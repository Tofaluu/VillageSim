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


class Examples(torch.utils.data.Dataset):
    """Each example as tokens, with only the reply's tokens counted in the loss."""

    def __init__(self, rows, tok, max_len):
        self.items = []
        for r in rows:
            msgs = r["messages"]
            # the game asks with thinking off ("think": false): hybrid models (Qwen3 8B/14B) then start the reply after
            # an empty thinking block, so the examples are laid out that way; templates without the switch ignore it
            prompt = tok.apply_chat_template(msgs[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
            full = prompt + msgs[-1]["content"] + tok.eos_token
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
    model = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
                                             target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.print_trainable_parameters()

    train = Examples(load(args.data), tok, args.max_len)
    val_path = args.data.replace(".jsonl", "_val.jsonl")
    val = Examples(load(val_path), tok, args.max_len) if os.path.exists(val_path) else None
    print("examples: %d train, %d held back" % (len(train), len(val) if val else 0))
    steps = math.ceil(len(train) / args.accum * args.epochs)
    trainer = Trainer(
        model=model, train_dataset=train, eval_dataset=val,
        data_collator=lambda b: collate(b, tok.pad_token_id),
        args=TrainingArguments(output_dir=args.out, per_device_train_batch_size=1, gradient_accumulation_steps=args.accum,
                               num_train_epochs=args.epochs, learning_rate=args.lr, lr_scheduler_type="cosine",
                               warmup_steps=max(1, steps // 20), logging_steps=5, save_strategy="no",
                               eval_strategy="epoch" if val else "no", per_device_eval_batch_size=1,
                               bf16=True, gradient_checkpointing=True, report_to=[], remove_unused_columns=False))
    trainer.train()
    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    print("saved", args.out)


if __name__ == "__main__":
    main()
