"""All results on the PAPER's groups."""
from d_base import *
GP={"Energy":["WTI","Brent","RBOB","HeatingOil","NatGas"],"Base Metals":BM,"Precious Metals":["Gold","Silver","Platinum","Palladium"],"Agriculture":["Corn","Wheat","Soybean","Sugar","Coffee","LiveCattle"],"Petroleum":["WTI","Brent","RBOB","HeatingOil","SingaporeGasoil"],"Gas and Emissions":["NatGas","TTF","UKGas","EUA"],"NGL":NGL}
Q=pd.read_csv(I/"eurostat.csv",index_col=0); Q.index=pd.PeriodIndex(Q.index,freq="M"); ST={**INV,"TTF":Q.gas_DE.dropna(),"UKGas":Q.gas_DE.dropna(),"SingaporeGasoil":Q.gasoil_NL_STKCL_NAT.dropna(),"Brent":Q.crude_EU27_2020_STKCL_NAT.dropna()}
g=pd.read_csv(I/"grain_stocks.csv",parse_dates=["date","rel"]); QX={}
for p in("Corn","Wheat","Soybean"):
    q=g[g.crop==p].sort_values("date"); l=pd.Series(np.log(q.v.values),index=pd.PeriodIndex(q.date,freq="M")); x=pd.Series({k:l[k]-np.mean(h) for k in l.index if len(h:=[l[k-12*j] for j in range(1,6) if k-12*j in l.index])>=2}); QX[p]=pd.Series(x.values,index=pd.DatetimeIndex(pd.Series(q.rel.values,index=l.index)[x.index].values))
def comb(L):   # the paper's rule: cumulative log return of each product read on common dates, then equal weight
    D=pd.concat([x.cumsum() for x in L],axis=1,join="inner"); return D.diff().fillna(D.iloc[:1]).mean(axis=1)
def shp(L): return float(np.expm1(252*L.mean())/(np.expm1(L).std()*252**.5))
def avail(p,mode):   # deviation of stocks indexed by the day it is usable
    if p in QX: return QX[p]
    x=dev(ST[p]); return pd.Series(x.values,index={"orig":(x.index+1).to_timestamp(),"A":(x.index+1).to_timestamp()+pd.Timedelta(days=9),"B":(x.index+3).to_timestamp()}[mode])
def st_s(p,mode="A"):
    a=avail(p,mode); ix=C[p]["r"].index; v=a.reindex(a.index.union(ix)).ffill(); v=(v.shift(1) if p in QX else v).reindex(ix); v[ix>a.index[-1]+pd.Timedelta(days=95 if p in QX else 31)]=np.nan; return -np.sign(v)
