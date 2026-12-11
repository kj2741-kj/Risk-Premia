"""LaTeX version of the full report (2026-12-05), built from the SAME section builders, REFS and renumbering as
assemble_report.py (via record_calls.py), so text, numbers and cross-references match Risk_Premia_Report_Full.docx.
-> Analysis/_report_build/latex/overleaf/ (main.tex + figures/) and Risk_Premia_Report.zip, ready to upload to Overleaf
(compiler: pdfLaTeX, the Overleaf default).
  * section, figure and table numbers are LaTeX's own (\\label/\\ref); the script asserts that LaTeX's counters give the
    same numbers as the Word report, so every \\ref prints the number the Word text used;
  * footnotes are real \\footnote{} with the same texts; equations are hand-set LaTeX (checked against the builder text);
  * appendix tables are longtables (they break across pages), body tables and figures are floats kept in their section.
Run from the repo root:  python -I Analysis/_report_build/latex/build_latex.py"""
import os, re, shutil, sys, zipfile

sys.stdout.reconfigure(encoding="utf-8")
HERE = "Analysis/_report_build/latex"
sys.argv = [sys.argv[0]]
REC = {"__name__": "record"}
exec(compile(open(f"{HERE}/record_calls.py", encoding="utf-8").read(), "record_calls.py", "exec"), REC)
CALLS, SRC = REC["CALLS"], REC["SRC"]
OUT = f"{HERE}/overleaf"
FIGDIR = f"{OUT}/figures"

# ------------------------------------------------------------------ equations (hand-set; key = builder text, so a change fails loudly)
EQS = {
    "P(t) = P(t−1) × F1(t) / F1(t−1)        before the roll day": r"P(t) = P(t-1)\,\frac{F_1(t)}{F_1(t-1)} \qquad \text{before the roll day}",
    "P(t) = P(t−1) × F2(t) / F2(t−1)        from the roll day to the last trade date": r"P(t) = P(t-1)\,\frac{F_2(t)}{F_2(t-1)} \qquad \text{from the roll day to the last trade date}",
    "P(t) = P(t−1) × F1(t) / F2(t−1)        on the first day after the last trade date": r"P(t) = P(t-1)\,\frac{F_1(t)}{F_2(t-1)} \qquad \text{on the first day after the last trade date}",
    "π(t) = signal(t − 2),": r"\pi(t) = \operatorname{signal}(t-2),",
    "Mom(t) = sign( ⅓ × Σ_{k} sign( MA(m_{k}) − MA(n_{k}) ) ),   k = 1, 2, 3": r"\mathrm{Mom}(t) = \operatorname{sign}\Big( \tfrac{1}{3} \sum_{k} \operatorname{sign}\big( \mathrm{MA}(m_k) - \mathrm{MA}(n_k) \big) \Big), \qquad k = 1, 2, 3",
    "s(t) = ( F_{near}(t) − F_{far}(t) ) / F_{near}(t)": r"s(t) = \frac{F_{\mathrm{near}}(t) - F_{\mathrm{far}}(t)}{F_{\mathrm{near}}(t)}",
    "Carry(t) = sign( z_{short}(t) + z_{long}(t) )": r"\mathrm{Carry}(t) = \operatorname{sign}\big( z_{\mathrm{short}}(t) + z_{\mathrm{long}}(t) \big)",
    "CM(t) = sign( Δs_{short}(t) + Δs_{long}(t) )": r"\mathrm{CM}(t) = \operatorname{sign}\big( \Delta s_{\mathrm{short}}(t) + \Delta s_{\mathrm{long}}(t) \big)",
    "d(t) = ( P_{V}(t) − MA_{5y}(t) ) / MA_{5y}(t),": r"d(t) = \frac{P_V(t) - \mathrm{MA}_{5y}(t)}{\mathrm{MA}_{5y}(t)},",
    "Skew(t) = − sign( SK(t) ),": r"\mathrm{Skew}(t) = -\operatorname{sign}\big( \mathrm{SK}(t) \big),",
    "r(t) = π(t) × [ ln P(t) − ln P(t−1) ] − cost(t)": r"r(t) = \pi(t) \times \big[ \ln P(t) - \ln P(t-1) \big] - \mathrm{cost}(t)",
    "w(i,t) = [ 1 / σ(i,t) ] / Σⱼ [ 1 / σ(j,t) ]": r"w(i,t) = \frac{1/\sigma(i,t)}{\sum_{j} 1/\sigma(j,t)}",
    "R = m × p × σ_{25}": r"R = m \times p \times \sigma_{25}",
    "x = ADV × R": r"x = \mathrm{ADV} \times R",
    "L = K / x": r"L = K / x",
    "V = x / σ_{25} = ADV × m × p": r"V = x / \sigma_{25} = \mathrm{ADV} \times m \times p",
    "Nᵢ = C × wᵢ / 5": r"N_i = C \times w_i / 5",
    "Qᵢ(t) = uᵢ(t) × Nᵢ": r"Q_i(t) = u_i(t) \times N_i",
    "Φᵢ(t) = min( Qᵢ(t) / Vᵢ , 1 )": r"\Phi_i(t) = \min\big( Q_i(t) / V_i,\; 1 \big)",
    "Iᵢ(t) = Qᵢ(t) × Y × σᵢ(t) × √Eᵢ(t)": r"I_i(t) = Q_i(t) \times Y \times \sigma_i(t) \times \sqrt{E_i(t)}",
    "r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]": r"r_p(t) = r_{p,\mathrm{gross}}(t) - \frac{1}{C} \sum_{i} \big[ k \times Q_i(t) + I_i(t) \big]",
}

