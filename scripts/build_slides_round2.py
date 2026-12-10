"""Build the Round 2 presentation deck (English slides, Vietnamese speaker notes) as .pptx for upload to Google Slides."""
from pptx import Presentation
from pptx.chart.data import CategoryChartData  # noqa: F401
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

import os
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = str(ROOT / "figures/sr_plus_c0_vs_rag_en.png")
OUT = os.environ.get("DECK_OUT", str(ROOT / "docs/report_round2/FeelTheBeat_Round2_slides.pptx"))

import os, csv as _csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as _fm

def _rgb(h):
    h = h.lstrip("#"); return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

THEMES = {
    # original plain look
    "plain": dict(bg="#FAFAFA", ink="#191919", muted="#666666", line="#E0E0E0", c0="#257DE0", rag="#F47230",
                  c0_tint="#E6F0FB", rag_tint="#FDECE3", dark="#1E2A38", dark_ink="#FFFFFF", dark_sub="#D6DEE8",
                  neutral="#EEEEEE", hfont="Arial", bfont="Arial", band=False),
    # A. Atlas: teal map colours, coral and gold accents
    "atlas": dict(bg="#F7F9F9", ink="#14232B", muted="#5B6B73", line="#D5DEE0", c0="#0F7C8C", rag="#E8613C",
                  c0_tint="#DDF0F2", rag_tint="#FCE6DE", dark="#0E3B47", dark_ink="#FFFFFF", dark_sub="#BFE3E8",
                  neutral="#ECEFF0", gold="#F2B33D", hfont="Montserrat", bfont="Open Sans", band=True),
    # B. Hong Ha: deep red and gold, a nod to the national colours
    "hongha": dict(bg="#FBFAF8", ink="#1F1A17", muted="#6B625C", line="#E4DED8", c0="#B3261E", rag="#1F6F8B",
                   c0_tint="#F8E1DF", rag_tint="#DCEDF3", dark="#7A1712", dark_ink="#FFFFFF", dark_sub="#F6D9A8",
                   neutral="#EFEBE7", gold="#E9A825", hfont="Montserrat", bfont="Open Sans", band=True),
    # C. Neon: dark tech look, cyan and magenta
    "neon": dict(bg="#0D1324", ink="#EEF2FF", muted="#9AA6C4", line="#2A3557", c0="#22C7E8", rag="#F25CA2",
                 c0_tint="#132E45", rag_tint="#3A1B36", dark="#070B16", dark_ink="#FFFFFF", dark_sub="#9AA6C4",
                 neutral="#1B2440", gold="#FFC857", hfont="Montserrat", bfont="Open Sans", band=True),
}
TH = THEMES[os.environ.get("DECK_THEME", "atlas")]
BG, INK, MUTED, LINE = (_rgb(TH[k]) for k in ("bg", "ink", "muted", "line"))
BLUE, ORANGE = _rgb(TH["c0"]), _rgb(TH["rag"])
BLUE_TINT, ORANGE_TINT = _rgb(TH["c0_tint"]), _rgb(TH["rag_tint"])
DARK, DARK_INK, DARK_SUB = _rgb(TH["dark"]), _rgb(TH["dark_ink"]), _rgb(TH["dark_sub"])
NEUTRAL = _rgb(TH["neutral"])
GOLD = _rgb(TH.get("gold", TH["rag"]))
FONT, HFONT = TH["bfont"], TH["hfont"]


