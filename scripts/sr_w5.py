"""Tính SR, SR⁺ tuần 5 cho 3 mô hình × C0, C4 trên 308 câu, dùng nhãn người cho phần NEEDS_JUDGE.

Nhãn mỗi câu trả lời:
  - auto_label nếu luật chấm được;
  - NEEDS_JUDGE -> nhãn chấm tay tuần 5 (outputs/human_w5/labels/TV*.jsonl);
  - câu chấm chồng mà hai người khác nhau -> DISAGREE, chờ cả nhóm phân xử. Khi đó báo
    khoảng [cận dưới, cận trên]: cận dưới coi DISAGREE là không lỗi thời, cận trên coi là lỗi thời
    nếu ít nhất một người gán lỗi thời. Có file phân xử (--adjudicated) thì dùng nhãn đã chốt.

Khoảng tin cậy: bootstrap 1.000 lần, seed 0 (eval.metrics.bootstrap_ci), tính trên cận dưới.
McNemar C0 so với C4 (cặp theo câu) cho SR⁺, dùng eval.metrics.mcnemar_exact.
Không gán nhãn bằng AI.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.metrics import DEFAULT_ENTITY_MAPS, auto_label, bootstrap_ci, load_vocab, mcnemar_exact  # noqa: E402

MODELS = ("gemini-flash", "qwen-7b", "llama-3.1-8b")
CONFIGS = ("C0", "C4")
SUBDIRS = ("pilot_80_v0.3", "tv1_v0.3", "tv3_v0.3")


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def human_labels(labels_dir: Path, adjudicated: Path | None) -> dict[tuple, dict]:
    raw: dict[tuple, list[str]] = defaultdict(list)
    for p in sorted(labels_dir.glob("TV*.jsonl")):
        for r in load_jsonl(p):
            raw[(r["question_id"], r["model_id"], r["config"])].append(r["label"])
    adj = {}
    if adjudicated and adjudicated.exists():
        for r in load_jsonl(adjudicated):
            adj[(r["question_id"], r["model_id"], r["config"])] = r["label"]
    out = {}
    for k, labs in raw.items():
        if k in adj:
            out[k] = {"label": adj[k], "all": labs}
        elif len(set(labs)) == 1:
            out[k] = {"label": labs[0], "all": labs}
        else:
            out[k] = {"label": "DISAGREE", "all": labs}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bench", type=Path, default=ROOT / "data/benchmark/benchmark_v0.3.jsonl")
    ap.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    ap.add_argument("--labels-dir", type=Path, default=ROOT / "outputs/human_w5/labels")
    ap.add_argument("--adjudicated", type=Path, default=ROOT / "outputs/human_w5/adjudicated_w5.jsonl")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "results/sr_w5")
    ap.add_argument("--bootstrap", type=int, default=1000)
    args = ap.parse_args()

    bench = {r["id"]: r for r in load_jsonl(args.bench)}
    vocab = load_vocab(DEFAULT_ENTITY_MAPS, bench.values())
    human = human_labels(args.labels_dir, args.adjudicated)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    items: list[dict] = []
    for model in MODELS:
        for cfg in CONFIGS:
            for sd in SUBDIRS:
                p = args.outputs / sd / cfg / f"{model}.jsonl"
                if not p.exists():
                    continue
                for pr in load_jsonl(p):
                    q = bench.get(pr["question_id"])
                    if q is None or (pr.get("prompt") and q["question"] not in pr["prompt"]):
                        continue
                    lab, src, alls = auto_label(pr["output"], q, vocab), "rule", []
                    if lab == "NEEDS_JUDGE":
                        h = human.get((pr["question_id"], model, cfg))
                        lab, src, alls = (h["label"], "human", h["all"]) if h else ("PENDING", "pending", [])
                    items.append({"model": model, "config": cfg, "question_id": pr["question_id"],
                                  "category": q.get("category"), "label": lab, "source": src,
                                  "human_labels": "+".join(alls)})

    with (args.out_dir / "items.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)

    def flags(rows, S, upper=False):
        out = []
        for r in rows:
            if r["label"] == "DISAGREE":
                out.append(upper and any(x in S for x in r["human_labels"].split("+")))
            else:
                out.append(r["label"] in S)
        return out

    summary = []
    by = defaultdict(list)
    for r in items:
        by[(r["model"], r["config"])].append(r)
    for (model, cfg), rows in sorted(by.items(), key=lambda x: (MODELS.index(x[0][0]), x[0][1])):
        n = len(rows)
        row = {"model": model, "config": cfg, "n": n,
               "n_rule": sum(r["source"] == "rule" for r in rows),
               "n_human": sum(r["source"] == "human" for r in rows),
               "n_pending": sum(r["label"] == "PENDING" for r in rows),
               "n_disagree": sum(r["label"] == "DISAGREE" for r in rows)}
        for name, S in (("SR", {"STALE"}), ("SRplus", {"STALE", "BLENDED"}), ("correct", {"CORRECT_CURRENT"})):
            lo = flags(rows, S)
            hi = flags(rows, S, upper=True)
            ci = bootstrap_ci([float(x) for x in lo], n_boot=args.bootstrap, seed=0)
            row[name] = round(sum(lo) / n, 4)
            row[f"{name}_upper"] = round(sum(hi) / n, 4)
            row[f"{name}_ci_lo"], row[f"{name}_ci_hi"] = (round(ci[0], 4), round(ci[1], 4)) if ci else (None, None)
        summary.append(row)

    with (args.out_dir / "summary.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    mc = []
    for model in MODELS:
        a = {r["question_id"]: r for r in by[(model, "C0")]}
        b = {r["question_id"]: r for r in by[(model, "C4")]}
        qs = sorted(set(a) & set(b))
        fa = flags([a[q] for q in qs], {"STALE", "BLENDED"})
        fb = flags([b[q] for q in qs], {"STALE", "BLENDED"})
        n10 = sum(x and not y for x, y in zip(fa, fb))
        n01 = sum(y and not x for x, y in zip(fa, fb))
        res = mcnemar_exact(n10, n01)
        p = res["p_value"] if isinstance(res, dict) else res
        mc.append({"model": model, "n_pairs": len(qs), "staleplus_C0_only": n10, "staleplus_C4_only": n01, "p_value": p})
    with (args.out_dir / "mcnemar_C0_C4_srplus.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mc[0].keys()))
        w.writeheader()
        w.writerows(mc)

    for s in summary:
        print(json.dumps(s, ensure_ascii=False))
    for m in mc:
        print(json.dumps(m, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
