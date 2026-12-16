"""Convert the clean Risk Premia report (docx) to a LaTeX project: main.tex + figs/."""
import zipfile, re, os, sys, shutil
from lxml import etree

SRC = sys.argv[1]
OUT = sys.argv[2]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
TEXTW = 6.5  # inches

z = zipfile.ZipFile(SRC)
doc = etree.fromstring(z.read('word/document.xml'))
rels = etree.fromstring(z.read('word/_rels/document.xml.rels'))
RID = {r.get('Id'): r.get('Target') for r in rels}
FOOT = {}
for fn in etree.fromstring(z.read('word/footnotes.xml')).findall(W + 'footnote'):
    FOOT[fn.get(W + 'id')] = fn
body = list(doc.find(W + 'body'))

# ---------------------------------------------------------------- text escaping
GREEK = {'σ': r'\sigma', 'π': r'\pi', 'Φ': r'\Phi', 'Σ': r'\Sigma', 'Δ': r'\Delta'}
SUB = {'ᵢ': 'i', 'ⱼ': 'j', 'ₖ': 'k', 'ₚ': 'p', '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5',
       '₆': '6', '₇': '7', '₈': '8', '₉': '9'}
SUP = {'²': '2', '³': '3'}


def esc(s):
    s = s.replace('\xa0', ' ')
    s = s.replace('r\u0304', '\x01RBAR\x01')
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in SUB:
            j = i
            while j < len(s) and s[j] in SUB:
                j += 1
            out.append(r'\ensuremath{_{%s}}' % ''.join(SUB[c] for c in s[i:j]))
            i = j
            continue
        if ch in SUP:
            out.append(r'\ensuremath{^{%s}}' % SUP[ch])
        elif ch in GREEK:
            out.append(r'\ensuremath{%s}' % GREEK[ch])
        elif ch == '−':
            out.append(r'\ensuremath{-}')
        elif ch == '×':
            out.append(r'\ensuremath{\times}')
        elif ch == '√':
            out.append(r'\ensuremath{\surd}')
        elif ch == '⅓':
            out.append(r'\ensuremath{\tfrac{1}{3}}')
        elif ch == '\\':
            out.append(r'\textbackslash{}')
        elif ch in '&%$#_{}':
            out.append('\\' + ch)
        elif ch == '~':
            out.append(r'\textasciitilde{}')
        elif ch == '^':
            out.append(r'\textasciicircum{}')
        elif ch == '\t':
            out.append(' ')
        else:
            out.append(ch)
        i += 1
    t = ''.join(out).replace('\x01RBAR\x01', r'\ensuremath{\bar{r}}')
    # merge adjacent math groups: \ensuremath{a}\ensuremath{b} -> \ensuremath{ab}
    while True:
        n = re.sub(r'\\ensuremath\{((?:[^{}]|\{[^{}]*\}|\{(?:[^{}]|\{[^{}]*\})*\})*)\}\\ensuremath\{', r'\\ensuremath{\1', t)
        if n == t:
            break
        t = n
    return t


REF = re.compile(r'((?:Appendix )?(Table|Figure) ((?:[A-D]|\d+)\.\d+))')
LABELS = set()


def key(kind, num):
    return ('tab:' if kind == 'Table' else 'fig:') + num


def linked(raw, link=True):
    """Escape raw text; wrap table/figure references in clickable links."""
    if not link:
        return esc(raw)
    parts = []
    pos = 0
    for m in REF.finditer(raw):
        parts.append(esc(raw[pos:m.start()]))
        parts.append(r'\hyperref[%s]{%s}' % (key(m.group(2), m.group(3)), esc(m.group(1))))
        pos = m.end()
    parts.append(esc(raw[pos:]))
    return ''.join(parts)


