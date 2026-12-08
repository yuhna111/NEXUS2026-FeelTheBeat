"""Biểu đồ SR⁺ C0 (không truy xuất) so với C4 (RAG lai + prompt thời gian) cho 3 mô hình, tuần 5 (TV2).

Số liệu đọc từ `results/sr_w5/summary.csv` (luật + nhãn người, đã phân xử; bootstrap 95%, 308 câu).
Xuất bản tiếng Anh (báo cáo) và tiếng Việt (slide), PNG 200 dpi và SVG, vào `figures/`.

    python scripts/plot_sr_w5.py
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = [("gemini-flash", "Gemini 3.5\nFlash-Lite"), ("qwen-7b", "Qwen2.5-7B"), ("llama-3.1-8b", "Llama-3.1-8B")]
# bảng màu phân loại chuẩn, ô 1 và 2 theo thứ tự cố định
C0_COLOR, RAG_COLOR = "#257de0", "#f47230"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

TEXT = {
    "en": {
        "title": "Stale answers drop sharply with retrieval",
        "subtitle": "SR⁺ (STALE + BLENDED) on 308 verified questions, 95% bootstrap CI",
        "ylabel": "Answers judged stale (SR⁺, %)",
        "c0": "C0: closed-book",
        "rag": "C4: hybrid RAG + temporal prompt",
        "note": "Labels: rules + blind human annotation (619 answers), adjudicated. McNemar C0 vs C4: p < 1e-27 for all models.\n"
                "Llama's low C0 SR⁺ is not better knowledge: only 13% of its C0 answers are correct (most others are wrong or abstain).",
    },
    "vi": {
        "title": "Tỷ lệ trả lời lỗi thời giảm mạnh khi có truy xuất",
        "subtitle": "SR⁺ (STALE + BLENDED) trên 308 câu đã kiểm, khoảng tin cậy 95% (bootstrap)",
        "ylabel": "Câu trả lời lỗi thời (SR⁺, %)",
        "c0": "C0: không truy xuất",
        "rag": "C4: RAG lai + prompt thời gian",
        "note": "Nhãn: luật tự động + chấm tay mù 619 câu, đã phân xử. McNemar C0 so với C4: p < 1e-27 ở cả 3 mô hình.\n"
                "SR⁺ C0 của Llama thấp không có nghĩa là hiểu biết tốt hơn: chỉ 13% câu C0 đúng, phần lớn còn lại sai kiểu khác hoặc từ chối.",
    },
}


def load(summary: Path) -> dict[tuple[str, str], dict]:
    with summary.open(encoding="utf-8") as f:
        return {(r["model"], r["config"]): r for r in csv.DictReader(f)}


def plot(data: dict, lang: str, out_stem: Path) -> None:
    t = TEXT[lang]
    fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
    fig.patch.set_facecolor("white")
    width, gap = 0.36, 0.04
    for i, (mid, _) in enumerate(MODELS):
        for j, (cfg, color) in enumerate((("C0", C0_COLOR), ("C4", RAG_COLOR))):
            r = data[(mid, cfg)]
            v, lo, hi = (100 * float(r[k]) for k in ("SRplus", "SRplus_ci_lo", "SRplus_ci_hi"))
            x = i + (j - 0.5) * (width + gap)
            ax.bar(x, v, width, color=color, edgecolor="white", linewidth=0,
                   label=(t["c0"] if cfg == "C0" else t["rag"]) if i == 0 else None, zorder=2)
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=INK2, elinewidth=1, capsize=3, zorder=3)
            label = f"{v:.1f}".replace(".", ",") if lang == "vi" else f"{v:.1f}"
            ax.text(x, hi + 1.5, label, ha="center", va="bottom", fontsize=10, color=INK)

    ax.set_xticks(range(len(MODELS)), [name for _, name in MODELS], fontsize=10, color=INK)
    ax.set_ylim(0, 75)
    ax.set_ylabel(t["ylabel"], color=INK2, fontsize=10)
    ax.tick_params(axis="y", colors=INK2, labelsize=9, length=0)
    ax.tick_params(axis="x", length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    fig.suptitle(t["title"], x=0.06, y=0.97, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.06, 0.885, t["subtitle"], fontsize=10, color=INK2, ha="left")
    fig.legend(loc="upper left", bbox_to_anchor=(0.055, 0.86), ncol=2, frameon=False, fontsize=9.5, labelcolor=INK,
               handlelength=1.2, borderaxespad=0)
    fig.text(0.06, 0.012, t["note"], fontsize=7.5, color=INK2, ha="left", linespacing=1.5)
    fig.subplots_adjust(left=0.1, right=0.97, top=0.78, bottom=0.16)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_stem.with_suffix(".png"))
    fig.savefig(out_stem.with_suffix(".svg"))
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", type=Path, default=ROOT / "results/sr_w5/summary.csv")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "figures")
    a = ap.parse_args(argv)
    data = load(a.summary)
    for lang in ("en", "vi"):
        stem = a.out_dir / f"sr_plus_c0_vs_rag_{lang}"
        plot(data, lang, stem)
        print("->", stem.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
