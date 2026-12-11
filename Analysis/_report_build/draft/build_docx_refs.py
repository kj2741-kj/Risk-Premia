"""References (2026-12-10, mentor comment 4): the full references, alphabetical, after the Conclusion; the footnotes cite Author (Year).
The list itself is REFLIST in assemble_report.py (each entry is checked to be cited in a footnote). Runs only inside assemble_report.py / record_calls.py."""
D = "Analysis/_report_build/draft"
src = open(f"{D}/build_docx.py", encoding="utf-8").read()
HEAD_END = "# ------------------------------------------------------------------ title block"
TAIL_START = "# ------------------------------------------------------------------ write footnotes part"
head, tail = src[:src.index(HEAD_END)], src[src.index(TAIL_START):]
g = {}
exec(compile(head, "head", "exec"), g)
P, H1 = g["P"], g["H1"]
g["OUTFILE"] = f"{D}/Risk_Premia_Draft_References.docx"

H1("References")
for _short, _full in g["REFLIST"]:
    _p = P(g["REFSTYLE"](_full))
    if hasattr(_p, "paragraph_format"):
        from docx.shared import Pt as _Pt
        _p.paragraph_format.left_indent = _Pt(18); _p.paragraph_format.first_line_indent = _Pt(-18); _p.paragraph_format.space_after = _Pt(4)