# ---------------------------------------------------------------- runs
def runs_of(p):
    """Yield (text, bold, italic, valign, footnote_id) segments in order, flattening hyperlinks."""
    for el in p.iter(W + 'r'):
        # skip runs inside deleted text (should be none in clean doc)
        rpr = el.find(W + 'rPr')
        b = i = False
        va = None
        if rpr is not None:
            bb = rpr.find(W + 'b')
            b = bb is not None and bb.get(W + 'val') not in ('0', 'false')
            ii = rpr.find(W + 'i')
            i = ii is not None and ii.get(W + 'val') not in ('0', 'false')
            v = rpr.find(W + 'vertAlign')
            va = v.get(W + 'val') if v is not None else None
        for ch in el:
            if ch.tag == W + 't':
                yield (ch.text or '', b, i, va, None)
            elif ch.tag == W + 'tab':
                yield (' ', b, i, va, None)
            elif ch.tag == W + 'footnoteReference':
                yield ('', b, i, va, ch.get(W + 'id'))
            elif ch.tag == W + 'br':
                yield (' ', b, i, va, None)


def para_tex(p, link=True, footnotes=True):
    segs = []
    for t, b, i, va, fid in runs_of(p):
        if segs and fid is None and segs[-1][4] is None and segs[-1][1:4] == (b, i, va):
            segs[-1] = (segs[-1][0] + t, b, i, va, None)
        else:
            segs.append((t, b, i, va, fid))
    out = []
    for t, b, i, va, fid in segs:
        if fid is not None:
            if footnotes:
                out.append(r'\footnote{%s}' % footnote_tex(fid))
            continue
        if not t:
            continue
        s = linked(t, link)
        if va == 'subscript':
            s = r'\textsubscript{%s}' % s
        elif va == 'superscript':
            s = r'\textsuperscript{%s}' % s
        lead = re.match(r'^\s*', t).group(0)
        if (b or i) and t.strip():
            core = linked(t.strip(), link)
            if va == 'subscript':
                core = r'\textsubscript{%s}' % core
            if b:
                core = r'\textbf{%s}' % core
            if i:
                core = r'\textit{%s}' % core
            s = (' ' if lead else '') + core + (' ' if t != t.rstrip() else '')
        out.append(s)
    return re.sub(r' {2,}', ' ', ''.join(out)).strip()


FOOT_OVERRIDE = {
    # z-score: typeset the formula
    'z-score': r'The z-score is $z(t) = \bigl(s(t) - m(t)\bigr) / v(t)$, where $m(t)$ and $v(t)$ are the mean and the '
               r'standard deviation of the slope $s$ over the past 252 observations. The denominator is therefore '
               r'the volatility of the slope itself, not of prices.',
    # skewness: the docx sentence is scrambled; rebuilt from its own words, formula typeset
    'SK(t)': r'$SK(t) = \dfrac{\frac{1}{252}\sum_s \bigl(r(s) - \bar{r}\bigr)^3}'
             r'{\Bigl[\frac{1}{252}\sum_s \bigl(r(s) - \bar{r}\bigr)^2\Bigr]^{3/2}}$, '
             r'where the sums run over the 252 daily log returns $r(s)$ of the continuous series ending on day $t$ '
             r'and $\bar{r}$ is their mean.',
}


def footnote_tex(fid):
    fn = FOOT[fid]
    raw = ''.join(fn.itertext()).strip()
    for k, v in FOOT_OVERRIDE.items():
        if k in raw[:40]:
            return v
    return ' '.join(para_tex(p, footnotes=False) for p in fn.findall(W + 'p')).strip()


