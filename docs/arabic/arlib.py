"""Small python-docx helper for right-to-left Arabic documents (Word shapes the Arabic itself)."""
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from PIL import Image as PI
TEAL = RGBColor(0x11, 0x70, 0x5F); DARK = RGBColor(0x2B, 0x21, 0x18); GREY = RGBColor(0x6B, 0x72, 0x80)

class ArDoc:
    def __init__(self, font="Arial", base=13):
        self.font, self.base = font, base
        self.d = Document(); s = self.d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2.2); s.top_margin = Cm(2.2); s.bottom_margin = Cm(2)
        st = self.d.styles["Normal"]; st.font.name = font; st.font.size = Pt(base)
        rf = st.element.rPr.rFonts; rf.set(qn("w:cs"), font); rf.set(qn("w:ascii"), font); rf.set(qn("w:hAnsi"), font)
        self.nfig = 0; self.ntab = 0

    def _rtl_p(self, p):
        pPr = p._element.get_or_add_pPr(); b = OxmlElement("w:bidi"); pPr.insert(0, b)

    def _run(self, p, text, size=None, bold=False, color=None, italic=False, mono=False):
        r = p.add_run(text); f = "Consolas" if mono else self.font
        r.font.name = f; r.font.size = Pt(size or self.base); r.bold = bold; r.italic = italic
        if color is not None: r.font.color.rgb = color
        rPr = r._element.get_or_add_rPr(); rf = rPr.get_or_add_rFonts(); rf.set(qn("w:cs"), f)
        for tag in ("w:rtl",) + (("w:bCs",) if bold else ()) + (("w:szCs",) if True else ()):
            e = OxmlElement(tag)
            if tag == "w:szCs": e.set(qn("w:val"), str(int((size or self.base) * 2)))
            rPr.append(e)
        return r

    def para(self, text="", size=None, bold=False, color=None, align=None, space_after=6, keep=False, shade=None):
        p = self.d.add_paragraph(); self._rtl_p(p)
        if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after); p.paragraph_format.line_spacing = 1.25
        if keep: p.paragraph_format.keep_with_next = True
        # **bold** segments
        parts = text.split("**")
        for i, seg in enumerate(parts):
            if seg: self._run(p, seg, size, bold or i % 2 == 1, color)
        if shade:
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), shade); p._element.get_or_add_pPr().append(sh)
        return p

    def h1(self, t, newpage=True):
        if newpage: self.page_break()
        p = self.para(t, size=22, bold=True, color=TEAL, space_after=10, keep=True)
        p.paragraph_format.space_before = Pt(0); p.style = self.d.styles["Heading 1"]; self._style_heading(p, 22, TEAL); return p
    def h2(self, t):
        p = self.para(t, size=16, bold=True, color=DARK, space_after=5, keep=True); p.style = self.d.styles["Heading 2"]; self._style_heading(p, 16, DARK); p.paragraph_format.space_before = Pt(10); return p
    def h3(self, t):
        p = self.para(t, size=13.5, bold=True, color=TEAL, space_after=3, keep=True); p.paragraph_format.space_before = Pt(6); return p
    def _style_heading(self, p, size, color):
        for r in p.runs: r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = self.font
    def bullets(self, items, size=None):
        for t in items:
            p = self.para("•  " + t, size=size, space_after=3); p.paragraph_format.right_indent = Cm(0.6); p.paragraph_format.first_line_indent = Cm(-0.5)
    def numbered(self, items):
        for i, t in enumerate(items, 1):
            p = self.para("%d.  %s" % (i, t), space_after=3); p.paragraph_format.right_indent = Cm(0.7); p.paragraph_format.first_line_indent = Cm(-0.6)
    def page_break(self): self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    def code(self, text):
        for ln in text.split("\n"):
            p = self.d.add_paragraph(); p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            self._run(p, ln, 9, mono=True)
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "F3F1EA"); p._element.get_or_add_pPr().append(sh)
        self.d.add_paragraph()

    def image(self, path, width_cm, caption=None, kind="شكل"):
        iw, ih = PI.open(path).size; w = min(width_cm, 16.5)
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = bool(caption)
        p.add_run().add_picture(path, width=Cm(w))
        if caption:
            self.nfig += 1; c = self.para("%s %d. %s" % (kind, self.nfig, caption), size=11, color=GREY, align="center", space_after=10)
    def logos(self, paths, h=2.8):
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for f in paths: p.add_run().add_picture(f, height=Cm(h)); p.add_run("      ")

    def table(self, rows, widths_cm, caption=None, size=11, header=True):
        if caption:
            self.ntab += 1; self.para("جدول %d. %s" % (self.ntab, caption), size=11, color=GREY, align="center", space_after=3, keep=True)
        t = self.d.add_table(rows=0, cols=len(rows[0])); t.style = "Table Grid"
        t.autofit = False; tblPr = t._tbl.tblPr; tblPr.append(OxmlElement("w:bidi"))
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths_cm) * 567))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
        for i, r in enumerate(rows):
            cells = t.add_row().cells
            for j, v in enumerate(r):
                c = cells[j]; c.width = Cm(widths_cm[j]); c.text = ""
                p = c.paragraphs[0]; self._rtl_p(p); p.paragraph_format.space_after = Pt(1)
                parts = str(v).split("**")
                for k, seg in enumerate(parts):
                    if seg: self._run(p, seg, size, bold=(header and i == 0) or k % 2 == 1, color=RGBColor(255, 255, 255) if (header and i == 0) else None)
                if header and i == 0: self._shade(c, "11705F")
                elif i % 2 == 0: self._shade(c, "FAF6EE")
        self.d.add_paragraph().paragraph_format.space_after = Pt(4)

    def _shade(self, cell, fill):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), fill); tcPr.append(sh)

    def footer(self, text):
        sec = self.d.sections[0]; p = sec.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._run(p, text + "  ·  ", 9, color=GREY)
        r = p.add_run(); r.font.size = Pt(9)
        for typ, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            if typ: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), typ); r._r.append(e)
            else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
    def save(self, path): self.d.save(path)
