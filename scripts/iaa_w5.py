"""Cohen's κ trên phần chấm chồng của vòng chấm tay tuần 5 (nhãn độc lập, trước phân xử).

Đầu vào: outputs/human_w5/labels/TV*.jsonl (mỗi dòng có "code", "annotator", "label").
Một mã câu (code) có đúng hai người chấm thì thuộc phần chấm chồng.
Báo cáo: κ 5 nhãn kèm bootstrap 95%, κ nhị phân (STALE; STALE|BLENDED = SR⁺; CORRECT_CURRENT),
κ theo từng cặp người chấm, và các cặp nhãn bất đồng.

Usage:  python scripts/iaa_w5.py [--labels-dir DIR] [--out results/sr_w5/iaa_w5.json] [--bootstrap 1000]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.compute_iaa import binary_kappa, confusion_pairs  # noqa: E402
from eval.metrics import cohen_kappa  # noqa: E402

BINARY = {
    "STALE": frozenset({"STALE"}),
    "STALE|BLENDED": frozenset({"STALE", "BLENDED"}),
    "CORRECT_CURRENT": frozenset({"CORRECT_CURRENT"}),
}

Pair = tuple[str, str, str, str, str]


def load_labels(labels_dir: Path) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = defaultdict(dict)
    for p in sorted(labels_dir.glob("TV*.jsonl")):
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            code, label = r.get("code"), (r.get("label") or "").strip()
            if not code or not label:
                continue
            ann = r.get("annotator") or p.stem
            if ann in out[code] and out[code][ann] != label:
                raise ValueError(f"{code}: {ann} có hai nhãn khác nhau")
            out[code][ann] = label
    return dict(out)


def overlap_pairs(labels: dict[str, dict[str, str]]) -> list[Pair]:
    pairs: list[Pair] = []
    for code in sorted(labels):
        anns = labels[code]
        if len(anns) == 2:
            a, b = sorted(anns)
            pairs.append((code, a, b, anns[a], anns[b]))
    return pairs


def kappa_ci(a: Sequence[str], b: Sequence[str], n_boot: int = 1000, seed: int = 0,
             alpha: float = 0.05) -> tuple[float, float] | None:
    n = len(a)
    if n == 0 or n_boot <= 0:
        return None
    rng = random.Random(seed)
    ks: list[float] = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        k = cohen_kappa([a[i] for i in idx], [b[i] for i in idx])
        if k is not None:
            ks.append(k)
    if not ks:
        return None
    ks.sort()
    return ks[int(alpha / 2 * len(ks))], ks[min(len(ks) - 1, int((1 - alpha / 2) * len(ks)))]


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 4)


def summarize(pairs: Sequence[Pair], n_boot: int = 1000, seed: int = 0) -> dict[str, Any]:
    a = [p[3] for p in pairs]
    b = [p[4] for p in pairs]
    ci = kappa_ci(a, b, n_boot, seed)
    by_pair: dict[tuple[str, str], list[Pair]] = defaultdict(list)
    for p in pairs:
        by_pair[(p[1], p[2])].append(p)
    return {
        "n": len(pairs),
        "agree": sum(x == y for x, y in zip(a, b)),
        "kappa": _r(cohen_kappa(a, b)),
        "kappa_ci95": [_r(ci[0]), _r(ci[1])] if ci else None,
        "binary_kappa": {name: _r(binary_kappa(a, b, pos)) for name, pos in BINARY.items()},
        "by_annotator_pair": [
            {"annotators": f"{x}+{y}", "n": len(ps), "agree": sum(p[3] == p[4] for p in ps),
             "kappa": _r(cohen_kappa([p[3] for p in ps], [p[4] for p in ps]))}
            for (x, y), ps in sorted(by_pair.items())
        ],
        "disagreement_types": [{"labels": list(k), "count": c} for k, c in confusion_pairs(a, b)],
        "disagreements": [{"code": p[0], p[1]: p[3], p[2]: p[4]} for p in pairs if p[3] != p[4]],
        "bootstrap": {"n_boot": n_boot, "seed": seed},
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels-dir", type=Path, default=ROOT / "outputs/human_w5/labels")
    ap.add_argument("--out", type=Path, default=ROOT / "results/sr_w5/iaa_w5.json")
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    pairs = overlap_pairs(load_labels(args.labels_dir))
    if not pairs:
        print("Không có câu chấm chồng.", file=sys.stderr)
        return 1
    res = summarize(pairs, args.bootstrap, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ci = res["kappa_ci95"]
    print(f"n = {res['n']}, khớp {res['agree']}/{res['n']}, κ 5 nhãn = {res['kappa']:.4f}"
          + (f" (bootstrap 95%: {ci[0]:.4f}–{ci[1]:.4f})" if ci else ""))
    for name, k in res["binary_kappa"].items():
        print(f"  κ nhị phân {name} vs rest = {k:.4f}" if k is not None else f"  κ nhị phân {name}: n/a")
    for r in res["by_annotator_pair"]:
        k = f"{r['kappa']:.4f}" if r["kappa"] is not None else "n/a"
        print(f"  {r['annotators']}: n = {r['n']}, khớp {r['agree']}, κ = {k}")
    for d in res["disagreement_types"]:
        print(f"  bất đồng {d['labels'][0]} / {d['labels'][1]}: {d['count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
