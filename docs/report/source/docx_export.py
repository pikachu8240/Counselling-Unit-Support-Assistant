"""Exports the report story (reportlab flowables) to an editable Word file. Run:  DOCX=1 python build_report.py"""
import html, re, os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from reportlab.platypus import Paragraph, Table, KeepTogether, Image, PageBreak, Spacer, CondPageBreak
from reportlab.platypus.tableofcontents import TableOfContents

TEAL = RGBColor(0x11, 0x70, 0x5F)

def plain_arabic(txt, orig):
    # <font name="Ar">shaped</font> -> original Arabic string
    def rep(m):
        return orig.get(m.group(1), m.group(1))
    return re.sub(r'<font name="Ar">(.*?)</font>', lambda m: '\x01' + rep(m) + '\x02', txt)

def add_runs(par, markup, orig, size=None, color=None, bold=None):
    markup = plain_arabic(markup, orig)
    bold_on = ital = mono = False
    for tok in re.split(r'(<[^>]+>|\x01|\x02)', markup):
        if not tok: continue
        if tok == "\x01": continue
        if tok == "\x02": continue
        if tok.startswith("<"):
            t = tok.lower()
            if t in ("<b>", "<strong>"): bold_on = True
            elif t in ("</b>", "</strong>"): bold_on = False
            elif t in ("<i>", "<em>"): ital = True
            elif t in ("</i>", "</em>"): ital = False
            elif t.startswith("<font") and "mono" in t: mono = True
            elif t == "</font>": mono = False
            elif t.startswith("<br"): par.add_run().add_break()
            continue
        text = html.unescape(tok).replace(" ", " ")
        if not text: continue
        r = par.add_run(text); r.bold = bool(bold_on or bold); r.italic = ital
        if mono: r.font.name = "Consolas"; r.font.size = Pt((size or 12) - 1.5)
        else:
            r.font.name = "Times New Roman"
            if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
        if re.search(r"[؀-ۿ]", text):
            rpr = r._element.get_or_add_rPr(); rtl = OxmlElement("w:rtl"); rpr.append(rtl)

def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)

def field(par, instr):
    r = par.add_run(); b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r._element.append(b)
    r2 = par.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r2._element.append(it)
    r3 = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r3._element.append(e)