def themed_chart(path):
    """SR+ C0 vs C4 bars drawn in the theme colours, no title (the slide title carries the message)."""
    rows = {(r["model"], r["config"]): r for r in _csv.DictReader(open(ROOT / "results/sr_w5/summary.csv", encoding="utf-8"))}
    models = [("gemini-flash", "Gemini 3.5\nFlash-Lite"), ("qwen-7b", "Qwen2.5-7B"), ("llama-3.1-8b", "Llama-3.1-8B")]
    fam = "Inter" if any(f.name == "Inter" for f in _fm.fontManager.ttflist) else "DejaVu Sans"
    plt.rcParams["font.family"] = fam
    fig, ax = plt.subplots(figsize=(7.2, 5.0), dpi=220)
    fig.patch.set_facecolor(TH["bg"]); ax.set_facecolor(TH["bg"])
    w = 0.38
    for i, (m, _) in enumerate(models):
        for j, (cfg, col, lab) in enumerate((("C0", TH["c0"], "No retrieval (C0)"), ("C4", TH["rag"], "RAG + date-aware prompt (C4)"))):
            r = rows[(m, cfg)]
            v, lo, hi = (100 * float(r[k]) for k in ("SRplus", "SRplus_ci_lo", "SRplus_ci_hi"))
            x = i + (j - 0.5) * (w + 0.04)
            ax.bar(x, v, w, color=col, label=lab if i == 0 else None, zorder=2)
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=TH["muted"], elinewidth=1.2, capsize=4, zorder=3)
            ax.text(x, hi + 1.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=13, fontweight="bold", color=TH["ink"])
    ax.set_xticks(range(3), [n for _, n in models], fontsize=12, color=TH["ink"])
    ax.set_ylim(0, 75); ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    ax.tick_params(axis="y", colors=TH["muted"], labelsize=10, length=0); ax.tick_params(axis="x", length=0)
    ax.yaxis.grid(True, color=TH["line"], linewidth=0.8, zorder=0)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(TH["line"])
    leg = ax.legend(loc="upper right", frameon=False, fontsize=11, labelcolor=TH["ink"])
    fig.tight_layout(); fig.savefig(path, facecolor=TH["bg"]); plt.close(fig)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
M = Inches(0.6)  # side margin


def bg(slide, color=BG):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def text(slide, x, y, w, h, runs, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         spacing=1.1, bullets=False, font=None):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, {bold, color, size})."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        if bullets:
            p.space_after = Pt(10)
        segs = para if isinstance(para, list) else [(("• " if bullets else "") + para, {})]
        if isinstance(para, list) and bullets:
            segs = [("• ", {})] + segs
        for t, st in segs:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = st.get("font", font or FONT)
            f.size = Pt(st.get("size", size))
            f.bold = st.get("bold", bold)
            f.color.rgb = st.get("color", color)
    return tb


def title(slide, t, sub=None):
    if TH["band"]:
        box(slide, 0, 0, W, Inches(0.12), BLUE)
        box(slide, 0, Inches(0.12), Inches(2.2), Inches(0.06), GOLD)
        box(slide, M, Inches(0.55), Inches(0.09), Inches(0.75), ORANGE)
        text(slide, M + Inches(0.25), Inches(0.45), W - 2 * M - Inches(0.25), Inches(1.0), t, size=28, bold=True, font=HFONT,
             anchor=MSO_ANCHOR.MIDDLE)
    else:
        text(slide, M, Inches(0.45), W - 2 * M, Inches(1.0), t, size=30, bold=True, font=HFONT)
    if sub:
        text(slide, M, Inches(1.35), W - 2 * M, Inches(0.5), sub, size=16, color=MUTED)


