"""
Standalone Prakriti eval for the robustness task (no lab-server dependencies).

Loads base Qwen/Qwen3-8B in 4-bit + the fine-tuned LoRA adapter, regenerates the final Rudra
turn of every chat in a test.jsonl (greedy), extracts the Prakriti code and scores it against
the doctor's code (`dr_prakriti`). Same prompt format and decoding as the original eval, which
gave 55.9% exact / 71.8% dominant on the unmodified test set.

Generate (one GPU; split across GPUs with --shard/--num_shards):
    python run_eval.py generate --test_file data/test.jsonl --adapter model --out preds/clean.jsonl
Score (merges shard files given as a glob):
    python run_eval.py score --test_file data/test.jsonl --preds "preds/clean*.jsonl"
"""
import argparse
import glob
import json
import os
import re
from collections import Counter

CODES = ["VPK", "VKP", "PVK", "PKV", "KVP", "KPV"]
CODE_RE = re.compile(r"\b([VPK]{3})\b")
NAME_RE = re.compile(r"\b(Vata|Pitta|Kapha)[\s-]+(Vata|Pitta|Kapha)[\s-]+(Vata|Pitta|Kapha)\b", re.I)


def prakriti_code(text):
    """First standalone 3-letter code ("PKV"), else a "Pitta-Kapha-Vata" style name; None if neither."""
    m = CODE_RE.search(text)
    if m:
        return m.group(1)
    m = NAME_RE.search(text)
    if m and len({g.lower() for g in m.groups()}) == 3:
        return "".join(g[0].upper() for g in m.groups())
    return None


def generate(args):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    rows = [json.loads(l) for l in open(args.test_file)]
    shard = [(i, r) for i, r in enumerate(rows) if i % args.num_shards == args.shard][: args.limit]
    out_path = args.out if args.num_shards == 1 else args.out.replace(".jsonl", f"_shard{args.shard}.jsonl")
    done = set()
    if os.path.exists(out_path):  # resume
        done = {json.loads(l)["idx"] for l in open(out_path)}
    shard = [(i, r) for i, r in shard if i not in done]
    pre = {i: args.prefill.replace("\\n", "\n") for i in range(len(rows))}
    if args.prefill_file:  # per-chat prefill: {"idx": i, "prefill": text}; chats without one are skipped
        pre = {g["idx"]: g["prefill"] for g in map(json.loads, open(args.prefill_file))}
        shard = [(i, r) for i, r in shard if i in pre]

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True),
        torch_dtype=torch.float16,
        device_map={"": 0},
        attn_implementation="sdpa",
    )
    model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "a") as f:
        for b in range(0, len(shard), args.batch_size):
            batch = shard[b : b + args.batch_size]
            # Everything except the held-out final Rudra turn, ending with an open assistant turn
            prompts = [tokenizer.apply_chat_template(r["messages"][:-1], tokenize=False, add_generation_prompt=True,
                                                     enable_thinking=args.enable_thinking) + pre[i]
                       for i, r in batch]
            enc = tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
            with torch.no_grad():
                gen = model.generate(**enc, max_new_tokens=args.max_new_tokens, do_sample=False,
                                     eos_token_id=[tokenizer.eos_token_id])
            texts = tokenizer.batch_decode(gen[:, enc["input_ids"].shape[1] :], skip_special_tokens=True)
            texts = [pre[i] + t for (i, _), t in zip(batch, texts)]  # keep the forced start in the prediction
            for (i, r), t in zip(batch, texts):
                f.write(json.dumps({"idx": i, "id": r["id"], "prediction": t.strip()}, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[shard {args.shard}] {b + len(batch)}/{len(shard)}", flush=True)


def score(args):
    rows = [json.loads(l) for l in open(args.test_file)]
    preds = {}
    for p in sorted(glob.glob(args.preds)):
        for l in open(p):
            g = json.loads(l)
            preds[g["idx"]] = prakriti_code(g["prediction"])
    missing = len(rows) - len(preds)
    gold = [r["dr_prakriti"] for i, r in enumerate(rows) if i in preds]
    pred = [preds[i] for i in range(len(rows)) if i in preds]
    n = len(pred)
    exact = sum(p == g for p, g in zip(pred, gold)) / n
    dominant = sum(p is not None and p[0] == g[0] for p, g in zip(pred, gold)) / n
    pc, gc = Counter(pred), Counter(gold)
    chance = sum(pc[c] * gc[c] for c in CODES) / n ** 2
    result = {
        "n_scored": n, "n_missing": missing, "no_code": pred.count(None),
        "exact_acc": round(exact, 4), "dominant_acc": round(dominant, 4),
        "cohen_kappa": round((exact - chance) / (1 - chance), 4),
        "predicted_codes": dict(pc.most_common()),
    }
    print(json.dumps(result, indent=2))
    if missing:
        print(f"WARNING: {missing} chats have no prediction yet")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--test_file", required=True)
    g.add_argument("--adapter", required=True, help="folder with adapter_config.json + adapter_model.safetensors")
    g.add_argument("--out", required=True)
    g.add_argument("--base_model", default="Qwen/Qwen3-8B")
    g.add_argument("--batch_size", type=int, default=4)
    g.add_argument("--max_new_tokens", type=int, default=700)
    g.add_argument("--enable_thinking", action="store_true",
                   help="leave the <think> block open (for adapters trained with a chain of thought)")
    g.add_argument("--prefill", default="", help="text forced at the start of the reply (\\n = newline), e.g. "
                   "'<think>\\nStep 1. Signs in each answer:\\n'; it is kept in the saved prediction")
    g.add_argument("--prefill_file", default=None, help="jsonl of {idx, prefill}: a different forced start per chat")
    g.add_argument("--shard", type=int, default=0)
    g.add_argument("--num_shards", type=int, default=1)
    g.add_argument("--limit", type=int, default=None, help="only the first N chats of the shard (smoke test)")
    s = sub.add_parser("score")
    s.add_argument("--test_file", required=True)
    s.add_argument("--preds", required=True, help="prediction file or glob of shard files")
    args = parser.parse_args()
    generate(args) if args.cmd == "generate" else score(args)


if __name__ == "__main__":
    main()