# ------------------------------------------------------------------ text conversion
GREEK = {"σ": r"\sigma", "Φ": r"\Phi", "π": r"\pi", "Δ": r"\Delta", "Σ": r"\Sigma"}
SUBS = {"ᵢ": "i", "ⱼ": "j", "ₖ": "k", "ₚ": "p", **{chr(0x2080 + d): str(d) for d in range(10)}}
SUBCH = "".join(SUBS)
NUM = r"\d(?:\.\d+)?(?!\d)"
SEP = r"(?:,\s*|\s+and\s+|\s+to\s+|\s+or\s+|–|-)"
REF = rf"\b(Sections?|Figures?|Tables?) ((?:[A-D]\.\d+|{NUM})(?:{SEP}(?:[A-D]\.\d+|{NUM}))*)"
PREFIX = {"Section": "sec", "Figure": "fig", "Table": "tab"}
REFS_USED = set()


def refs_to_latex(t):
    def one(m):
        word, nums = m.group(1), m.group(2)
        pre = PREFIX[word.rstrip("s")]

        def tok(n):
            REFS_USED.add(f"{pre}:{n.group(0)}")
            return r"\ref{" + pre + ":" + n.group(0) + "}"
        return word + "~" + re.sub(rf"[A-D]\.\d+|{NUM}", tok, nums)
    return re.sub(REF, one, t)


