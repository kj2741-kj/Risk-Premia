p = "Analysis/_report_build/draft/build_docx.py"
s = open(p, encoding="utf-8").read()

old = '''    r = p.add_run("\\t" + text); r.font.name = "Cambria Math"; r.font.size = Pt(11)
    r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Cambria Math")
'''
new = '''    for part in re.split(r"(_\\{[^}]*\\})", "\\t" + text):
        if not part:
            continue
        sub = part.startswith("_{")
        r = p.add_run(part[2:-1] if sub else part); r.font.name = "Cambria Math"; r.font.size = Pt(11)
        r.font.subscript = sub
        r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Cambria Math")
'''
assert old in s
s = s.replace(old, new)

rep = {
    'signalₘ(t) = sign( ⅓ × Σₖ sign( MA(mₖ) − MA(nₖ) ) ),   k = 1, 2, 3': 'Mom(t) = sign( ⅓ × Σ_{k} sign( MA(m_{k}) − MA(n_{k}) ) ),   k = 1, 2, 3',
    's(t) = ( Fₐ(t) − F_b(t) ) / Fₐ(t)': 's(t) = ( F_{near}(t) − F_{far}(t) ) / F_{near}(t)',
    'signal_c(t) = sign( z_short(t) + z_long(t) )': 'Carry(t) = sign( z_{short}(t) + z_{long}(t) )',
    'signal_cm(t) = sign( Δs_short(t) + Δs_long(t) )': 'CM(t) = sign( Δs_{short}(t) + Δs_{long}(t) )',
    'd(t) = ( P_V(t) − MA₁₂₆₀(P_V)(t) ) / MA₁₂₆₀(P_V)(t),': 'd(t) = ( P_{V}(t) − MA_{1260}(t) ) / MA_{1260}(t),',
    'signal_sk(t) = − sign( SK(t) ),': 'Skew(t) = − sign( SK(t) ),',
    'rₚ(t) = rₚ,gross(t) − (1/C) × Σᵢ [ k × Qᵢ(t) + Iᵢ(t) ]': 'r_{p}(t) = r_{p,gross}(t) − (1/C) × Σ_{i} [ k × Q_{i}(t) + I_{i}(t) ]',
    'Let P_V(t) be its price and MA₁₂₆₀ its': 'Let P(V,t) be its price and MA(1260) its',
    '["P_V(t), d(t)"': '["P(V,t), d(t)"',
    '["MA₁₂₆₀", "1,260': '["MA(1260)", "1,260',
    'Fₐ(t), F_b(t)': 'F(near,t), F(far,t)',
    "{fn:impact}{fn:almgren}": "{fn:impact}",
}
for a, b in rep.items():
    assert a in s, a[:50]
    s = s.replace(a, b)

# merge the Almgren note into the impact footnote
i = s.index('    "almgren":'); j = s.index("\n", i)
s = s[:i] + s[j + 1:]
a = 'Cambridge University Press.",'
assert a in s
s = s.replace(a, 'Cambridge University Press. Almgren, R., Thum, C., Hauptmann, E. and Li, H. (2005), “Direct Estimation of Equity Market Impact”, *Risk* 18(7), 57–62, estimate an exponent of 3/5 for equities; the square root is used here as the simplest widely used form, not as an estimate for commodity swaps.",', 1)

# heading fonts: drop theme font attributes
old = 'h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)'
assert old in s
s = s.replace(old, '''rf = h.element.rPr.rFonts
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT)''')
open(p, "w", encoding="utf-8").write(s)
print("patched")