def has(p): return p in QX or p in ST
if __name__=="__main__":
    P=lambda ps:grp([pd.DataFrame({s:C[p]["P"][s]*C[p]["r"] for s in SIG}|{"All five":C[p]["P"].mean(axis=1)*C[p]["r"]}) for p in ps]); 
    def sr(ps,s):   # paper formula: r = position x log return; (exp(252 mean r)-1)/(sd(exp(r)-1) sqrt 252)
        L=P(ps)[s]; return L,np.expm1(252*L.mean())/(np.expm1(L).std()*252**.5)
    print("G1 Sharpe by signal, paper formula"); T1={}
    for n,ps in GP.items(): T1[n]={s:sr(ps,s)[1] for s in SIG+["All five"]}|{"ret%":100*np.expm1(252*sr(ps,"All five")[0].mean()),"vol%":100*np.expm1(sr(ps,"All five")[0]).std()*252**.5}
    T1=pd.DataFrame(T1).T; print(T1.round(2).to_string()); T1.to_csv(I/"g1_sharpe.csv")
    a=P(GP["Energy"])["All five"]; b=P(GP["Agriculture"])["All five"]; z=pd.concat([a/a.std(),b/b.std()],axis=1).dropna(); print("Energy minus Agriculture at equal risk t",round(T(z.iloc[:,0]-z.iloc[:,1]),2),"| t Agriculture",round(T(b),2),"t Energy",round(T(a),2))
    print("\nG2 agreement split, full sample curve (all products) and same-day curve v stocks"); out=[]
    for n,ps in GP.items():
        F=grp([split(p,st_curve(p,C[p]["r"].index)) for p in ps]); show(n+" CURVE all",F); hp=[p for p in ps if has(p)]; miss=[p for p in ps if not has(p)]
        if not hp: continue
        for m in("orig","A","B"):
            S_=grp([split(p,st_s(p,m)) for p in hp]); show(f"{n} STOCKS {m}",S_); out.append((n,m,S_.w.sum(),T(S_.w),S_.a.sum(),T(S_.a),T(S_.w-S_.a)))
            if m=="A": V=grp([split(p,st_curve(p,C[p]["r"].index))[lambda d,p=p:st_s(p,"A").reindex(d.index).notna()] for p in hp]); show(f"{n} CURVE same days",V); e=S_[S_.index.year!=2020]; show(f"{n} STOCKS A ex2020",e); out.append((n,"curve_same",V.w.sum(),T(V.w),V.a.sum(),T(V.a),T(V.w-V.a)))
        print("    no stock data:",miss)
    pd.DataFrame(out,columns=["g","m","w","tw","a","ta","tgap"]).to_csv(I/"g2_split.csv",index=False)
    print("\nG3 four cells, stocks version A")
    for n,ps in GP.items():
        hp=[p for p in ps if has(p)]
        if not hp: continue
        F=[]
        for p in hp:
            r=C[p]["r"]; W=C[p]["P"]; cs=st_curve(p,r.index); xs=st_s(p,"A"); ok=xs.notna()&cs.notna(); o=pd.DataFrame({(i,j):W.where(np.sign(W).mul(cs,axis=0)==i,0).where(np.sign(W).mul(xs,axis=0)==j,0).mean(axis=1) for i in(1,-1) for j in(1,-1)}); F.append((o.mul(r,axis=0)[ok],o.abs()[ok]))
        ix=sorted(set().union(*[f[0].index for f in F])); R_=sum(f[0].reindex(ix).fillna(0) for f in F)/len(F); E_=sum(f[1].reindex(ix).fillna(0) for f in F)/len(F); k=E_[(1,1)].sum()/E_[(1,-1)].sum(); print(f"{n:18s}"," | ".join(f"c{i:+d} s{j:+d}: {R_[(i,j)].sum():5.2f} {1e4*R_[(i,j)].sum()/E_[(i,j)].sum():5.1f}bp" for i,j in R_),"| stocks add given curve t %.2f"%T(R_[(1,1)]-k*R_[(1,-1)]))
    print("\nG4 regression next-month return on curve and scarcity; version A not needed at monthly grid: stocks of month t-1, curve of month t-1"); 
    def cl(y,X,m): return sm.OLS(y,X).fit(cov_type="cluster",cov_kwds={"groups":m.astype(str).astype("category").cat.codes})
    for n,ps in GP.items():
        D=[]
        for p in ps:
            if not has(p): continue
            r=C[p]["r"]; mr=r.groupby(r.index.to_period("M")).sum(); s=last(C[p]["slope"]); x=st_x=(QX[p].groupby(QX[p].index.to_period("M")).last().reindex(pd.period_range("2011-03","2026-12",freq="M")).ffill(limit=3).dropna() if p in QX else dev(ST[p]))
            D+=[(p,q,s[q-1],-x[q-1],100*mr[q]) for q in mr.index if q-1 in s.index and q-1 in x.index]
        if not D: continue
        D=pd.DataFrame(D,columns=list("pmcxy")); D.y-=D.groupby("p").y.transform("mean")
        for k in "cx": D[k]=D.groupby("p")[k].transform(lambda v:(v-v.mean())/v.std())
        f=cl(D.y,D[["c","x"]],D.m); print(f"{n:18s} n {len(D)} joint: curve {f.params.c:5.2f} (t {f.tvalues.c:5.2f}) scarcity {f.params.x:5.2f} (t {f.tvalues.x:5.2f}) corr {D.c.corr(D.x):.2f}")
    print("\nG5 persistence by paper group (next month, in own s.d.)"); 
    def pan(ps):
        D=[]
        for p in ps:
            r=C[p]["r"]; m=r.groupby(r.index.to_period("M")).sum(); s=last(C[p]["slope"]); ds=s.diff(); D+=[(p,q,m[q],m[q-1],ds[q-1]) for q in m.index[1:] if q-1 in ds.index and np.isfinite(ds[q-1])]
        D=pd.DataFrame(D,columns=["p","m","y","r1","dc"]); 
        for k in("y","r1","dc"): D[k]=D.groupby("p")[k].transform(lambda v:(v-v.mean())/v.std())
        return D
    X={n:pan(ps) for n,ps in GP.items()}
    for n,D in X.items(): print(f"{n:18s}"," ".join(f"{k}: {f.params[k]:6.3f} (t {f.tvalues[k]:5.2f}) n {len(D)}" for k in("r1","dc") if (f:=cl(D.y,D[[k]],D.m))))
    for n in("Energy","Petroleum","NGL"):
        D=pd.concat([X[n].assign(e=1.0),X["Agriculture"].assign(e=0.0)],ignore_index=True)
        for k in("r1","dc"): D["i"]=D[k]*D.e; f=cl(D.y,D[[k,"i"]],D.m); print(f"  {n} minus Agriculture {k}: {f.params.i:.3f} (t {f.tvalues.i:.2f})")

    print("\nG6 Gas and Emissions / Precious regression robustness")
    for n,cut in(("Gas and Emissions",[2021,2022]),("Gas and Emissions",[2020]),("Precious Metals",[2020])):
        D=[]
        for p in [q for q in GP[n] if has(q)]:
            r=C[p]["r"]; mr=r.groupby(r.index.to_period("M")).sum(); s=last(C[p]["slope"]); x=dev(ST[p]); D+=[(p,q,s[q-1],-x[q-1],100*mr[q]) for q in mr.index if q-1 in s.index and q-1 in x.index and q.year not in cut]
        D=pd.DataFrame(D,columns=list("pmcxy")); D.y-=D.groupby("p").y.transform("mean")
        for k in "cx": D[k]=D.groupby("p")[k].transform(lambda v:(v-v.mean())/v.std())
        f=cl(D.y,D[["c","x"]],D.m); print(n,"without",cut,f"n {len(D)} curve {f.params.c:.2f} (t {f.tvalues.c:.2f}) scarcity {f.params.x:.2f} (t {f.tvalues.x:.2f})")
    F=grp([split(p,st_s(p,"A")) for p in ("NatGas","TTF","UKGas")]); show("Gas STOCKS A ex 2021-22",F[~F.index.year.isin([2021,2022])])