def plain(t):
    """plain text (no markup) -> LaTeX"""
    t = t.replace("\\", r"\textbackslash{}")
    for ch in "&%#":
        t = t.replace(ch, "\\" + ch)
    t = refs_to_latex(t)
    # subscript markup (before the Greek and Unicode rules, which make their own math) X_{..}: P_{V}(t), F_{near}(t), MA_{5y}(t)
    t = re.sub(r"\b([A-Za-z]+)_\{([^}]+)\}", lambda m: "$" + (m.group(1) if len(m.group(1)) == 1 else r"\mathrm{" + m.group(1) + "}")
               + "_{" + (m.group(2) if len(m.group(2)) == 1 else r"\mathrm{" + m.group(2) + "}") + "}$", t)
    t = t.replace("“", "``").replace("”", "''").replace("‘", "`").replace("’", "'")
    t = t.replace("—", "---").replace("–", "--").replace("−", "$-$").replace("×", r"$\times$")
    t = t.replace("²", r"\textsuperscript{2}").replace("⅓", r"$\tfrac{1}{3}$")
    t = re.sub(r"√(\d+(?:\.\d+)?)", r"$\\sqrt{\1}$", t).replace("√", r"$\surd$")
    for g, cmd in GREEK.items():
        t = t.replace(g, f"${cmd}$")
    # base + unicode subscripts: σᵢ, Φ₀, MA₁₂₆₀, Nᵢ, $\sigma$₂₅
    def sub(m):
        base, s = m.group(1), "".join(SUBS[c] for c in m.group(2))
        if base.startswith("$"):
            base = base[1:-1]
        elif len(base) > 1:
            base = r"\mathrm{" + base + "}"
        return f"${base}_{{{s}}}$"
    t = re.sub(rf"(\$\\[A-Za-z]+\$|[A-Za-z]+)([{SUBCH}]+)", sub, t)
    assert not re.search(f"[{SUBCH}]", t), t
    # ASCII subscripts written with an underscore: F_near(t), P_V(t)
    t = re.sub(r"\b([A-Za-z])_([A-Za-z0-9]+)\b", lambda m: f"${m.group(1)}_{{{m.group(2) if len(m.group(2)) == 1 else chr(92) + 'mathrm{' + m.group(2) + '}'}}}$", t)
    t = "".join(seg if seg.startswith("$") else seg.replace("_", r"\_") for seg in re.split(r"(\$[^$]*\$)", t))
    while "$$" in t:
        t = t.replace("$$", "")
    return t


# 2026-12-11: Appendix A tables keep their old bookmarks (AppTabA2 ...) but are shown renumbered; same map as assemble_report.py
APPMAP = eval(re.search(r"APPMAP = (\{.*?\})", open("Analysis/_report_build/draft/assemble_report.py", encoding="utf-8").read()).group(1))


def bm_label(name):                    # AppTabA2 -> tab:A.1 (renumbered), AppFigA2 -> fig:A.2
    m = re.fullmatch(r"App(Tab|Fig)([A-D])(\d+)", name)
    n = APPMAP[int(m.group(3))] if (m.group(1), m.group(2)) == ("Tab", "A") else int(m.group(3))
    return ("tab" if m.group(1) == "Tab" else "fig") + f":{m.group(2)}.{n}"


def tex(t, footnotes=True):
    """text with *italic*, {fn:key} and [[ap:Bookmark|text]] markup -> LaTeX"""
    out = []
    for part in re.split(r"(\{fn:[a-z]+\}|\*[^*]+\*|\[\[ap:[A-Za-z0-9]+\|[^\]]+\]\])", t):
        if not part:
            continue
        if part.startswith("{fn:"):
            assert footnotes, t
            out.append(r"\footnote{" + tex(SRC[part[4:-1]], footnotes=False) + "}")
        elif part.startswith("[["):
            m = re.fullmatch(r"\[\[ap:([A-Za-z0-9]+)\|([^\]]+)\]\]", part)
            lab = bm_label(m.group(1)); REFS_USED.add(lab)
            kind, num = lab.split(":")
            shown = m.group(2)
            assert re.fullmatch(rf"(Appendix )?{'Table' if kind == 'tab' else 'Figure'} {re.escape(num)}", shown), (shown, lab)
            out.append(shown[: -len(num)].rstrip() + r"~\ref{" + lab + "}")
        elif part.startswith("*"):
            out.append(r"\emph{" + plain(part[1:-1]) + "}")
        else:
            out.append(plain(part))
    return "".join(out)


# ------------------------------------------------------------------ tables
SIZE = lambda s: r"\footnotesize" if s >= 9 else r"\scriptsize"
TEXTW = 6.5                                   # inches (letter, 1in margins)


