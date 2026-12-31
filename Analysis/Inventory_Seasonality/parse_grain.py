"""US stocks in all positions, 1,000 bushels, by quarter. Takes the summary table of each release; keeps the FIRST published value and its release month."""
import re,pathlib,pandas as pd
H=pathlib.Path(__file__).parent; rows=[]; bad=[]
MO={"March":3,"June":6,"September":9,"December":12}
for f in sorted((H/"raw/grain").glob("*.txt")):
    t=f.read_text(encoding="latin-1"); m=re.search(r"Released\s+(\w+ \d+, *\d{4})",t)
    if not m: bad.append(f.name); continue
    rel=pd.to_datetime(m[1]); got=0
    i=t.find("Stocks by Position and Month"); 
    for h in re.finditer(r"Total all",t):
        blk=t[h.start()-700:h.start()+6000]; blk=blk if 'Metric' not in blk[:700] else ''; yrs=re.findall(r":\s+((?:19|20)\d\d)\s+:\s+((?:19|20)\d\d)",blk)
        if not yrs: continue
        y=[int(x) for x in yrs[0]]; crop=None
        for l in blk.split("\n"):
            if "Metric" in l: break
            c=re.match(r"\s*([A-Z][^:.]*?)\s*(?:\d/)?\s*:\s*$",l)
            if c: k=c[1].strip().lower(); crop="Corn" if k=="corn" else "Wheat" if k=="all wheat" else "Soybean" if k.startswith("soybean") else None
            q=re.match(r"\s*(March|June|September|December) 1\s*[.\s]*(?:\d/)?\s*:(.*)",l)
            if q and crop:
                n=[int(x.replace(",","")) for x in re.findall(r"\d[\d,]*",q[2])]
                if len(n) in(3,6):
                    for k,yy in enumerate(y[:len(n)//3]): rows.append((crop,pd.Timestamp(yy,MO[q[1]],1),n[3*k+2],rel,abs(n[3*k]+n[3*k+1]-n[3*k+2]))); got+=1
        if got: break
    if not got: bad.append(f.name+" "+str(rel.date()))
d=pd.DataFrame(rows,columns=["crop","date","v","rel","gap"]); print("no table:",bad); print("on+off farm = total fails:",(d.gap>5).sum(),"of",len(d))
d=d.sort_values("rel",kind="stable").drop_duplicates(["crop","date"]); d.to_csv(H/"grain_stocks.csv",index=False)
for c,g in d.groupby("crop"):
    g=g.set_index("date").sort_index(); e=pd.date_range("2006-03-01",g.index[-1],freq="QS-MAR"); print(c,len(g),g.index[0].date(),g.index[-1].date(),"missing",[str(x.date()) for x in e if x not in g.index],"first-print lag days",int((g.rel-g.index).dt.days.loc["2012":].median()))
print(d[d.crop=="Corn"].sort_values("date").tail(5).to_string())

for c,(lo,hi) in dict(Corn=(.7e6,14e6),Wheat=(.3e6,2.8e6),Soybean=(.08e6,3.9e6)).items(): q=d[d.crop==c]; print(c,"outside plausible bushel range:",q[(q.v<lo)|(q.v>hi)][["date","v"]].values.tolist())
