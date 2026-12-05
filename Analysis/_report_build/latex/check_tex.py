"""Static checks of overleaf/main.tex (no LaTeX installation needed): escaping, math, labels/refs, counts, and that
every word of the Word report's body text appears in the LaTeX text. Run from the repo root after build_latex.py:
  python -I Analysis/_report_build/latex/check_tex.py"""
import re, sys, zipfile
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
T = "Analysis/_report_build/latex/overleaf/main.tex"
DOCX = "Analysis/_report_build/draft/Risk_Premia_Report_Full.docx"
t = open(T, encoding="utf-8").read()
b = t[t.index(r"\begin{document}"):]
bad = []

maths = re.findall(r"\$[^$]*\$", b)
print("distinct inline math:", " ".join(sorted(set(maths))))
if any(r"\_" in m for m in maths): bad.append("escaped underscore inside math")
noeq = re.sub(r"\\begin\{equation\*?\}.*?\\end\{equation\*?\}", "", b, flags=re.S)
nomath = re.sub(r"\$[^$]*\$", "", noeq)
for ch in "_^&%#":
    for l in nomath.splitlines():
        if ch == "&" and (l.rstrip().endswith("\\\\") or "&" in l and "\\\\" in l):
            continue                                   # table rows
        if re.search(r"(?<!\\)" + re.escape(ch), re.sub(r"\\(label|ref|includegraphics)(\[[^]]*\])?\{[^}]*\}", "", l)):
            bad.append(f"raw {ch}: {l[:90]}")
labels = re.findall(r"\\label\{([^}]+)\}", b)
dup = [k for k, v in Counter(labels).items() if v > 1]
if dup: bad.append(f"duplicate labels {dup}")
refs = set(re.findall(r"\\ref\{([^}]+)\}", b))
miss = sorted(r for r in refs if r not in labels and not re.fullmatch(r"sec:[A-D]", r))
if miss: bad.append(f"refs without label {miss}")
for env in ("figure", "table", "longtable", "equation", "itemize", "minipage", "titlepage"):
    if b.count(r"\begin{" + env + "}") != b.count(r"\end{" + env + "}"): bad.append(f"unbalanced {env}")
if b.count("{") - b.count(r"\{") != b.count("}") - b.count(r"\}"): bad.append("unbalanced braces")
print("counts: footnotes", b.count(r"\footnote{"), "| figures", b.count(r"\begin{figure}"), "| body tables", b.count(r"\begin{table}"),
      "| longtables", b.count(r"\begin{longtable}"), "| equations", b.count(r"\begin{equation}"), "| sections", b.count(r"\section{"),
      "| subsections", b.count(r"\subsection{"), "| appendix sections", b.count(r"\appsection{"), "| labels", len(labels), "| distinct refs", len(refs))

# every word of the Word body text (outside tables/equations) must appear in the LaTeX text
from docx import Document
d = Document(DOCX)
word_txt = " ".join(p.text for p in d.paragraphs if p.style.name not in ("toc 1", "toc 2") and not p.style.name.startswith("TOC"))
z = zipfile.ZipFile(DOCX)
word_txt += " " + re.sub(r"<[^>]+>", " ", z.read("word/footnotes.xml").decode("utf-8")).replace("&amp;", "&")
def words(s):
    s = re.sub(r"\\appsection\{([A-D])\}", r"Appendix \1 ", s)          # the macro prints "Appendix X."
    s = re.sub(r"_\{\\mathrm\{([a-z]+)\}\}", r"\1", s)                 # F_{\mathrm{near}} reads "Fnear" in Word's flat equation text
    s = re.sub(r"\\(ref|label|footnote|emph|textbf|caption|section|subsection|appsection|includegraphics|mathrm|sqrt|frac|textsuperscript)\b", " ", s)
    s = s.replace("``", " ").replace("''", " ").replace("---", " ").replace("--", " ").replace("~", " ")
    return Counter(w.lower() for w in re.findall(r"[A-Za-zéèó]{4,}", s))
W, L = words(word_txt), words(b)
lost = {w: n for w, n in W.items() if L[w] < n and w not in ("contents", "right", "click", "choose", "update", "field", "build")}
print("words in Word text but missing/fewer in LaTeX:", lost or "none")
if lost: bad.append(f"text differences {lost}")
print("RESULT:", "CLEAN" if not bad else bad)