def colspec(c):
    w = c["widths"]; f = min(1.0, (TEXTW - 0.05) / sum(w)); al = c["aligns"] or ["l"] * len(w)
    A = {"l": r"\raggedright", "c": r"\centering", "r": r"\raggedleft"}
    return "".join(f">{{{A[a]}\\arraybackslash}}p{{{max(w_ * f - 0.12, 0.3):.2f}in}}" for w_, a in zip(w, al))


def row_tex(r, header, bold_first):
    cells = []
    for j, v in enumerate(r):
        s = tex(v, footnotes=False)
        cells.append(r"\textbf{" + s + "}" if (header or (bold_first and j == 0)) and s else s)
    return " & ".join(cells) + r" \\"


def tabular(c):
    rows = c["rows"]; hdr = c["header"]
    L = [r"\begin{tabular}{" + colspec(c) + "}", r"\toprule"]
    if hdr:
        L += [row_tex(rows[0], True, False), r"\midrule"]
    L += [row_tex(r, False, c["bold_first_col"]) for r in (rows[1:] if hdr else rows)]
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L)


def longtable(c, caption, label, note):
    rows = c["rows"]; n = len(rows[0])
    head = row_tex(rows[0], True, False)
    L = [r"{" + SIZE(c["size"]), r"\setlength{\tabcolsep}{3pt}", r"\begin{longtable}{" + colspec(c) + "}",
         r"\caption{" + caption + "}" + lab(label) + r"\\",r"\toprule", head, r"\midrule", r"\endfirsthead",
         r"\multicolumn{" + str(n) + r"}{l}{\emph{Table~\ref{" + label + r"} (continued)}}\\", r"\toprule", head, r"\midrule", r"\endhead",
         r"\bottomrule", r"\endlastfoot"]
    L += [row_tex(r, False, c["bold_first_col"]) for r in rows[1:]]
    L += [r"\end{longtable}"]
    if note:
        L += [r"\vspace{-0.6\baselineskip}", r"\noindent\begin{minipage}{\linewidth}\scriptsize " + note + r"\end{minipage}"]
    L += ["}", r"\medskip"]
    return "\n".join(L)


# ------------------------------------------------------------------ walk the calls
body, cnt = [], dict(sec=0, sub=0, app=None, fig=0, tab=0)
FIGS = {}
LABELS = set()
in_app = False
in_refs = False
i = 0
first_h1 = True


def lab(x):
    assert x not in LABELS, x
    LABELS.add(x)
    return r"\label{" + x + "}"


def expect(kind, word_label):
    """advance LaTeX's counter and check it prints the Word number"""
    cnt[kind] += 1
    s = cnt["app"] if in_app and cnt["app"] else str(cnt["sec"])
    mine = f"{'Figure' if kind == 'fig' else 'Table'} {s}.{cnt[kind]}"
    assert mine == word_label, (mine, word_label)
    return f"{kind}:{s}.{cnt[kind]}"


