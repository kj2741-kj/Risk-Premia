"""S8: winter heating. Rules in SPEC_deeper_1231.md."""
import re; src=open("p_season.py",encoding="utf-8").read(); exec(src[:src.index("print(\"S1 share")].replace('from p_groups import *','from p_groups import *')); exec(src[src.index("def desea"):src.index("print(\"\\ncheck")]); from scipy.stats import spearmanr
HEAT=["Propane","NatGas","TTF","UKGas","HeatingOil"]; OTH=["WTI","Brent","RBOB","Ethane","Butane","NatGasoline"]; WIN=[11,12,1,2,3]
def sr1(D): return np.expm1(252*D.mean())/(np.expm1(D).std()*252**.5)
# HDD
u=[]
for y in range(2006,2027):
    L=[l for l in open(I/f"hdd/{y}.txt") if "|" in l]; h=L[0].strip().split("|"); c=[l for l in L if l.startswith("CONUS")][0].strip().split("|"); k=[(a,float(b)) for a,b in zip(h[1:],c[1:]) if a.strip() and b.strip()]; u.append(pd.Series(dict(k)))
u=pd.concat(u); u.index=pd.to_datetime(u.index); u=u.where(u>-900); US=u.groupby(u.index.to_period("M")).agg(["sum","count"]); print("US days per month min",US["count"].min(),"to",u.index[-1].date()); US=US[US["count"]>=27]["sum"]
e=json.load(open(I/"hdd_eu.json")); t=list(e["dimension"]["time"]["category"]["index"]); DE=pd.Series([e["value"].get(str(i),np.nan) for i in range(len(t))],index=pd.PeriodIndex(t,freq="M")).dropna()
def anom(s): return pd.Series({q:s[q]-np.mean(h) for q in s.index if len(h:=[s[q-12*j] for j in range(1,6) if q-12*j in s.index])>=2})
AN={p:anom(DE if p in("TTF","UKGas") else US) for p in HEAT+OTH}; print("winter HDD, US",US.groupby([US.index.year+(US.index.month>=11)]).sum().loc[2013:2026].round(0).astype(int).to_dict())
# H1/H2
OUTJ={"H1":{},"H2":{},"H3":{},"H4":{}}; RAW={};SF={};G={}
for p in HEAT+OTH:
    r=C[p]["r"]; o=C[p]["P"][["Carry","CarryMom"]]; d=pd.concat([at(p,sig(p,desea,w),2) for w in("Carry","CarryMom")],axis=1); ok=d.notna().all(axis=1); RAW[p]=(o.mean(axis=1)*r)[ok]; SF[p]=(d.mean(axis=1)*r)[ok]; G[p]=RAW[p]-SF[p]
print("\nH1/H2 by product: seasonal share short pair; Sharpe of Carry+Carry-Mom raw, season free; seasonal gain bp/day winter, summer (t)")
for p in HEAT+OTH:
    w=G[p].index.month.isin(WIN); OUTJ["H1"][p]=[float(v) for v in(100*share(last(base(CV[p]["curve"],*pairs(p)[0])).loc["2012":]),sr1(RAW[p]),sr1(SF[p]),1e4*G[p][w].mean(),T(G[p][w]),1e4*G[p][~w].mean(),T(G[p][~w]))]; print(f"{p:12s} {100*share(last(base(CV[p]['curve'],*pairs(p)[0])).loc['2012':]):4.0f}%  {sr1(RAW[p]):5.2f} -> {sr1(SF[p]):5.2f} | winter {1e4*G[p][w].mean():5.1f} (t {T(G[p][w]):5.2f}) summer {1e4*G[p][~w].mean():5.1f} (t {T(G[p][~w]):5.2f})")
def did(A,B,lab):
    a,b=comb([G[p] for p in A]),comb([G[p] for p in B]); z=pd.concat([a,b],axis=1,keys="ab").dropna(); y=1e4*(z.a-z.b); w=y.index.month.isin(WIN)*1.0; f=sm.OLS(y,np.column_stack([np.ones(len(y)),w])).fit(cov_type="HAC",cov_kwds={"maxlags":21})
    OUTJ["H2"][lab.strip()]=[float(v) for v in(1e4*z.a[w==1].mean(),1e4*z.a[w==0].mean(),1e4*z.b[w==1].mean(),1e4*z.b[w==0].mean(),np.asarray(f.params)[1],np.asarray(f.tvalues)[1])]
    q=lambda s:f"{1e4*s[w==1].mean():5.1f}/{1e4*s[w==0].mean():5.1f}"; print(f"{lab}: heating winter/summer {q(z.a)} other {q(z.b)} | gap overall {y.mean():.1f} (t {T(y):.2f}) | DIFF-IN-DIFF {f.params.iloc[1] if hasattr(f.params,'iloc') else f.params[1]:.1f} bp (t {f.tvalues.iloc[1] if hasattr(f.tvalues,'iloc') else f.tvalues[1]:.2f}) n {len(y)} from {y.index[0].date()}")
