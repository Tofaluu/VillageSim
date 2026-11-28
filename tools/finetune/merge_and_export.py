"""
Make a trained LoRA add-on a model the game's local runner can load (Claude, 2026-11-28): fold the add-on into the
base (full precision), then have Ollama import and compress it (q4_K_M, as the game's models are), with the chat
template of the Ollama model it stands in for. The result is a new model name; the old one is untouched, so going
back is a setting.

    C:/Users/Tofalu/ml/lora-env/Scripts/python.exe tools/finetune/merge_and_export.py \
        --base C:/Users/Tofalu/ml/base/Qwen3-4B-Instruct-2507 --adapter C:/Users/Tofalu/ml/adapters/village-4b \
        --like qwen3:4b-instruct-2507-q4_K_M --name village-4b
"""
import argparse
import os
import re
import shutil
import subprocess

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--like", required=True, help="the Ollama model whose template and settings to keep")
    ap.add_argument("--name", required=True)
    ap.add_argument("--quantize", default="q4_K_M")
    args = ap.parse_args()

    merged = args.adapter.rstrip("/\\") + "-merged"
    if os.path.exists(merged):
        shutil.rmtree(merged)
    model = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.bfloat16, device_map={"": "cpu"})
    model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
    model.save_pretrained(merged, safe_serialization=True)
    AutoTokenizer.from_pretrained(args.base).save_pretrained(merged)
    print("merged into", merged)

    like = subprocess.run(["ollama", "show", "--modelfile", args.like], capture_output=True, text=True, encoding="utf-8").stdout
    keep = [l for l in like.splitlines() if re.match(r"^(TEMPLATE|PARAMETER|SYSTEM)\b", l) or (l and not l.startswith(("FROM", "#")))]
    # TEMPLATE blocks span lines in triple quotes: keep everything after the FROM line, the template included
    body = like.split("\n", 1)[1] if like.startswith("#") else like
    body = "\n".join(l for l in body.splitlines() if not l.startswith("FROM"))
    modelfile = os.path.join(merged, "Modelfile")
    open(modelfile, "w", encoding="utf-8").write("FROM %s\n%s\n" % (merged.replace("\\", "/"), body))
    subprocess.run(["ollama", "create", args.name, "--quantize", args.quantize, "-f", modelfile], check=True)
    print("ollama model:", args.name, "(%d template lines kept)" % len(keep))


if __name__ == "__main__":
    main()
