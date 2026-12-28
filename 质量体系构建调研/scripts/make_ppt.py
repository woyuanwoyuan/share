# -*- coding: utf-8 -*-
"""生成《AI 时代端到端质量看护体系》深度调研 PPT（16:9，中文，28 页）。

运行方式（本机 HarmonyOS 请在 DSH 会话的 python 工具中执行）：
    python scripts/make_ppt.py

依赖：python-pptx 1.0.x。脚本不读取任何外部图片，全部视觉元素由形状、
表格与原生柱状图构成；生成后自动做结构校验并打印问题清单。

设计规范：
- 画布 13.333 × 7.5 in；深海军蓝 #1F3864 / 蓝 #2F5597 / 青绿 #0F7B7B /
  金 #C9A227 / 浅蓝 #D9E2F3 / 浅灰 #F2F2F2 / 深灰 #262626。
- 字体 Microsoft YaHei（同时写入 latin / ea / cs 三个 typeface，保证中文生效）。
- 标题 26pt（封面/分节页更大），正文 9—12pt，表格 9—9.5pt，脚注 8pt。
- 每页含页眉、页脚、来源脚注、页码与演讲者备注。
"""
from __future__ import annotations

import math
import os
import sys

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_MARK
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "AI时代质量看护体系深度调研报告.pptx")
TOTAL = 28

# ---------------------------------------------------------------- palette
def C(h: str) -> RGBColor:
    return RGBColor.from_string(h)


NAVY = C("1F3864")
BLUE = C("2F5597")
TEAL = C("0F7B7B")
GOLD = C("C9A227")
LIGHT_BLUE = C("D9E2F3")
LIGHT_GRAY = C("F2F2F2")
DARK = C("262626")
WHITE = C("FFFFFF")
MID_GRAY = C("595959")
MUTED = C("7F8BA3")
LINE = C("DCE3F0")
DARK_LINE = C("3A4F7A")
PALE_TEXT = C("C9D3E8")
FOOT_DARK = C("8FA3C8")

FONT = "Microsoft YaHei"

# ---------------------------------------------------------------- globals
CURRENT_PAGE = 0
TEXT_LOG = []
TABLE_LOG = []
FIT_ISSUES = []


def _add_ea(rPr, font=FONT):
    """在 rPr 中按 latin → ea → cs 的顺序写入字体，保证中文与西文都用微软雅黑。"""
    latin = rPr.find(qn("a:latin"))
    ea = rPr.find(qn("a:ea"))
    cs = rPr.find(qn("a:cs"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {"typeface": font})
        if cs is not None:
            cs.addprevious(ea)
        elif latin is not None:
            latin.addnext(ea)
        else:
            rPr.append(ea)
    else:
        ea.set("typeface", font)
    if cs is None:
        cs = rPr.makeelement(qn("a:cs"), {"typeface": font})
        ea.addnext(cs)
    else:
        cs.set("typeface", font)


def style_run(run, size=10, bold=False, color=DARK, italic=False, font=FONT, spacing=None):
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    _add_ea(run._r.get_or_add_rPr(), font)
    if spacing is not None:
        run._r.get_or_add_rPr().set("spc", str(spacing))


# ---------------------------------------------------------------- text model
def _norm_content(content, size, color, bold, align):
    if isinstance(content, str):
        return [
            {"runs": [(ln, {})], "size": size, "color": color, "bold": bold, "align": align}
            for ln in content.split("\n")
        ]
    out = []
    for p in content:
        if isinstance(p, str):
            out.append({"runs": [(p, {})], "size": size, "color": color, "bold": bold, "align": align})
        elif isinstance(p, tuple):
            opts = p[1] if len(p) > 1 else {}
            out.append({"runs": [(p[0], opts)], "size": size, "color": color, "bold": bold, "align": align})
        elif isinstance(p, dict):
            runs = p.get("runs")
            if runs is None:
                runs = [(p.get("text", ""), {})]
            norm_runs = []
            for r in runs:
                if isinstance(r, str):
                    norm_runs.append((r, {}))
                else:
                    norm_runs.append((r[0], r[1] if len(r) > 1 else {}))
            out.append(
                {
                    "runs": norm_runs,
                    "size": p.get("size", size),
                    "color": p.get("color", color),
                    "bold": p.get("bold", bold),
                    "align": p.get("align", align),
                    "space_before": p.get("space_before", 0),
                    "space_after": p.get("space_after", 0),
                    "line_spacing": p.get("line_spacing", 1.0),
                    "italic": p.get("italic", False),
                }
            )
        else:
            raise TypeError("unsupported paragraph: %r" % (p,))
    return out


def text(slide, x, y, w, h, content, size=10, color=DARK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing=1.0, space_after=0, margins=(0.02, 0.02, 0.02, 0.02),
         tag=None, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    tf.vertical_anchor = anchor
    paras = _norm_content(content, size, color, bold, align)
    tf.clear()
    log_paras = []
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get("align", align)
        sb = p.get("space_before", 0)
        sa = p.get("space_after", space_after)
        para.space_before = Pt(sb)
        para.space_after = Pt(sa)
        ls = p.get("line_spacing", line_spacing)
        para.line_spacing = ls
        sizes = []
        for (rtxt, ropts) in p["runs"]:
            r = para.add_run()
            r.text = rtxt
            rsize = ropts.get("size", p["size"])
            sizes.append(rsize)
            style_run(
                r,
                size=rsize,
                bold=ropts.get("bold", p["bold"]),
                color=ropts.get("color", p["color"]),
                italic=ropts.get("italic", p.get("italic", False)),
                spacing=ropts.get("spc"),
            )
        full = "".join(rt[0] for rt in p["runs"])
        log_paras.append((full, max(sizes) if sizes else p["size"], ls, sb, sa))
    TEXT_LOG.append((CURRENT_PAGE, tag or (log_paras[0][0][:20] if log_paras else ""), x, y, w, h, log_paras))
    return tb


# ---------------------------------------------------------------- shapes
def _apply_alpha(shp, which, pct):
    spPr = shp._element.spPr
    if which == "fill":
        container = spPr.find(qn("a:solidFill"))
    else:
        ln = spPr.find(qn("a:ln"))
        container = ln.find(qn("a:solidFill")) if ln is not None else None
    if container is None:
        return
    clr = container.find(qn("a:srgbClr"))
    if clr is None:
        return
    for old in clr.findall(qn("a:alpha")):
        clr.remove(old)
    a = clr.makeelement(qn("a:alpha"), {"val": str(int(pct * 1000))})
    clr.append(a)


def rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75, radius=0.08,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, alpha=None, line_alpha=None, rot=None):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    try:
        shp.shadow.inherit = False
    except Exception:
        pass
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
        if alpha is not None:
            _apply_alpha(shp, "fill", alpha)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
        if line_alpha is not None:
            _apply_alpha(shp, "line", line_alpha)
    if rot is not None:
        shp.rotation = rot
    shp.text_frame.text = ""
    return shp


def hline(slide, x, y, w, color=LINE, h=0.012):
    return rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.RECTANGLE)


def pill(slide, x, y, w, h, label, fill=LIGHT_BLUE, color=NAVY, size=9, bold=True,
         radius=0.5, line=None, align=PP_ALIGN.CENTER):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=radius)
    text(slide, x + 0.04, y + 0.01, w - 0.08, h - 0.02, label, size=size, color=color, bold=bold,
         align=align, anchor=MSO_ANCHOR.MIDDLE, margins=(0.01, 0.01, 0.01, 0.01))