# ---------------------------------------------------------------- equations
EQ = {
    1: r'P(t) = P(t-1) \times \frac{F_1(t)}{F_1(t-1)} \qquad \text{before the roll day}',
    2: r'P(t) = P(t-1) \times \frac{F_2(t)}{F_2(t-1)} \qquad \text{from the roll day to the last trade date}',
    3: r'P(t) = P(t-1) \times \frac{F_1(t)}{F_2(t-1)} \qquad \text{on the first day after the last trade date}',
    4: r'r(t) = \pi(t) \times \bigl[\ln P(t) - \ln P(t-1)\bigr] - \mathrm{cost}(t)',
    5: r'\pi(t) = \mathrm{signal}(t-2),',
    6: r'\mathrm{Mom}(t) = \operatorname{sign}\Bigl(\tfrac{1}{3} \sum_{k=1}^{3} \operatorname{sign}\bigl(\mathrm{MA}(m_k) - \mathrm{MA}(n_k)\bigr)\Bigr)',
    7: r's(t) = \frac{F_{\mathrm{near}}(t) - F_{\mathrm{far}}(t)}{F_{\mathrm{near}}(t)}',
    8: r'\mathrm{Carry}(t) = \operatorname{sign}\bigl(z_{\mathrm{short}}(t) + z_{\mathrm{long}}(t)\bigr)',
    9: r'\mathrm{CM}(t) = \operatorname{sign}\bigl(\Delta s_{\mathrm{short}}(t) + \Delta s_{\mathrm{long}}(t)\bigr)',
    10: r'd(t) = \frac{P_V(t) - \mathrm{MA}_{5y}(t)}{\mathrm{MA}_{5y}(t)},',
    11: r'\mathrm{Skew}(t) = -\operatorname{sign}\bigl(SK(t)\bigr),',
    12: r'w(i,t) = \frac{1/\sigma(i,t)}{\sum_j 1/\sigma(j,t)}',
    13: r'V = \mathrm{ADV} \times m \times p',
    14: r'x = V \times \sigma_{25}',
    15: r'L = K / x',
    16: r'L = \frac{K}{\mathrm{ADV} \times m \times p \times \sigma_{25}}',
    17: r'N_i = C \times w_i / 5',
    18: r'Q_i(t) = u_i(t) \times N_i',
    19: r'\Phi_i(t) = \min\bigl(Q_i(t) / V_i,\ 1\bigr)',
    20: r'I_i(t) = Q_i(t) \times Y \times \sigma_i(t) \times \sqrt{E_i(t)}',
    21: r'r_p(t) = r_{p,\mathrm{gross}}(t) - \frac{1}{C} \sum_i \bigl[k \times Q_i(t) + I_i(t)\bigr]',
}
EQ_RE = re.compile(r'\((\d{1,2})\)\s*$')


def eq_number(text):
    t = text.replace('\xa0', ' ').strip()
    m = EQ_RE.search(t)
    if not m or len(t) > 140 or '. ' in t[:-6]:
        return None
    n = int(m.group(1))
    return n if n in EQ else None


# ---------------------------------------------------------------- tables
def cell_tex(tc, small_link=True):
    ps = tc.findall(W + 'p')
    s = r' \newline '.join(x for x in (para_tex(p) for p in ps) if x)
    s = re.sub(r'(^|(?<=\s)|(?<=/))-(?=\d)', r'\\ensuremath{-}', s)  # hyphen-minus before digits
    return s


