"""Collects results for the document, part 1 (paper groups)."""
from p_groups import *
J={}; f2=lambda v:float(v)
cl=lambda y,X,m:sm.OLS(y,X).fit(cov_type="cluster",cov_kwds={"groups":m.astype(str).astype("category").cat.codes})
def avg(ps,fn,mode):
    D=pd.concat([fn(p) for p in ps],axis=1); return D.mean(axis=1) if mode=="avail" else D.dropna().mean(axis=1) if mode=="common" else D.fillna(0).sum(axis=1)/len(ps)
one=lambda s:(lambda p:(C[p]["P"][s] if s!="All five" else C[p]["P"].mean(axis=1))*C[p]["r"])
J["rv"]={n:[100*np.expm1(252*L.mean()),100*np.expm1(L).std()*252**.5,T(L)] for n,ps in GP.items() if (L:=comb([one("All five")(p) for p in ps])) is not None}; print(J["rv"])
for md in(): print(md,{n:(round(shp(L),3),round(100*np.expm1(252*L.mean()),2),round(100*np.expm1(L).std()*252**.5,2)) for n,ps in GP.items() if (L:=avg(ps,one("All five"),md)) is not None})
J["sharpe"]={n:{s:f2(shp(comb([one(s)(p) for p in ps]))) for s in SIG+["All five"]} for n,ps in GP.items()}
# test A, every product with stocks
A_={}
def tA(p,x,sl,L):
    z=pd.concat([sl,x],axis=1,keys="yx").dropna().loc["2012":]; f=nw(z.y,sm.add_constant(z.x),L); d=z.diff().dropna(); fd=nw(d.y,sm.add_constant(d.x),L); return dict(n=len(z),r=f2(z.corr().iloc[0,1]),t=f2(f.tvalues[1]),low=f2(z.y[z.x<0].mean()),high=f2(z.y[z.x>0].mean()),dr=f2(d.corr().iloc[0,1]),dt=f2(fd.tvalues[1]),first=str(z.index[0]),last=str(z.index[-1]))
for p in ST:
    s=last(C[p]["slope"]); x=dev(ST[p]); A_[p]=tA(p,x,s,12); z=pd.concat([s,x.shift(2)],axis=1,keys="yx").dropna().loc["2012":]; A_[p]["r2"]=f2(z.corr().iloc[0,1]); A_[p]["t2"]=f2(nw(z.y,sm.add_constant(z.x),12).tvalues[1])
for p in QX: s=last(C[p]["slope"]); x=QX[p]; y=pd.Series([s.get(pd.Period(d,"M"),np.nan) for d in x.index],index=pd.PeriodIndex(x.index,freq="M")); A_[p]=tA(p,pd.Series(x.values,index=y.index),y,4)
J["A"]=A_
def row(D): return dict(w=f2(D.w.sum()),tw=f2(T(D.w)),a=f2(D.a.sum()),ta=f2(T(D.a)),tg=f2(T(D.w-D.a)),s=str(D.index[0].date()),e=str(D.index[-1].date()))
B={}
for n,ps in GP.items():
    hp=[p for p in ps if has(p)]; b={"prod":hp,"miss":[p for p in ps if not has(p)],"curve_all":row(grp([split(p,st_curve(p,C[p]["r"].index)) for p in ps]))}
    for m in("orig","A","B"): b[m]=row(grp([split(p,st_s(p,m)) for p in hp]))
    F=grp([split(p,st_s(p,"A")) for p in hp]); b["A_ex2020"]=row(F[F.index.year!=2020]); b["A_ex2122"]=row(F[~F.index.year.isin([2021,2022])]); b["curve"]=row(grp([split(p,st_curve(p,C[p]["r"].index))[lambda d,p=p:st_s(p,"A").reindex(d.index).notna()] for p in hp]))
    b["cells"]={}; G_=[]
    for p in hp:
        r=C[p]["r"]; W=C[p]["P"]; cs=st_curve(p,r.index); xs=st_s(p,"A"); ok=xs.notna()&cs.notna(); o=pd.DataFrame({f"{i}{j}":W.where(np.sign(W).mul(cs,axis=0)==i,0).where(np.sign(W).mul(xs,axis=0)==j,0).mean(axis=1) for i in(1,-1) for j in(1,-1)}); G_.append((o.mul(r,axis=0)[ok],o.abs()[ok]))
    ix=sorted(set().union(*[q[0].index for q in G_])); R_=sum(q[0].reindex(ix).fillna(0) for q in G_)/len(G_); E_=sum(q[1].reindex(ix).fillna(0) for q in G_)/len(G_)
    for k in R_: b["cells"][k]=[f2(R_[k].sum()),f2(1e4*R_[k].sum()/E_[k].sum()),f2(100*E_[k].sum()/E_.sum().sum())]
    b["cells_t"]=f2(T(R_["11"]-E_["11"].sum()/E_["1-1"].sum()*R_["1-1"]))
    D=[]
    for p in hp:
        r=C[p]["r"]; mr=r.groupby(r.index.to_period("M")).sum(); s=last(C[p]["slope"]); sg=(C[p]["P"].mean(axis=1)*r); sg=sg.groupby(sg.index.to_period("M")).sum(); x=(QX[p].groupby(QX[p].index.to_period("M")).last().reindex(pd.period_range("2011-03","2026-12",freq="M")).ffill(limit=3).dropna() if p in QX else dev(ST[p])); D+=[(p,q,s[q-1],-x[q-1],100*mr[q],100*sg[q]) for q in mr.index if q-1 in s.index and q-1 in x.index]
    D=pd.DataFrame(D,columns=list("pmcxys")); D["q"]=D.groupby("p").x.transform(lambda v:pd.qcut(-v,5,labels=False)+1); k=pd.get_dummies(D.q).astype(float); f=cl(D.s,k,D.m); h=np.array([1,-1/3,-1/3,-1/3,0]); b["fifth"]=[f2(v) for v in f.params]; b["fifth_t"]=f2(h@f.params/np.sqrt(h@f.cov_params()@h))
    D.y-=D.groupby("p").y.transform("mean")
    for c in "cx": D[c]=D.groupby("p")[c].transform(lambda v:(v-v.mean())/v.std())
    f=cl(D.y,D[["c","x"]],D.m); b["reg"]=dict(n=len(D),c=f2(f.params.c),tc=f2(f.tvalues.c),x=f2(f.params.x),tx=f2(f.tvalues.x)); e=D[~D.m.dt.year.isin([2021,2022])]; f=cl(e.y,e[["c","x"]],e.m); b["reg2122"]=dict(x=f2(f.params.x),tx=f2(f.tvalues.x)); B[n]=b
