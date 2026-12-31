"""LME stocks from the Westmetall public tables, one page a second. Copper to 2026-07-08 comes from the file already in data/."""
import re,sys,time,urllib.request,pathlib
O=pathlib.Path(sys.argv[1]); 
for f in ("Al","Pb","Zn","Cu"):
    for y in (range(2008,2027) if f!="Cu" else (2026,)):
        p=O/f"{f}_{y}.html"
        if p.exists(): continue
        u=f"https://www.westmetall.com/en/markdaten.php?action=table&field=LME_{f}_cash&year={y}"
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-script"}),timeout=30) as r: p.write_bytes(r.read())
        time.sleep(1)
print(len(list(O.glob("*.html"))))