while i < len(CALLS):
    c = CALLS[i]; k = c["kind"]; nxt = CALLS[i + 1] if i + 1 < len(CALLS) else {"kind": None}
    if k == "END_FILE":
        i += 1; continue
    if k == "H1":
        t = c["text"]
        if not first_h1:
            body.append(r"\clearpage")
        if t.startswith("1. Introduction"):      # 2026-12-11: abstract under the title, contents page after it
            body.append(r"\tableofcontents")
            body.append(r"\clearpage")
        first_h1 = False
        m = re.match(r"^(\d+)\. (.*)$", t)
        if m:
            cnt["sec"] += 1; cnt["sub"] = 0; cnt["fig"] = cnt["tab"] = 0
            assert int(m.group(1)) == cnt["sec"], t
            body.append(r"\section{" + tex(m.group(2)) + "}" + lab(f"sec:{cnt['sec']}"))
        else:
            in_refs = t == "References"
            if t == "Appendix":
                in_app = True
                body.append(r"\appendix")
            body.append(r"\section*{" + tex(t) + r"}\addcontentsline{toc}{section}{" + tex(t) + "}")
    elif k == "H2":
        t = c["text"]
        m = re.match(r"^(\d+)\.(\d+) (.*)$", t)
        ma = re.match(r"^Appendix ([A-D])\. (.*)$", t)
        if m:
            cnt["sub"] += 1
            assert (int(m.group(1)), int(m.group(2))) == (cnt["sec"], cnt["sub"]), t
            body.append(r"\subsection{" + tex(m.group(3)) + "}" + lab(f"sec:{cnt['sec']}.{cnt['sub']}"))
        elif ma:
            cnt["app"] = ma.group(1); cnt["fig"] = cnt["tab"] = 0
            body.append(r"\appsection{" + ma.group(1) + "}{" + tex(ma.group(2)) + "}")
        else:
            raise ValueError(t)
    elif k == "P":
        body.append((r"\noindent\hangindent=1.5em " if in_refs else "") + tex(c["text"]) + "\n")
    elif k == "BUL":
        items = []
        while CALLS[i]["kind"] == "BUL":
            items.append(r"  \item " + tex(CALLS[i]["text"])); i += 1
        body.append("\\begin{itemize}\n" + "\n".join(items) + "\n\\end{itemize}")
        continue
    elif k == "EQ":
        assert c["text"] in EQS, c["text"]
        if c["n"]:
            body.append("\\begin{equation}\n" + EQS[c["text"]] + "\n" + lab(f"eq:{c['n']}") + "\n\\end{equation}")
        else:
            body.append("\\begin{equation*}\n" + EQS[c["text"]] + "\n\\end{equation*}")
    elif k == "FIG":
        assert nxt["kind"] == "CAP" and nxt["label"].startswith("Figure"), nxt
        src = c["path"]; name = os.path.basename(src)
        assert FIGS.get(name, src) == src, name
        FIGS[name] = src
        label = expect("fig", nxt["label"])
        if nxt.get("bookmark"):
            assert bm_label(nxt["bookmark"]) == label, (nxt["bookmark"], label)
        w = min(c["width"], TEXTW)
        body.append("\\begin{figure}[" + ("H" if in_app else "htbp") + "]\n\\centering\n"
                    + r"\includegraphics[width=" + (r"\linewidth" if w >= TEXTW - 0.05 else f"{w:.2f}in") + "]{figures/" + name + "}\n"
                    + r"\caption{" + tex(nxt["text"], footnotes=False) + "}" + lab(label) + "\n\\end{figure}")
        i += 2; continue
    elif k == "CAP":
        assert c["label"].startswith("Table") and nxt["kind"] == "TABLE", c
        label = expect("tab", c["label"])
        if c.get("bookmark"):
            assert bm_label(c["bookmark"]) == label, (c["bookmark"], label)
        tab = nxt
        note = None
        if i + 2 < len(CALLS) and CALLS[i + 2]["kind"] == "NOTE":
            note = tex(CALLS[i + 2]["text"], footnotes=False)
        cap = tex(c["text"], footnotes=False)
        if in_app:
            body.append(longtable(tab, cap, label, note))
        else:
            blk = ["\\begin{table}[htbp]", "\\centering", SIZE(tab["size"]), r"\setlength{\tabcolsep}{4pt}",
                   r"\caption{" + cap + "}" + lab(label), tabular(tab)]
            if note:
                blk.append(r"\par\smallskip\begin{minipage}{\linewidth}\scriptsize " + note + r"\end{minipage}")
            blk.append("\\end{table}")
            body.append("\n".join(blk))
        i += 3 if note else 2; continue
    elif k == "NOTE":
        raise ValueError(("NOTE without table", c))
    elif k == "TABLE":
        raise ValueError(("TABLE without caption", c))
    else:
        raise ValueError(k)
    i += 1

