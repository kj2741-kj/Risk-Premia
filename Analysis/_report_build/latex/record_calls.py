"""Run every section builder of the full report (same order, REFS and renumbering as assemble_report.py) and record each
helper call (P, H1, H2, BUL, EQ, TABLE, CAP, NOTE, FIG, bookmark) instead of writing Word. Used by build_latex.py.
Run from the repo root."""
import re, json, sys
D = "Analysis/_report_build/draft"
A_SRC = open(f"{D}/assemble_report.py", encoding="utf-8").read()
A_SRC = A_SRC[:A_SRC.index("ORDER = [")]
NS = {"__name__": "assemble_head"}
exec(compile(A_SRC, "assemble_head", "exec"), NS)          # G, RN, RN_HEAD, REFS, SHORT (writes nothing to disk)
G, RN, RN_HEAD, REFS, SHORT = NS["G"], NS["RN"], NS["RN_HEAD"], NS["REFS"], NS["SHORT"]
ORDER = re.search(r"ORDER = (\[.*?\])", open(f"{D}/assemble_report.py", encoding="utf-8").read()).group(1)
ORDER = eval(ORDER)
CALLS = []


class Par:                      # stand-in for a python-docx paragraph returned by CAP / P
    def __init__(self, i): self.i = i


def rec(kind, **kw):
    CALLS.append(dict(kind=kind, **kw)); return Par(len(CALLS) - 1)


G["P"] = lambda text, align=None, after=None, keep=False: rec("P", text=RN(text), align=align)
G["BUL"] = lambda text: rec("BUL", text=RN(text))
G["H1"] = lambda t: rec("H1", text=RN_HEAD(t))
G["H2"] = lambda t: rec("H2", text=RN_HEAD(t))
G["CAP"] = lambda label, text: rec("CAP", label=RN(label), text=RN(text))
G["NOTE"] = lambda text: rec("NOTE", text=RN(text))
G["FIG"] = lambda path, width=6.3: rec("FIG", path=path, width=width)


def EQ(text, label=True):
    if label:
        G["EQN"][0] += 1
    return rec("EQ", text=text, n=G["EQN"][0] if label else None)


G["EQ"] = EQ


def TABLE(rows, widths, aligns=None, size=9.5, header=True, bold_first_col=False):
    return rec("TABLE", rows=[[RN(str(c)) for c in r] for r in rows], widths=list(widths), aligns=aligns, size=size, header=header, bold_first_col=bold_first_col)


G["TABLE"] = TABLE
G["BOOKMARK"] = lambda par, name: CALLS[par.i].__setitem__("bookmark", name)

for fn in ORDER:
    s = open(f"{D}/{fn}", encoding="utf-8").read()
    for old, new in REFS.get(fn, []):
        assert s.count(old) == 1, (fn, old, s.count(old))
        s = s.replace(old, new)
    s = s.replace('g = {}\nexec(compile(head, "head", "exec"), g)', "g = __G__")
    s = s.replace('exec(compile(tail, "tail", "exec"), g)', "pass")
    s = re.sub(r'g\["OUTFILE"\] = .*\n', "", s)
    s = s.replace('g["EQN"][0] = 12', "pass")
    s = s.replace("def bookmark(par, name):\n", "def bookmark(par, name):\n    return __G__['BOOKMARK'](par, name)\n")
    assert "g = __G__" in s, fn
    if fn == ORDER[1]:
        G["SRC"].update(SHORT)
    exec(compile(s, fn, "exec"), {"__name__": "section", "__G__": G})
    if fn == ORDER[1]:
        G["SRC"].update(SHORT)
    CALLS.append(dict(kind="END_FILE", file=fn))
SRC = dict(G["SRC"])
SRC = {k: NS["CITE"](RN(v)) for k, v in SRC.items()}

if __name__ == "__main__":
    json.dump(dict(calls=CALLS, src=SRC), open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    print(Counter(c["kind"] for c in CALLS))