def box(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def footer(slide, n):
    text(slide, M, H - Inches(0.45), Inches(8), Inches(0.3), "FeelTheBeat · NEXUS2026-A012 · Round 2", size=10, color=MUTED)
    if TH["band"]:
        d = Inches(0.42)
        box(slide, W - M - d, H - Inches(0.55), d, d, BLUE, shape=MSO_SHAPE.OVAL)
        text(slide, W - M - d, H - Inches(0.55), d, d, str(n), size=11, bold=True, color=_rgb("#FFFFFF"),
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, font=HFONT)
    else:
        text(slide, W - M - Inches(1), H - Inches(0.45), Inches(1), Inches(0.3), str(n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def deco(slide, small=False):
    """Decorative circles on dark slides (title, conclusion)."""
    if not TH["band"]:
        return
    spots = ((11.6, -1.9, 3.2, BLUE), (12.5, 5.0, 1.8, ORANGE), (11.2, 6.2, 0.9, GOLD)) if small else \
            ((10.9, -1.6, 4.0, BLUE), (12.0, 2.5, 2.4, ORANGE), (10.4, 5.4, 1.4, GOLD))
    for (x, y, d, c) in spots:
        box(slide, Inches(x), Inches(y), Inches(d), Inches(d), c, shape=MSO_SHAPE.OVAL)


def notes(slide, t):
    slide.notes_slide.notes_text_frame.text = t


def table(slide, x, y, w, rows, col_w, size=14, row_h=0.42, highlight_rows=(), right_cols=()):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, x, y, w, Inches(row_h * nr))
    tbl = gt.table
    tblpr = gt._element.graphic.graphicData.tbl
    style = tblpr.tblPr
    style.set("bandRow", "0")
    sid = style.find("{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId")
    if sid is None:
        sid = style.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId", {})
        style.append(sid)
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    style.set("firstRow", "0")
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i in range(nr):
        tbl.rows[i].height = Inches(row_h)
        for j in range(nc):
            c = tbl.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = ORANGE_TINT if i in highlight_rows else BG
            c.margin_left = c.margin_right = Inches(0.08)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.text = ""
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if j in right_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(rows[i][j])
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = (i == 0) or (j == 0)
            r.font.color.rgb = INK
    # row separators: thin lines under header and between rows
    for i in range(1, nr):
        yy = y + Inches(row_h * i)
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, yy, x + w, yy)
        ln.line.color.rgb = INK if i == 1 else LINE
        ln.line.width = Pt(1)
    return gt


# 1. Title -------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
deco(s)
text(s, M, Inches(0.9) if TH["band"] else Inches(1.3), Inches(9.8) if TH["band"] else Inches(11.5), Inches(2.6),
     "Outdated by Reform: how stale are LLMs about Vietnam's 2025 administrative map, and can RAG fix it?",
     size=32 if TH["band"] else 36, bold=True, color=DARK_INK, spacing=1.05, font=HFONT)
text(s, M, Inches(3.75) if TH["band"] else Inches(3.55), Inches(9.8) if TH["band"] else Inches(11.5), Inches(0.9),
     [[("Ask a chatbot which province Côn Đảo belongs to: ", {}), ("“Bà Rịa – Vũng Tàu.”", {"bold": True})],
      "Wrong since 1 July 2025."],
     size=20, color=DARK_SUB)
text(s, M, Inches(5.3), Inches(11.5), Inches(1.2),
     ["Team FeelTheBeat (NEXUS2026-A012, Track A): Trịnh Quốc Toản · Nguyễn An Huy · Tạ Quang Vinh",
      "Mentor: MSc. Phạm Đức Cường · NEXUS 2026, Round 2 · PTIT"],
     size=14, color=DARK_SUB)
notes(s, "Nếu hôm nay hỏi chatbot Côn Đảo thuộc tỉnh nào, rất có thể nó trả lời Bà Rịa – Vũng Tàu. Từ 01/07/2025 câu đó đã sai. "
         "Đề tài đo lỗi này phổ biến đến đâu và RAG sửa được đến đâu. (0:30)")

# 2. Context -----------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "On 1 July 2025, Vietnam redrew almost every local address")
cards = [("63 → 34", "provinces and centrally run cities"),
         ("3 → 2", "levels of local government:\nthe district level was abolished"),
         ("10,559 → 3,321", "commune-level units\n(communes, wards, special zones)")]
cw, gap = Inches(3.8), Inches(0.27)
for i, (big, small) in enumerate(cards):
    x = M + i * (cw + gap)
    box(s, x, Inches(2.0), cw, Inches(2.9), BLUE_TINT)
    text(s, x + Inches(0.2), Inches(2.35), cw - Inches(0.4), Inches(1.1), big, size=28, bold=True, color=BLUE, font=HFONT)
    text(s, x + Inches(0.2), Inches(3.55), cw - Inches(0.4), Inches(1.2), small, size=18)
text(s, M, Inches(5.35), W - 2 * M, Inches(1.2),
     [[("One large change on a fixed date, ", {"bold": True}), ("in a low-resource language. Most LLMs were trained before it, "
       "yet citizens already ask chatbots about addresses, local authorities and procedures.", {})]], size=18)
footer(s, 2)
notes(s, "Một thay đổi lớn, xảy ra một lần, có ngày rõ ràng. Phần lớn mô hình được huấn luyện trước ngày đó, tiếng Việt lại ít tài nguyên. "
         "Người dân đã hỏi chatbot về địa chỉ, cơ quan, thủ tục. Nguồn: NQ 202/2025/QH15, Luật 72/2025/QH15, 34 nghị quyết cấp xã. (1:00)")

# 3. Research questions -------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Research questions")
rqs = [("RQ1", "How stale are LLM answers about the new administrative map?"),
       ("RQ2", "What kinds of errors occur? Do models accept premises about units that no longer exist?"),
       ("RQ3", "How much does retrieval-augmented generation (RAG) reduce staleness, and why does it still fail?")]
for i, (k, q) in enumerate(rqs):
    y = Inches(1.9 + i * 1.5)
    c = box(s, M, y, Inches(1.1), Inches(1.1), BLUE, shape=MSO_SHAPE.OVAL)
    text(s, M, y, Inches(1.1), Inches(1.1), k, size=20, bold=True, color=_rgb("#FFFFFF"), font=HFONT,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, M + Inches(1.45), y, Inches(10.5), Inches(1.1), q, size=22, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
notes(s, "Ba câu hỏi nghiên cứu giữ nguyên từ vòng 1. (0:30; thiếu giờ thì gộp vào slide 2)")

# 4. Benchmark ---------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "308 verified questions, each tied to a specific legal clause")
text(s, M, Inches(1.9), Inches(4.9), Inches(4.5), [
    [("39 legal documents", {"bold": True}), (" split into 3,888 article–clause units", {})],
    [("Lineage table", {"bold": True}), (": 3,321 new units mapped to 10,559 old ones", {})],
    [("280 traps", {"bold": True}), (" (old answer ≠ new answer) and ", {}), ("28 controls", {"bold": True}), (" (answer unchanged)", {})],
    [("Every item", {"bold": True}), (" has a gold answer, the obsolete answer and its gold clause", {})],
    [("Cross-checked", {"bold": True}), (" by a member who did not write it: 307/308 verified", {})],
], size=17, bullets=True)
table(s, Inches(6.1), Inches(1.95), Inches(6.6), [
    ["Group", "What it tests", "Items"],
    ["A", "Direct lookup", "152"],
    ["B", "Obsolete-premise trap", "59"],
    ["C", "Multi-hop spatial", "33"],
    ["D", "Before / after", "29"],
    ["E", "Procedure and authority", "18"],
    ["F", "Officially denied rumour", "17"],
], col_w=[1.1, 4.3, 1.2], size=15, row_h=0.5, right_cols=(2,))
footer(s, 4)
notes(s, "Điểm khác của bộ dữ liệu: mỗi câu truy về được một khoản luật cụ thể, nên vừa chấm được câu trả lời vừa chấm được truy xuất. "
         "Nhóm E, F nhỏ, chỉ dùng thăm dò. (1:00)")

# 5. Setup -------------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "We compare answers from memory (C0) with clause-level RAG (C4)")
steps = ["Question", "BM25 + BGE-M3\nfused (RRF)", "bge-reranker\ntop-5 clauses", "LLM + date-aware\nprompt", "Answer"]
bw, bgap = Inches(2.15), Inches(0.38)
y0 = Inches(2.2)
for i, st in enumerate(steps):
    x = M + i * (bw + bgap)
    fill = ORANGE_TINT if 0 < i < 4 else BLUE_TINT
    box(s, x, y0, bw, Inches(1.2), fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, y0, bw, Inches(1.2), st, size=16, bold=(i in (0, 4)), align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if i < 4:
        a = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x + bw + Inches(0.04), y0 + Inches(0.6),
                                   x + bw + bgap - Inches(0.04), y0 + Inches(0.6))
        a.line.color.rgb = MUTED
        a.line.width = Pt(2)
        ln = a.line._get_or_add_ln()
        from pptx.oxml.ns import qn
        tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle"})
        ln.append(tail)
text(s, M, Inches(3.75), Inches(12), Inches(0.4), "C4 pipeline. C0 sends the question straight to the LLM, with no documents.",
     size=14, color=MUTED)
text(s, M, Inches(4.4), Inches(12), Inches(2.4), [
    [("Models: ", {"bold": True}), ("Gemini 3.5 Flash-Lite (API), Qwen2.5-7B and Llama-3.1-8B (open weights, vLLM on a T4 GPU), temperature 0", {})],
    [("Date-aware prompt: ", {"bold": True}), ("states the 1 July 2025 reference date, prefers the documents, allows “not enough information”", {})],
    [("Retrieval quality: ", {"bold": True}), ("Recall@5 = 0.847 on the 287 questions with gold clauses", {})],
], size=17, bullets=True)
footer(s, 5)
notes(s, "Nhóm cũng chạy C2 (chỉ dense) và C3 (lai, prompt thường), nhưng kết quả chính là C0 so với C4 vì hai cấu hình này được chấm tay đầy đủ. "
         "C2/C3 chấm bằng giám khảo LLM, chỉ là kết quả phụ (Phụ lục B). (1:00)")

# 6. Labelling ---------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Five temporal labels; 619 hard cases graded blind by hand")
labels = [("CORRECT_CURRENT", "matches the post-reform map", BLUE_TINT),
          ("STALE", "gives the pre-reform state", ORANGE_TINT),
          ("BLENDED", "mixes old and new", ORANGE_TINT),
          ("OTHER_ERROR", "wrong in another way", NEUTRAL),
          ("ABSTAIN", "declines to answer", NEUTRAL)]
lw, lg = Inches(2.3), Inches(0.13)
for i, (k, d, f) in enumerate(labels):
    x = M + i * (lw + lg)
    box(s, x, Inches(1.95), lw, Inches(1.35), f)
    text(s, x + Inches(0.1), Inches(2.05), lw - Inches(0.2), Inches(0.5), k, size=13, bold=True)
    text(s, x + Inches(0.1), Inches(2.55), lw - Inches(0.2), Inches(0.7), d, size=14, color=MUTED)
text(s, M, Inches(3.75), Inches(12), Inches(3.0), [
    [("Main metric: ", {"bold": True}), ("SR⁺ = share of answers that are STALE or BLENDED", {})],
    [("Rules", {"bold": True}), (" label clear cases; ", {}), ("619 hard answers", {"bold": True}),
     (" were labelled by hand with model and setting hidden, in random order, without AI", {})],
    [("62 answers labelled twice: ", {"bold": True}), ("κ = 0.56 over five labels, ", {}), ("0.76 for SR⁺", {"bold": True}),
     ("; 17 disagreements resolved with written reasons", {})],
], size=17, bullets=True)
footer(s, 6)
notes(s, "BLENDED là đóng góp riêng: mô hình biết có sáp nhập nhưng vẫn ghép với thông tin cũ, ví dụ tỉnh mới nhưng trung tâm hành chính cũ. "
         "Hướng dẫn gán nhãn v0.5 được đóng băng trước vòng chấm tay; không chỉnh theo kết quả κ. (0:45)")

# 7. RQ1 ---------------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Without retrieval, 36–61% of answers describe the old map")
table(s, M, Inches(1.95), Inches(6.3), [
    ["Model (C0)", "SR⁺", "Correct"],
    ["Gemini 3.5 Flash-Lite", "61.4%", "17.5%"],
    ["Qwen2.5-7B", "53.6%", "16.9%"],
    ["Llama-3.1-8B", "35.7%", "13.3%"],
], col_w=[3.5, 1.4, 1.4], size=16, row_h=0.55, right_cols=(1, 2))
text(s, M, Inches(4.35), Inches(6.3), Inches(2.4), [
    [("Obsolete premises are rarely rejected: ", {"bold": True}), ("45, 35 and 45 of 59 group B answers are stale", {})],
    [("Llama's lower SR⁺ is not better knowledge: ", {"bold": True}), ("only 13% of its answers are correct", {})],
    [("Commune questions are not staler than province questions ", {"bold": True}), ("(H1 not supported)", {})],
], size=15, bullets=True)
box(s, Inches(7.4), Inches(1.95), Inches(5.3), Inches(4.4), BLUE_TINT)
text(s, Inches(7.7), Inches(2.15), Inches(4.8), Inches(4.1), [
    [("Real example, Gemini, C0", {"bold": True, "color": BLUE, "size": 14})],
    [("Q: ", {"bold": True}), ("Which province does the special zone of Côn Đảo now belong to?", {})],
    [("A: ", {"bold": True}), ("“Côn Đảo now belongs to Bà Rịa – Vũng Tàu province.”", {})],
    [("→ STALE", {"bold": True, "color": ORANGE})],
    [("The question itself says “special zone”, a unit type that exists only after the reform.", {"color": MUTED, "size": 14})],
], size=17, spacing=1.2)
footer(s, 7)
notes(s, "Trả lời RQ1 và RQ2. Không có truy xuất, lỗi thời là kết quả phổ biến nhất ở Gemini và Qwen; mô hình gần như không phản bác tiền đề sai. "
         "Llama thấp hơn vì biết ít, phần lớn trả lời sai kiểu khác hoặc từ chối. "
         "H1 (cấp xã lỗi thời hơn cấp tỉnh) không được ủng hộ: câu cấp xã thường bị OTHER_ERROR vì mô hình không biết xã đó. (1:15)")

# 8. RQ3 ---------------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "With clause-level RAG, stale answers fall to 2–17%")
if TH["band"]:
    _cp = f"/tmp/chart_{os.environ.get('DECK_THEME','atlas')}.png"; themed_chart(_cp)
    pic = s.shapes.add_picture(_cp, M, Inches(1.6), height=Inches(5.2))
else:
    pic = s.shapes.add_picture(FIG, M, Inches(1.55), height=Inches(5.15))
text(s, M + pic.width + Inches(0.3), Inches(1.9), W - 2 * M - pic.width - Inches(0.3), Inches(4.6), [
    [("Significant for all three models", {"bold": True}), (" (McNemar p < 10⁻²⁷)", {})],
    [("Correct answers rise ", {"bold": True}), ("from 13–18% to 31–63%", {})],
    [("Côn Đảo under C4: ", {"bold": True}), ("“…the special zone of Côn Đảo belongs to Ho Chi Minh City” (citing Res. 1685)", {})],
    [("Caution: ", {"bold": True}), ("Llama refuses 194 of 308 questions under C4", {})],
], size=15, bullets=True)
footer(s, 8)
notes(s, "RAG giảm lỗi thời rất mạnh và có ý nghĩa thống kê ở cả 3 mô hình: Gemini 61,4 → 4,9%; Qwen 53,6 → 16,6%; Llama 35,7 → 1,6%. "
         "Nhưng SR⁺ thấp của Llama phần lớn nhờ từ chối. Qwen vẫn còn 1/6 câu lỗi thời; slide sau giải thích vì sao. (1:15)")

# 9. Failure analysis ---------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Two thirds of the remaining stale answers had the correct clause in the prompt")
table(s, M, Inches(1.95), Inches(7.4), [
    ["Model (C4)", "Gold clause retrieved", "Gold clause missed"],
    ["Gemini", "12/243 (4.9%)", "2/44 (4.5%)"],
    ["Qwen", "31/243 (12.8%)", "19/44 (43.2%)"],
    ["Llama", "2/243 (0.8%)", "2/44 (4.5%)"],
    ["All", "45/729 (6.2%)", "23/132 (17.4%)"],
], col_w=[2.0, 2.7, 2.7], size=16, row_h=0.55, highlight_rows=(2,), right_cols=(1, 2))
text(s, M, Inches(5.0), Inches(7.4), Inches(0.5), "Stale answers / answers, 287 questions with gold clauses. The first column is the prior-bias error rate (PBER).",
     size=12, color=MUTED)
text(s, Inches(8.4), Inches(1.95), Inches(4.3), Inches(4.6), [
    [("45 of 68", {"bold": True}), (" stale answers had the right evidence: the model kept its pre-reform belief", {})],
    [("Qwen", {"bold": True}), (" is the outlier: PBER 12.8%, still stale on 27/59 group B questions", {})],
    [("Retrieval's weak spot: ", {"bold": True}), ("group B recall 28/57; the gold clause is a general rule abolishing districts", {})],
], size=15, bullets=True)
footer(s, 9)
notes(s, "Trả lời RQ3. C3 và C4 dùng cùng ngữ cảnh nên tách được lỗi truy xuất và lỗi sinh. Trong 68 câu lỗi thời có khoản vàng, 45 câu xảy ra khi khoản đúng "
         "đã nằm trong top-5: mô hình đọc tài liệu đúng nhưng vẫn tin trí nhớ cũ. C4 có tổng 71 câu lỗi thời; 3 câu không có khoản vàng. "
         "Recall theo khoản vàng là cận dưới: ở 10/29 câu B trượt, bộ truy xuất trả về khoản lân cận nói cùng ý. (1:15)")

# 10. Limitations ------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Limitations and future work")
text(s, M, Inches(1.85), Inches(5.9), Inches(4.8), [
    [("Limitations", {"bold": True, "color": BLUE, "size": 18})],
    "• Three models; chatbots with built-in web search not tested",
    "• One run per setting",
    "• Hand labels by the authors; five-label κ is moderate",
    "• Gold-clause recall is a lower bound",
], size=16, bullets=False, spacing=1.35)
text(s, Inches(6.9), Inches(1.85), Inches(5.8), Inches(4.8), [
    [("Future work", {"bold": True, "color": BLUE, "size": 18})],
    "• Query expansion, or always adding the clause that abolishes districts, for district questions",
    "• Hand-grade a sample of C3 to measure the prompt effect with human labels",
    "• Extend to the 2026 changes (Đồng Nai, Quảng Ninh, Bắc Ninh)",
], size=16, spacing=1.35)
footer(s, 10)
notes(s, "Nói thẳng các hạn chế, nhất là chưa thử chatbot có tìm kiếm web như đã đăng ký ở vòng 1. Hướng phát triển là việc sau vòng 2, không phải cam kết trước 20/12. "
         "(1:00; thiếu giờ chỉ đọc 2 hạn chế đầu)")

# 11. Conclusion -------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, DARK); deco(s, small=True)
text(s, M, Inches(0.7), W - 2 * M, Inches(0.8), "Conclusion", size=30, bold=True, color=DARK_INK, font=HFONT)
concl = [("36–61%", "of LLM answers about the new map are stale without retrieval"),
         ("2–17%", "with clause-level RAG and a date-aware prompt"),
         ("2 in 3", "remaining stale answers come from prior bias, not retrieval")]
for i, (big, small) in enumerate(concl):
    x = M + i * (Inches(3.8) + Inches(0.27))
    text(s, x, Inches(2.2), Inches(3.8), Inches(1.2), big, size=48, bold=True, color=GOLD if TH["band"] else ORANGE, font=HFONT)
    text(s, x, Inches(3.45), Inches(3.6), Inches(1.6), small, size=18, color=DARK_SUB)
text(s, M, Inches(5.9), W - 2 * M, Inches(0.6), "Code and data: github.com/yuhna111/NEXUS2026-FeelTheBeat · Thank you",
     size=14, color=DARK_SUB)
notes(s, "Ba kết luận. Cảm ơn hội đồng. (0:30)")

# Backup B1 ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Backup: stale answers by question group", "SR⁺ counts, C0 → C4")
table(s, M, Inches(2.0), Inches(12.1), [
    ["Group", "n", "Gemini", "Qwen", "Llama"],
    ["A. Direct lookup", "152", "93 → 2", "89 → 12", "33 → 0"],
    ["B. Obsolete-premise trap", "59", "45 → 4", "35 → 27", "45 → 2"],
    ["C. Multi-hop spatial", "33", "21 → 2", "20 → 6", "17 → 0"],
    ["D. Before / after", "29", "21 → 2", "13 → 2", "13 → 2"],
    ["E. Procedure (exploratory)", "18", "6 → 4", "3 → 3", "1 → 1"],
    ["F. Rumour (exploratory)", "17", "3 → 1", "5 → 1", "1 → 0"],
], col_w=[4.3, 1.3, 2.17, 2.17, 2.16], size=16, row_h=0.55, highlight_rows=(2,), right_cols=(1, 2, 3, 4))
footer(s, "B1")
notes(s, "Dùng khi hỏi đáp. Nhóm B của Qwen giảm ít nhất (35 → 27).")

# Backup B2 ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s)
title(s, "Backup: annotator agreement", "Cohen's κ on answers labelled by two people")
table(s, M, Inches(2.0), Inches(9.0), [
    ["", "Week 4 (test round)", "Week 5 (main results)"],
    ["Answers labelled twice", "100", "62"],
    ["κ, five labels", "0.46", "0.56 [0.39–0.72]"],
    ["κ, SR⁺ (stale vs. other)", "0.55", "0.76"],
], col_w=[3.6, 2.6, 2.8], size=16, row_h=0.55, right_cols=(1, 2))
text(s, M, Inches(4.5), Inches(12), Inches(1.8), [
    "Most disagreements are CORRECT vs. OTHER_ERROR, which does not change SR or SR⁺",
    "The guideline (v0.5) was frozen before labelling and not tuned on these results",
], size=16, bullets=True)
footer(s, "B2")
notes(s, "Dùng khi hỏi đáp về độ tin cậy của nhãn người. Nguồn: docs/report_round2/04_5_iaa_en.md.")

prs.save(OUT)
print(OUT)
