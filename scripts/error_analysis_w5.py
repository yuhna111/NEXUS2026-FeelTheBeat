"""Phân tích lỗi tuần 5: tách lỗi truy xuất với lỗi sinh ở cấu hình RAG (mặc định C4).

Với mỗi câu trả lời (mô hình × câu hỏi):
  - gold_in_ctx: có ít nhất một khoản vàng (gold_clause_ids) trong top-k context_ids (Recall@k, spec §5.4).
  - all_gold_in_ctx: mọi khoản vàng đều có trong top-k (quan trọng cho câu nhiều bước).
  - nhãn: auto_label nếu luật chấm được; nếu NEEDS_JUDGE thì lấy nhãn người từ
    outputs/human_w5/labels/*.jsonl (nhãn chấm tay mù tuần 5). Chưa có nhãn người -> PENDING.

Bảng chéo cho ra:
  - lỗi truy xuất  = câu lỗi thời (STALE/BLENDED) mà khoản vàng KHÔNG có trong ngữ cảnh;
  - lỗi sinh / bám trí nhớ cũ = câu lỗi thời dù khoản vàng CÓ trong ngữ cảnh (PBER, spec §5.5).

Không dùng AI để gán nhãn; chỉ ghép nhãn luật và nhãn người đã có.

    python scripts/error_analysis_w5.py            # C4, k=5
    python scripts/error_analysis_w5.py --config C3
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.metrics import DEFAULT_ENTITY_MAPS, auto_label, load_vocab  # noqa: E402
from eval.qa_schema import recall_gold_ids  # noqa: E402

MODELS = ("gemini-flash", "qwen-7b", "llama-3.1-8b")
SUBDIRS = ("pilot_80_v0.3", "tv1_v0.3", "tv3_v0.3")
STALEISH = {"STALE", "BLENDED"}


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_contexts(outputs: Path, cfg: str, model: str) -> dict[str, list[str]]:
    """context_ids nằm trong đầu ra C4; C2/C3 nằm ở outputs/contexts/<subdir>/<cfg>.jsonl."""
    ctx: dict[str, list[str]] = {}
    for sd in SUBDIRS:
        p = outputs / sd / cfg / f"{model}.jsonl"
        if p.exists():
            for r in load_jsonl(p):
                if r.get("context_ids"):
                    ctx[r["question_id"]] = r["context_ids"]
        pc = outputs / "contexts" / sd / f"{cfg}.jsonl"
        if pc.exists():
            for r in load_jsonl(pc):
                ctx.setdefault(r["question_id"], r["context_ids"])
    return ctx


def load_human(labels_dir: Path) -> dict[tuple[str, str, str], list[str]]:
    out: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    for p in sorted(labels_dir.glob("TV*.jsonl")):
        for r in load_jsonl(p):
            out[(r["question_id"], r["model_id"], r["config"])].append(r["label"])
    adj = labels_dir.parent / "adjudicated_w5.jsonl"  # nhãn đã phân xử cho câu chấm chồng bất đồng
    if adj.exists():
        for r in load_jsonl(adj):
            out[(r["question_id"], r["model_id"], r["config"])] = [r["label"]]
    return out


def resolve_human(labels: list[str]) -> str:
    if not labels:
        return "PENDING"
    if len(set(labels)) == 1:
        return labels[0]
    return "DISAGREE"  # câu chấm chồng mà hai người khác nhau: chờ phân xử, không tự chọn


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", type=Path, default=ROOT / "data/benchmark/benchmark_v0.3.jsonl")
    ap.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    ap.add_argument("--labels-dir", type=Path, default=ROOT / "outputs/human_w5/labels")
    ap.add_argument("--config", default="C4")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "results/error_analysis_w5")
    args = ap.parse_args()

    bench = {r["id"]: r for r in load_jsonl(args.bench)}
    vocab = load_vocab(DEFAULT_ENTITY_MAPS, bench.values())
    human = load_human(args.labels_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for model in MODELS:
        ctx = load_contexts(args.outputs, args.config, model)
        for sd in SUBDIRS:
            p = args.outputs / sd / args.config / f"{model}.jsonl"
            if not p.exists():
                continue
            for pr in load_jsonl(p):
                q = bench.get(pr["question_id"])
                if q is None or (pr.get("prompt") and q["question"] not in pr["prompt"]):
                    continue
                gold = recall_gold_ids(q)
                top = list(ctx.get(pr["question_id"], []))[: args.k]
                lab = auto_label(pr["output"], q, vocab)
                src = "rule"
                if lab == "NEEDS_JUDGE":
                    lab = resolve_human(human.get((pr["question_id"], model, args.config), []))
                    src = "human" if lab not in {"PENDING", "DISAGREE"} else lab.lower()
                rows.append({
                    "model": model, "config": args.config, "question_id": pr["question_id"],
                    "category": q.get("category"), "item_role": q.get("item_role"),
                    "n_gold": len(gold) if gold else 0,
                    "gold_in_ctx": None if not gold else bool(gold & set(top)),
                    "all_gold_in_ctx": None if not gold else gold <= set(top),
                    "label": lab, "label_source": src,
                })

    with (args.out_dir / f"items_{args.config}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = []
    groups = [(m, None) for m in MODELS] + [("ALL", None)]
    for model, _ in groups:
        sub = [r for r in rows if (model == "ALL" or r["model"] == model) and r["gold_in_ctx"] is not None]
        labelled = [r for r in sub if r["label"] not in {"PENDING", "DISAGREE"}]
        hit = [r for r in labelled if r["gold_in_ctx"]]
        miss = [r for r in labelled if not r["gold_in_ctx"]]
        stale_hit = sum(r["label"] in STALEISH for r in hit)
        stale_miss = sum(r["label"] in STALEISH for r in miss)
        stale_all = stale_hit + stale_miss
        summary.append({
            "model": model, "config": args.config, "k": args.k,
            "n_with_gold": len(sub),
            "recall_at_k": round(sum(r["gold_in_ctx"] for r in sub) / len(sub), 4) if sub else None,
            "all_gold_at_k": round(sum(r["all_gold_in_ctx"] for r in sub) / len(sub), 4) if sub else None,
            "n_labelled": len(labelled),
            "n_pending": sum(r["label"] == "PENDING" for r in sub),
            "n_disagree": sum(r["label"] == "DISAGREE" for r in sub),
            "n_hit": len(hit), "staleish_when_hit": stale_hit,
            "PBER": round(stale_hit / len(hit), 4) if hit else None,
            "n_miss": len(miss), "staleish_when_miss": stale_miss,
            "stale_rate_when_miss": round(stale_miss / len(miss), 4) if miss else None,
            "share_staleish_from_retrieval": round(stale_miss / stale_all, 4) if stale_all else None,
            "correct_when_hit": sum(r["label"] == "CORRECT_CURRENT" for r in hit),
            "correct_when_miss": sum(r["label"] == "CORRECT_CURRENT" for r in miss),
        })

    with (args.out_dir / f"summary_{args.config}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    by_cat = Counter()
    for r in rows:
        if r["gold_in_ctx"] is not None and r["model"] == MODELS[0]:
            by_cat[(r["category"], r["gold_in_ctx"])] += 1
    for s in summary:
        print(json.dumps(s, ensure_ascii=False))
    print("recall theo nhóm (một mô hình, vì cùng bộ truy xuất):")
    for cat in sorted({c for c, _ in by_cat}):
        h, m = by_cat[(cat, True)], by_cat[(cat, False)]
        print(f"  {cat}: {h}/{h + m}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