did(HEAT,OTH,"\nH2 primary"); did(["Propane","NatGas","HeatingOil"],OTH,"H2 US only"); did(["Propane","NatGas"],OTH,"H2 Propane+US gas"); did(HEAT,["WTI","Brent","RBOB"],"H2 other=petroleum only")
print("five-signal Sharpe winter/summer:",{n:tuple(round(sr1(D[m]),2) for m in(D.index.month.isin(WIN),~D.index.month.isin(WIN))) for n,ps in(("heating",HEAT),("other",OTH),("NGL",NGL),("Gas&Em",GP["Gas and Emissions"])) for D in [comb([C[p]["P"].mean(axis=1)*C[p]["r"] for p in ps])]})
# H3
def pan(ps):
    D=[]
    for p in ps:
        c=CV[p]["curve"]; pr=pairs(p); sh,lo=[last(100*base(c,*k)) for k in(pr[0],pr[-1])]; x=100*dev(ST[p]); r=C[p]["r"]; mr=100*r.groupby(r.index.to_period("M")).sum(); sg=100*(C[p]["P"][["Carry","CarryMom"]].mean(axis=1)*r); sg=sg.groupby(sg.index.to_period("M")).sum()
        for q in AN[p].index:
            if q.month in WIN and q>=pd.Period("2012-01","M"): D.append((p,q,AN[p][q],x.get(q,np.nan)-x.get(q-1,np.nan),sh.get(q,np.nan)-sh.get(q-1,np.nan),lo.get(q,np.nan)-lo.get(q-1,np.nan),mr.get(q,np.nan),sg.get(q,np.nan),sg.get(q+1,np.nan)))
    D=pd.DataFrame(D,columns=["p","m","h","stocks","short","long","price","signal","signal_next"]); 
    for k in D.columns[2:]: D[k]=D.groupby("p")[k].transform(lambda v:(v-v.mean())/v.std())
    return D
print("\nH3 colder winter month (+1 s.d. HDD), effect in s.d., t clustered by month"); H,O_=pan(HEAT),pan(OTH)
def cl(y,X,m): return sm.OLS(y,X).fit(cov_type="cluster",cov_kwds={"groups":m.astype(str).astype("category").cat.codes})
for k in H.columns[3:]:
    a=[ (f.params.h,f.tvalues.h,len(z)) for z in(H[["h",k,"m"]].dropna(),O_[["h",k,"m"]].dropna()) for f in [cl(z[k],z[["h"]],z.m)]]; z=pd.concat([H.assign(e=1.),O_.assign(e=0.)],ignore_index=True)[["h",k,"m","e"]].dropna(); z["i"]=z.h*z.e; f=cl(z[k],z[["h","i"]],z.m); OUTJ["H3"][k]=[float(v) for v in(a[0][0],a[0][1],a[1][0],a[1][1],f.tvalues.i)]+[int(a[0][2]),int(a[1][2])]; print(f"{k:12s} heating {a[0][0]:5.2f} (t {a[0][1]:5.2f}, n {a[0][2]}) other {a[1][0]:5.2f} (t {a[1][1]:5.2f}, n {a[1][2]}) difference t {f.tvalues.i:5.2f}")
for p in HEAT: z=H[H.p==p]; print("  ",p,{k:round(z.h.corr(z[k]),2) for k in H.columns[3:]})
# H4
print("\nH4 winters: seasonal gain v cold"); W=[]
for p in HEAT:
    a=AN[p]; g_=G[p]; 
    for y in range(2012,2027):
        ms=[pd.Period(f"{y-1}-11","M"),pd.Period(f"{y-1}-12","M")]+[pd.Period(f"{y}-0{k}","M") for k in(1,2,3)]
        if all(q in a.index for q in ms) and (g_.index.to_period("M").isin(ms)).sum()>90: W.append((p,y,sum(a[q] for q in ms),100*g_[g_.index.to_period("M").isin(ms)].sum(),100*RAW[p][g_.index.to_period("M").isin(ms)].sum()))
W=pd.DataFrame(W,columns=["p","y","cold","gain","ret"]); 
for p in HEAT: z=W[W.p==p]; OUTJ["H4"][p]=[len(z)]+[float(v) for v in spearmanr(z.cold,z.gain)]; print("  ",p,len(z),"winters; rank corr cold v gain",round(spearmanr(z.cold,z.gain)[0],2),"cold v Carry return",round(spearmanr(z.cold,z.ret)[0],2))
A=W.assign(cold=W.cold/W.groupby("p").cold.transform("std")).groupby("y")[["cold","gain","ret"]].mean(); print("average",len(A),"gain rho,p",[round(v,2) for v in spearmanr(A.cold,A.gain)],"ret",[round(v,2) for v in spearmanr(A.cold,A.ret)])

OUTJ["H4"]["avg"]=[len(A)]+[float(v) for v in spearmanr(A.cold,A.gain)]; json.dump(OUTJ,open(I/"res_heat.json","w"),indent=1)