# ------------------------------------------------------------------ document
PRE = r"""% Risk Premia in Commodity Futures -- generated by Analysis/_report_build/latex/build_latex.py from the same builders as
% Risk_Premia_Report_Full.docx. Edit the builders and regenerate, or edit here once the text is final.
% Compiler: pdfLaTeX (Overleaf default).
\documentclass[11pt,letterpaper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{newtxtext,newtxmath}
\usepackage[margin=1in]{geometry}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{booktabs,array,longtable}
\usepackage{float}
\usepackage[section]{placeins}
\usepackage{caption}
\captionsetup{font=small,labelfont=bf,labelsep=period,justification=justified,singlelinecheck=true}
\captionsetup[longtable]{font=small}
\usepackage{enumitem}
\setlist[itemize]{topsep=2pt,itemsep=2pt}
\usepackage{parskip}
\usepackage{microtype}
\usepackage{xcolor}
\definecolor{linkblue}{HTML}{1F4E79}
\usepackage[colorlinks=true,linkcolor=linkblue,urlcolor=linkblue,citecolor=linkblue]{hyperref}
\linespread{1.08}
\numberwithin{figure}{section}
\numberwithin{table}{section}
\setcounter{tocdepth}{2}
\setlength{\LTcapwidth}{\textwidth}
% appendix sections: "Appendix A. Title", numbered A, B, ... so tables and figures read A.1, B.2, ...
\newcommand{\appsection}[2]{%
  \refstepcounter{section}\label{sec:#1}%
  \subsection*{Appendix #1. #2}%
  \addcontentsline{toc}{subsection}{Appendix #1. #2}}

\begin{document}

\begin{center}
\vspace*{0.5in}
{\LARGE\bfseries Risk Premia in Commodity Futures\par}
\vspace{0.6em}
{\Large Where They Work and How Much Capital They Can Carry\par}
\vspace{1.2em}
{\itshape Draft, 11 December 2026\par}
\vspace{1.5em}
\end{center}
\thispagestyle{empty}
"""
# \appendix sets \thesection to \Alph; the appsection label sec:A is defined by the macro
doc = PRE + "\n".join(body) + "\n\\end{document}\n"

# ------------------------------------------------------------------ checks
labels_def = set(re.findall(r"\\label\{([^}]+)\}", doc))
missing = sorted(r for r in REFS_USED if r not in labels_def and not re.fullmatch(r"sec:[A-D]", r))
assert not missing, missing
assert doc.count("{") - doc.count(r"\{") == doc.count("}") - doc.count(r"\}"), "unbalanced braces"
gen = "\n".join(body)                       # generated part only (the preamble uses % on purpose)
stripped = re.sub(r"\\[%&#_$]", "", gen)
assert "%" not in stripped, [l for l in stripped.splitlines() if "%" in l][:3]
assert "#" not in stripped.replace("#1", "").replace("#2", ""), "stray #"
for blk in body:
    assert (blk.replace(r"\$", "").count("$")) % 2 == 0, blk[:200]
bad = sorted({ch for ch in doc if ord(ch) > 127} - set("éèóáíúüöäçñ"))
assert not bad, bad

# ------------------------------------------------------------------ write
os.makedirs(FIGDIR, exist_ok=True)                 # empty the folder rather than delete it (Windows may hold a handle on it)
for f in os.listdir(FIGDIR):
    os.remove(f"{FIGDIR}/{f}")
for f in os.listdir(OUT):
    if os.path.isfile(f"{OUT}/{f}"):
        os.remove(f"{OUT}/{f}")
open(f"{OUT}/main.tex", "w", encoding="utf-8").write(doc)
for name, src in FIGS.items():
    shutil.copy(src, f"{FIGDIR}/{name}")
zp = f"{HERE}/Risk_Premia_Report.zip"          # Overleaf names the project after the zip
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(f"{OUT}/main.tex", "main.tex")
    for name in FIGS:
        z.write(f"{FIGDIR}/{name}", f"figures/{name}")
print(f"main.tex: {len(doc.splitlines())} lines; sections {cnt['sec']}; figures {len(FIGS)}; labels {len(labels_def)}; refs {len(REFS_USED)}; zip -> {zp}")
