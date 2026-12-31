import pickle,json,pathlib,numpy as np,pandas as pd,statsmodels.api as sm,warnings; warnings.filterwarnings("ignore")

I=pathlib.Path(__file__).resolve().parent; ROOT=I.parents[1]; META=json.load(open(I/"products.json"))
_D=pd.read_csv(I/"signals_returns.csv.gz",parse_dates=["date"],float_precision="round_trip").set_index("date"); C={}
for _p,_g in _D.groupby("product",sort=False):   # r = daily log return of the rolled F1 series, slope = 100*log(near/far) of the long pair, then the five positions
    C[_p]=dict(slope=_g["slope"].dropna().rename(None),r=_g["r"].dropna().rename(None),pair=tuple(META[_p]["pair"])); C[_p]["P"]=_g.loc[C[_p]["r"].index,["Momentum","Carry","CarryMom","Value","Skewness"]]
assert len(C)==27
_S=pd.read_csv(I/"stocks_monthly.csv",index_col=0); _S.index=pd.PeriodIndex(_S.index,freq="M"); INV={k:_S[k].dropna() for k in _S}; REP=json.load(open(I/"groups.json"))
def load_curves():
    """Futures curves of all products from data/Prices_1218 through the engine's own loaders (kept in curves_cache.pkl after the first run)."""
    import os,sys,importlib
    f=I/"curves_cache.pkl"
    if f.exists(): return pickle.load(open(f,"rb"))
    os.environ["RP_PRICES_DIR"]="Prices_1218"; w=os.getcwd(); os.chdir(ROOT); sys.path[:0]=[str(ROOT/x) for x in("research","research/configs","scripts")]; o={}
    for p,m in META.items(): M=importlib.import_module(m["module"]); cp=getattr(M,"carry_pairs",None); o[p]=dict(curve=M.load_curve(p),pairs=cp(p) if cp else None)
    os.chdir(w); pickle.dump(o,open(f,"wb")); return o
SIG=["Momentum","Carry","CarryMom","Value","Skewness"]
def eia(c):
    s=json.load(open(I/f"raw/dbnomics_eia/{c}.M.json",encoding="utf-8"))["series"]["docs"][0]; return pd.Series(pd.to_numeric(pd.Series(s["value"]),errors="coerce").values,index=pd.PeriodIndex(s["period"],freq="M")).dropna()
def dev(s,k=5,mn=2):
    l=np.log(s[s>0].astype(float)); return pd.Series({p:l[p]-np.mean(h) for p in l.index if len(h:=[l[p-12*j] for j in range(1,k+1) if p-12*j in l.index])>=mn})
last=lambda s:s.dropna().groupby(s.dropna().index.to_period("M")).last()
nw=lambda y,X,L:sm.OLS(np.asarray(y,float),np.asarray(X,float)).fit(cov_type="HAC",cov_kwds={"maxlags":L})
T=lambda y:nw(y,np.ones(len(y)),21).tvalues[0] if np.std(y)>0 else np.nan
def st_month(x,ix): return pd.Series([np.sign(x.get(q-1,np.nan)) for q in ix.to_period("M")],index=ix)
def st_curve(p,ix): z=np.sign(C[p]["slope"]); return z.reindex(z.index.union(ix)).ffill().shift(1).reindex(ix)
def split(p,st):      # st>0 means "long agrees"
    r=C[p]["r"]; P=C[p]["P"]; L=P.clip(lower=0).mean(axis=1)*r; H=P.clip(upper=0).mean(axis=1)*r; return pd.DataFrame({"w":L*(st>0)+H*(st<0),"a":L*(st<0)+H*(st>0)})[st.notna()]
def grp(F):
    ix=sorted(set().union(*[f.index for f in F])); return sum(f.reindex(ix).fillna(0) for f in F)/len(F)
def show(nm,D): print(f"{nm:34s} with {D.w.sum():6.2f} (t {T(D.w):5.2f})  against {D.a.sum():6.2f} (t {T(D.a):5.2f})  gap t {T(D.w-D.a):5.2f}  {D.index[0].date()} {D.index[-1].date()}")
def A(nm,sl,x,L=12):
    z=pd.concat([sl,x],axis=1,keys=["y","x"]).dropna(); z=z.loc["2012":]; f=nw(z.y,sm.add_constant(z.x),L); g=z.diff().dropna(); fd=nw(g.y,sm.add_constant(g.x),L); print(f"{nm:34s} n {len(z):4d} corr {z.corr().iloc[0,1]:5.2f} (t {f.tvalues[1]:5.2f})  effect of +1sd {f.params[1]*z.x.std():6.1f}  low {z.y[z.x<0].mean():6.1f} high {z.y[z.x>0].mean():6.1f}  changes corr {g.corr().iloc[0,1]:5.2f} (t {fd.tvalues[1]:5.2f})  %low {100*(z.x<0).mean():3.0f}  {z.index[0]} {z.index[-1]}")
PET=["WTI","RBOB","HeatingOil"]; NGL=["Ethane","Propane","Butane","NatGasoline"]; US8=PET+["NatGas"]+NGL; BM=["Copper","Aluminium","Lead","Zinc"]