def card(slide, x, y, w, h, title, body, accent=BLUE, fill=LIGHT_GRAY, title_size=11, body_size=9.5,
         title_color=NAVY, body_color=DARK, accent_pos="left", body_align=PP_ALIGN.LEFT, line=None,
         radius=0.07, title_h=0.34, body_space_after=2.5, tag=None):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=radius)
    if accent_pos == "left":
        rect(slide, x, y + 0.1, 0.065, h - 0.2, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        tx = x + 0.19
        tw = w - 0.29
    elif accent_pos == "top":
        rect(slide, x, y, w, 0.07, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        tx = x + 0.15
        tw = w - 0.25
    else:
        tx = x + 0.15
        tw = w - 0.25
    text(slide, tx, y + 0.07, tw, title_h, title, size=title_size, color=title_color, bold=True,
         anchor=MSO_ANCHOR.TOP, tag=tag)
    text(slide, tx, y + 0.07 + title_h, tw, h - 0.07 - title_h - 0.06, body, size=body_size,
         color=body_color, line_spacing=0.98, space_after=body_space_after, align=body_align)


def stat_card(slide, x, y, w, h, big, label, sub, accent=GOLD, fill=LIGHT_GRAY, big_size=27,
              label_size=10.5, sub_size=8.5, big_color=None, tag=None):
    rect(slide, x, y, w, h, fill=fill, line=None, radius=0.07)
    rect(slide, x, y + 0.12, 0.07, h - 0.24, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    text(slide, x + 0.2, y + 0.07, w - 0.28, 0.6, big, size=big_size, color=big_color or accent,
         bold=True, anchor=MSO_ANCHOR.TOP, tag=tag)
    text(slide, x + 0.2, y + 0.66, w - 0.28, 0.3, label, size=label_size, color=NAVY, bold=True)
    text(slide, x + 0.2, y + 0.97, w - 0.28, h - 1.02, sub, size=sub_size, color=MID_GRAY, line_spacing=0.95)


# ---------------------------------------------------------------- table
def _set_cell_borders(cell, bottom=None, sides=None, bottom_w=0.75):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcPr.findall(qn(tag)):
            tcPr.remove(el)
    ns = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    parts = []
    for edge, color in (("L", sides), ("R", sides), ("T", sides), ("B", bottom)):
        if color is None:
            parts.append('<a:ln%s w="0" %s><a:noFill/></a:ln%s>' % (edge, ns, edge))
        else:
            w = bottom_w if edge == "B" else 0.75
            parts.append(
                '<a:ln%s w="%d" cap="flat" cmpd="sng" algn="ctr" %s><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:prstDash val="solid"/></a:ln%s>'
                % (edge, int(w * 12700), ns, color, edge)
            )
    for p in reversed(parts):
        tcPr.insert(0, parse_xml(p))


def table(slide, x, y, col_widths, rows, row_h=0.5, header_h=0.42, header=True, body_size=9.0,
          header_size=9.5, header_fill=NAVY, header_color=WHITE, body_fill=WHITE, alt_fill=LIGHT_GRAY,
          first_col_bold=True, first_col_color=NAVY, highlight_col=None, highlight_fill=LIGHT_BLUE,
          col_aligns=None, cell_fills=None, bottom_color="DCE3F0", tag=None):
    nrows = len(rows)
    ncols = len(col_widths)
    total_w = sum(col_widths)
    total_h = (header_h if header else 0.0) + row_h * (nrows - (1 if header else 0))
    gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(total_w), Inches(total_h))
    tbl = gf.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for r in range(nrows):
        tbl.rows[r].height = Inches(header_h if (header and r == 0) else row_h)
    for attr in ("first_row", "first_col", "last_row", "last_col", "horz_banding", "vert_banding"):
        try:
            setattr(tbl, attr, False)
        except Exception:
            pass
    for r, row in enumerate(rows):
        is_head = header and r == 0
        for c in range(ncols):
            cell = tbl.cell(r, c)
            val = row[c] if c < len(row) else ""
            fill_color = header_fill if is_head else (alt_fill if (r % 2 == 0) else body_fill)
            if highlight_col is not None and c == highlight_col and not is_head:
                fill_color = highlight_fill
            if cell_fills and (r, c) in cell_fills:
                fill_color = cell_fills[(r, c)]
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill_color
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            _set_cell_borders(cell, bottom=(header_fill if is_head else bottom_color), sides=None)
            tf = cell.text_frame
            tf.word_wrap = True
            tf.clear()
            lines = str(val).split("\n")
            for li, line in enumerate(lines):
                para = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                if col_aligns is not None:
                    para.alignment = col_aligns[c]
                else:
                    para.alignment = PP_ALIGN.CENTER if is_head else PP_ALIGN.LEFT
                para.line_spacing = 0.95
                r_obj = para.add_run()
                r_obj.text = line
                if is_head:
                    style_run(r_obj, size=header_size, bold=True, color=header_color)
                else:
                    bold = bool(first_col_bold and c == 0)
                    color = first_col_color if (first_col_bold and c == 0) else DARK
                    if highlight_col is not None and c == highlight_col:
                        color = NAVY
                        bold = True
                    style_run(r_obj, size=body_size, bold=bold, color=color)
    TABLE_LOG.append(
        {
            "page": CURRENT_PAGE,
            "x": x,
            "y": y,
            "col_widths": list(col_widths),
            "rows": [list(r) for r in rows],
            "header_h": header_h,
            "row_h": row_h,
            "body_size": body_size,
            "header_size": header_size,
            "header": header,
            "tag": tag,
        }
    )
    return tbl


# ---------------------------------------------------------------- page chrome
def new_slide(prs, page, bg=WHITE):
    global CURRENT_PAGE
    CURRENT_PAGE = page
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def add_header(slide, section, title, message, page):
    # header row
    rect(slide, 0.62, 0.26, 0.09, 0.14, fill=TEAL, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 0.79, 0.17, 6.2, 0.3, section, size=8.5, color=TEAL, bold=True, tag="header-section")
    text(slide, 7.2, 0.17, 5.51, 0.3, "AI 时代端到端质量看护体系 · 2026-12", size=8.5, color=MUTED,
         align=PP_ALIGN.RIGHT, tag="header-right")
    hline(slide, 0.62, 0.52, 12.09, LINE, 0.01)
    # title
    rect(slide, 0.62, 0.73, 0.07, 0.5, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 0.83, 0.63, 11.88, 0.68, title, size=26, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE,
         tag="title")
    # core message
    text(slide, 0.84, 1.27, 11.87, 0.36, message, size=11.5, color=TEAL, bold=False,
         anchor=MSO_ANCHOR.MIDDLE, tag="message")


def add_footer(slide, source, page, dark=False):
    if dark:
        hline(slide, 0.85, 6.86, 11.63, DARK_LINE, 0.01)
        text(slide, 0.85, 6.94, 10.0, 0.34, source, size=8, color=FOOT_DARK, tag="source")
        text(slide, 11.1, 6.94, 1.38, 0.3, "%02d / %d" % (page, TOTAL), size=8.5, color=LIGHT_BLUE,
             bold=True, align=PP_ALIGN.RIGHT, tag="page")
    else:
        hline(slide, 0.62, 6.86, 12.09, LINE, 0.01)
        text(slide, 0.62, 6.93, 10.85, 0.34, source, size=8, color=MUTED, tag="source")
        text(slide, 11.55, 6.93, 1.16, 0.3, "%02d / %d" % (page, TOTAL), size=8.5, color=NAVY, bold=True,
             align=PP_ALIGN.RIGHT, tag="page")


def add_notes(slide, notes):
    slide.notes_slide.notes_text_frame.text = notes


# ================================================================ slides 1-6
def slide_cover(prs):
    s = new_slide(prs, 1, NAVY)
    rect(s, 8.9, -1.7, 6.4, 6.4, fill=None, line=BLUE, line_w=1.0, shape=MSO_SHAPE.OVAL)
    rect(s, 10.55, 4.05, 2.55, 2.55, fill=TEAL, alpha=26, shape=MSO_SHAPE.OVAL)
    rect(s, 9.35, 4.95, 0.52, 0.52, fill=GOLD, shape=MSO_SHAPE.OVAL)
    rect(s, 7.95, 1.3, 0.06, 1.15, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.85, 1.0, 6.0, 0.34,
         [{"runs": [("深度调研报告 · 2026", {"spc": 260})], "size": 12, "color": GOLD, "bold": True}],
         tag="cover-kicker")
    text(s, 0.82, 1.68, 10.7, 1.35, "AI 时代的端到端质量看护体系", size=36, color=WHITE, bold=True,
         line_spacing=1.0, tag="cover-title")
    text(s, 0.85, 3.06, 9.9, 0.58, "国内外大厂在金融、软件工程与云原生领域的深度调研", size=17,
         color=LIGHT_BLUE, tag="cover-sub")
    rect(s, 0.85, 3.84, 1.45, 0.05, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.85, 4.04, 9.0, 0.34,
         "2026 年 12 月　·　v1.0　·　编制：DeepSeek Harness 智能体协作团队", size=11.5, color=PALE_TEXT,
         tag="cover-meta")
    text(s, 0.85, 4.44, 9.0, 0.32,
         "证据截止：2026-12-25　·　覆盖金融、软件工程、云原生三大领域", size=10.5, color=MUTED,
         tag="cover-meta2")
    rect(s, 0.85, 5.26, 7.55, 0.88, fill=WHITE, alpha=8, line=DARK_LINE, line_w=0.75, radius=0.12)
    text(s, 1.05, 5.34, 7.15, 0.72,
         [{"runs": [("质量看护 = ", {"color": LIGHT_BLUE, "size": 12}),
                    ("确定性门禁 × 独立验证 × 证据链 × 人在环治理 × 反馈飞轮", {"color": WHITE, "size": 12, "bold": True})]}],
         anchor=MSO_ANCHOR.MIDDLE, tag="cover-formula")
    hline(s, 0.85, 6.86, 11.63, DARK_LINE, 0.01)
    text(s, 0.85, 6.94, 9.8, 0.34, "来源：公开监管文件、标准、论文与公司官方资料；证据截止 2026-12-25", size=8,
         color=FOOT_DARK, tag="source")
    text(s, 11.1, 6.94, 1.38, 0.3, "01 / 28", size=8.5, color=LIGHT_BLUE, bold=True,
         align=PP_ALIGN.RIGHT, tag="page")
    add_notes(s,
              "本报告基于 2026-12-25 前的公开资料，由 1 名 Lead 与 6 名方向研究员协作完成，覆盖金融、软件工程、云原生三大领域。"
              "核心结论：AI 时代质量看护 = 确定性门禁 × 独立验证 × 证据链 × 人在环治理 × 反馈飞轮。"
              "完整报告见《AI 时代质量看护体系深度调研报告》（v1.0），配套六份调研简报位于 research/ 目录。")


def slide_exec(prs):
    s = new_slide(prs, 2)
    add_header(s, "执行摘要", "执行摘要：生成变便宜，信任仍昂贵",
               "AI 时代质量看护体系 = 用确定性的门禁、独立验证与证据链，包裹概率性的生成与决策", 2)
    # formula band
    rect(s, 0.62, 1.74, 12.09, 0.8, fill=NAVY, radius=0.1)
    rect(s, 0.62, 1.86, 0.07, 0.56, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.9, 1.8, 11.6, 0.68,
         [{"runs": [("质量看护 = ", {"color": LIGHT_BLUE, "size": 14}),
                    ("确定性门禁", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("独立验证", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("证据链", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("人在环治理", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("反馈飞轮", {"color": WHITE, "size": 15, "bold": True})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="exec-formula")
    # KPI cards
    kpis = [
        ("90%", "使用 AI", "DORA 2025：近 5,000 名技术从业者", NAVY),
        ("30%", "低信任", "对 AI 生成代码“信任很少或没有”", GOLD),
        ("1/3", "回滚率", "Meta RADAR：被评审 diff 的回滚率约为非 RADAR 的 1/3", TEAL),
        ("15%", "规模化", "WQR 2025-26：仅 15% 企业把 AI 规模化到质量工程", BLUE),
    ]
    for i, (big, label, sub, accent) in enumerate(kpis):
        x = 0.62 + i * 3.07
        stat_card(s, x, 2.72, 2.9, 1.56, big, label, sub, accent=accent, big_size=30, label_size=11,
                  sub_size=8.5, tag="kpi-%d" % i)
    # three conclusions
    concl = [
        ("01", "瓶颈转移", "生成成本下降，验证与信任成本上升；验证税是 AI ROI 的主要直接障碍。"),
        ("02", "体系骨架", "风险分层自动化 + 独立验证 + 证据链，让稀缺的人类注意力聚焦高风险变更。"),
        ("03", "可控自治", "终点不是“无人”；每提高一级自治，门禁、证据与审计要求更高。"),
    ]
    for i, (num, head, body) in enumerate(concl):
        x = 0.62 + i * 4.09
        card(s, x, 4.48, 3.93, 1.55, "%s  %s" % (num, head), body, accent=[BLUE, TEAL, GOLD][i],
             title_size=11.5, body_size=9.5, tag="concl-%d" % i)
    rect(s, 0.62, 6.2, 12.09, 0.46, fill=LIGHT_BLUE, radius=0.18)
    text(s, 0.85, 6.23, 11.65, 0.4, "审批可被说服，门禁不可绕过；AI 可以生成，但不能自证。", size=11,
         color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="exec-quote")
    add_footer(s, "来源：DORA 2025 / 2024 / ROI 2026；WQR 2025-26；METR 2025；Meta RADAR；中国信通院《驾驭工程》", 2)
    add_notes(s,
              "DORA 2025 基于近 5,000 名技术从业者：约 90% 使用 AI，80% 以上自评提效，但约 30% 对 AI 生成代码信任很少或没有（https://dora.dev/research/2025/dora-report/）。"
              "Meta RADAR 覆盖 53.5 万+ diff，被评审 diff 的回滚率约为非 RADAR 的 1/3（https://dl.acm.org/doi/10.1145/3832783.3834493）。"
              "WQR 2025-26 显示仅 15% 企业把 AI 规模化到质量工程（https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf）。"
              "公式与三条结论为主报告作者综合判断。")


def slide_map(prs):
    s = new_slide(prs, 3)
    add_header(s, "报告地图", "报告地图：四个部分，一条主线",
               "从“为什么变”到“怎么做”，再到“行业怎么落”与“组织怎么保”", 3)
    parts = [
        ("01", "为什么", "验证经济学", ["DORA 2024 / 2025 / ROI 2026", "WQR 2025-26、METR 2025", "测试体系 vs 质量看护体系"], "P5–6", NAVY),
        ("02", "怎么做", "七阶段控制回路", ["总体框架 + 三条贯穿线", "七阶段门禁与证据", "需求 / 设计 / 开发 / 测试 / 发布 / 运行 / 复盘"], "P8–14", BLUE),
        ("03", "行业深潜", "同一逻辑，三种约束", ["金融：监管驱动的全生命周期", "软件工程：Agentic SDLC", "云原生 + 标准与评测六层"], "P16–20", TEAL),
        ("04", "治理与落地", "组织、度量与路线图", ["三线模型与指标对", "国内外大厂对比矩阵", "路线图、风险与结论"], "P22–27", GOLD),
    ]
    for i, (num, title, sub, bullets, pages, accent) in enumerate(parts):
        x = 0.62 + i * 3.07
        rect(s, x, 1.74, 2.9, 3.56, fill=WHITE, line=LINE, radius=0.06)
        rect(s, x, 1.74, 2.9, 0.1, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.22, 1.96, 2.5, 0.28, [{"runs": [("PART %s" % num, {"spc": 220})], "size": 8.5, "color": accent, "bold": True}])
        text(s, x + 0.22, 2.26, 2.5, 0.5, title, size=21, color=NAVY, bold=True)
        text(s, x + 0.22, 2.82, 2.5, 0.3, sub, size=10.5, color=TEAL, bold=True)
        hline(s, x + 0.22, 3.2, 0.9, accent, 0.025)
        text(s, x + 0.22, 3.34, 2.48, 1.5, ["· " + b for b in bullets], size=9.5, color=DARK,
             line_spacing=1.0, space_after=4, tag="map-%d" % i)
        pill(s, x + 0.22, 4.82, 0.86, 0.3, pages, fill=LIGHT_BLUE, color=NAVY, size=8.5)
    # main line
    rect(s, 0.62, 5.5, 12.09, 0.52, fill=LIGHT_BLUE, radius=0.16)
    text(s, 0.85, 5.54, 11.65, 0.44,
         [{"runs": [("一条主线：", {"color": NAVY, "bold": True, "size": 10.5}),
                    ("验证经济学", {"color": TEAL, "bold": True, "size": 10.5}), ("  →  ", {"color": GOLD, "bold": True, "size": 10.5}),
                    ("门禁 + 证据 + 独立验证", {"color": NAVY, "bold": True, "size": 10.5}), ("  →  ", {"color": GOLD, "bold": True, "size": 10.5}),
                    ("可控自治", {"color": TEAL, "bold": True, "size": 10.5})]}],
         anchor=MSO_ANCHOR.MIDDLE, tag="map-line")
    text(s, 0.62, 6.16, 12.09, 0.34,
         "研究方法：6 条并行调研线 + Lead 交叉验证　·　190+ 公开来源　·　证据分级 A/B/C/D　·　证据截止 2026-12-25",
         size=9, color=MID_GRAY, align=PP_ALIGN.CENTER, tag="map-method")
    add_footer(s, "来源：主报告 §1、执行摘要、附录 D；research/README.md", 3)
    add_notes(s,
              "报告共 12 章 + 附录 A—E，PPT 按四个部分重组：为什么、怎么做、行业深潜、治理与落地。"
              "研究方法为 6 条并行调研线 + Lead 交叉验证，证据分级 A/B/C/D，证据截止 2026-12-25。"
              "完整来源见主报告附录 D 与 research/01—06 六份简报。")


def slide_divider(prs, page, num, title, thesis, body, items, source, notes):
    s = new_slide(prs, page, NAVY)
    rect(s, 9.2, -1.9, 6.2, 6.2, fill=None, line=BLUE, line_w=1.0, shape=MSO_SHAPE.OVAL)
    rect(s, 10.9, 4.35, 2.1, 2.1, fill=TEAL, alpha=24, shape=MSO_SHAPE.OVAL)
    rect(s, 0.85, 1.35, 0.06, 1.05, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 1.12, 1.26, 4.0, 0.34,
         [{"runs": [("PART %s" % num, {"spc": 260})], "size": 12, "color": GOLD, "bold": True}], tag="div-kicker")
    text(s, 1.08, 1.66, 6.8, 1.0, title, size=42, color=WHITE, bold=True, tag="div-title")
    text(s, 1.12, 2.82, 6.4, 0.85, thesis, size=19, color=LIGHT_BLUE, line_spacing=1.05, tag="div-thesis")
    rect(s, 1.12, 3.78, 1.35, 0.045, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 1.12, 4.02, 6.2, 1.2, body, size=12.5, color=PALE_TEXT, line_spacing=1.12, tag="div-body")
    for i, (big, label) in enumerate(items):
        y = 1.72 + i * 1.52
        rect(s, 8.0, y, 4.35, 1.3, fill=WHITE, alpha=8, line=DARK_LINE, line_w=0.75, radius=0.1)
        rect(s, 8.0, y + 0.14, 0.07, 1.02, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
        text(s, 8.22, y + 0.12, 4.0, 0.58, big, size=28, color=WHITE, bold=True, tag="div-item-big")
        text(s, 8.22, y + 0.72, 4.0, 0.5, label, size=9.5, color=LIGHT_BLUE, line_spacing=0.98, tag="div-item-label")
    add_footer(s, source, page, dark=True)
    add_notes(s, notes)


def slide_why_chart(prs):
    s = new_slide(prs, 5)
    add_header(s, "01 为什么 · 验证瓶颈", "AI 采用与信任的剪刀差：90% 在用，30% 不信",
               "采用曲线陡峭、信任曲线平缓——验证税成为 AI ROI 的主要直接障碍", 5)
    # chart card
    rect(s, 0.62, 1.74, 6.35, 4.42, fill=WHITE, line=LINE, radius=0.06)
    text(s, 0.84, 1.86, 5.9, 0.34, "DORA 2025：AI 使用、提效与信任（%）", size=10.5, color=NAVY, bold=True,
         tag="chart-title")
    cd = CategoryChartData()
    cd.categories = ["使用 AI", "自评提效", "信任很少/没有"]
    cd.add_series("占比", (90, 80, 30))
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.84), Inches(2.22), Inches(5.9), Inches(3.52), cd)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = FONT
    ch.font.size = Pt(10)
    ch.font.color.rgb = DARK
    plot = ch.plots[0]
    plot.gap_width = 75
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = '0"%"'
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(14)
    dl.font.bold = True
    dl.font.color.rgb = NAVY
    dl.font.name = FONT
    ser = plot.series[0]
    for idx, col in enumerate([NAVY, BLUE, GOLD]):
        pt = ser.points[idx]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = col
        pt.format.line.fill.background()
    va = ch.value_axis
    va.minimum_scale = 0
    va.maximum_scale = 100
    va.major_unit = 20
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = LINE
    va.major_gridlines.format.line.width = Pt(0.5)
    va.tick_labels.font.size = Pt(9)
    va.tick_labels.font.color.rgb = MUTED
    va.tick_labels.font.name = FONT
    va.format.line.color.rgb = LINE
    va.format.line.width = Pt(0.75)
    va.major_tick_mark = XL_TICK_MARK.NONE
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(11)
    ca.tick_labels.font.bold = True
    ca.tick_labels.font.color.rgb = NAVY
    ca.tick_labels.font.name = FONT
    ca.format.line.color.rgb = LINE
    ca.format.line.width = Pt(0.75)
    ca.major_tick_mark = XL_TICK_MARK.NONE
    # add EA font to chart text runs
    for el in ch._chartSpace.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("defRPr", "rPr", "endParaRPr"):
            _add_ea(el, FONT)
    text(s, 0.84, 5.8, 5.9, 0.28, "样本：近 5,000 名技术从业者；“自评提效”为 80% 以上", size=8.5, color=MID_GRAY,
         tag="chart-note")
    # right stat cards 2x2
    stats = [
        ("-1.5% / -7.2%", "DORA 2024：J 曲线", "AI 采用每 +25%，交付吞吐约 -1.5%、稳定性约 -7.2%", GOLD, 21),
        ("验证税", "DORA 2026 ROI", "最大直接障碍：开发者花在审查 AI 输出上的时间", TEAL, 24),
        ("15%", "WQR 2025-26", "仅 15% 企业把 AI 规模化到质量工程；自动化覆盖约 1/3", BLUE, 28),
        ("19% 更慢", "METR 随机对照实验", "经验开发者实际慢 19%；预期快 24%、自评仍称快 20%", NAVY, 23),
    ]
    for i, (big, label, sub, accent, bs) in enumerate(stats):
        x = 7.15 + (i % 2) * 2.84
        y = 1.74 + (i // 2) * 2.26
        stat_card(s, x, y, 2.68, 2.14, big, label, sub, accent=accent, big_size=bs, label_size=10,
                  sub_size=8.5, tag="stat-%d" % i)
    # bottom quote
    rect(s, 0.62, 6.26, 12.09, 0.46, fill=LIGHT_BLUE, radius=0.18)
    text(s, 0.85, 6.29, 11.65, 0.4,
         "作者判断：AI 时代质量看护的第一性问题是“验证经济学”——工具不是答案，验证能力与证据体系才是。",
         size=10.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="why-quote")
    add_footer(s, "来源：DORA 2025、DORA 2024、DORA ROI 2026；WQR 2025-26；METR 2025", 5)
    add_notes(s,
              "柱状图数据来自 DORA 2025：约 90% 使用 AI、80% 以上自评提效、约 30% 信任很少或没有（https://dora.dev/research/2025/dora-report/）。"
              "DORA 2024 估算 AI 采用每提高 25%，交付吞吐约下降 1.5%、稳定性约下降 7.2%（https://services.google.com/fh/files/misc/2024_final_dora_report.pdf）。"
              "DORA ROI 2026 把最大直接障碍称为 verification tax（https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf）。"
              "WQR 2025-26 仅 15% 规模化（https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf）；METR 实验实际慢 19%（https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/）。")


def slide_why_compare(prs):
    s = new_slide(prs, 6)
    add_header(s, "01 为什么 · 范式迁移", "从测试体系到质量看护体系：六个维度的范式迁移",
               "质量不是某个阶段的产物，而是每次状态转换时“证据 + 门禁 + 责任人 + 回退路径”共同作用的结果", 6)
    rows = [
        ["维度", "测试体系", "质量看护体系"],
        ["范围", "以测试阶段为主", "需求—设计—开发—测试—发布—运行—复盘"],
        ["核心对象", "用例、缺陷、覆盖率", "状态转换、门禁、证据、风险、模型 / Agent"],
        ["判断方式", "测试通过 / 失败", "多源证据 + 风险分级 + 独立验证 + 人工责任"],
        ["AI 角色", "辅助生成用例", "生成、评审、判断、运维；同时作为被看护对象"],
        ["组织", "测试团队为主", "业务 owner + QE / SRE / 平台 / 安全 / MRM / 合规 + 内审"],
        ["成功标准", "缺陷数量、覆盖率", "缺陷逃逸率、变更失败率、恢复时间、复发率、合规证据"],
    ]
    table(s, 0.62, 1.76, [1.85, 4.05, 6.19], rows, row_h=0.54, header_h=0.44, body_size=9.5,
          header_size=9.5, highlight_col=2, highlight_fill=LIGHT_BLUE, tag="compare")
    # five principles
    principles = [
        ("风险分级", "低风险自动放行，高风险加人工与证据"),
        ("证据默认", "可复现、可审计、可回放，不靠“某人说没问题”"),
        ("独立验证", "实现与验证分离；AI 可以生成，但不能自证"),
        ("责任到人", "每个门禁、评测集、模型用例都有具名 owner"),
        ("可逆优先", "小批量、Flag、灰度、SLO、自动回滚；先想怎么退"),
    ]
    for i, (head, body) in enumerate(principles):
        x = 0.62 + i * 2.45
        rect(s, x, 5.66, 2.32, 0.98, fill=LIGHT_GRAY, radius=0.08)
        rect(s, x, 5.66, 2.32, 0.06, fill=[NAVY, BLUE, TEAL, GOLD, BLUE][i], shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.14, 5.78, 2.05, 0.28, head, size=10.5, color=NAVY, bold=True)
        text(s, x + 0.14, 6.06, 2.05, 0.52, body, size=8, color=MID_GRAY, line_spacing=0.95)
    text(s, 0.62, 6.66, 12.09, 0.18, "五条设计原则：把“质量”从活动变成机制，把“信任”从个人判断变成可复用证据。",
         size=8.5, color=MUTED, align=PP_ALIGN.CENTER)
    add_footer(s, "来源：主报告 §2.6–2.7；腾讯质量门禁；Meta RADAR；Anthropic；ISO/IEC/IEEE 29148", 6)
    add_notes(s,
              "对比表来自主报告 §2.6，五条设计原则来自 §2.7。核心差异是：测试体系以用例 / 覆盖率为中心，质量看护体系以状态转换、门禁、证据与责任为中心。"
              "腾讯实践强调“审批可被说服、门禁不可绕过”（https://developer.aliyun.com/article/1788287）；"
              "阿里云 15-Agent 要求实现与验证分离（https://cloud.tencent.com.cn/developer/article/2781669）。")


# ================================================================ slides 7-14
def slide_divider_02(prs):
    slide_divider(
        prs, 7, "02", "怎么做",
        "七阶段控制回路：每个状态转换都要有证据、门禁、责任人与回退路径",
        "把每个阶段当作“状态”，把阶段之间的转换当作“控制点”。质量不是某个阶段的产物，而是“证据 + 门禁 + 责任人 + 回退路径”共同作用的结果。",
        [
            ("7", "个阶段：需求 → 设计 → 开发 → 测试 → 发布 → 运行 → 复盘"),
            ("3", "条贯穿线：证据链 · 人在环治理 · 反馈飞轮"),
            ("5", "条设计原则：风险分级 · 证据默认 · 独立验证 · 责任到人 · 可逆优先"),
        ],
        "来源：主报告 §2.5、§3、§2.7；CAICT《驾驭工程》",
        "第二部分回答“怎么做”：把每个阶段当作状态，把阶段之间的转换当作控制点。七阶段为需求、设计、开发、测试、发布、运行、复盘；三条贯穿线为证据链、人在环治理、反馈飞轮。整体框架见主报告 §2.5 与 §3。",
    )


def slide_framework(prs):
    s = new_slide(prs, 8)
    add_header(s, "02 怎么做 · 总体框架", "总体框架：七阶段控制回路 + 三条贯穿线",
               "AI 负责提出假设，确定性工具负责验证假设，人负责承担结果", 8)
    # two faces
    pill(s, 0.62, 1.74, 5.92, 0.42, "AI for Quality｜用 AI 降低验证成本", fill=TEAL, color=WHITE, size=10)
    pill(s, 6.79, 1.74, 5.92, 0.42, "Quality for AI｜把 AI 生成物当作被看护对象", fill=BLUE, color=WHITE, size=10)
    # stages
    stages = [
        ("需求", "DoR · AC 可测\n风险分级 · RTM", NAVY),
        ("设计", "NFR 预算\n威胁建模 · ADR", BLUE),
        ("开发", "AI Review\nSAST/SCA · 溯源", BLUE),
        ("测试", "TIA · 契约\n压测 · 混沌 · 红队", TEAL),
        ("发布", "灰度 · Flag\nSLO/错误预算", TEAL),
        ("运行", "可观测 · AIOps\n护栏 · 自动回滚", NAVY),
        ("复盘", "根因 · eval\n规则 · 门禁更新", NAVY),
    ]
    for i, (name, kw, accent) in enumerate(stages):
        x = 0.62 + i * 1.73
        rect(s, x, 2.32, 1.6, 1.15, fill=LIGHT_GRAY, radius=0.08)
        rect(s, x, 2.32, 1.6, 0.06, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.1, 2.42, 1.4, 0.32, name, size=11.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER,
             tag="stage-%d" % i)
        text(s, x + 0.08, 2.78, 1.44, 0.62, kw, size=8.3, color=MID_GRAY, align=PP_ALIGN.CENTER,
             line_spacing=0.95, tag="stage-kw-%d" % i)
        if i < 6:
            rect(s, x + 1.61, 2.79, 0.11, 0.22, fill=GOLD, shape=MSO_SHAPE.RIGHT_ARROW)
    # three lines
    lines = [
        ("证据链", NAVY,
         "需求 ID → Spec/设计 → 代码/模型 → 测试/eval → 发布/灰度 → 运行/事故 → 复盘/规则；每一段都有可复现、可审计的证据"),
        ("人在环治理", TEAL,
         "高风险变更、模型/Agent 自主动作、监管报告、合规例外，由具名责任人批准或接管；AI 不能替代“承担责任的人”"),
        ("反馈飞轮", BLUE,
         "事故 / 回退 / 逃逸缺陷 → 回归用例 / eval / 规则 / 门禁 → 再验证；没有回流的复盘只是故事，不是体系"),
    ]
    for i, (label, color, body) in enumerate(lines):
        y = 3.72 + i * 0.8
        rect(s, 0.62, y, 12.09, 0.72, fill=LIGHT_GRAY, radius=0.08)
        rect(s, 0.62, y, 1.55, 0.72, fill=color, radius=0.08)
        text(s, 0.62, y + 0.02, 1.55, 0.68, label, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, tag="line-label-%d" % i)
        text(s, 2.3, y + 0.03, 10.3, 0.66, body, size=9.6, color=DARK, anchor=MSO_ANCHOR.MIDDLE,
             line_spacing=0.98, tag="line-body-%d" % i)
    # base strip
    rect(s, 0.62, 6.18, 12.09, 0.46, fill=NAVY, radius=0.14)
    text(s, 0.85, 6.21, 11.65, 0.4,
         [{"runs": [("质量数据底座：", {"color": GOLD, "bold": True, "size": 9.5}),
                    ("指标 · 用例 · 缺陷 · 评测集 · 血缘 · 审计", {"color": WHITE, "size": 9.5}),
                    ("　｜　五条设计原则：", {"color": GOLD, "bold": True, "size": 9.5}),
                    ("风险分级 · 证据默认 · 独立验证 · 责任到人 · 可逆优先", {"color": WHITE, "size": 9.5})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="framework-base")
    add_footer(s, "来源：主报告 §2.2、§2.5、§2.7；CAICT《驾驭工程》；Meta RADAR；腾讯 Harness", 8)
    add_notes(s,
              "七阶段与三条贯穿线来自主报告 §2.5；“AI 负责提出假设、确定性工具验证假设、人承担结果”是主报告作者判断。"
              "AI for Quality 与 Quality for AI 两个面向见 §2.2。"
              "CAICT《驾驭工程》提出连接、编排、循环、效能、安全、评估优化六能力（https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm）。")


def slide_stage_table(prs):
    s = new_slide(prs, 9)
    add_header(s, "02 怎么做 · 七阶段门禁", "七阶段门禁：每个状态转换都要“过门有据”",
               "门禁的对象不是代码，而是状态转换；审批可以被说服，门禁不能被绕过", 9)
    rows = [
        ["阶段", "入口 / 出口准则（简）", "质量门禁", "关键证据"],
        ["需求", "入：业务 / 合规目标；出：DoR、AC 可测、需求 ID", "AI 评审 + 负责人确认；高风险签核", "工单、AC、评审记录、RTM、变更单"],
        ["设计", "入：需求基线；出：NFR 可测、威胁有处置、ADR", "架构评审、威胁建模、SLO / 性能预算", "设计文档、ADR、威胁模型、NFR 计划"],
        ["开发", "入：需求 / 设计就绪；出：评审通过、流水线绿、来源可溯", "AI + 人评审、SAST/SCA、来源证明、merge queue", "PR、CI、扫描、SBOM、AI 会话 / trace"],
        ["测试", "入：可测构建；出：风险覆盖、性能 / 安全 / 韧性通过、UAT", "关键路径覆盖 / 变异、契约、TIA、压测 / 混沌 / 安全", "测试报告、覆盖率、变异得分、混沌 / 安全报告、UAT"],
        ["发布", "入：测试 / 合规就绪、预算足；出：灰度达标或回滚", "自动证据门禁 + 分级人工签核 + 灰度指标门禁", "审批、灰度分析、flag 审计、错误预算、回滚记录"],
        ["运行", "入：生产部署；出：SLO 达成、事故闭环", "SLO / 错误预算告警、自动回滚、事件分级、复盘", "遥测、告警、事件时间线、审计日志、eval 分数"],
        ["复盘", "入：事故 / 回退 / 逃逸；出：根因、行动项、eval 与门禁更新", "复盘评审、行动项跟踪、eval 回归", "复盘报告、新增测试 / eval、规则变更、门禁配置"],
    ]
    table(s, 0.62, 1.74, [1.02, 3.02, 3.55, 4.5], rows, row_h=0.55, header_h=0.44, body_size=9.0,
          header_size=9.5, tag="stage-table")
    rect(s, 0.62, 6.12, 12.09, 0.5, fill=LIGHT_BLUE, radius=0.16)
    text(s, 0.85, 6.15, 11.65, 0.44,
         [{"runs": [("门禁三要素：", {"color": NAVY, "bold": True, "size": 10}),
                    ("可执行判据 · 具名 owner · 例外到期；没有证据的门禁，只是审批流程。", {"color": NAVY, "size": 10}),
                    ("　AI 可以生成，但不能自证。", {"color": TEAL, "bold": True, "size": 10})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="stage-quote")
    add_footer(s, "来源：主报告 §3 与附录 B；腾讯质量门禁；阿里云 15-Agent；NFRA 金发〔2026〕8 号", 9)
    add_notes(s,
              "七阶段总表来自主报告 §3 与附录 B。每个门禁应有可执行判据、具名 owner、例外与到期；门禁对象是状态转换而非代码。"
              "腾讯的“数字必须可信、门禁规则要能被反证”见 https://developer.aliyun.com/article/1788287。"
              "阿里云 15-Agent 要求交付测试报告、审查证据、阻塞信息与完整 trace（https://cloud.tencent.com.cn/developer/article/2781669）。")


def slide_req_design(prs):
    s = new_slide(prs, 10)
    add_header(s, "02 怎么做 · 需求与设计", "需求与设计：把“可验证”写进入口",
               "需求侧是回报最高、公开量化数据最少的左移环节；Spec 正在成为新的“合同”", 10)
    req_body = [
        "目标｜必要、无歧义、完整、可测试、可追溯、风险可分级（ISO/IEC/IEEE 29148）",
        "门禁｜DoR；AC 可测（含边界 / 异常）；高风险业务 / 合规 / 风险签核；变更影响分析",
        "AI 增强｜AC 草案 + 歧义 / 完整性清单 + 测试场景 + 风险标签，由需求负责人确认",
        "证据｜需求工单、AC、评审记录、RTM、风险评估、签核记录",
        "边界｜AI 是评审助手与草案生成器，不是需求决策者",
    ]
    des_body = [
        "目标｜编码前把架构、安全、可靠性、性能、可测试性、可运维性变成可验证约束",
        "门禁｜架构评审、威胁建模（STRIDE）、ADR、NFR 预算、SLO / 性能预算",
        "AI 增强｜威胁 / 测试场景草案、影响分析、ADR 初稿、架构一致性检查",
        "证据｜设计文档、ADR、威胁模型、NFR 测试计划、评审记录",
        "边界｜架构选择与风险接受必须由人负责；公开大规模“AI 设计评审”证据较少",
    ]
    card(s, 0.62, 1.74, 7.35, 2.38, "需求｜把业务意图变成可验证基线", req_body, accent=NAVY,
         title_size=11.5, body_size=9.3, body_space_after=3.5, tag="req-card")
    card(s, 0.62, 4.22, 7.35, 2.38, "设计｜把质量属性变成可验证约束", des_body, accent=TEAL,
         title_size=11.5, body_size=9.3, body_space_after=3.5, tag="design-card")
    # ARC-V evidence card
    rect(s, 8.15, 1.74, 4.56, 2.38, fill=LIGHT_GRAY, radius=0.07)
    rect(s, 8.15, 1.74, 4.56, 0.07, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 8.34, 1.9, 4.2, 0.3, "JPMorgan ARC-V｜需求左移的实证", size=10.5, color=NAVY, bold=True,
         tag="arcv-title")
    arc_stats = [("79%", "本会逃逸缺陷\n在测试前发现", TEAL), ("+8.5", "价值陈述\n质量分", BLUE), ("+4", "验收标准\n质量分", NAVY)]
    for i, (big, label, color) in enumerate(arc_stats):
        x = 8.34 + i * 1.44
        rect(s, x, 2.28, 1.3, 0.96, fill=WHITE, line=LINE, radius=0.08)
        text(s, x + 0.06, 2.34, 1.18, 0.44, big, size=19, color=color, bold=True, align=PP_ALIGN.CENTER,
             tag="arcv-big-%d" % i)
        text(s, x + 0.06, 2.8, 1.18, 0.4, label, size=7.8, color=MID_GRAY, align=PP_ALIGN.CENTER,
             line_spacing=0.9, tag="arcv-label-%d" % i)
    text(s, 8.34, 3.34, 4.2, 0.34, "84 张历史 Jira 工单、13 个团队回溯评估；AI 做需求工单对标与代码对需求验证。",
         size=8.5, color=DARK, line_spacing=0.95, tag="arcv-note")
    text(s, 8.34, 3.76, 4.2, 0.28, "启示：需求侧是回报最高、公开量化数据最少的左移环节。", size=8.5, color=TEAL,
         bold=True, tag="arcv-insight")
    # Spec card
    spec_body = [
        "字节 / 火山 AgentKit｜Spec 明确目标、边界、依赖与验收标准，把人工决策与多 Agent 执行编排到同一交付流程",
        "HSBC｜业务约束 Harness 把架构、流程顺序与事故经验显性化，作为 Agent 生成与验证的上下文",
        "设计侧｜架构评审、威胁建模（STRIDE）、ADR、NFR 预算、SLO / 性能预算；架构选择与风险接受必须由人负责",
    ]
    card(s, 8.15, 4.22, 4.56, 2.38, "Spec 合同｜人机共同的任务合约", spec_body, accent=BLUE,
         title_size=10.5, body_size=9.0, body_space_after=4, tag="spec-card")
    add_footer(s, "来源：JPMorgan ARC-V；字节 AgentKit；HSBC 案例；ISO/IEC/IEEE 29148；ISO/IEC 25010", 10)
    add_notes(s,
              "JPMorgan Chase ARC-V 用 84 张历史 Jira 工单、13 个团队回溯评估，投产后价值陈述质量分 +8.5、验收标准 +4，79% 本会逃逸到生产的缺陷在测试前被发现（https://dl.acm.org/doi/abs/10.1145/3803437.3805221）。"
              "字节 / 火山 AgentKit 以 Spec 明确目标、边界、依赖与验收标准（https://aicon.infoq.cn/202612/beijing/presentation/7416）。"
              "HSBC 的“业务约束 Harness”见案例转述；设计阶段的 NFR 与威胁建模分别映射 ISO/IEC 25010 与 STRIDE。")


def slide_develop(prs):
    s = new_slide(prs, 11)
    add_header(s, "02 怎么做 · 开发", "开发：风险分层评审，接住 AI 的产量",
               "不是“全量 AI 评审”，而是“低风险自动放行、高风险增加人工与证据”", 11)
    rect(s, 0.62, 1.74, 12.09, 0.6, fill=LIGHT_BLUE, radius=0.12)
    text(s, 0.86, 1.78, 11.62, 0.52,
         [{"runs": [("Meta 数据：", {"color": NAVY, "bold": True, "size": 9.8}),
                    ("AI 使每 diff 显著代码行 +105.9%、人均 diff 量 +51%、80%+ 增量来自 agentic AI → 评审容量成为新瓶颈", {"color": NAVY, "size": 9.8})]}],
         anchor=MSO_ANCHOR.MIDDLE, tag="dev-stat")
    cards = [
        ("Meta RADAR｜风险分层", "来源分类 → 静态启发式 → Diff Risk Score → LLM 评审 → 确定性验证；53.5 万+ diff、33.1 万+ 自动落地；回滚率约 1/3、生产事故率约 1/50、中位关闭快 4.3 倍", NAVY),
        ("Google AutoCommenter｜评审有效性", "学习并执行数百条编码最佳实践，覆盖数万开发者；有用率从约 54% 提升到 80% 目标；A/B 显示评审总时长无显著变化 → 价值在质量与一致性，不在直接省时间", BLUE),
        ("Microsoft / GitHub｜规模化信号", "微软内部 AI review 覆盖 90%+ PR、每月影响 60 万+ PR；GitHub Copilot 累计 6,000 万次评审，71% 可操作、29% 沉默；以“问题是否在合入前解决”为生产信号", TEAL),
        ("Anthropic（自报）｜人承担最终责任", "约 90% 代码由 Claude 编写；六层检查 + 风险分级 0/1/2 人审批；agent 批准永不算人类批准；批准只对特定 commit 有效；事故转每日 eval；合并 PR 翻倍、回退占比降 40%+", GOLD),
    ]
    for i, (title, body, accent) in enumerate(cards):
        x = 0.62 + (i % 2) * 6.13
        y = 2.52 + (i // 2) * 1.9
        card(s, x, y, 5.96, 1.76, title, body, accent=accent, title_size=11, body_size=9.2,
             body_space_after=3, tag="dev-card-%d" % i)
    rect(s, 0.62, 6.3, 12.09, 0.42, fill=LIGHT_GRAY, radius=0.14)
    text(s, 0.85, 6.32, 11.65, 0.38,
         "三条铁律：AI 评审是增强不是替代 · 来源可溯（来源分类 + 会话 trace + 构建来源）· 用回滚率 / 事故率 / 缺陷逃逸率检验真实效果",
         size=9.2, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="dev-rules")
    add_footer(s, "来源：Meta RADAR；Google AutoCommenter；Microsoft；GitHub；Anthropic（厂商自报，未独立审计）", 11)
    add_notes(s,
              "Meta RADAR 五级漏斗与数据见 https://dl.acm.org/doi/10.1145/3832783.3834493；Google AutoCommenter 见 https://ar5iv.labs.arxiv.org/html/2405.13565；"
              "Microsoft AI review 覆盖 90%+ PR、每月 60 万+ PR（https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/）；"
              "GitHub Copilot code review 6,000 万次、71% 可操作、29% 沉默（https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/）；"
              "Anthropic 数据为厂商自报（https://claude.dev/blog/solving-code-review-at-anthropic/）。")


def slide_test(prs):
    s = new_slide(prs, 12)
    add_header(s, "02 怎么做 · 测试", "测试：先证明，再放行",
               "AI 测试的成败在过滤器，不在生成量——“可构建、稳定通过、提升覆盖 / 变异杀伤”是最低门槛", 12)
    text(s, 0.62, 1.72, 3.4, 0.32, "有效模式：生成 → 过滤 → 证据 → 回写", size=10.5, color=NAVY, bold=True,
         tag="test-funnel-title")
    steps = [
        ("生成", "AI 生成用例 / 数据 / 断言（按风险分层）", NAVY),
        ("过滤", "可构建 · 稳定通过 · 提升覆盖 / 变异杀伤", BLUE),
        ("证据", "落盘即凭证 · 关键日志断言 · 防“假通过”", TEAL),
        ("回写", "失败 / 漏检回流评测集与门禁", GOLD),
    ]
    for i, (name, desc, color) in enumerate(steps):
        y = 2.12 + i * 1.0
        rect(s, 0.62, y, 3.4, 0.9, fill=LIGHT_GRAY, radius=0.08)
        rect(s, 0.62, y + 0.1, 0.065, 0.7, fill=color, shape=MSO_SHAPE.RECTANGLE)
        rect(s, 0.78, y + 0.12, 0.34, 0.34, fill=color, shape=MSO_SHAPE.OVAL)
        text(s, 0.78, y + 0.13, 0.34, 0.32, str(i + 1), size=10.5, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 1.24, y + 0.08, 2.65, 0.3, name, size=11, color=NAVY, bold=True)
        text(s, 1.24, y + 0.4, 2.65, 0.44, desc, size=8.6, color=MID_GRAY, line_spacing=0.95)
        if i < 3:
            rect(s, 2.22, y + 0.91, 0.16, 0.08, fill=GOLD, shape=MSO_SHAPE.DOWN_ARROW)
    cards = [
        ("Meta TestGen-LLM｜过滤器", "75% 可构建、57% 稳定通过、25% 提升覆盖、73% 建议被接受；关键不是生成量，而是“可构建、稳定通过、提升覆盖 / 变异杀伤”的过滤器", NAVY),
        ("字节 TestGPT-Server｜API 自动测试", "用 LLM 解析接口与代码语义，结合定向请求生成与引导式随机 fuzzer，自动测试微服务 API；已在字节部署", BLUE),
        ("蚂蚁｜预发接口自测", "2 个 skill + 三重防线：落盘即凭证、关卡硬拦截、执行后审查；8 节点执行链脚本化，约 4—8 倍压缩；关键日志断言拦住“返回值对但走降级分支”的假通过", TEAL),
        ("腾讯｜数字必须可信", "“数字不可信时，门禁就变成仪表盘；门禁规则要能被反证”；2025 年 50% 新增代码 AI 辅助、评审 AI 参与 94%、28% 缺陷由 AI 发现、有效问题检出 +44%", GOLD),
    ]
    for i, (title, body, accent) in enumerate(cards):
        x = 4.2 + (i % 2) * 4.26
        y = 1.78 + (i // 2) * 2.22
        card(s, x, y, 4.16, 2.05, title, body, accent=accent, title_size=10.5, body_size=8.9,
             body_space_after=3, tag="test-card-%d" % i)
    rect(s, 0.62, 6.16, 12.09, 0.5, fill=LIGHT_BLUE, radius=0.16)
    text(s, 0.85, 6.18, 11.65, 0.46,
         "反“假通过”清单：空断言 / mock 失效 / 连真服务 / 失败自动重试 / 漏业务顺序与边界（HSBC：40 个代码仓幂等独立实现率 >90%，但通用 Agent 仍可能漏业务顺序）",
         size=8.8, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="test-bottom")
    add_footer(s, "来源：Meta TestGen-LLM；字节 TestGPT-Server；蚂蚁预发接口自测；腾讯；HSBC 案例", 12)
    add_notes(s,
              "Meta TestGen-LLM 数据见 https://dl.acm.org/doi/10.1145/3663529.3663839；字节 TestGPT-Server 见 https://dl.acm.org/doi/10.1145/3696630.3728545；"
              "蚂蚁预发接口自测见 https://juejin.cn/post/7716590387712983074；腾讯数据与门禁观点见 https://finance.sina.com.cn/tech/it/2025-10-24/doc-infuyrfq6957124.shtml 与 https://developer.aliyun.com/article/1788287；"
              "HSBC 40 个代码仓幂等独立实现率 >90% 为案例转述。")


def slide_release_run(prs):
    s = new_slide(prs, 13)
    add_header(s, "02 怎么做 · 发布与运行", "发布与运行：可逆交付，AI 运维要设护栏",
               "发布是一次带停止条件的实验；当 AI 从助手变成操作者，护栏必须同步升级", 13)
    rect(s, 0.62, 1.74, 5.95, 0.46, fill=NAVY, radius=0.1)
    text(s, 0.84, 1.77, 5.55, 0.4, "发布｜可逆交付 + 分级审批", size=10.5, color=WHITE, bold=True,
         anchor=MSO_ANCHOR.MIDDLE, tag="rel-left-head")
    rect(s, 6.76, 1.74, 5.95, 0.46, fill=TEAL, radius=0.1)
    text(s, 6.98, 1.77, 5.55, 0.4, "运行｜可观测 + AIOps 护栏", size=10.5, color=WHITE, bold=True,
         anchor=MSO_ANCHOR.MIDDLE, tag="rel-right-head")
    left_cards = [
        ("门禁", "自动证据门禁（测试 / SAST-SCA / SBOM / 签名 / SLO 预检 / 错误预算）+ 风险分级人工签核 + 灰度指标动态门禁", NAVY),
        ("机制", "金丝雀 / 蓝绿 · Feature Flag · SLO / 错误预算 · 自动暂停 / 回滚 · 双跑 / 逐笔对账", BLUE),
        ("实践", "Google SRE 错误预算耗尽则收紧发布；工行企业级灰度 + 自动化灰度测试；金融高风险应用经风委会批准（NFRA 8 号）", TEAL),
        ("提醒", "DORA 2019：外部变更审批委员会对交付绩效有负面影响，且无证据表明降低变更失败率 → 审批前移到同行评审与自动化", GOLD),
    ]
    right_cards = [
        ("可观测与 AIOps", "metrics / logs / traces / profiles · SLO / SLI · 告警降噪 · LLM RCA · 事件管理 · 模型监控（漂移 / 幻觉 / 延迟 / 成本）", NAVY),
        ("AI 作为操作者", "KubeCon 2025：自动回滚坏部署、开 incident、更新状态页；Salesforce 在 1,400 个集群用多 Agent 诊断与回滚（据会议转述）", BLUE),
        ("新攻击面", "Tenable：Gemini Cloud Assist “日志到提示注入”（已修复）；MCP “rug-pull” 工具定义被静默改写；CVE-2025-66404 mcp-server-kubernetes 命令注入", GOLD),
        ("护栏七件套", "默认只读 · 工具分级授权 · 写操作人工审批 · dry-run · 爆炸半径 · 自动停止条件 · 全量审计", TEAL),
    ]
    for i in range(4):
        y = 2.32 + i * 1.05
        card(s, 0.62, y, 5.95, 0.95, left_cards[i][0], left_cards[i][1], accent=left_cards[i][2],
             title_size=10, body_size=8.8, title_h=0.28, body_space_after=2, tag="rel-left-%d" % i)
        card(s, 6.76, y, 5.95, 0.95, right_cards[i][0], right_cards[i][1], accent=right_cards[i][2],
             title_size=10, body_size=8.8, title_h=0.28, body_space_after=2, tag="rel-right-%d" % i)
    add_footer(s, "来源：Google SRE；Argo Rollouts / Flagger；KubeCon 2025；Tenable；Microsoft ZT；NFRA 8 号；DORA 2019", 13)
    add_notes(s,
              "发布门禁与错误预算见 Google SRE https://sre.google/workbook/error-budget-policy/ 与 Argo Rollouts https://argoproj.github.io/argo-rollouts/features/analysis/；"
              "DORA 2019 关于变更审批的结论见 https://dora.dev/capabilities/streamlining-change-approval/。"
              "AI 运维趋势见 KubeCon 2025 复盘 https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta；MCP 风险见 Microsoft 零信任文档与 CVE-2025-66404；"
              "NFRA 8 号要求高风险应用经风委会批准（https://www.nfra.gov.cn/en/view/pages/ItemDetail.html?docId=1264488）。")


def slide_review(prs):
    s = new_slide(prs, 14)
    add_header(s, "02 怎么做 · 复盘", "复盘：让每一次事故都变成体系资产",
               "没有回流的复盘只是故事，不是体系；复盘是反馈飞轮的入口", 14)
    text(s, 0.62, 1.7, 6.2, 0.32, "反馈飞轮：从事故到体系资产", size=10.5, color=NAVY, bold=True,
         tag="fly-title")
    cx, cy, R = 3.72, 4.28, 1.82
    nodes = [
        "事故 / 回退 /\n逃逸缺陷",
        "根因与\ncontributing factors",
        "回归用例 /\neval / 规则",
        "门禁与\n阈值更新",
        "再验证 /\n再发布或退出",
    ]
    nw, nh = 1.82, 0.72
    for k, label in enumerate(nodes):
        ang = math.radians(-90 + k * 72)
        nx = cx + R * math.cos(ang)
        ny = cy + R * math.sin(ang)
        rect(s, nx - nw / 2, ny - nh / 2, nw, nh, fill=LIGHT_BLUE, line=LINE, radius=0.14)
        text(s, nx - nw / 2 + 0.06, ny - nh / 2 + 0.04, nw - 0.12, nh - 0.08, label, size=8.4, color=NAVY,
             bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.92,
             tag="fly-node-%d" % k)
    for k in range(5):
        mid = -54 + k * 72
        ang = math.radians(mid)
        r_arrow = R * math.cos(math.radians(36))
        ax = cx + r_arrow * math.cos(ang)
        ay = cy + r_arrow * math.sin(ang)
        rect(s, ax - 0.18, ay - 0.11, 0.36, 0.22, fill=GOLD, shape=MSO_SHAPE.RIGHT_ARROW, rot=mid + 90)
    d = 1.45
    rect(s, cx - d / 2, cy - d / 2, d, d, fill=NAVY, line=GOLD, line_w=1.0, shape=MSO_SHAPE.OVAL)
    text(s, cx - 0.65, cy - 0.34, 1.3, 0.36, "反馈飞轮", size=11.5, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, tag="fly-center")
    text(s, cx - 0.65, cy + 0.02, 1.3, 0.3, "事故 → 资产", size=8.2, color=LIGHT_BLUE,
         align=PP_ALIGN.CENTER, tag="fly-center-sub")
    text(s, 0.62, 6.28, 6.2, 0.3, "没有回流的复盘只是故事，不是体系。", size=9.5, color=TEAL, bold=True,
         align=PP_ALIGN.CENTER, tag="fly-quote")
    cards = [
        ("Anthropic（自报）｜事故转每日 eval", "历史事故与回退转成 eval 集，每日运行；prompt / 工具 / 模型变更后重新评分", BLUE),
        ("腾讯｜线上问题回流", "线上问题回流用例库与判据；“数字必须可信”，门禁规则要能被反证", TEAL),
        ("信通院《驾驭工程》｜运行—评估—优化—再运行", "以闭环与全链路审计为治理能力；L1—L5 成熟度", NAVY),
        ("复盘三问", "根因确认了吗？行动项有 owner / 期限 / 验收吗？新增的测试 / eval / 规则进 CI 了吗？", GOLD),
    ]
    for i, (title, body, accent) in enumerate(cards):
        y = 1.74 + i * 1.22
        card(s, 7.15, y, 5.56, 1.1, title, body, accent=accent, title_size=10.2, body_size=9.0,
             title_h=0.3, body_space_after=2, fill=(LIGHT_BLUE if i == 3 else LIGHT_GRAY),
             tag="fly-card-%d" % i)
    add_footer(s, "来源：Anthropic；腾讯质量门禁；CAICT《驾驭工程》；主报告 §3.7", 14)
    add_notes(s,
              "Anthropic 将历史事故与回退转成 eval 集，每日运行并按 prompt / 工具 / 模型变更重评分（https://claude.dev/blog/solving-code-review-at-anthropic/）。"
              "腾讯强调线上问题回流用例库与判据（https://developer.aliyun.com/article/1788287）。"
              "信通院《驾驭工程》以“运行—评估—优化—再运行”闭环与全链路审计为治理能力（https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm）。")


# ================================================================ slides 15-20
def slide_divider_03(prs):
    slide_divider(
        prs, 15, "03", "行业深潜",
        "同一套看护逻辑，三种约束条件",
        "金融的约束是资金安全、合规与业务连续性；软件工程是交付速度、代码质量与可维护性；云原生是韧性、供应链、弹性与效率。三者正在收敛到同一套“Spec + 门禁 + 独立验证 + 证据”框架。",
        [
            ("金融", "资金安全 · 合规 · 业务连续性"),
            ("软件工程", "交付速度 · 代码质量 · 可维护性"),
            ("云原生", "韧性 · 供应链 · 弹性与效率"),
        ],
        "来源：主报告 §4—§7；research/01—04 调研简报",
        "第三部分进入行业深潜：金融的约束是资金安全、合规与业务连续性；软件工程是交付速度、代码质量与可维护性；云原生是韧性、供应链、弹性与效率。三者正在收敛到同一套“Spec + 门禁 + 独立验证 + 证据”框架。",
    )


def slide_finance_reg(prs):
    s = new_slide(prs, 16)
    add_header(s, "03 行业深潜 · 金融监管", "金融：监管从“原则”走向“全生命周期 + 证据”",
               "监管对象从“模型”扩展到“模型 + 提示 + 工具 + 知识库 + 智能体编排 + 人工监督”的全生命周期", 16)
    cards = [
        ("中国｜NFRA 金发〔2026〕8 号（32 条）", [
            "全生命周期：需求分析 → 数据准备 → 训练开发 → 部署运行 → 维护迭代 → 评估退出",
            "五维分类分级；高风险应用经风险管理委员会批准；关键环节保留人工监督与干预",
            "日志保存不低于业务存续期；独立算法审计；可解释性不足的高风险 AI 仅作辅助工具",
        ], NAVY),
        ("美国｜SR 26-2（2026-04-17）", [
            "取代 SR 11-7 与 SR 21-8；面向总资产超 300 亿美元的机构",
            "原则导向、按模型风险画像裁剪；强调风险为本与持续监控",
            "据 OCC 说明与公开解读，生成式 AI / 智能体 AI 暂不在指引范围内 → 监管留白，需自建平行治理",
        ], BLUE),
        ("欧盟｜AI Act + DORA", [
            "AI Act 将信用评估 / 信用评分列为高风险（Annex III 5(b)）",
            "Reg (EU) 2026/1744：Annex III 高风险义务推迟至 2027-12-02、Annex I(a) 至 2028-08-02",
            "DORA：ICT 风险管理、事件报告、韧性测试、第三方风险；重要实体至少每三年 TLPT",
        ], TEAL),
        ("标准与评测｜标尺体系", [
            "T/BFIA 056-2025：系统性、任务能力、安全可信三维",
            "3+12+X：国金认证 3 方面 / 12 类能力 / 71 子域；国家金融与发展实验室另一口径",
            "FLMM：3 域 / 21 子域 / 54 项 1—5 级；Finova：智能体、复杂推理、安全合规；CEMM 五级",
        ], GOLD),
    ]
    for i, (title, bullets, accent) in enumerate(cards):
        x = 0.62 + (i % 2) * 6.14
        y = 1.74 + (i // 2) * 2.18
        card(s, x, y, 5.95, 2.06, title, bullets, accent=accent, title_size=10.6, body_size=9.0,
             body_space_after=4, tag="fin-reg-%d" % i)
    pill(s, 0.62, 6.14, 5.6, 0.46, "一套治理 · 六道门禁 · 四类证据 · 一个飞轮", fill=NAVY, color=WHITE, size=9.5)
    pill(s, 6.34, 6.14, 6.37, 0.46, "把合规翻译成：清单 · 分级 · 门禁 · 评测 · 日志 · 审计 · 退出", fill=LIGHT_BLUE,
         color=NAVY, size=9.5)
    add_footer(s, "来源：NFRA 金发〔2026〕8 号；Fed SR 26-2；OCC 2026-13；EU AI Act；Reg (EU) 2026/1744；DORA；T/BFIA 056-2025；国金认证；CAICT；CEMM", 16)
    add_notes(s,
              "NFRA 金发〔2026〕8 号（2026-06-18，32 条）见 https://www.nfra.gov.cn/en/view/pages/ItemDetail.html?docId=1264488；"
              "Fed SR 26-2（2026-04-17）见 https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm，OCC 说明见 https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html；"
              "EU AI Act 与 Reg (EU) 2026/1744 见 https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng 与 https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng；"
              "T/BFIA 056-2025 见 https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html。注意“3+12+X”有国金认证与国家金融与发展实验室两个口径，引用须注明版本与发布方；CEMM 依据 YD/T 6485-2025。")


def slide_finance_cases(prs):
    s = new_slide(prs, 17)
    add_header(s, "03 行业深潜 · 金融案例", "金融案例矩阵：规模、安全与工程化并行",
               "共同公式：用确定性工程（双跑、对账、幂等、限额、熔断、回滚、人工兜底）包裹概率模型", 17)
    rows = [
        ["机构", "核心做法", "可引用数据 / 事实", "启示"],
        ["工商银行", "工银智涌 + 全链路安全 + 企业级灰度 + 主机下移", "30+ 领域、500+ 场景、5.5 万人年；核心“投产零停机”；1-5-10", "规模与安全同步设计；发布可度量、可回退"],
        ["建设银行 / 建信金科", "端到端 MRM 平台 + AI 研发工艺规范", "600+ 场景；模型风险事件 -30%、部署周期 -2 个月（Asian Banker）", "MRM 平台化是大型机构必选项"],
        ["招商银行", "把大模型当“概率应用”运营", "1588 工作项、856 场景；迭代 32→8 天；260 亿 Token/日；风险预警提前 42 天", "用迭代周期、评测通过率管理 AI 研发"],
        ["四川银行", "全栈信创核心测试 + 可回滚迁移", "200+ 系统日期一致；“深瞳”未知威胁识别 70%+；人工研判成本 -2/3", "中小行可在核心测试与安全运营做深"],
        ["蚂蚁", "HOP 外部核验 + Finova + 可验证重构", "AI 可靠性 70%—85%，金融 99% 只是及格线；60 万行巨石应用差分验真", "用外部确定性系统兜住模型不确定性"],
        ["JPMorgan", "ARC-V 多智能体需求 / 代码验证", "价值陈述 +8.5、验收标准 +4；79% 逃逸缺陷提前发现；84 张 Jira 工单 / 13 团队", "质量左移到需求与提交级"],
        ["DBS", "AI 规模化与韧性纳入同一框架", "430+ 场景、2,000+ 模型、约 10 亿新元；85%+ 回归自动化；部署时间 -25%", "AI 指标与工程效能、风险同表管理"],
        ["HSBC", "代码数字孪生 + TDD + 业务约束 Harness", "600+ AI 用例；40 个代码仓幂等独立实现率 >90%（案例转述）", "业务约束显性化；生成与验证分离"],
    ]
    table(s, 0.62, 1.74, [1.38, 2.86, 4.26, 3.59], rows, row_h=0.53, header_h=0.42, body_size=9.0,
          header_size=9.5, tag="finance-cases")
    add_footer(s, "来源：主报告 §4.4—4.5；ICBC / CCB / CMB / 四川银行 / 蚂蚁 / JPM / DBS / HSBC 公开资料（链接见备注）", 17)
    add_notes(s,
              "工商银行数据见 https://www.mpaypass.com.cn/news/202604/08100524.html；建设银行 / 建信金科 MRM 见 https://www.theasianbanker.com/updates-and-articles/best-ai-ml-model-management-platform-initiative-in-asia-pacific-for-integrates-and-efficient-ai-platform-2025；"
              "招商银行见 https://www.mpaypass.com.cn/news/202604/13104207.html；四川银行见微信公众号案例；蚂蚁 HOP 见 https://news.qq.com/rain/a/20250728A04D8M00；"
              "JPM ARC-V 见 https://dl.acm.org/doi/abs/10.1145/3803437.3805221；DBS 见 https://www.dbs.com/annualreports/2025/cio-statement.html；"
              "HSBC 见 https://www.hsbc.com/who-we-are/hsbc-and-digital/hsbc-and-ai/transforming-hsbc-with-ai 与案例转述。")


def slide_software(prs):
    s = new_slide(prs, 18)
    add_header(s, "03 行业深潜 · 软件工程", "软件工程：从 AI 辅助编码到 Agentic SDLC",
               "Agentic SDLC 的核心是 Harness，不是 Agent；瓶颈常在交接处的证据丢失", 18)
    # six elements band
    rect(s, 0.62, 1.74, 1.62, 0.42, fill=NAVY, radius=0.12)
    text(s, 0.62, 1.76, 1.62, 0.38, "Agentic SDLC\n六要素", size=8.2, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.9, tag="swe-band-label")
    elems = ["Spec 合同", "权限与沙箱", "多 Agent 编排", "质量门禁", "观测与评测", "自治等级"]
    for i, el in enumerate(elems):
        x = 2.34 + i * 1.72
        rect(s, x, 1.74, 1.65, 0.42, fill=(LIGHT_BLUE if i % 2 == 0 else LIGHT_GRAY), radius=0.12)
        text(s, x + 0.03, 1.76, 1.59, 0.38, el, size=8.7, color=NAVY, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, tag="swe-elem-%d" % i)
    # left: harness six capabilities
    text(s, 0.62, 2.32, 5.85, 0.3, "Harness 工程：六能力 + 四层", size=10.5, color=NAVY, bold=True,
         tag="swe-left-title")
    caps = [
        ("连接", "工具 / 数据 / 环境接入"),
        ("编排", "多 Agent 分工与交接"),
        ("循环", "反馈与迭代"),
        ("效能", "成本 / 时延 / 吞吐"),
        ("安全", "权限 / 沙箱 / 审计"),
        ("评估优化", "评测集 / 红队 / 持续校准"),
    ]
    for i, (name, desc) in enumerate(caps):
        x = 0.62 + (i % 2) * 2.96
        y = 2.7 + (i // 2) * 0.78
        card(s, x, y, 2.84, 0.7, name, desc, accent=[NAVY, BLUE, TEAL, BLUE, TEAL, GOLD][i],
             title_size=9.6, body_size=7.9, title_h=0.24, body_space_after=0, tag="swe-cap-%d" % i)
    text(s, 0.62, 5.12, 5.85, 0.3, "L1—L5 成熟度：等级越高，门禁与证据要求越强", size=9.6, color=NAVY, bold=True,
         tag="swe-l-title")
    lv = [("L1", "工具接入"), ("L2", "运行底座"), ("L3", "治理闭环"), ("L4", "协同自治"), ("L5", "规模生产")]
    lv_fill = [LIGHT_BLUE, LIGHT_BLUE, BLUE, TEAL, NAVY]
    lv_color = [NAVY, NAVY, WHITE, WHITE, WHITE]
    for i, (code, name) in enumerate(lv):
        x = 0.62 + i * 1.12
        rect(s, x, 5.46, 1.05, 0.74, fill=lv_fill[i], radius=0.12)
        text(s, x + 0.03, 5.51, 0.99, 0.3, code, size=9.5, color=lv_color[i], bold=True, align=PP_ALIGN.CENTER,
             tag="swe-lv-%d" % i)
        text(s, x + 0.03, 5.79, 0.99, 0.36, name, size=7.8, color=lv_color[i], align=PP_ALIGN.CENTER,
             line_spacing=0.9, tag="swe-lv-name-%d" % i)
    text(s, 0.62, 6.28, 5.85, 0.3, "进入 L3 前需完成权限分级与审计事件定义；L1 强调可登记、可调用、可关停与人工确认。",
         size=7.8, color=MID_GRAY, tag="swe-l-note")
    # right: practices table
    text(s, 6.68, 2.32, 6.03, 0.3, "国内外实践：平台、门禁与可验证性", size=10.5, color=NAVY, bold=True,
         tag="swe-right-title")
    rows = [
        ["机构", "做法与关键数据"],
        ["华为", "编码军规 / 缺陷库注入上下文 + Code Check Subagent；长程任务准确率 80%+；瓶颈在需求理解与软件规划"],
        ["腾讯", "50% 新增代码 AI 辅助、评审 AI 参与 94%、28% 缺陷由 AI 发现；Harness P0—P6 + 独立 SubAgent 评分 ≥95"],
        ["字节 / 火山", "TestGPT-Server 自动测试微服务 API；AgentKit 以 Spec 驱动多 Agent，含权限 / 沙箱 / 门禁 / 观测"],
        ["阿里云", "15-Agent：19 题约 10 道追平专家；周期一个月 → 一周；交付必须含测试报告、审查证据与完整 trace"],
        ["蚂蚁", "预发接口自测：2 skill + 三重防线；8 节点链约 4—8 倍压缩；拟引入独立对抗 Agent"],
        ["微众", "Text2SQL / ChatBI 评测：相关性、忠实度、召回、可执行性、性能、稳定性、合规底线"],
    ]
    table(s, 6.68, 2.68, [1.08, 4.95], rows, row_h=0.58, header_h=0.36, body_size=9.0, header_size=9.3,
          tag="swe-practices")
    add_footer(s, "来源：CAICT《驾驭工程》；腾讯 Harness；华为；字节 AgentKit；阿里云 15-Agent；蚂蚁；微众", 18)
    add_notes(s,
              "CAICT《驾驭工程》（2026-09）提出连接、编排、循环、效能、安全、评估优化六能力，基础 / 执行 / 保障 / 进化四层与 L1—L5 成熟度（https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm）。"
              "腾讯 Harness 以 P0—P6 阶段契约、TDD、根因先行、运行证据、独立 SubAgent 评分 ≥95 为门禁；阿里云 15-Agent 要求交付测试报告、审查证据、阻塞信息与完整 trace（https://cloud.tencent.com.cn/developer/article/2781669）。"
              "华为、字节 AgentKit、蚂蚁、微众数据见主报告 §5.3。一个反直觉发现：多 Agent 的瓶颈往往不在代码生成，而在交接处的证据丢失。")


def feature_card(slide, x, y, w, h, title, body, judge, accent, tag=None):
    rect(slide, x, y, w, h, fill=LIGHT_GRAY, radius=0.07)
    rect(slide, x, y, w, 0.06, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    text(slide, x + 0.16, y + 0.1, w - 0.28, 0.28, title, size=10.2, color=NAVY, bold=True, tag=tag)
    text(slide, x + 0.16, y + 0.42, w - 0.28, 0.62, body, size=8.5, color=DARK, line_spacing=0.96,
         tag=(tag + "-body") if tag else None)
    text(slide, x + 0.16, y + 1.1, w - 0.28, 0.48, judge, size=8.1, color=TEAL, bold=True,
         line_spacing=0.96, tag=(tag + "-judge") if tag else None)


def slide_cloud(prs):
    s = new_slide(prs, 19)
    add_header(s, "03 行业深潜 · 云原生", "云原生：可验证的供应链、可执行的策略、可逆的发布",
               "用可执行策略与可验证证据，把供应链、配置、运行时与模型四类不确定性约束在可接受的爆炸半径内", 19)
    cards = [
        ("供应链与工件", "SBOM · SLSA v1.2 · Sigstore / cosign · in-toto · SPIFFE / SPIRE · OMS 模型签名；CRA 报告时限 24h / 72h / 14 天",
         "判断：签名只证明来源与完整性，不证明安全", NAVY),
        ("策略即代码与运行时", "PSA · ValidatingAdmissionPolicy · OPA / Gatekeeper · Kyverno（2026-03 毕业）；Trivy 三层扫描；Falco / Tetragon",
         "判断：只写策略不做策略测试 = 告警疲劳与“人人有例外”", BLUE),
        ("渐进交付与 SLO", "GitOps（Argo CD 近 60% 集群）· Argo Rollouts / Flagger · OpenFeature；SLO / 错误预算自动暂停 / 回滚",
         "判断：Flag 要有 owner 与到期，否则成为配置债务", TEAL),
        ("混沌与 ML 管道", "Chaos Mesh · LitmusChaos · AWS FIS；YD/T 6485-2025 + CEMM 五级；ML Test Score 28 项",
         "判断：ML 故障常不抛错——特征过期、数据漂移、版本错配", NAVY),
        ("可观测与 AIOps", "OTel（2026-05 毕业，semconv 含 GenAI / MCP）· Prometheus / Grafana / eBPF；LLM RCA；KubeCon 2025“AI 成为操作者”",
         "判断：Agent 既是“不可信代码”，又是“特权操作者”", BLUE),
        ("AI 工作负载", "K8s AI Conformance · DRA · Kueue · KServe / vLLM；OTel GenAI；Llama Guard 4 / Prompt Shields / NeMo Guardrails；OWASP LLM01",
         "判断：门禁 = 评测通过 + 护栏命中率 + 推理 SLO + 成本", TEAL),
    ]
    for i, (title, body, judge, accent) in enumerate(cards):
        x = 0.62 + (i % 3) * 4.08
        y = 1.74 + (i // 3) * 1.78
        feature_card(s, x, y, 3.93, 1.66, title, body, judge, accent, tag="cloud-%d" % i)
    # bands
    rect(s, 0.62, 5.32, 12.09, 0.54, fill=LIGHT_BLUE, radius=0.14)
    text(s, 0.85, 5.35, 11.65, 0.48,
         [{"runs": [("三道自动门禁 + 到期例外：", {"color": NAVY, "bold": True, "size": 9.3}),
                    ("构建门（扫描 / 签名 / 证明）→ 准入门（验证 / 策略 / PSA）→ 发布门（SLO / 错误预算 / 渐进分析）", {"color": NAVY, "size": 9.3})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="cloud-gates")
    rect(s, 0.62, 5.98, 12.09, 0.54, fill=LIGHT_GRAY, radius=0.14)
    text(s, 0.85, 6.01, 11.65, 0.48,
         [{"runs": [("CNCF 2025：", {"color": TEAL, "bold": True, "size": 9.1}),
                    ("98% 组织采用云原生；82% 容器用户在 production 运行 K8s；66% 在 K8s 上跑生成式 AI；47% 把文化阻力列为首要障碍", {"color": DARK, "size": 9.1})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="cloud-cncf")
    add_footer(s, "来源：CNCF 2025 调查；SLSA / in-toto / Sigstore；EU CRA；Kyverno；Falco；Argo / Flagger；Chaos Mesh；CEMM；OTel；KubeCon 2025；OWASP", 19)
    add_notes(s,
              "CNCF 2025 调查（628 名受访者）见 https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/；"
              "SLSA v1.2 见 https://slsa.dev/spec/v1.2/；EU CRA 时限见 https://cra.nbu.gov.sk/en/getting-started/dates/；"
              "Kyverno 毕业见 https://www.cncf.io/announcements/2026/03/24/cloud-native-computing-foundation-announces-kyvernos-graduation/；OTel 毕业见 https://opentelemetry.io/blog/2026/otel-graduates/；"
              "MCP 风险见 https://learn.microsoft.com/en-us/security/zero-trust/catalog-ai-attack-techniques/rug-pull-attack；OWASP LLM Top 10 见 https://genai.owasp.org/llm-top-10/。")


def slide_standards(prs):
    s = new_slide(prs, 20)
    add_header(s, "03 行业深潜 · 标准与评测", "标准与评测：LLM / Agent 评测六层",
               "评测正从“榜单”走向“发布门禁 + 持续监测”；不要用单次成功率替代可靠性", 20)
    layers = [
        ("L6 安全对抗\n与运行期", "提示注入 / 越狱 / 数据泄露 / 工具滥用 + 线上采样 / 漂移监控", "攻击成功率、拦截率、人工接管率、漂移告警", NAVY, WHITE),
        ("L5 Agent 工具\n与轨迹", "工具调用正确性、多轮任务、轨迹评审", "任务成功率、pass^k、策略违规率、工具参数正确率", TEAL, WHITE),
        ("L4 RAG\n忠实度", "忠实度、答案相关性、引用覆盖率", "幻觉率、拒答准确率", BLUE, WHITE),
        ("L3 业务\n任务能力", "场景化 golden set + 人工评分", "任务成功率、业务正确率、可执行性", BLUE, WHITE),
        ("L2 模型\n基础能力", "基准评测、任务能力评测", "准确率、鲁棒性、拒答率、延迟", LIGHT_BLUE, NAVY),
        ("L1 语料与\n数据安全", "数据质量、去重、污染检查、合规审查", "覆盖率、污染率、合规通过率", LIGHT_BLUE, NAVY),
    ]
    for i, (tag, method, metric, fill, fg) in enumerate(layers):
        y = 1.74 + i * 0.76
        rect(s, 0.62, y, 1.55, 0.68, fill=fill, radius=0.1)
        text(s, 0.62, y + 0.02, 1.55, 0.64, tag, size=8.3, color=fg, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.9, tag="std-layer-%d" % i)
        rect(s, 2.25, y, 5.46, 0.68, fill=LIGHT_GRAY, radius=0.1)
        text(s, 2.4, y + 0.05, 5.2, 0.58,
             [{"runs": [(method + "　", {"color": DARK, "size": 8.5}),
                        ("｜指标：", {"color": TEAL, "bold": True, "size": 8.5}),
                        (metric, {"color": TEAL, "size": 8.5})]}],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.94, tag="std-row-%d" % i)
    cards = [
        ("golden set｜评测集的“测试用例”", "按风险与任务分层、版本化、人工复核、定期污染检查；业务 / 模型风险 / 合规共同签认", NAVY),
        ("LLM-as-judge｜低成本但非裁决者", "存在位置 / 冗长 / 自我增强偏差；高风险最终放行用“人工复核 + 自动评测”双轨", BLUE),
        ("红队｜覆盖直接与间接注入", "工具描述投毒、跨会话记忆污染、越权调用、数据外泄；自适应攻击可绕过静态防御", TEAL),
        ("Agent 成熟度｜标准仍在形成", "MLCommons Agentic Product Maturity Ladder V0.1（R0—R5，原型提案）；T/SAIAS《智能体评测指标与方法》草案", GOLD),
    ]
    for i, (title, body, accent) in enumerate(cards):
        y = 1.74 + i * 1.12
        card(s, 7.95, y, 4.76, 1.04, title, body, accent=accent, title_size=9.6, body_size=8.4,
             title_h=0.28, body_space_after=1.5, tag="std-card-%d" % i)
    rect(s, 0.62, 6.28, 12.09, 0.42, fill=LIGHT_GRAY, radius=0.12)
    text(s, 0.85, 6.3, 11.65, 0.38,
         "标准底座：ISO/IEC 25010 / 25059 / 29119 / 42001 · NIST AI RMF / AI 600-1 · T/BFIA 056-2025 · TR/CBA 228-2025 · 3+12+X · FLMM · Finova · CEMM · YD/T 6485-2025　｜　ISO/IEC 42001 认证 ≠ 满足 EU AI Act / NFRA 实体义务",
         size=7.8, color=MID_GRAY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="std-base")
    add_footer(s, "来源：ISO/IEC 25010 / 25059 / 29119 / 42001；NIST AI RMF；T/BFIA 056-2025；TR/CBA 228-2025；CAICT；MLCommons；OWASP LLM Top 10", 20)
    add_notes(s,
              "六层评测框架综合 research/04-standards-governance.md 与主报告 §7.3：语料与数据安全、模型基础能力、业务任务能力、RAG 忠实度、Agent 工具调用与轨迹、安全对抗与运行期行为。"
              "MLCommons Agentic Product Maturity Ladder V0.1（2025-12）见 https://mlcommons.org/wp-content/uploads/2025/12/ReleaseVersion.pdf；"
              "T/BFIA 056-2025 见 https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html；OWASP LLM Top 10 2025 见 https://genai.owasp.org/llm-top-10/。"
              "ISO/IEC 42001 认证不等于满足 EU AI Act / NFRA 的实体义务。")


# ================================================================ slides 21-28
def slide_divider_01(prs):
    slide_divider(
        prs, 4, "01", "为什么",
        "AI 采用已过拐点，验证能力没有同步跟上",
        "验证经济学：谁能以更低成本获得更高的验证覆盖、更快的反馈、更可靠的证据，谁就能把 AI 的生产力转化为交付价值。",
        [
            ("90%", "使用 AI（DORA 2025：近 5,000 名从业者）"),
            ("30%", "对 AI 生成代码“信任很少或没有”"),
            ("15%", "把 AI 规模化到质量工程（WQR 2025-26）"),
        ],
        "来源：DORA 2025；WQR 2025-26；METR 2025",
        "第一部分回答“为什么”：AI 采用率已高，但验证与信任没有同步跟上。DORA 2025 的 90% / 30% 与 WQR 的 15% 构成“采用—信任—规模化”三重落差。"
        "METR 随机对照实验显示经验开发者实际慢 19%，说明感知提效不可靠（https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/）。",
    )


def slide_divider_04(prs):
    slide_divider(
        prs, 21, "04", "治理与落地",
        "先有证据与门禁，再有自治；先有验证能力，再扩 AI 生成规模",
        "组织上落三线模型与人在环治理；度量上用“结果 + 护栏”与成对指标；落地上先 90 天试点，再 3—6 月建能力、6—12 月扩规模。",
        [
            ("组织", "三线模型 · 人在环 · 责任到人"),
            ("度量", "结果 + 护栏 + 成对指标"),
            ("路线图", "0—90 天 / 3—6 月 / 6—12 月"),
        ],
        "来源：主报告 §8—§12；DORA；CAICT《驾驭工程》；CEMM",
        "第四部分回答“组织怎么保、路线怎么走”。核心原则：先有证据与门禁，再有自治；先有验证能力，再扩 AI 生成规模。"
        "所有路线图建议均属作者判断，组织应按自身风险、监管与成熟度裁剪。",
    )


def slide_org_metrics(prs):
    s = new_slide(prs, 22)
    add_header(s, "04 治理与落地 · 组织与度量", "组织与度量：谁来看护，看什么数",
               "三线协同 + 人在环 + 责任到人；度量从“活动量”转向“结果 + 护栏”", 22)
    # left: three lines
    text(s, 0.62, 1.72, 5.75, 0.3, "三线模型：风险拥有、能力挑战、独立确认", size=10.5, color=NAVY, bold=True,
         tag="org-title")
    boxes = [
        ("董事会 / 高管层 + AI 治理委员会", "风险偏好 · 高风险审批 · 升级与熔断权", NAVY, WHITE, LIGHT_BLUE, 2.08, 0.62),
        ("第一线｜业务 / 产品 / 研发团队", "风险 owner · 门禁 owner · AI champion", BLUE, WHITE, LIGHT_BLUE, 2.78, 0.62),
        ("第二线｜QE 平台 · SRE · 平台工程 · 安全 · MRM · 合规", "能力与挑战：质量数据底座、SLO、评测与护栏、独立验证", TEAL, WHITE, LIGHT_BLUE, 3.48, 0.62),
        ("第三线｜内部审计", "独立确认与咨询", LIGHT_BLUE, NAVY, MID_GRAY, 4.18, 0.56),
        ("AI 质量 CoE（跨职能虚拟组织）", "标准 · 评测集 · 红队 · 工具 · 培训 · 度量", LIGHT_GRAY, NAVY, MID_GRAY, 4.82, 0.56),
    ]
    for i, (title, sub, fill, tc, sc, y, h) in enumerate(boxes):
        rect(s, 0.62, y, 5.75, h, fill=fill, radius=0.1)
        text(s, 0.8, y + 0.05, 5.42, h - 0.1,
             [{"runs": [(title, {"color": tc, "bold": True, "size": 9.5})], "space_after": 1.5},
              {"runs": [(sub, {"color": sc, "size": 7.9})]}],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.95, tag="org-box-%d" % i)
    card(s, 0.62, 5.48, 5.75, 1.12, "角色在变",
         "测试 → 评测 / 质量工程师；评审者认知负荷上升；SRE → Agent 运维护栏；MRM → 独立验证 + 持续监控 + 年度复评；AI champion 嵌入业务团队。",
         accent=GOLD, title_size=9.6, body_size=8.5, title_h=0.26, body_space_after=2, tag="org-roles")
    # right: metrics
    text(s, 6.62, 1.72, 6.09, 0.3, "度量：结果 + 护栏 + 指标对", size=10.5, color=NAVY, bold=True,
         tag="metric-title")
    metric_rows = [
        ("结果", "DORA 五项 · 缺陷逃逸率 · SLO / 错误预算 · MTTD / MTTR · 事故复发率 · 质量成本", NAVY),
        ("护栏", "回滚率 · 生产事故率 · flaky 率 · 变异得分 · 人工复核率 · 拦截率 · 模型漂移", BLUE),
        ("领先", "评审时延 · 验证时间 · AI 代码占比 · 评测集通过率 · 红队通过率", TEAL),
    ]
    for i, (label, body, color) in enumerate(metric_rows):
        y = 2.08 + i * 0.78
        rect(s, 6.62, y, 0.95, 0.7, fill=color, radius=0.1)
        text(s, 6.62, y + 0.02, 0.95, 0.66, label, size=8.8, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, tag="metric-label-%d" % i)
        rect(s, 7.64, y, 5.07, 0.7, fill=LIGHT_GRAY, radius=0.1)
        text(s, 7.78, y + 0.04, 4.82, 0.62, body, size=8.7, color=DARK, anchor=MSO_ANCHOR.MIDDLE,
             line_spacing=0.96, tag="metric-body-%d" % i)
    text(s, 6.62, 4.46, 6.09, 0.28, "必须成对观察的指标", size=9.6, color=NAVY, bold=True, tag="pairs-title")
    pairs = [
        ("AI 代码占比 × 返工率 / 生产事故率", "防止“多产代码”被奖励"),
        ("自动化覆盖率 × 变异得分 / 稳定性", "防止空断言 / 假通过"),
        ("评审速度 × 缺陷逃逸率", "防止“为了快而放水”"),
        ("AI 采用率 × 验证时间 / 评审等待", "防止“个体提效、组织变慢”"),
        ("发布频率 × 变更失败率 / 恢复时间", "防止“快而不稳”"),
    ]
    for i, (pair, why) in enumerate(pairs):
        y = 4.78 + i * 0.38
        rect(s, 6.62, y, 6.09, 0.34, fill=(LIGHT_BLUE if i % 2 == 0 else LIGHT_GRAY), radius=0.12)
        text(s, 6.74, y + 0.01, 5.85, 0.32,
             [{"runs": [(pair, {"color": NAVY, "bold": True, "size": 8.7}),
                        ("　" + why, {"color": MID_GRAY, "size": 8.2})]}],
             anchor=MSO_ANCHOR.MIDDLE, tag="pair-%d" % i)
    add_footer(s, "来源：主报告 §8.1—8.2；DORA；CAICT《驾驭工程》；Citi 招聘；CEMM", 22)
    add_notes(s,
              "三线模型与角色变化见主报告 §8.1；度量原则与指标对见 §8.2。"
              "Citi 招聘 Generative AI Quality Engineer，职责含 Agentic AI 流程测试、RAG 校验、AI 安全与性能可靠性（https://jobs.citi.com/job/pune/generative-ai-quality-engineer-assistant-vice-president/287/102161051536）。"
              "CAICT《驾驭工程》L1—L5 与 CEMM 五级为成熟度标尺；度量应成对观察、纵向基线，防止 Goodhart 效应。")


def slide_matrix(prs):
    s = new_slide(prs, 23)
    add_header(s, "04 治理与落地 · 对比矩阵", "国内外大厂对比矩阵：五个共同点，一条收敛路径",
               "美国偏“研究 + 产品化 + 风险校准”，中国偏“平台 + 规模 + 标准评估”；共同收敛到 Spec + 门禁 + 独立验证 + 证据", 23)
    rows = [
        ["机构", "最强环节", "代表机制", "关键数据 / 可借鉴"],
        ["Meta", "代码评审 / 风险分层", "RADAR：来源分类 → DRS → LLM 评审 → 确定性验证；可暂停、阈值可配", "53.5 万+ diff、33.1 万+ 自动落地；回滚率 1/3、事故率 1/50；中位关闭快 4.3 倍"],
        ["Google", "评审 / 测试 / 安全", "AutoCommenter、Jules critic、TAP 推测性测试、CodeMender", "有用率目标 80%，但 A/B 评审总时长无显著变化；CodeMender 72 个上游修复"],
        ["Microsoft / GitHub", "PR 评审规模化", "内部 AI review + Copilot code review；以“可操作反馈 / 沉默”为信号", "90%+ PR、每月 60 万+ PR；6,000 万次评审、71% 可操作、29% 沉默"],
        ["Anthropic", "Agentic 评审", "六层检查 + 0/1/2 人审批；agent 不算人；批准绑定 commit；事故转每日 eval", "约 90% 代码由 Claude 编写；合并 PR 翻倍、回退占比 -40%+（自报）"],
        ["JPMorgan", "需求左移", "ARC-V 多智能体需求 / 代码验证；LLM Suite", "价值陈述 +8.5、验收标准 +4；79% 逃逸缺陷提前发现；84 张工单 / 13 团队"],
        ["华为", "可信软件工程", "军规 / 缺陷库注入上下文、Code Check Subagent、精准测试、灰度", "长程任务准确率 80%+；“创造性中的确定性 + 过程中的可验证性”"],
        ["腾讯", "平台 + 门禁 + Harness", "CodeBuddy / WeTest；P0—P6 阶段契约、TDD、独立 SubAgent 评分 ≥95", "50% 新增代码 AI 辅助、评审 AI 94%、28% 缺陷由 AI 发现、有效检出 +44%"],
        ["阿里云 / 蚂蚁", "多 Agent + 证据链", "15-Agent、ATS、HOP、Finova；实现与验证分离；交付完整 trace", "19 题约 10 道追平专家；周期一个月 → 一周；幂等 / 一致性外部核验"],
    ]
    table(s, 0.62, 1.74, [1.25, 1.35, 4.6, 4.89], rows, row_h=0.5, header_h=0.4, body_size=9.0,
          header_size=9.5, tag="matrix")
    rect(s, 0.62, 6.24, 12.09, 0.42, fill=LIGHT_BLUE, radius=0.14)
    text(s, 0.85, 6.26, 11.65, 0.38,
         "五个共同点：① 风险分层自动化　② 确定性 / 独立验证　③ 证据链　④ 评测从榜单到门禁　⑤ 平台化默认路径",
         size=9.2, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="matrix-bottom")
    add_footer(s, "来源：主报告 §9；Meta RADAR；Google AutoCommenter；Microsoft / GitHub；Anthropic；JPM ARC-V；华为；腾讯；阿里云", 23)
    add_notes(s,
              "对比矩阵来自主报告 §9，“最强环节”仅就公开证据而言；关键数据多为企业自报或会议披露，口径不可直接横比。"
              "五个共同点：风险分层自动化、确定性 / 独立验证、证据链、评测从榜单到门禁、平台化默认路径。"
              "Meta RADAR、Google AutoCommenter、Microsoft / GitHub、Anthropic、JPM ARC-V、华为、腾讯、阿里云等来源见前文备注。")


def slide_roadmap(prs):
    s = new_slide(prs, 24)
    add_header(s, "04 治理与落地 · 路线图", "分行业落地路线图：先建基线，再建门禁，再扩规模",
               "先有证据与门禁，再有自治；先有验证能力，再扩 AI 生成规模", 24)
    text(s, 0.62, 1.78, 0.95, 0.36, "行业 /\n阶段", size=8.3, color=MID_GRAY, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.9, tag="road-corner")
    phases = [("0—90 天｜建基线与试点", NAVY), ("3—6 月｜建门禁与验证能力", BLUE), ("6—12 月｜扩规模与受控自治", TEAL)]
    for i, (label, color) in enumerate(phases):
        x = 1.65 + i * 3.7
        rect(s, x, 1.74, 3.6, 0.44, fill=color, radius=0.12)
        text(s, x + 0.05, 1.76, 3.5, 0.4, label, size=9.6, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, tag="road-phase-%d" % i)
    rows = [
        ("金融", "合规优先", NAVY, [
            "监管映射与场景盘点；对照 NFRA 8 号、T/BFIA、FLMM、3+12+X、SR 26-2、EU AI Act；五维分级；明确 MRM 范围（模型 + 提示 + 工具 + 知识库 + 编排）",
            "高风险风委会审批、人工监督、紧急停用 / 退出；场景化 golden set + 红队；核心链路双跑 / 逐笔对账、幂等 / 一致性、限额 / 熔断 / 回滚演练；日志 ≥ 业务存续期",
            "漂移 / 幻觉 / 拦截率与人工复核率监控；年度评估、算法审计、模型退出演练；纳入全面风险管理与内审",
        ]),
        ("软件工程", "效率优先", BLUE, [
            "DORA 五项 + 返工率 + 缺陷逃逸率 + flaky + 评审时延基线；变更风险分级与门禁 owner；1—2 个低风险团队试点 AI review；建证据账本；近 12 个月事故转 eval",
            "TIA / 精准测试；AI 测试生成过滤器（可构建 / 稳定通过 / 提升覆盖或变异）；flaky 治理；SAST/SCA/SBOM；AI 代码来源标注；评审噪声 / 沉默率 / 采纳率",
            "Agentic SDLC 试点：Spec 合同、权限 / 沙箱、独立验证 Agent、Human Gate、完整 trace；按 CAICT L1—L5 目标进入 L3，谨慎评估 L4",
        ]),
        ("云原生", "韧性优先", TEAL, [
            "SBOM / 签名 / provenance；PSA + OPA/Kyverno 基线策略；镜像扫描、最小 RBAC、NetworkPolicy；GitOps 与 SLO 基线；CRA 时限纳入发布日历",
            "金丝雀 / 蓝绿 + SLO / 错误预算 + 自动暂停 / 回滚；Chaos Mesh / Litmus / AWS FIS 常态化；Falco / Tetragon + SIEM；多集群 / 灾备实测 RTO/RPO；例外到期",
            "AIOps RCA + 受控自愈（默认只读、写审批、dry-run、爆炸半径、停止条件、全量审计）；MCP 工具签名与变更监控；AI 负载评测 / 护栏 / 推理 SLO / 成本；模型签名与 AI BOM",
        ]),
    ]
    for r, (name, sub, color, cells) in enumerate(rows):
        y = 2.28 + r * 1.32
        rect(s, 0.62, y, 0.95, 1.24, fill=color, radius=0.1)
        text(s, 0.62, y + 0.08, 0.95, 1.08,
             [{"runs": [(name, {"color": WHITE, "bold": True, "size": 9.8})], "align": PP_ALIGN.CENTER, "space_after": 3},
              {"runs": [(sub, {"color": LIGHT_BLUE, "size": 7.8})], "align": PP_ALIGN.CENTER}],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.95, tag="road-label-%d" % r)
        for c, txt in enumerate(cells):
            x = 1.65 + c * 3.7
            rect(s, x, y, 3.6, 1.24, fill=LIGHT_GRAY, radius=0.1)
            text(s, x + 0.14, y + 0.08, 3.34, 1.08, txt, size=8.7, color=DARK, line_spacing=0.96,
                 tag="road-cell-%d-%d" % (r, c))
    rect(s, 0.62, 6.24, 12.09, 0.42, fill=LIGHT_BLUE, radius=0.14)
    text(s, 0.85, 6.26, 11.65, 0.38,
         "90 天八件事：基线报告 · AI 用例与风险台账 · 门禁 owner 名单 · AI 使用政策 v1 · 试点章程 · 评测集 v1 · 指标字典 · 反证测试报告",
         size=8.8, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="road-bottom")
    add_footer(s, "来源：主报告 §10；NFRA 金发〔2026〕8 号；CAICT《驾驭工程》；DORA；CEMM；EU CRA", 24)
    add_notes(s,
              "路线图来自主报告 §10，分行业给出 0—90 天、3—6 月、6—12 月重点；均属作者建议。"
              "90 天八件事见 §10.5：基线报告、AI 用例与风险台账、门禁 owner 名单、AI 使用政策 v1、试点章程、评测集 v1、指标字典、反证测试报告。"
              "组织应按自身风险、监管与成熟度裁剪，不追求“一次性大爆炸”。")


def slide_risks(prs):
    s = new_slide(prs, 25)
    add_header(s, "04 治理与落地 · 风险与趋势", "风险、误区与趋势：别让“提效”变成“质量债务”",
               "验证税、自动化偏差与 Agent 越权是三大新风险；2026—2028 的关键词是“证据 + 护栏 + 受控自治”", 25)
    cols = [
        ("七类风险：验证税与自动化偏差", NAVY, [
            "验证税与评审瓶颈：AI 生成越多，验证负担越重",
            "AI 代码质量与安全：Veracode 称 45% 样本含安全缺陷；GitClear 提示克隆 / 重复上升",
            "评审疲劳与自动化偏差：“AI 已看过”让人放松警惕；29% 评审沉默是设计",
            "Agent 越权与提示注入：CVE-2025-66404；MCP “rug-pull”",
            "供应链与模型来源：镜像 / 依赖 / 模型 / 提示都可能被投毒；签名 ≠ 安全",
            "模型漂移与第三方集中度：数据、检索库、模型版本、工具 API 都会漂移",
            "监管碎片化与技能退化：中 / 美 / 欧叠加合规；METR 19% 提示感知与实测背离",
        ]),
        ("六个误区：把活动量当质量", BLUE, [
            "只买工具，不改流程",
            "以覆盖率 / 用例数 / 自动化率为目标",
            "把 AI 代码占比、建议采纳率当生产力",
            "门禁只“审查”不可执行：无 owner、无例外到期",
            "评测集由供应商提供且从不更新",
            "不做基线就宣称提效；把 J 曲线误判为失败；用 AI 采用率做考核",
        ]),
        ("七个趋势（2026—2028）", TEAL, [
            "Agentic SDLC 从试点走向平台化",
            "Harness Engineering 成为质量看护新范式",
            "证据账本与“软件工程工厂”",
            "AI 从“助手”变成“操作者”",
            "评测工程化与 AI BOM",
            "监管从“原则”走向“证据”",
            "“Quality of AI”成为董事会话题",
        ]),
    ]
    for i, (title, color, items) in enumerate(cols):
        x = 0.62 + i * 4.08
        rect(s, x, 1.74, 3.93, 4.5, fill=LIGHT_GRAY, radius=0.07)
        rect(s, x, 1.74, 3.93, 0.52, fill=color, radius=0.07)
        text(s, x + 0.14, 1.78, 3.65, 0.44, title, size=10, color=WHITE, bold=True,
             anchor=MSO_ANCHOR.MIDDLE, tag="risk-col-%d" % i)
        paras = []
        for j, item in enumerate(items):
            paras.append({"runs": [("%02d  " % (j + 1), {"color": color, "bold": True, "size": 8.6}),
                                   (item, {"color": DARK, "size": 8.6})],
                          "space_after": 4.5, "line_spacing": 0.96})
        text(s, x + 0.15, 2.38, 3.64, 3.78, paras, tag="risk-body-%d" % i)
    rect(s, 0.62, 6.36, 12.09, 0.38, fill=LIGHT_BLUE, radius=0.14)
    text(s, 0.85, 6.38, 11.65, 0.34,
         "一句话：AI 让“生成”变便宜，但“信任”仍然昂贵——验证能力投资必须与 AI 采用同步上升。",
         size=9.4, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="risk-bottom")
    add_footer(s, "来源：DORA ROI 2026；GitClear；Veracode；METR；CVE-2025-66404；Microsoft ZT；CAICT；主报告 §11", 25)
    add_notes(s,
              "风险、误区与趋势来自主报告 §11。Veracode 2025 报告称 45% 的 AI 生成代码样本含安全缺陷（厂商研究，样本与方法需审视，https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals）；"
              "GitClear 分析 2.11 亿行代码提示重复上升（https://www.gitclear.com/ai_assistant_code_quality_2025_research）；"
              "CVE-2025-66404 与 MCP rug-pull 见云原生部分备注；METR 19% 见 https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/。")


def slide_conclusion(prs):
    s = new_slide(prs, 26)
    add_header(s, "04 治理与落地 · 结论", "结论：终点不是“无人”，而是“可控自治”",
               "AI 可以生成，但不能自证；AI 不能替代“承担责任的人”", 26)
    rect(s, 0.62, 1.74, 12.09, 0.78, fill=NAVY, radius=0.1)
    rect(s, 0.62, 1.86, 0.07, 0.54, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.9, 1.8, 11.6, 0.66,
         [{"runs": [("质量看护 = ", {"color": LIGHT_BLUE, "size": 14}),
                    ("确定性门禁", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("独立验证", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("证据链", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("人在环治理", {"color": WHITE, "size": 15, "bold": True}), ("  ×  ", {"color": GOLD, "size": 15, "bold": True}),
                    ("反馈飞轮", {"color": WHITE, "size": 15, "bold": True})]}],
         anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, tag="concl-formula")
    elements = [
        ("确定性门禁", "审批可被说服，门禁不可绕过", NAVY),
        ("独立验证", "AI 可以生成，但不能自证", BLUE),
        ("证据链", "从需求 ID 到事故复盘", TEAL),
        ("人在环治理", "AI 不能替代承担责任的人", BLUE),
        ("反馈飞轮", "每次事故都变成体系资产", GOLD),
    ]
    for i, (head, sub, accent) in enumerate(elements):
        x = 0.62 + i * 2.445
        rect(s, x, 2.68, 2.31, 1.0, fill=LIGHT_GRAY, radius=0.08)
        rect(s, x, 2.68, 2.31, 0.06, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.13, 2.8, 2.05, 0.28, head, size=10, color=NAVY, bold=True, tag="elem-%d" % i)
        text(s, x + 0.13, 3.1, 2.05, 0.52, sub, size=8.3, color=MID_GRAY, line_spacing=0.95, tag="elem-sub-%d" % i)
    actions = [
        ("01  建基线、分风险、定 owner",
         "DORA 五项、缺陷逃逸、flaky、评审时延；AI 用例风险台账；每个门禁与评测集都有具名 owner。", NAVY),
        ("02  建证据链、做独立验证、跑通一个闭环",
         "选一个高价值场景，跑通“需求 ID → Spec → 代码 → 测试/eval → 发布 → 运行 → 复盘 → 规则更新”。", BLUE),
        ("03  把验证能力与 AI 采用同步投资",
         "评审、测试自动化、评测、红队、MRM、审计的预算与人力，必须随 AI 采用率同步上升。", TEAL),
    ]
    for i, (title, body, accent) in enumerate(actions):
        x = 0.62 + i * 4.09
        card(s, x, 3.86, 3.93, 1.72, title, body, accent=accent, title_size=10.6, body_size=9.2,
             title_h=0.34, body_space_after=3, tag="action-%d" % i)
    text(s, 0.62, 5.78, 12.09, 0.6,
         "AI 时代的质量看护，不是“用 AI 替代测试”，而是“用工程化的确定性，包裹概率性的智能”。",
         size=13, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="concl-quote")
    text(s, 0.62, 6.42, 12.09, 0.3,
         "从 L1 到 L5：每提高一级自治，门禁、证据与审计的要求不是降低，而是提高。",
         size=9.5, color=TEAL, bold=True, align=PP_ALIGN.CENTER, tag="concl-note")
    add_footer(s, "来源：主报告 §12；DORA 2026 ROI；CAICT《驾驭工程》L1—L5", 26)
    add_notes(s,
              "结论与 3 个 90 天行动来自主报告 §12。质量看护公式：确定性门禁 × 独立验证 × 证据链 × 人在环治理 × 反馈飞轮。"
              "DORA 2026 ROI 报告把早期下滑称为“转型学费”，ROI 采用（价值 − 投资）/ 投资（https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf）。"
              "从 L1 到 L5，每提高一级自治，门禁、证据与审计的要求不是降低，而是提高。")


def slide_sources(prs):
    s = new_slide(prs, 27)
    add_header(s, "附录 · 主要来源", "主要来源：190+ 公开来源，证据分级 A/B/C/D",
               "证据优先级：监管 / 标准原文 > 同行评审论文 > 公司官方博客 / 年报 > 权威媒体 > 二手转述", 27)
    groups = [
        ("标准与监管", [
            "NFRA 金发〔2026〕8 号；Fed SR 26-2；EU AI Act；EU DORA；T/BFIA 056-2025；YD/T 6485-2025",
            "ISO/IEC 25010 / 25059 / 29119 / 42001；NIST AI RMF；CAICT《驾驭工程》；OWASP LLM Top 10 2025",
        ], NAVY),
        ("行业报告与调查", [
            "DORA 2024 / 2025 / ROI 2026；WQR 2025-26；CNCF 2025 年度调查；METR 2025",
            "GitClear 2025；Veracode 2025；MLCommons Agentic Product Maturity Ladder V0.1",
        ], BLUE),
        ("论文与工程实践", [
            "Meta RADAR；Meta TestGen-LLM；Google AutoCommenter；JPM ARC-V；ByteDance TestGPT-Server",
            "Microsoft AI review；GitHub Copilot code review；Anthropic code review；Amazon ARG；The Software Engineering Factory",
        ], TEAL),
        ("公司 / 机构案例", [
            "工商银行；建设银行 / 建信金科；招商银行；四川银行；蚂蚁 HOP；微众银行；DBS；HSBC；Citi",
            "华为；腾讯；字节 AgentKit；阿里云 15-Agent；中国信通院",
        ], GOLD),
    ]
    for i, (title, lines, accent) in enumerate(groups):
        x = 0.62 + (i % 2) * 6.14
        y = 1.74 + (i // 2) * 1.88
        rect(s, x, y, 5.95, 1.76, fill=LIGHT_GRAY, radius=0.07)
        rect(s, x, y, 0.07, 1.76, fill=accent, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.22, y + 0.1, 5.5, 0.3, title, size=10.5, color=NAVY, bold=True, tag="src-title-%d" % i)
        text(s, x + 0.22, y + 0.46, 5.5, 1.2, ["· " + ln for ln in lines], size=8.8, color=DARK,
             line_spacing=1.0, space_after=5, tag="src-body-%d" % i)
    rect(s, 0.62, 5.52, 12.09, 0.56, fill=LIGHT_BLUE, radius=0.14)
    text(s, 0.85, 5.55, 11.65, 0.5,
         "完整链接与逐条出处见主报告附录 D 与 research/01—06 六份简报；证据截止 2026-12-25。厂商自报数据未经独立审计，不可直接横比。",
         size=9.2, color=NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, tag="src-note")
    levels = [
        ("A 级", "监管 / 标准原文、同行评审论文", NAVY),
        ("B 级", "公司官方博客、年报、技术报告、开源文档", BLUE),
        ("C 级", "权威媒体、会议演讲、招聘信息", TEAL),
        ("D 级", "搜索摘要、社区整理（仅作线索）", GOLD),
    ]
    for i, (tag, desc, color) in enumerate(levels):
        x = 0.62 + i * 3.05
        rect(s, x, 6.2, 2.92, 0.44, fill=LIGHT_GRAY, radius=0.12)
        rect(s, x, 6.28, 0.06, 0.28, fill=color, shape=MSO_SHAPE.RECTANGLE)
        text(s, x + 0.16, 6.22, 2.68, 0.4,
             [{"runs": [(tag + "｜", {"color": color, "bold": True, "size": 8.4}),
                        (desc, {"color": DARK, "size": 8.0})]}],
             anchor=MSO_ANCHOR.MIDDLE, tag="src-level-%d" % i)
    add_footer(s, "来源：主报告附录 D、附录 E；research/README.md", 27)
    add_notes(s,
              "完整参考文献见主报告附录 D 与 research/01—06 六份简报。证据分级：A 级为监管 / 标准原文与同行评审论文；B 级为公司官方博客 / 年报 / 技术报告；"
              "C 级为权威媒体、会议演讲、招聘信息；D 级为搜索摘要 / 社区整理，仅作线索。厂商自报数据未经独立审计，不可直接横比。")


def slide_thanks(prs):
    s = new_slide(prs, 28, NAVY)
    rect(s, 9.4, -1.8, 6.0, 6.0, fill=None, line=BLUE, line_w=1.0, shape=MSO_SHAPE.OVAL)
    rect(s, 10.85, 4.55, 2.2, 2.2, fill=TEAL, alpha=24, shape=MSO_SHAPE.OVAL)
    rect(s, 9.7, 5.1, 0.46, 0.46, fill=GOLD, shape=MSO_SHAPE.OVAL)
    text(s, 0.85, 1.85, 5.0, 1.0, "谢谢", size=54, color=WHITE, bold=True, tag="thanks-1")
    text(s, 0.85, 2.92, 5.0, 0.8, "Q&A", size=40, color=GOLD, bold=True, tag="thanks-2")
    text(s, 0.88, 3.9, 5.0, 0.42, "欢迎交流与指正", size=17, color=LIGHT_BLUE, tag="thanks-sub")
    rect(s, 0.88, 4.55, 1.4, 0.045, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    for i, label in enumerate(["可控自治", "证据说话", "责任落地"]):
        x = 0.88 + i * 1.72
        pill(s, x, 4.86, 1.56, 0.44, label, fill=WHITE, color=NAVY, size=10)
    # right quote
    rect(s, 7.35, 2.3, 0.06, 1.5, fill=GOLD, shape=MSO_SHAPE.RECTANGLE)
    text(s, 7.65, 2.28, 4.95, 0.8, "AI 可以生成，\n但不能自证。", size=24, color=WHITE, bold=True,
         line_spacing=1.05, tag="thanks-quote")
    text(s, 7.68, 3.4, 4.9, 0.6, "AI 不能替代“承担责任的人”。", size=14, color=LIGHT_BLUE, tag="thanks-quote2")
    text(s, 7.68, 4.18, 4.9, 0.5, "把昂贵的信任，变成可复用的工程能力。", size=10.5, color=MUTED, tag="thanks-quote3")
    hline(s, 0.85, 6.86, 11.63, DARK_LINE, 0.01)
    text(s, 0.85, 6.94, 9.8, 0.34,
         "来源：AI 时代端到端质量看护体系深度调研报告（v1.0）；公开资料，证据截止 2026-12-25", size=8,
         color=FOOT_DARK, tag="source")
    text(s, 11.1, 6.94, 1.38, 0.3, "28 / 28", size=8.5, color=LIGHT_BLUE, bold=True,
         align=PP_ALIGN.RIGHT, tag="page")
    add_notes(s,
              "本报告基于公开资料，不构成合规、投资或采购建议；具体实施请结合机构实际、最新监管要求与专业意见。"
              "欢迎围绕三线模型、门禁设计、评测集建设与 90 天试点交流。完整报告与六份简报位于工作区根目录与 research/ 目录。")


# ================================================================ validation
def _char_em(ch):
    if ch == "\t":
        return 2.0
    o = ord(ch)
    if o < 128:
        if ch == " ":
            return 0.34
        if ch in "ilI.,:;|!'`":
            return 0.34
        if ch in "mwMW@%":
            return 0.9
        if ch.isupper():
            return 0.72
        return 0.58
    return 1.0


def _line_count(txt, width_in, size_pt):
    if not txt:
        return 1
    usable = max((width_in * 72.0) / max(size_pt, 1), 1.0) * 0.98
    lines = 0
    for seg in str(txt).split("\n"):
        em = sum(_char_em(c) for c in seg)
        lines += max(1, math.ceil(em / usable))
    return max(lines, 1)


def audit_fit():
    for page, tag, x, y, w, h, paras in TEXT_LOG:
        need = 0.0
        for (ptxt, psize, ls, sb, sa) in paras:
            lines = _line_count(ptxt, w - 0.04, psize)
            mult = ls if (isinstance(ls, (int, float)) and ls > 0) else 1.0
            need += lines * psize * 1.34 * mult / 72.0 + (sb + sa) / 72.0
        if need > h + 0.08:
            FIT_ISSUES.append("TEXT p%02d %-22r need %.2f in > box %.2f in (w=%.2f, %d para)" % (page, tag[:22], need, h, w, len(paras)))
    for t in TABLE_LOG:
        ncols = len(t["col_widths"])
        for r, row in enumerate(t["rows"]):
            is_head = t["header"] and r == 0
            avail = t["header_h"] if is_head else t["row_h"]
            size = t["header_size"] if is_head else t["body_size"]
            need = 0.0
            for c, val in enumerate(row):
                usable = t["col_widths"][c] - 0.16
                lines = 0
                for seg in str(val).split("\n"):
                    lines += _line_count(seg, usable, size)
                need = max(need, lines * size * 1.34 / 72.0 + 0.08)
            if need > avail + 0.03:
                FIT_ISSUES.append("TABLE p%02d %r row%d need %.2f in > row %.2f in | %s" % (t["page"], t["tag"], r, need, avail, str(row[0])[:16]))
        total_h = (t["header_h"] if t["header"] else 0) + t["row_h"] * (len(t["rows"]) - (1 if t["header"] else 0))
        if t["y"] + total_h > 6.82:
            FIT_ISSUES.append("TABLE p%02d %r bottom %.2f > 6.82" % (t["page"], t["tag"], t["y"] + total_h))


EXPECTED_TITLES = {
    1: "AI 时代的端到端质量看护体系",
    2: "执行摘要：生成变便宜，信任仍昂贵",
    3: "报告地图：四个部分，一条主线",
    4: "为什么",
    5: "AI 采用与信任的剪刀差：90% 在用，30% 不信",
    6: "从测试体系到质量看护体系：六个维度的范式迁移",
    7: "怎么做",
    8: "总体框架：七阶段控制回路 + 三条贯穿线",
    9: "七阶段门禁：每个状态转换都要“过门有据”",
    10: "需求与设计：把“可验证”写进入口",
    11: "开发：风险分层评审，接住 AI 的产量",
    12: "测试：先证明，再放行",
    13: "发布与运行：可逆交付，AI 运维要设护栏",
    14: "复盘：让每一次事故都变成体系资产",
    15: "行业深潜",
    16: "金融：监管从“原则”走向“全生命周期 + 证据”",
    17: "金融案例矩阵：规模、安全与工程化并行",
    18: "软件工程：从 AI 辅助编码到 Agentic SDLC",
    19: "云原生：可验证的供应链、可执行的策略、可逆的发布",
    20: "标准与评测：LLM / Agent 评测六层",
    21: "治理与落地",
    22: "组织与度量：谁来看护，看什么数",
    23: "国内外大厂对比矩阵：五个共同点，一条收敛路径",
    24: "分行业落地路线图：先建基线，再建门禁，再扩规模",
    25: "风险、误区与趋势：别让“提效”变成“质量债务”",
    26: "结论：终点不是“无人”，而是“可控自治”",
    27: "主要来源：190+ 公开来源，证据分级 A/B/C/D",
    28: "谢谢",
}


def validate_pptx(prs, path):
    """基于内存中的演示文稿做结构校验，避免重复打开大文件（本机打开一次约需 1—2 分钟）。"""
    problems = []
    slide_texts = []
    notes_lens = []
    total_tables = 0
    total_charts = 0
    chart_data = []
    for idx, slide in enumerate(prs.slides, start=1):
        texts = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                texts.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                total_tables += 1
                for row in sh.table.rows:
                    for cell in row.cells:
                        texts.append(cell.text)
            if getattr(sh, "has_chart", False) and sh.has_chart:
                total_charts += 1
                try:
                    ch = sh.chart
                    cats = list(ch.plots[0].categories)
                    vals = list(ch.plots[0].series[0].values)
                    chart_data.append((idx, cats, vals))
                except Exception as exc:
                    problems.append("chart read failed on slide %d: %r" % (idx, exc))
        alltext = "\n".join(texts)
        slide_texts.append(alltext)
        # title / footer / page / source
        if not alltext.strip():
            problems.append("slide %d is empty" % idx)
        if EXPECTED_TITLES[idx] not in alltext:
            problems.append("slide %d missing expected title: %s" % (idx, EXPECTED_TITLES[idx]))
        if ("%02d / %d" % (idx, TOTAL)) not in alltext:
            problems.append("slide %d missing page number" % idx)
        if "来源：" not in alltext:
            problems.append("slide %d missing source footnote" % idx)
        for bad in ("**", "##", "|---", "```", "&nbsp;"):
            if bad in alltext:
                problems.append("slide %d has markdown residue %r" % (idx, bad))
        if "|" in alltext:
            problems.append("slide %d has ASCII pipe (table/column residue)" % idx)
        # notes
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        notes_lens.append(len(notes))
        if not notes.strip():
            problems.append("slide %d missing speaker notes" % idx)
        # title font size check
        has_big = False
        for sh in slide.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.size is not None and r.font.size.pt >= 26:
                            has_big = True
        if not has_big:
            problems.append("slide %d has no title-size run (>=26pt)" % idx)
        # text shapes outside slide bounds
        for sh in slide.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip():
                try:
                    l, t, w, h = sh.left / 914400.0, sh.top / 914400.0, sh.width / 914400.0, sh.height / 914400.0
                except Exception:
                    continue
                if l < -0.02 or t < -0.02 or l + w > 13.36 or t + h > 7.52:
                    problems.append("slide %d text shape out of bounds: %s (%.2f,%.2f,%.2f,%.2f)" % (idx, sh.text_frame.text[:16], l, t, w, h))
    if len(prs.slides) != TOTAL:
        problems.append("slide count %d != %d" % (len(prs.slides), TOTAL))
    if total_charts < 1:
        problems.append("no chart found")
    if total_tables < 3:
        problems.append("too few tables: %d" % total_tables)
    # page setup
    if abs(prs.slide_width / 914400.0 - 13.333) > 0.01 or abs(prs.slide_height / 914400.0 - 7.5) > 0.01:
        problems.append("slide size is not 13.333 x 7.5 in")
    print("\n=== PPTX 结构校验 ===")
    print("文件：%s" % path)
    print("页数：%d（目标 %d）；尺寸：%.3f x %.3f in" % (len(prs.slides), TOTAL, prs.slide_width / 914400.0, prs.slide_height / 914400.0))
    print("表格数：%d；图表数：%d；演讲者备注：%d/%d 页有备注，最短 %d 字，最长 %d 字" % (
        total_tables, total_charts, sum(1 for n in notes_lens if n > 0), TOTAL, min(notes_lens or [0]), max(notes_lens or [0])))
    for item in chart_data:
        print("图表数据：slide %d categories=%s values=%s" % item)
    lens = [len(t) for t in slide_texts]
    print("每页文本字符数：%s" % ", ".join(str(n) for n in lens))
    print("最长单页文本：%d 字（第 %d 页）" % (max(lens), lens.index(max(lens)) + 1))
    if problems:
        print("结构问题（%d）：" % len(problems))
        for p in problems:
            print("  - " + p)
    else:
        print("结构校验：全部通过（页数、标题、页码、来源、备注、Markdown 残留、边界、字号）")
    return problems, slide_texts


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "AI 时代的端到端质量看护体系"
    prs.core_properties.author = "DeepSeek Harness 智能体协作团队"
    prs.core_properties.subject = "国内外大厂在金融、软件工程与云原生领域的深度调研"
    prs.core_properties.comments = "证据截止 2026-12-25；基于公开资料，不构成合规、投资或采购建议。"
    steps = [
        slide_cover, slide_exec, slide_map, slide_divider_01, slide_why_chart, slide_why_compare,
        slide_divider_02, slide_framework, slide_stage_table, slide_req_design, slide_develop,
        slide_test, slide_release_run, slide_review, slide_divider_03, slide_finance_reg,
        slide_finance_cases, slide_software, slide_cloud, slide_standards, slide_divider_04,
        slide_org_metrics, slide_matrix, slide_roadmap, slide_risks, slide_conclusion,
        slide_sources, slide_thanks,
    ]
    log_path = os.path.join(ROOT, "scripts", "_progress.log")
    debug = bool(os.environ.get("PPT_DEBUG"))

    def _log(msg):
        if debug:
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(msg + "\n")

    if debug:
        try:
            os.remove(log_path)
        except OSError:
            pass
    _log("start")
    for fn in steps:
        print("  - building %s" % fn.__name__, flush=True)
        _log("start " + fn.__name__)
        fn(prs)
        _log("done " + fn.__name__)
    print("  - auditing fit", flush=True)
    _log("audit")
    audit_fit()
    _log("save")
    print("  - saving", flush=True)
    prs.save(OUT_PATH)
    _log("saved")
    print("已生成：%s（%.1f KB）" % (OUT_PATH, os.path.getsize(OUT_PATH) / 1024.0), flush=True)
    if FIT_ISSUES:
        print("\n=== 排版空间预警（%d 条，供人工复核） ===" % len(FIT_ISSUES))
        for it in FIT_ISSUES:
            print("  - " + it)
    else:
        print("排版空间预警：无")
    problems, _ = validate_pptx(prs, OUT_PATH)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(build())