def table_tex(tbls, appendix):
    rows = []
    hdr = 0
    for t in tbls:
        for tr in t.findall(W + 'tr'):
            trpr = tr.find(W + 'trPr')
            is_h = trpr is not None and trpr.find(W + 'tblHeader') is not None
            cells = [cell_tex(tc) for tc in tr.findall(W + 'tc')]
            if is_h and len(rows) == hdr:
                hdr += 1
            rows.append(cells)
    if hdr == 0:
        hdr = 1
    ncol = max(len(r) for r in rows)
    rows = [r + [''] * (ncol - len(r)) for r in rows]
    raw_len = [max(len(re.sub(r'\\[a-z]+|[{}]', '', r[c])) for r in rows[hdr:] or rows) for c in range(ncol)]
    textual = [(L > 60) if c == 0 else (L > 38) for c, L in enumerate(raw_len)]
    if any(textual):
        spec = ''.join('X' if tx else ('l' if c == 0 else 'c') for c, tx in enumerate(textual))
        env_open, env_close = r'\begin{tabularx}{\textwidth}{%s}' % spec, r'\end{tabularx}'
        wrap = False
    else:
        def numeric(v):
            v = re.sub(r'\\ensuremath\{-\}|\\%|[,/ ]|neg\.|nan|n/a', '', v)
            return bool(re.fullmatch(r'[-+]?\d*\.?\d+(?:[-+]?\d*\.?\d+)*', v)) or v == ''
        body_rows = rows[hdr:] or rows
        spec = ''.join('l' if (c == 0 or sum(numeric(r[c]) for r in body_rows) < 0.5 * len(body_rows)) else 'c' for c in range(ncol))
        env_open, env_close = r'\begin{tabular}{%s}' % spec, r'\end{tabular}'
        wrap = True
    lines = ([r'\renewcommand{\arraystretch}{1.0}'] if any(textual) else []) + [env_open, r'\toprule']
    for k, r in enumerate(rows):
        cells = r
        if k < hdr:
            cells = [c for c in r]
        lines.append(' & '.join(cells) + r' \\')
        if k == hdr - 1:
            lines.append(r'\midrule')
    lines += [r'\bottomrule', env_close]
    tab = '\n'.join(lines)
    if wrap:
        tab = '\\begin{adjustbox}{max width=\\textwidth}\n' + tab + '\n\\end{adjustbox}'
    nrow = len(rows)
    if any(textual):
        size = r'\footnotesize'
    elif appendix:
        size = r'\small' if (nrow <= 22 and ncol <= 7) else r'\footnotesize'
    else:
        size = r'\footnotesize' if ncol >= 8 else r'\small'
    if ncol >= 12:
        size = r'\scriptsize'
    return size, tab


# ---------------------------------------------------------------- images
def image_file(p, n):
    blip = p.find('.//' + A + 'blip')
    target = RID[blip.get(R + 'embed')]
    data = z.read('word/' + target)
    ext = os.path.splitext(target)[1]
    name = 'fig_%s%s' % (n.replace('.', '_'), ext)
    with open(os.path.join(OUT, 'figs', name), 'wb') as f:
        f.write(data)
    ext_el = p.find('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent')
    w_in = int(ext_el.get('cx')) / 914400
    h_in = int(ext_el.get('cy')) / 914400
    return name, w_in, h_in


# ---------------------------------------------------------------- walk the body
def ptext(el):
    return ''.join(el.itertext()).replace('\xa0', ' ').strip() if el.tag == W + 'p' else ''


def pstyle(el):
    s = el.find(f'{W}pPr/{W}pStyle')
    return s.get(W + 'val') if s is not None else ''


def has_img(el):
    return el.find('.//' + A + 'blip') is not None


CAP = re.compile(r'^(Table|Figure) ((?:[A-D]|\d+)\.\d+)\.\s*(.*)$', re.S)

os.makedirs(os.path.join(OUT, 'figs'), exist_ok=True)
out = []
i = 0
appendix = False
in_list = False
title_lines = []


def close_list():
    global in_list
    if in_list:
        out.append(r'\end{itemize}')
        in_list = False


def caption_tex(p, kind, num):
    full = para_tex(p, link=False)
    m = re.match(r'^\\textbf\{(Table|Figure) (?:[A-D]|\d+)\.\d+\.?\}\s*', full)
    rest = full[m.end():] if m else re.sub(r'^(Table|Figure) (?:[A-D]|\d+)\.\d+\.?\s*', '', full)
    return r'\caption*{\textbf{%s %s.} %s}' % (kind, num, rest)


