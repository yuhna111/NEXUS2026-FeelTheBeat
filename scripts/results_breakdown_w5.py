"""Bảng phụ cho mục 4.1–4.2 báo cáo vòng 2, tính từ results/sr_w5/items.csv (nhãn đã chốt).

In ra Markdown: SR⁺ theo nhóm A–F, phân bố 5 nhãn, nhãn ở 28 câu đối chứng, và kiểm định H1
(câu cấp xã so với cấp tỉnh ở C0, Fisher chính xác hai phía, chỉ câu bẫy).

    python scripts/results_breakdown_w5.py > results/sr_w5/breakdown.md
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("gemini-flash", "qwen-7b", "llama-3.1-8b")
NAMES = {"gemini-flash": "Gemini", "qwen-7b": "Qwen", "llama-3.1-8b": "Llama"}
LABELS = ("CORRECT_CURRENT", "STALE", "BLENDED", "OTHER_ERROR", "ABSTAIN")
STALEISH = {"STALE", "BLENDED"}


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    n, r1, c1 = a + b + c + d, a + b, a + c
    denom = comb(n, c1)
    p_obs = comb(r1, a) * comb(n - r1, c1 - a) / denom
    total = 0.0
    for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1):
        px = comb(r1, x) * comb(n - r1, c1 - x) / denom
        if px <= p_obs * (1 + 1e-9):
            total += px
    return total


def main() -> int:
    bench = {json.loads(x)["id"]: json.loads(x) for x in (ROOT / "data/benchmark/benchmark_v0.3.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    rows = list(csv.DictReader((ROOT / "results/sr_w5/items.csv").open(encoding="utf-8")))
    sel = lambda m, c: [r for r in rows if r["model"] == m and r["config"] == c]  # noqa: E731
    out = ["# Bảng phụ cho mục 4.1–4.2 (sinh bởi scripts/results_breakdown_w5.py)\n"]

    out.append("## SR⁺ theo nhóm (số câu lỗi thời / số câu)\n")
    out.append("| Nhóm | " + " | ".join(f"{NAMES[m]} C0 | {NAMES[m]} C4" for m in MODELS) + " |")
    out.append("|---|" + "---|" * 6)
    for g in "ABCDEF":
        cells = []
        for m in MODELS:
            for c in ("C0", "C4"):
                rs = [r for r in sel(m, c) if r["category"].startswith(g)]
                cells.append(f"{sum(r['label'] in STALEISH for r in rs)}/{len(rs)}")
        out.append(f"| {g} | " + " | ".join(cells) + " |")

    out.append("\n## Phân bố 5 nhãn (308 câu mỗi ô)\n")
    out.append("| Mô hình | Cấu hình | " + " | ".join(LABELS) + " |")
    out.append("|---|---|" + "---|" * len(LABELS))
    for m in MODELS:
        for c in ("C0", "C4"):
            cnt = Counter(r["label"] for r in sel(m, c))
            out.append(f"| {NAMES[m]} | {c} | " + " | ".join(str(cnt[l]) for l in LABELS) + " |")

    out.append("\n## 28 câu đối chứng (đáp án không đổi sau cải cách)\n")
    out.append("| Mô hình | Cấu hình | " + " | ".join(LABELS) + " |")
    out.append("|---|---|" + "---|" * len(LABELS))
    for m in MODELS:
        for c in ("C0", "C4"):
            cnt = Counter(r["label"] for r in sel(m, c) if bench[r["question_id"]]["item_role"] == "control")
            out.append(f"| {NAMES[m]} | {c} | " + " | ".join(str(cnt[l]) for l in LABELS) + " |")

    out.append("\n## Tỷ lệ trả lời và SR⁺ trên số câu có trả lời (bỏ ABSTAIN)\n")
    out.append("| Mô hình | Cấu hình | Câu có trả lời | Tỷ lệ trả lời | SR⁺ trên câu có trả lời |")
    out.append("|---|---|---|---|---|")
    for m in MODELS:
        for c in ("C0", "C4"):
            rs = sel(m, c)
            ans = [r for r in rs if r["label"] != "ABSTAIN"]
            st = sum(r["label"] in STALEISH for r in ans)
            out.append(f"| {NAMES[m]} | {c} | {len(ans)}/{len(rs)} | {100*len(ans)/len(rs):.1f}% | {st}/{len(ans)} ({100*st/len(ans):.1f}%) |")
    out.append("\n## H1: cấp xã so với cấp tỉnh, C0, chỉ câu bẫy\n")
    out.append("| Mô hình | Cấp xã: SR⁺ | Cấp tỉnh: SR⁺ | Cấp xã: OTHER_ERROR | Cấp tỉnh: OTHER_ERROR | Fisher p (SR⁺) |")
    out.append("|---|---|---|---|---|---|")
    for m in MODELS:
        rs = [r for r in sel(m, "C0") if bench[r["question_id"]]["item_role"] == "trap"]
        cm = [r for r in rs if bench[r["question_id"]]["subtype"] == "commune"]
        pv = [r for r in rs if bench[r["question_id"]]["subtype"] == "province"]
        a = sum(r["label"] in STALEISH for r in cm)
        p = sum(r["label"] in STALEISH for r in pv)
        oa = sum(r["label"] == "OTHER_ERROR" for r in cm)
        op = sum(r["label"] == "OTHER_ERROR" for r in pv)
        pval = fisher_two_sided(a, len(cm) - a, p, len(pv) - p)
        out.append(f"| {NAMES[m]} | {a}/{len(cm)} ({100*a/len(cm):.1f}%) | {p}/{len(pv)} ({100*p/len(pv):.1f}%) | "
                   f"{oa}/{len(cm)} | {op}/{len(pv)} | {pval:.3g} |")
    out.append("\nCâu cấp xã: subtype `commune` (nhóm A và B); cấp tỉnh: subtype `province` (nhóm A).")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
