"""
Train a LoRA add-on for a local model on the training examples (Claude, 2026-11-28). The base model is loaded in 4
bits (QLoRA) so a 4B-14B model trains on a 16 GB card; only the reply part of each example is learned from (the
input is context, not something to imitate). Run in the training environment (C:/Users/Tofalu/ml/lora-env), not
the game's Python.

    C:/Users/Tofalu/ml/lora-env/Scripts/python.exe tools/finetune/train_lora.py \
        --base C:/Users/Tofalu/ml/base/Qwen3-4B-Instruct-2507 --data Saved/train/examples.jsonl \
        --out C:/Users/Tofalu/ml/adapters/village-4b

Then tools/finetune/merge_and_export.py makes it a model the game's local runner (Ollama) can load.
"""
import argparse
import json
import math
import os

import torch
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments


def load(path):
    return [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]


def reply_end(tok, _cache={}):
    """What the chat template puts after a reply (Qwen: "<|im_end|>\\n", Gemma 4: "<turn|>\\n"), read off the template
    itself: the model's general end token is not always the turn's end (Gemma 4's is "<eos>"), and a reply learnt
    ending in the wrong one doesn't stop where the runner expects."""
    if id(tok) not in _cache:
        mark = "XQZREPLYQZX"
        text = tok.apply_chat_template([{"role": "user", "content": "hi"}, {"role": "assistant", "content": mark}],
                                       tokenize=False, enable_thinking=False)
        end = text[text.rfind(mark) + len(mark):]
        _cache[id(tok)] = end.rstrip("\n") or tok.eos_token  # the turn's end token; a trailing newline is the next turn's
    return _cache[id(tok)]


class Examples(torch.utils.data.Dataset):
    """Each example as tokens, with only the reply's tokens counted in the loss."""

    def __init__(self, rows, tok, max_len):
        self.items = []
        for r in rows:
            msgs = r["messages"]
            # the game asks with thinking off ("think": false): hybrid models (Qwen3 8B/14B) then start the reply after
            # an empty thinking block, so the examples are laid out that way; templates without the switch ignore it
            prompt = tok.apply_chat_template(msgs[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
            full = prompt + msgs[-1]["content"] + reply_end(tok)
            p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
            ids = tok(full, add_special_tokens=False)["input_ids"]
            if len(ids) > max_len:  # keep the end (the latest talk, the line and the reply), drop the oldest
                cut = len(ids) - max_len
                ids, p_len = ids[cut:], max(0, len(p_ids) - cut)
            else:
                p_len = len(p_ids)
            labels = [-100] * p_len + ids[p_len:]
            if all(x == -100 for x in labels):
                continue
            self.items.append((ids, labels))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        ids, labels = self.items[i]
        return {"input_ids": ids, "labels": labels}


def collate(batch, pad_id):
    n = max(len(b["input_ids"]) for b in batch)
    ids = [b["input_ids"] + [pad_id] * (n - len(b["input_ids"])) for b in batch]
    labels = [b["labels"] + [-100] * (n - len(b["labels"])) for b in batch]
    mask = [[1] * len(b["input_ids"]) + [0] * (n - len(b["input_ids"])) for b in batch]
    return {"input_ids": torch.tensor(ids), "labels": torch.tensor(labels), "attention_mask": torch.tensor(mask)}


class ReplyOnlyTrainer(Trainer):
    """Scores (one per word of the vocabulary at each position) are worked out for the reply only: the loss is the
    reply's alone, and over a whole 2k-token input a 262k-word vocabulary (Gemma 4, Nemotron Bolt) makes those scores
    several GB with their gradients, more than a 16 GB card has left. The labelled tokens run from the end of the
    input to the end of each row, so keeping the last positions from the earliest labelled one keeps them all."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.model_accepts_loss_kwargs = True  # the loss below is already divided by the batch's labelled tokens

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs.pop("labels")
        n = labels.shape[1]
        first = int((labels != -100).float().argmax(dim=1).min())
        keep = min(n, n - first + 1)  # the position before the first labelled token predicts it
        out = model(**inputs, logits_to_keep=keep)
        logits = out.logits[:, :-1].float()
        target = labels[:, n - keep + 1:].to(logits.device)
        loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), target.reshape(-1),
                                                 ignore_index=-100, reduction="sum")
        loss = loss / (num_items_in_batch if num_items_in_batch is not None else (target != -100).sum())
        return (loss, out) if return_outputs else loss


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=3072)
    ap.add_argument("--accum", type=int, default=8)
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.base)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.base, device_map={"": 0}, torch_dtype=torch.bfloat16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True))
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    projs = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    # a model with image/audio parts (Gemma 4, Nemotron Bolt) uses the same layer names there: train the language
    # part only, the game sends text
    lm = any(".language_model." in n or n.startswith("language_model.") for n, _ in model.named_modules())
    targets = (r".*language_model.*\.(%s)$" % "|".join(projs)) if lm else projs
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
                                             target_modules=targets))
    model.print_trainable_parameters()

    train = Examples(load(args.data), tok, args.max_len)
    val_path = args.data.replace(".jsonl", "_val.jsonl")
    val = Examples(load(val_path), tok, args.max_len) if os.path.exists(val_path) else None
    print("examples: %d train, %d held back" % (len(train), len(val) if val else 0))
    steps = math.ceil(len(train) / args.accum * args.epochs)
    trainer = ReplyOnlyTrainer(
        model=model, train_dataset=train, eval_dataset=val,
        data_collator=lambda b: collate(b, tok.pad_token_id),
        args=TrainingArguments(output_dir=args.out, per_device_train_batch_size=1, gradient_accumulation_steps=args.accum,
                               num_train_epochs=args.epochs, learning_rate=args.lr, lr_scheduler_type="cosine",
                               warmup_steps=max(1, steps // 20), logging_steps=5,
                               # a checkpoint every 100 steps (owner), the last two kept, and the run resumes from the newest:
                               # a Windows Update restart at step 316 of 344 lost a 3-hour run (12-02)
                               save_strategy="steps", save_steps=100, save_total_limit=2,
                               eval_strategy="epoch" if val else "no", per_device_eval_batch_size=1,
                               bf16=True, gradient_checkpointing=True, report_to=[], remove_unused_columns=False))
    import glob as _glob
    resume = bool(_glob.glob(os.path.join(args.out, "checkpoint-*")))
    if resume:
        print("resuming from the newest checkpoint in", args.out)
    trainer.train(resume_from_checkpoint=True if resume else None)
    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    print("saved", args.out)


if __name__ == "__main__":
    main()
