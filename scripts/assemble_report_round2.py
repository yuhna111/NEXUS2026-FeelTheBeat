"""Ghép các mục báo cáo vòng 2 (docs/report_round2/*.md) thành một file Markdown, rồi xuất Word (.docx) bằng pandoc.

Bỏ chú thích HTML và các khối ghi chú nháp (dòng bắt đầu bằng "> " ngay dưới tiêu đề mục), bỏ "(draft …)" trong tiêu đề,
chèn Hình 1 vào mục 4.3. Không sửa nội dung các mục.

    python scripts/assemble_report_round2.py            # ra docs/report_round2/build/FeelTheBeat_Round2_report.{md,docx}
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEC = ROOT / "docs/report_round2"
OUT = SEC / "build"
ORDER = ["00_abstract_en.md", "01_introduction_en.md", "02_dataset_benchmark_en.md", "03_rag_setup_en.md",
         "04_results_en.md", "04_5_iaa_en.md", "05_related_work_en.md", "06_limitations_en.md", "07_conclusion_en.md",
         "08_references_en.md", "appendix_b_llm_judge_en.md"]
TITLE = ("Outdated by Reform: Temporal Knowledge Staleness of Large Language Models on Vietnam's 2025 "
         "Administrative Restructuring and the Effect of Retrieval-Augmented Generation")
FIG = "../../../figures/sr_plus_c0_vs_rag_en.png"


def clean(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines, out, in_note = text.split("\n"), [], False
    for i, line in enumerate(lines):
        # drop a draft note: a blockquote that starts within the first lines after a heading
        if line.startswith("> ") and (in_note or (out and (out[-1].startswith("#") or out[-1] == "") and
                                                  any(w in line for w in ("Draft", "draft", "Moved from", "Numbers come")))):
            in_note = True
            continue
        if in_note and line.startswith(">"):
            continue
        in_note = False
        out.append(line)
    text = "\n".join(out)
    text = re.sub(r"^(#+ .*?)\s*\((?:draft|Draft)[^)]*\)\s*$", r"\1", text, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def relevel(text: str, top: int) -> str:
    levels = [len(m.group(1)) for m in re.finditer(r"^(#+) ", text, flags=re.M)]
    if not levels:
        return text
    d = top - min(levels)
    return re.sub(r"^(#+) ", lambda m: "#" * (len(m.group(1)) + d) + " ", text, flags=re.M)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    parts = [f"---\ntitle: \"{TITLE}\"\nsubtitle: \"Round 2 report, NEXUS 2026 (Track A). Team FeelTheBeat, NEXUS2026-A012\"\n"
             f"author: \"Trịnh Quốc Toản · Nguyễn An Huy · Tạ Quang Vinh (mentor: MSc. Phạm Đức Cường)\"\n"
             f"date: \"Draft of 13 December 2026\"\n---\n"]
    for name in ORDER:
        t = relevel(clean((SEC / name).read_text(encoding="utf-8")), 2 if name == "04_5_iaa_en.md" else 1)
        if name == "04_results_en.md":
            t = t.replace("Figure 1 (`figures/sr_plus_c0_vs_rag_en.png`) shows", "Figure 1 shows")
            t = t.replace("## 4.4", f"![**Figure 1.** SR⁺ (stale or blended answers) on 308 questions, no retrieval (C0) "
                                    f"vs. article-level RAG with a date-aware prompt (C4). Error bars: 95% bootstrap CI.]({FIG})"
                                    "{width=80%}\n\n## 4.4", 1)
        if name == "appendix_b_llm_judge_en.md":
            t = "\\newpage\n\n" + t
        parts.append(t)
    md = "\n\n".join(parts).replace("Appendix B", "Appendix A").replace("Table B", "Table A")
    # pandoc reads Markdown headings; ensure section files keep their own levels (# for sections, ## for subsections)
    (OUT / "FeelTheBeat_Round2_report.md").write_text(md, encoding="utf-8")
    subprocess.run(["pandoc", "FeelTheBeat_Round2_report.md", "-o", "FeelTheBeat_Round2_report.docx",
                    "--resource-path", str(OUT), "--reference-doc", str(ROOT / "scripts/report_reference.docx")], cwd=OUT, check=True)
    print(OUT / "FeelTheBeat_Round2_report.docx")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