while i < len(body):
    el = body[i]
    tag = el.tag.replace(W, '')
    if tag == 'sectPr':
        i += 1
        continue
    if tag == 'p':
        st = pstyle(el)
        txt = ptext(el)
        if i < 5:
            title_lines.append(para_tex(el, link=False))
            i += 1
            continue
        if st.startswith('TOC') or txt == 'Contents':
            i += 1
            continue
        if not txt and not has_img(el):
            i += 1
            continue
        if st in ('Heading1', 'Heading2'):
            close_list()
            level = 'section' if st == 'Heading1' else 'subsection'
            if txt == 'Abstract':
                # abstract: following plain paragraphs until the Contents line
                j = i + 1
                abs_p = []; date_p = ''; disc_p = ''
                while ptext(body[j]) != 'Contents':
                    t = ptext(body[j])
                    if re.fullmatch(r'[A-Z][a-z]+ \d{4}', t):
                        date_p = esc(t)
                    elif t.startswith('This paper was prepared'):
                        disc_p = para_tex(body[j], link=False)
                    elif t:
                        abs_p.append(para_tex(body[j]))
                    j += 1
                out.append('\\begin{abstract}\n' + '\n\n'.join(abs_p) + '\n\\end{abstract}\n'
                           '\\vfill\n\\begin{center}\n{\\large ' + date_p + '\\par}\n\\end{center}\n\\vspace{0.6cm}\n'
                           '{\\footnotesize\\noindent ' + disc_p + '\\par}\n'
                           '\\thispagestyle{empty}\n\\newpage\n\\tableofcontents\n\\newpage')
                i = j
                continue
            m = re.match(r'^(\d+(?:\.\d+)?)\.?\s+(.*)$', txt)
            if txt == 'Appendix':
                appendix = True
                out.append('\\clearpage\n\\section*{Appendix}\n\\addcontentsline{toc}{section}{Appendix}')
            elif txt == 'References':
                out.append('\\section*{References}\n\\addcontentsline{toc}{section}{References}')
            elif m:
                num, title = m.group(1), m.group(2)
                numtxt = num + ('.' if level == 'section' else '')
                out.append('\\%s*{%s\\quad %s}\n\\addcontentsline{toc}{%s}{\\protect\\numberline{%s}%s}'
                           % (level, numtxt, esc(title), level, numtxt, esc(title)))
            else:
                if appendix and level == 'subsection':
                    out.append('\\FloatBarrier')
                out.append('\\%s*{%s}\n\\addcontentsline{toc}{%s}{%s}' % (level, esc(txt), level, esc(txt)))
            i += 1
            continue
        if has_img(el):
            close_list()
            cap = body[i + 1]
            m = CAP.match(ptext(cap))
            num = m.group(2)
            name, w_in, h_in = image_file(el, num)
            frac = min(w_in / TEXTW, 1.0) * (1.0 if appendix else 0.88)
            hcap = r',height=0.62\textheight,keepaspectratio' if h_in > 6 else ''
            out.append('\\begin{figure}[!htbp]\n\\centering\\phantomsection\\label{%s}\n\\includegraphics[width=%.2f\\textwidth%s]{figs/%s}\n%s\n\\end{figure}'
                       % (key('Figure', num), frac, hcap, name, caption_tex(cap, 'Figure', num)))
            LABELS.add(key('Figure', num))
            i += 2
            continue
        m = CAP.match(txt)
        if m and m.group(1) == 'Table':
            close_list()
            num = m.group(2)
            j = i + 1
            tbls = []
            while j < len(body) and body[j].tag == W + 'tbl':
                tbls.append(body[j])
                j += 1
            notes = []
            k = j
            while k < len(body) and body[k].tag == W + 'p' and not ptext(body[k]) and not has_img(body[k]):
                k += 1
            if k < len(body) and ptext(body[k]).startswith('Notes'):
                notes.append(para_tex(body[k]))
                j = k + 1
            size, tab = table_tex(tbls, appendix)
            block = ['\\begin{table}[!htbp]', '\\centering\\phantomsection\\label{%s}' % key('Table', num), caption_tex(el, 'Table', num),
                     size, tab]
            if notes:
                block.append('\\par\\smallskip\\begin{minipage}{\\textwidth}\\footnotesize %s\\end{minipage}' % notes[0])
            block.append('\\end{table}')
            out.append('\n'.join(block))
            LABELS.add(key('Table', num))
            i = j
            continue
        n = eq_number(txt)
        if n:
            close_list()
            out.append('\\begin{equation}\n%s \\tag{%d}\n\\end{equation}' % (EQ[n], n))
            out.append('\\noindent')
            i += 1
            continue
        if st == 'ListBullet':
            if not in_list:
                out.append('\\begin{itemize}')
                in_list = True
            out.append('\\item ' + para_tex(el))
            i += 1
            continue
        close_list()
        if appendix is False and out and out[-1] == '\\noindent':
            pass
        out.append(para_tex(el) + '\n')
        i += 1
        continue
    if tag == 'tbl':
        raise SystemExit('table without caption at body index %d' % i)
    i += 1
