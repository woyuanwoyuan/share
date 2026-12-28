#!/usr/bin/env python3
"""Convert the research report Markdown to a styled DOCX.

Usage: python3 scripts/md_to_docx.py input.md output.docx

Supports headings, paragraphs, bold, inline code, links, bullet/numbered lists,
blockquotes, fenced code blocks and pipe tables. Designed for the report's
controlled Markdown subset.
"""
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

CN_FONT = "微软雅黑"
EN_FONT = "Microsoft YaHei"
CODE_FONT = "Consolas"
NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK = RGBColor(0x26, 0x26, 0x26)
GRAY = RGBColor(0x59, 0x59, 0x59)
BLUE = RGBColor(0x05, 0x63, 0xC1)
LIGHT_BLUE = "D9E2F3"
LIGHT_GRAY = "F2F2F2"
LIGHT_YELLOW = "FFF2CC"

TOKEN_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def set_run_font(run, name=EN_FONT, eastasia=CN_FONT, size=None, bold=None,
                 italic=None, color=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), eastasia)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_style_font(style, name=EN_FONT, eastasia=CN_FONT, size=None,
                   bold=None, color=None):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), eastasia)
    if size is not None:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color


def add_hyperlink(paragraph, text, url, size=None):
    if url.startswith("#"):
        run = paragraph.add_run(text)
        set_run_font(run, size=size or 10.5, color=BLUE)
        return
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), EN_FONT)
    rfonts.set(qn("w:hAnsi"), EN_FONT)
    rfonts.set(qn("w:eastAsia"), CN_FONT)
    rpr.append(rfonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rpr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(u)
    if size is not None:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rpr.append(sz)
        szcs = OxmlElement("w:szCs")
        szcs.set(qn("w:val"), str(int(size * 2)))
        rpr.append(szcs)
    new_run.append(rpr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_inline(paragraph, text, bold=False, italic=False, size=None,
               color=None, code_size=None):
    pos = 0
    for match in TOKEN_RE.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos:match.start()])
            set_run_font(run, size=size, bold=bold, italic=italic, color=color)
        token = match.group(0)
        if token.startswith("**") and token.endswith("**"):
            add_inline(paragraph, token[2:-2], bold=True, italic=italic,
                       size=size, color=color, code_size=code_size)
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, name=CODE_FONT, size=code_size or ((size or 10.5) - 1),
                         bold=bold, color=RGBColor(0x44, 0x44, 0x44))
        else:
            label_match = re.match(r"\[([^\]]+)\]\(([^)]+)\)", token)
            if label_match:
                add_hyperlink(paragraph, label_match.group(1),
                              label_match.group(2), size=size)
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)


def shade_paragraph(paragraph, fill):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def border_paragraph(paragraph, color="BFBFBF", size="4", sides=("left",)):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    for side in sides:
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "4")
        el.set(qn("w:color"), color)
        pbdr.append(el)