for p in("TTF","UKGas","NatGas"): B[p]={m:row(split(p,st_s(p,m))) for m in("orig","A","B")}; F=split(p,st_s(p,"A")); B[p]["A_ex2122"]=row(F[~F.index.year.isin([2021,2022])])
J["B"]=B
# spline for all monthly products
S={}
for p in ST:
    x=dev(ST[p]); z=pd.concat([last(C[p]["slope"]),x],axis=1,keys="yx").dropna().loc["2012":]; u=z.x/z.x.std(); M=np.column_stack([(z.index.month==k).astype(float) for k in range(1,13)]+[u,u**2,u**3,np.where(u>0,u**3,0)]); f=nw(z.y,M,12); G=lambda v:np.r_[np.zeros(12),1,2*v,3*v*v,3*v*v if v>0 else 0]; lo,md=G(u.quantile(.1)),G(u.median()); d=lo-md; S[p]=[f2(lo@f.params),f2(md@f.params),f2(d@f.params/np.sqrt(d@f.cov_params()@d))]
J["spline"]=S
def pan(ps):
    D=[]
    for p in ps:
        r=C[p]["r"]; m=r.groupby(r.index.to_period("M")).sum(); ds=last(C[p]["slope"]).diff(); D+=[(p,q,m[q],m[q-1],ds[q-1]) for q in m.index[1:] if q-1 in ds.index and np.isfinite(ds[q-1])]
    D=pd.DataFrame(D,columns=["p","m","y","r1","dc"])
    for k in("y","r1","dc"): D[k]=D.groupby("p")[k].transform(lambda v:(v-v.mean())/v.std())
    return D
X={n:pan(ps) for n,ps in GP.items()}; K={}
for n,D in X.items():
    K[n]={k:[f2(f.params[k]),f2(f.tvalues[k])] for k in("r1","dc") if (f:=cl(D.y,D[[k]],D.m))}
    if n!="Agriculture":
        Z_=pd.concat([D.assign(e=1.0),X["Agriculture"].assign(e=0.0)],ignore_index=True)
        for k in("r1","dc"): Z_["i"]=Z_[k]*Z_.e; f=cl(Z_.y,Z_[[k,"i"]],Z_.m); K[n]["d_"+k]=[f2(f.params.i),f2(f.tvalues.i)]
J["persist"]=K; print(K)
a,b=[comb([one("All five")(p) for p in GP[n]]) for n in("Energy","Agriculture")]; z=pd.concat([a/a.std(),b/b.std()],axis=1).dropna(); J["e_minus_a"]=f2(T(z.iloc[:,0]-z.iloc[:,1]))
json.dump(J,open(I/"res1.json","w"),indent=1)
print({p:[round(v,1) for v in S[p]] for p in S}); print({n:([round(v,2) for v in B[n]["fifth"]],round(B[n]["fifth_t"],2)) for n in GP}); print("reg ex21-22",{n:B[n]["reg2122"] for n in GP}); print({p:{k:round(v,2) for k,v in A_[p].items() if k in("r","t","r2","t2","dr")} for p in A_})