def export_docx(story, orig, path, team):
    d = Document()
    sec = d.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
    st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for n, sz in (("Heading 1", 20), ("Heading 2", 14), ("Heading 3", 12)):
        h = d.styles[n]; h.font.name = "Times New Roman"; h.font.size = Pt(sz); h.font.bold = True
        h.font.color.rgb = TEAL if n != "Heading 2" else RGBColor(0x2B, 0x21, 0x18)
        h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; field(fp, "PAGE")
    hp = sec.header.paragraphs[0]; hp.text = "Counselling Unit Support Assistant · Technical Report"
    hp.runs[0].font.size = Pt(9); hp.runs[0].font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    # cover
    lp = d.add_paragraph(); lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for fn in ("university", "faculty", "department"):
        lp.add_run().add_picture(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos", fn + ".png"), height=Cm(3)); lp.add_run("      ")
    for line in (team["university"], team["faculty"], team["department"]):
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run(line); r.bold = True
    d.add_paragraph()
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run("TECHNICAL REPORT"); r.bold = True; r.font.color.rgb = TEAL
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run("Counselling Unit Support Assistant"); r.bold = True; r.font.size = Pt(30); r.font.color.rgb = TEAL
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run("A bilingual (Arabic / English) chatbot with a two-layer crisis-detection system for a university counselling unit").font.size = Pt(13)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run("%s · Project 2 (AI Lab)" % team["course"])
    d.add_paragraph().add_run("Prepared by").bold = True
    t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
    for c, h in zip(t.rows[0].cells, ("#", "Student name")): c.text = h; shade(c, "11705F"); c.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255); c.paragraphs[0].runs[0].bold = True
    for i, m in enumerate(team["students"], 1):
        cells = t.add_row().cells; cells[0].text = str(i); cells[1].text = m["name"]
    d.add_paragraph(); d.add_paragraph("Supervised by: " + (team["doctor"] or "Dr. ______________________"))
    p = d.add_paragraph(team["date"]); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.add_page_break()

    started = [False]
    def para(fl):
        sn = fl.style.name; txt = getattr(fl, "text", "") or ""
        if getattr(fl, "toc_level", None) is not None:
            lvl = fl.toc_level + 1
            if lvl == 1 and started[0]: d.add_page_break()
            if lvl == 1: started[0] = True
            h = d.add_heading(level=lvl); add_runs(h, txt, orig); return
        if sn == "h3": h = d.add_heading(level=3); add_runs(h, txt, orig); return
        if getattr(fl, "bulletText", None):
            p = d.add_paragraph(style="List Bullet"); add_runs(p, txt, orig); return
        p = d.add_paragraph()
        if sn == "cap": p.alignment = WD_ALIGN_PARAGRAPH.CENTER; add_runs(p, txt, orig, size=10); [setattr(r.font, "italic", True) for r in p.runs]
        elif sn == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER; add_runs(p, txt, orig)
        elif sn == "note": add_runs(p, txt, orig, size=11)
        else: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; add_runs(p, txt, orig)

    def table(fl):
        def un(v):
            while isinstance(v,(list,tuple)) and len(v)>=1: v=v[0]
            return v
        rows = [[un(v) for v in r] for r in fl._cellvalues]
        if len(rows) == 1 and len(rows[0]) == 1 and hasattr(rows[0][0], "style"):
            c = rows[0][0]
            if c.style.name == "code":
                p = d.add_paragraph(); txt = re.sub(r"<br\s*/?>", "\n", c.text); txt = html.unescape(re.sub(r"<[^>]+>", "", txt)).replace(" ", " ")
                r = p.add_run(txt); r.font.name = "Consolas"; r.font.size = Pt(8)
                pPr = p._element.get_or_add_pPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "F3F1EA"); pPr.append(shd); return
            p = d.add_paragraph(); add_runs(p, c.text, orig, size=11); pPr = p._element.get_or_add_pPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "E3F1EE"); pPr.append(shd); return
        ncol = max(len(r) for r in rows)
        t = d.add_table(rows=0, cols=ncol); t.style = "Table Grid"
        for i, r in enumerate(rows):
            cells = t.add_row().cells
            for j, v in enumerate(r):
                cells[j].text = ""
                p = cells[j].paragraphs[0]
                txt = v.text if hasattr(v, "text") and hasattr(v, "style") else (v if isinstance(v, str) else str(v))
                add_runs(p, txt, orig, size=10, bold=(i == 0), color=RGBColor(255, 255, 255) if (i == 0 and rows[0] and hasattr(r[0], "style") and r[0].style.name == "cellh") else None)
                if i == 0 and hasattr(r[0], "style") and r[0].style.name == "cellh": shade(cells[j], "11705F")
                elif i % 2 == 0 and i > 0: shade(cells[j], "FAF6EE")
        d.add_paragraph()

    def walk(fl):
        if isinstance(fl, (list, tuple)):
            for x in fl: walk(x)
        elif isinstance(fl, KeepTogether): walk(fl._content)
        elif isinstance(fl, TableOfContents):
            p = d.add_paragraph(); field(p, 'TOC \\o "1-2" \\h \\z \\u'); p2 = d.add_paragraph("(Right-click the table of contents in Word and choose Update Field to fill it.)"); p2.runs[0].italic = True
        elif isinstance(fl, Paragraph): para(fl)
        elif isinstance(fl, Table): table(fl)
        elif isinstance(fl, Image):
            try:
                d.add_picture(fl.filename, width=Cm(min(fl.drawWidth / 28.35, 16.2))); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            except Exception: pass
        elif isinstance(fl, PageBreak): d.add_page_break()
    # skip cover/abstract positions: story starts with logos table etc.; find Abstract heading
    idx = 0
    for i, fl in enumerate(story):
        if isinstance(fl, Paragraph) and getattr(fl, "text", "") == "Abstract": idx = i; break
    # abstract heading is a plain Paragraph (h1 style): emit as Heading 1
    for fl in story[idx:]:
        if isinstance(fl, Paragraph) and fl.style.name in ("h1",) and getattr(fl, "toc_level", None) is None:
            if started[0]: d.add_page_break()
            started[0] = True
            h = d.add_heading(level=1); add_runs(h, fl.text, orig); continue
        walk(fl)
    d.save(path); print("wrote", path)