close_list()

# --- equations: paragraphs right after a display equation continue the sentence when they start lower-case
txt = '\n\n'.join(out)
txt = re.sub(r'\\noindent\n\n(?=[A-Z\\])', '', txt)      # new sentence: normal paragraph
txt = re.sub(r'\\noindent\n\n', r'\\noindent ', txt)     # continuation: no indent
txt = re.sub(r'(\\end\{equation\})\n\n\\noindent ', r'\1\n\\noindent ', txt)

txt = re.sub(r'\s*\n\s*\n\s*(\\begin\{equation\})', r'\n\1', txt)
refs = set(re.findall(r'\\hyperref\[([^\]]+)\]', txt))
missing = sorted(refs - LABELS)

title = [re.sub(r'\\textbf\{(.*)\}', r'\1', t) for t in title_lines]
preamble = r'''\documentclass[11pt,letterpaper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{newtxtext,newtxmath}
\usepackage[margin=1in]{geometry}
\usepackage{microtype}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{booktabs,tabularx,adjustbox}
\usepackage{caption}
\captionsetup{font=small,justification=justified,singlelinecheck=false,skip=4pt}
\usepackage[section]{placeins}
\usepackage{enumitem}
\setlist[itemize]{leftmargin=1.5em,itemsep=2pt,topsep=4pt}
\usepackage[hidelinks]{hyperref}
\usepackage{bookmark}
\renewcommand{\topfraction}{0.9}
\renewcommand{\bottomfraction}{0.8}
\renewcommand{\textfraction}{0.07}
\renewcommand{\floatpagefraction}{0.75}
\setcounter{topnumber}{3}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{4}
\setlength{\textfloatsep}{12pt plus 2pt minus 2pt}
\setlength{\floatsep}{10pt plus 2pt minus 2pt}
\setlength{\intextsep}{10pt plus 2pt minus 2pt}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\renewcommand{\arraystretch}{1.12}
\setlength{\tabcolsep}{5pt}
\setcounter{tocdepth}{2}
\usepackage{tocloft}
\setlength{\cftbeforesecskip}{3pt}
\setlength{\cftbeforesubsecskip}{0pt}
\renewcommand{\cftsecfont}{\bfseries}
\makeatletter
\setlength{\@fptop}{0pt}
\setlength{\@fpsep}{16pt plus 4pt}
\setlength{\@fpbot}{0pt plus 1fil}
\makeatother
\raggedbottom
\clubpenalty=10000
\widowpenalty=10000
\hypersetup{pdftitle={%s: %s},pdfauthor={%s}}
\begin{document}
\begin{center}
\vspace*{0.8cm}
{\LARGE\bfseries %s\par}
\vspace{0.4cm}
{\Large %s\par}
\vspace{1.0cm}
{\large %s\par}
\vspace{0.15cm}
{\large %s\par}
\vspace{0.15cm}
{\large %s\par}
\vspace{0.8cm}
\end{center}
''' % (title[0], title[1], title[2], title[0], title[1], title[2], title[3], title[4])
# abstract on its own page after the title page
txt = (preamble + txt + '\n\\end{document}\n').replace('Prof. Ilia', 'Prof.~Ilia')
with open(os.path.join(OUT, 'main.tex'), 'w', encoding='utf8') as f:
    f.write(txt)
print('labels', len(LABELS), 'refs', len(refs), 'missing', missing)
print('figures', len(os.listdir(os.path.join(OUT, 'figs'))))
