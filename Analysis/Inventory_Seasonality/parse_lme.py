import re,sys,pathlib,pandas as pd
H=pathlib.Path(__file__).parent; out={}
for f,n in(("Cu","Copper"),("Al","Aluminum"),("Pb","Lead"),("Zn","Zinc")):
    rows=[]
    for p in sorted((H/"raw/lme").glob(f+"_*.html")):
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>",p.read_text(encoding="utf-8",errors="replace"),flags=re.S):
            c=[re.sub(r"<[^>]+>|\s+"," ",x).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",tr,flags=re.S)]
            m=re.match(r"(\d+)\.\s*(\w+)\s+(\d{4})",c[0]) if len(c)>=4 else None
            if m: rows.append((pd.to_datetime(" ".join(m.groups())),c[3].replace(",","")))
    s=pd.DataFrame(rows,columns=["d","v"]); s["v"]=pd.to_numeric(s.v,errors="coerce"); s=s.dropna().drop_duplicates("d").set_index("d").v.sort_index()
    if f=="Cu":
        o=pd.read_csv(H/"copper_lme_stock_westmetall.csv",parse_dates=["date"]).set_index("date")["stock"].astype(str).str.replace(",","").pipe(pd.to_numeric,errors="coerce").dropna()
        both=pd.concat([o,s],axis=1,join="inner"); print("Cu overlap",len(both),"diff",(both.iloc[:,0]!=both.iloc[:,1]).sum()); s=s.combine_first(o)
    print(n,len(s),s.index[0].date(),s.index[-1].date(),s.min(),s.max(),"per yr",s.groupby(s.index.year).size().to_dict()); out[n]=s
pd.DataFrame(out).to_csv(H/"lme_stocks.csv")
