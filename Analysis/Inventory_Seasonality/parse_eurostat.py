import json,pathlib,itertools,pandas as pd
H=pathlib.Path(__file__).parent
def load(n):
    d=json.load(open(H/f"raw/eurostat/{n}.json",encoding="utf-8")); ks=d["id"]; cats=[sorted(d["dimension"][k]["category"]["index"],key=d["dimension"][k]["category"]["index"].get) for k in ks]; out=[]
    for i,v in d["value"].items():
        i=int(i); c=[]
        for s in reversed(d["size"]): c.append(i%s); i//=s
        out.append([cats[j][x] for j,x in enumerate(reversed(c))]+[v])
    return pd.DataFrame(out,columns=ks+["v"])
g=load("gas"); o=load("oil"); S={}
for geo in("EU27_2020","NL","DE","UK"): q=g[(g.stk_flow=="STKCL_NAT")&(g.unit=="TJ_GCV")&(g.geo==geo)].set_index("time").v; S["gas_"+geo]=q if len(q) else g[(g.stk_flow=="STKCL_NAT")&(g.unit=="MIO_M3")&(g.geo==geo)].set_index("time").v
for sc,nm in(("O4671XR5220B","gasoil"),("O4671","gasoilbio"),("O4100_TOT","crude")):
    for geo in("EU27_2020","NL"):
        for fl in("STKCL_NAT","STK_CL"): S[f"{nm}_{geo}_{fl}"]=o[(o.stk_flow==fl)&(o.siec==sc)&(o.geo==geo)].set_index("time").v
for k,v in S.items(): v=v.sort_index(); print(k,len(v),v.index[0] if len(v) else "",v.index[-1] if len(v) else "",v.tail(2).tolist())
pd.DataFrame(S).sort_index().to_csv(H/"eurostat.csv")
