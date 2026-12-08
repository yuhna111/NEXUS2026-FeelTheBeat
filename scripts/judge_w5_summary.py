"""Tổng hợp kết quả giám khảo Mistral-Nemo tuần 5 (TV2): κ với nhãn người và SR/SR⁺ phụ cho C2, C3.

Đầu vào: `results/judge_w5/<judge>/<bộ>/<cấu hình>/<mô hình>.jsonl` do `notebooks/06_judge_w5_kaggle.ipynb`
sinh ra (`eval.judge --only-pending`: câu luật chấm được giữ nhãn luật, câu NEEDS_JUDGE do giám khảo chấm).

1. κ giám khảo–người trên các câu NEEDS_JUDGE của C0, C4 (619 câu). Nhãn người = nhãn chấm tay tuần 5,
   câu chấm chồng dùng nhãn đã phân xử (`outputs/human_w5/adjudicated_w5.jsonl`). Các nhãn này chưa từng
   được dùng để chỉnh `eval/judge_prompt_v1.txt` (prompt chỉ chỉnh trên 90 câu pilot tuần 3–4), nên κ ở
   đây là κ ngoài mẫu. Báo κ 5 nhãn, κ nhị phân STALE (SR) và STALE+BLENDED (SR⁺), kèm bootstrap 95%.
2. Độ lệch của giám khảo trên C0, C4: SR⁺ tính bằng nhãn giám khảo so với SR⁺ tính bằng nhãn người
   (cùng phần nhãn luật). Dùng để đọc số C2, C3 cho đúng chiều lệch.
3. SR, SR⁺ cho C2, C3 (luật + giám khảo) kèm bootstrap 95%. Đây là kết quả phụ: phần NEEDS_JUDGE của
   C2, C3 không có nhãn người.

Câu giám khảo trả lời không đọc được nhãn (label = NEEDS_JUDGE) được đếm riêng (`n_unparsed`) và tính
là không lỗi thời ở cận dưới, lỗi thời ở cận trên.

    python scripts/judge_w5_summary.py --judge mistral-nemo-12b
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.metrics import LABELS, bootstrap_ci, cohen_kappa, mcnemar_exact  # noqa: E402
from scripts.sr_w5 import human_labels, load_jsonl  # noqa: E402

MODELS = ("gemini-flash", "qwen-7b", "llama-3.1-8b")
SUBDIRS = ("pilot_80_v0.3", "tv1_v0.3", "tv3_v0.3")
STALE = {"STALE"}
STALE_PLUS = {"STALE", "BLENDED"}
CONFIG_PAIRS = (("C0", "C2"), ("C2", "C3"), ("C3", "C4"), ("C0", "C3"))


def load_judge_rows(judge_dir: Path) -> list[dict]:
    """Đọc mọi file giám khảo; thêm model, config, bench từ đường dẫn."""
    rows = []
    for sd in SUBDIRS:
        for p in sorted((judge_dir / sd).glob("C*/*.jsonl")):
            cfg, model = p.parent.name, p.stem
            for r in load_jsonl(p):
                rows.append({**r, "model": model, "config": cfg, "bench": sd})
    return rows


def kappa_with_ci(a: list, b: list, n_boot: int = 1000, seed: int = 0) -> dict:
    k = cohen_kappa(a, b)
    rng = random.Random(seed)
    n = len(a)
    ks = []
    for _ in range(n_boot if n else 0):
        idx = [rng.randrange(n) for _ in range(n)]
        v = cohen_kappa([a[i] for i in idx], [b[i] for i in idx])
        if v is not None:
            ks.append(v)
    ks.sort()
    ci = (ks[int(0.025 * len(ks))], ks[min(len(ks) - 1, int(0.975 * len(ks)))]) if ks else (None, None)
    r4 = lambda x: None if x is None else round(x, 3)  # noqa: E731
    return {"kappa": r4(k), "ci_lo": r4(ci[0]), "ci_hi": r4(ci[1])}


def agreement_stats(pairs: list[tuple[str, str]], n_boot: int) -> dict:
    """pairs = [(nhãn người, nhãn giám khảo)] trên câu giám khảo trả nhãn hợp lệ."""
    h = [x for x, _ in pairs]
    j = [y for _, y in pairs]
    return {
        "n": len(pairs),
        "agree": sum(x == y for x, y in pairs),
        "kappa5": kappa_with_ci(h, j, n_boot),
        "kappa_SR": kappa_with_ci([x in STALE for x in h], [y in STALE for y in j], n_boot),
        "kappa_SRplus": kappa_with_ci([x in STALE_PLUS for x in h], [y in STALE_PLUS for y in j], n_boot),
    }


def rate_row(labels: list[str], n_boot: int) -> dict:
    n = len(labels)
    out = {"n": n, "n_unparsed": sum(lab not in LABELS for lab in labels)}
    for name, S in (("SR", STALE), ("SRplus", STALE_PLUS), ("correct", {"CORRECT_CURRENT"})):
        lo = [float(lab in S) for lab in labels]
        hi = [float(lab in S or (lab not in LABELS and name != "correct")) for lab in labels]
        ci = bootstrap_ci(lo, n_boot=n_boot, seed=0)
        out[name] = round(sum(lo) / n, 4) if n else None
        out[f"{name}_upper"] = round(sum(hi) / n, 4) if n else None
        out[f"{name}_ci_lo"], out[f"{name}_ci_hi"] = (round(ci[0], 4), round(ci[1], 4)) if ci else (None, None)
    return out


def summarize(rows: list[dict], human: dict, n_boot: int) -> dict:
    judged = [r for r in rows if r.get("source") == "llm_judge"]

    # 1. κ trên C0, C4 (câu NEEDS_JUDGE có nhãn người chốt)
    pairs_by: dict[str, list[tuple[str, str]]] = defaultdict(list)
    unparsed_c04 = 0
    missing_human = 0
    confusion: Counter = Counter()
    for r in judged:
        if r["config"] not in ("C0", "C4"):
            continue
        h = human.get((r["question_id"], r["model"], r["config"]))
        if not h or h["label"] not in LABELS:
            missing_human += 1
            continue
        if r["label"] not in LABELS:
            unparsed_c04 += 1
            continue
        pair = (h["label"], r["label"])
        confusion[pair] += 1
        for key in ("all", r["model"], r["config"]):
            pairs_by[key].append(pair)
    agreement = {k: agreement_stats(v, n_boot) for k, v in pairs_by.items()}

    # 2 + 3. SR theo mô hình × cấu hình
    by: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        by[(r["model"], r["config"])].append(r)
    rates = []
    for (model, cfg), rs in sorted(by.items(), key=lambda x: (MODELS.index(x[0][0]), x[0][1])):
        judge_labels = [r["label"] for r in rs]
        row = {"model": model, "config": cfg, "n_rule": sum(r.get("source") == "auto" for r in rs),
               "n_judge": sum(r.get("source") == "llm_judge" for r in rs)}
        row.update({f"judge_{k}": v for k, v in rate_row(judge_labels, n_boot).items()})
        if cfg in ("C0", "C4"):
            human_based = []
            for r in rs:
                if r.get("source") == "llm_judge":
                    h = human.get((r["question_id"], model, cfg))
                    human_based.append(h["label"] if h else "MISSING")
                else:
                    human_based.append(r["label"])
            hr = rate_row(human_based, n_boot)
            row.update({"human_SR": hr["SR"], "human_SRplus": hr["SRplus"],
                        "bias_SRplus_pp": round(100 * (row["judge_SRplus"] - hr["SRplus"]), 1)})
        rates.append(row)

    # 4. McNemar từng cặp cấu hình trên SR⁺, cùng nguồn nhãn (luật + giám khảo) ở hai phía
    lab = {(r["model"], r["config"], r["bench"], r["question_id"]): r["label"] for r in rows}
    paired = []
    for model in MODELS:
        for a, b in CONFIG_PAIRS:
            keys = [k[2:] for k in lab if k[0] == model and k[1] == a and (model, b, *k[2:]) in lab]
            if not keys:
                continue
            xa = [lab[(model, a, *k)] in STALE_PLUS for k in keys]
            xb = [lab[(model, b, *k)] in STALE_PLUS for k in keys]
            n10 = sum(x and not y for x, y in zip(xa, xb))
            n01 = sum(y and not x for x, y in zip(xa, xb))
            paired.append({"model": model, "from": a, "to": b, "n": len(keys),
                           "SRplus_from": round(sum(xa) / len(keys), 4), "SRplus_to": round(sum(xb) / len(keys), 4),
                           "stale_only_from": n10, "stale_only_to": n01, "p_mcnemar": mcnemar_exact(n10, n01)})

    return {
        "agreement": agreement,
        "confusion_human_to_judge": {f"{h}->{j}": c for (h, j), c in confusion.most_common()},
        "n_unparsed_C0C4": unparsed_c04,
        "n_missing_human_C0C4": missing_human,
        "rates": rates,
        "paired_SRplus": paired,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judge", default="mistral-nemo-12b")
    ap.add_argument("--judge-root", type=Path, default=ROOT / "results/judge_w5")
    ap.add_argument("--labels-dir", type=Path, default=ROOT / "outputs/human_w5/labels")
    ap.add_argument("--adjudicated", type=Path, default=ROOT / "outputs/human_w5/adjudicated_w5.jsonl")
    ap.add_argument("--bootstrap", type=int, default=1000)
    a = ap.parse_args(argv)

    judge_dir = a.judge_root / a.judge
    rows = load_judge_rows(judge_dir)
    if not rows:
        print(f"Không có file giám khảo trong {judge_dir}", file=sys.stderr)
        return 1
    res = summarize(rows, human_labels(a.labels_dir, a.adjudicated), a.bootstrap)

    (judge_dir / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (judge_dir / "rates.csv").open("w", encoding="utf-8", newline="") as f:
        keys = list(dict.fromkeys(k for r in res["rates"] for k in r))
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(res["rates"])
    for k, v in res["agreement"].items():
        print(k, json.dumps(v, ensure_ascii=False))
    for r in res["rates"]:
        print(json.dumps(r, ensure_ascii=False))
    for r in res["paired_SRplus"]:
        print(json.dumps(r, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