def shade_cell(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def mark_header_row(row):
    trpr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    trpr.append(tbl_header)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("AI 时代端到端质量看护体系深度调研报告  |  第 ")
    set_run_font(run, size=8.5, color=GRAY)
    run = p.add_run()
    set_run_font(run, size=8.5, color=GRAY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run = p.add_run(" 页")
    set_run_font(run, size=8.5, color=GRAY)


def add_header(section, title):
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(title)
    set_run_font(run, size=8, color=GRAY)
    border_paragraph(p, color="D9D9D9", size="4", sides=("bottom",))


def setup_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    set_style_font(normal, size=10.5, color=DARK)
    normal.paragraph_format.line_spacing = 1.4
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.space_before = Pt(0)

    title = doc.styles["Title"]
    set_style_font(title, size=26, bold=True, color=NAVY)
    title.paragraph_format.space_before = Pt(70)
    title.paragraph_format.space_after = Pt(14)
    title.paragraph_format.line_spacing = 1.15

    for level, size, color in [
        (1, 20, NAVY),
        (2, 15, NAVY),
        (3, 12.5, RGBColor(0x2F, 0x54, 0x96)),
        (4, 11.5, RGBColor(0x2F, 0x54, 0x96)),
        (5, 11, DARK),
        (6, 10.5, DARK),
    ]:
        style = doc.styles[f"Heading {level}"]
        set_style_font(style, size=size, bold=True, color=color)
        style.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.line_spacing = 1.15

    add_header(section, "AI 时代端到端质量看护体系 · 深度调研报告")
    add_page_number_footer(section)
    return doc


def parse_table(lines, doc, first_h1):
    rows = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        content = stripped.strip("|")
        cells = [c.strip() for c in content.split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
            continue
        rows.append(cells)
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    font_size = 8.2 if ncols >= 6 else (8.8 if ncols >= 4 else 9.5)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            add_inline(p, value, size=font_size, bold=(i == 0),
                       code_size=font_size - 0.5)
            if i == 0:
                shade_cell(cell, LIGHT_BLUE)
    mark_header_row(table.rows[0])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)


def add_code_block(doc, lines):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.right_indent = Cm(0.3)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    shade_paragraph(p, LIGHT_GRAY)
    border_paragraph(p, color="BFBFBF", size="4", sides=("left", "right", "top", "bottom"))
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, name=CODE_FONT, size=8.0, color=RGBColor(0x33, 0x33, 0x33))
        if i < len(lines) - 1:
            run.add_break()


def convert(src, dst):
    with open(src, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = setup_document()
    first_h1 = True
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, code_lines)
            continue

        # Heading
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level == 1:
                if first_h1:
                    p = doc.add_paragraph(style="Title")
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    add_inline(p, text, size=26, color=NAVY)
                    first_h1 = False
                else:
                    p = doc.add_paragraph(style="Heading 1")
                    p.paragraph_format.page_break_before = True
                    add_inline(p, text, size=20, bold=True, color=NAVY)
            else:
                p = doc.add_paragraph(style=f"Heading {level}")
                size_map = {2: 15, 3: 12.5, 4: 11.5, 5: 11, 6: 10.5}
                color_map = {
                    2: NAVY,
                    3: RGBColor(0x2F, 0x54, 0x96),
                    4: RGBColor(0x2F, 0x54, 0x96),
                    5: DARK,
                    6: DARK,
                }
                add_inline(p, text, size=size_map.get(level, 10.5), bold=True,
                           color=color_map.get(level, DARK))
            i += 1
            continue

        # Table
        if stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            parse_table(table_lines, doc, first_h1)
            continue

        # Horizontal rule
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q = lines[i].strip()
                q = re.sub(r"^>\s?", "", q)
                quote_lines.append(q)
                i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.45)
            p.paragraph_format.right_indent = Cm(0.2)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            shade_paragraph(p, LIGHT_YELLOW)
            border_paragraph(p, color="D6B656", size="12", sides=("left",))
            add_inline(p, " ".join(quote_lines), size=9.8, italic=False,
                       color=DARK)
            continue

        # Bullet list
        bullet = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
        if bullet:
            indent = len(bullet.group(1))
            level = max(0, indent // 2)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75 + 0.55 * level)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, "• " + bullet.group(2), size=10.5, color=DARK)
            i += 1
            continue

        # Numbered list
        numbered = re.match(r"^(\s*)(\d+)[.)]\s+(.*)$", line)
        if numbered:
            indent = len(numbered.group(1))
            level = max(0, indent // 2)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75 + 0.55 * level)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, f"{numbered.group(2)}. " + numbered.group(3),
                       size=10.5, color=DARK)
            i += 1
            continue

        # Normal paragraph: collect consecutive plain lines
        para_lines = []
        while i < len(lines):
            current = lines[i]
            s = current.strip()
            if not s:
                break
            if re.match(r"^(#{1,6})\s+", current):
                break
            if s.startswith("```") or s.startswith("|") or s.startswith(">"):
                break
            if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", s):
                break
            if re.match(r"^(\s*)[-*+]\s+", current) or re.match(r"^(\s*)\d+[.)]\s+", current):
                break
            para_lines.append(current)
            i += 1
        text = "".join(para_lines).strip()
        if text:
            p = doc.add_paragraph()
            add_inline(p, text, size=10.5, color=DARK)
        continue

    doc.save(dst)
    print(f"Saved: {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 scripts/md_to_docx.py input.md output.docx")
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])
