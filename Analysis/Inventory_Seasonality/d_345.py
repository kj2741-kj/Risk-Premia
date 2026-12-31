from d_base import *
W=pd.read_csv(I/"eia_weekly_crude.csv",index_col=0,parse_dates=True)
def wdev(s,k=5,mn=2):
    l=np.log(s.dropna()); l=l[~l.index.duplicated()]; o={}
    for d in l.index:
        h=[l.iloc[j] for y in range(1,k+1) if abs((l.index[(j:=l.index.get_indexer([d-pd.Timedelta(days=364*y+(y+1)//4*0)],method="nearest")[0])]-(d-pd.Timedelta(days=364*y))).days)<=3]
        if len(h)>=mn: o[d]=l[d]-np.mean(h)
    return pd.Series(o)
print("T3/T5 WTI weekly")
for nm in("stocks","cushing"):
    x=wdev(W[nm]); s=C["WTI"]["slope"]; k=s.reindex(s.index.union(x.index)).ffill().reindex(x.index); A("WTI weekly "+nm,k,x,52)
    av=pd.Series(x.values,index=x.index+pd.Timedelta(days=6)); ix=C["WTI"]["r"].index; st=-np.sign(av.reindex(av.index.union(ix)).ffill().shift(1).reindex(ix)); st=st[st.index<=x.index[-1]+pd.Timedelta(days=12)].reindex(ix); D=split("WTI",st); show("  by "+nm,D); show("  by "+nm+" ex2020",D[D.index.year!=2020]); show("  2026",D.loc["2026":]); 
D=split("WTI",st_curve("WTI",C["WTI"]["r"].index)); show("  by curve",D); show("  by curve ex2020",D[D.index.year!=2020]); show("  by curve 2026",D.loc["2026":])
print("\nT4 days of supply (trailing 12-month use + exports)")
E=eia; use={"WTI":E("MCRRIUS2")+E("MCREXUS2"),"RBOB":E("MGFUPUS2")+E("MGFEXUS2"),"HeatingOil":E("MDIUPUS2")+E("MDIEXUS2"),"NatGas":(E("N9140US2")+E("N9130US2"))/30.4,"Ethane":E("M_EPLLEA_VPP_NUS_MBBLD").add(E("M_EPLLEA_EEX_NUS-Z00_2"),fill_value=0),"Propane":E("M_EPLLPA_VPP_NUS_MBBLD")+E("MPAEX_NUS-Z00_2"),"Butane":E("M_EPLLBAN_VPP_NUS_MBBLD")+E("MBUEX_NUS-Z00_2"),"NatGasoline":E("M_EPLLNG_VPP_NUS_MBBLD")+E("M_EPLLNG_EEX_NUS-Z00_MBBLD")}
DS={}
for p in US8:
    u=use[p].reindex(INV[p].index).rolling(12).mean(); d=(INV[p]/u).dropna(); DS[p]=d; y=lambda t:d.get(pd.Period(t),np.nan); print(f"{p:12s} days of supply Mar-2012 {y('2012-03'):6.1f}  Mar-2019 {y('2019-03'):6.1f}  Mar-2026 {y('2026-03'):6.1f}  use {u.min():.0f}-{u.max():.0f}")
for p in US8: A(p+" days",last(C[p]["slope"]),dev(DS[p]))
for nm,ps in(("Petroleum",PET),("NGL",NGL),("US energy (8)",US8),*[(p,[p]) for p in US8]):
    F=grp([split(p,-st_month(dev(DS[p]),C[p]["r"].index)) for p in ps]); show(nm+" days",F)
    if len(ps)>1: show(nm+" days ex2020",F[F.index.year!=2020])
print("\nT5 other locations")
Q=pd.read_csv(I/"eurostat.csv",index_col=0); Q.index=pd.PeriodIndex(Q.index,freq="M"); q=lambda k:Q[k].dropna()
for p,k in(("SingaporeGasoil","gasoil_NL_STKCL_NAT"),("SingaporeGasoil","gasoil_EU27_2020_STKCL_NAT"),("Brent","crude_EU27_2020_STKCL_NAT"),("Brent","crude_NL_STKCL_NAT"),("TTF","gas_EU27_2020"),("TTF","gas_NL"),("TTF","gas_DE"),("UKGas","gas_UK"),("UKGas","gas_EU27_2020"),("WTI","cush")):
    if p not in C: print("no",p,list(C)); continue
    v=eia("MCRST_YCUOK_1") if k=="cush" else q(k); x=dev(v); A(p+" "+k[:18],last(C[p]["slope"]),x); F=split(p,-st_month(x,C[p]["r"].index)); show("   by stocks",F); G_=split(p,st_curve(p,C[p]["r"].index)); show("   by curve same days",G_.reindex(F.index))
