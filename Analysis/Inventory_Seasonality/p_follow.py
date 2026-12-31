from p_groups import *
CV=load_curves()
def past(s): return pd.Series({q:s[q]-np.mean(h) for q in s.index if len(h:=[s[q-12*j] for j in range(1,6) if q-12*j in s.index])>=2})
def pan(ps,k,de,dr):
    D=[]
    for p in ps:
        c=CV[p]["curve"]; a,b=(CV[p]["pairs"] or [("F1","F2")])[k]; s=last(((c[a]-c[b])/c[a]).dropna()); s=past(s) if de else s; r=C[p]["r"]; m=r.groupby(r.index.to_period("M")).sum(); m=past(m) if dr else m
        d=pd.Series({q:s[q]-s[q-1] for q in s.index if q-1 in s.index}); D+=[(p,q,m[q],d[q-1]) for q in m.index if q-1 in d.index]
    D=pd.DataFrame(D,columns=list("pmyx")); 
    for v in "yx": D[v]=D.groupby("p")[v].transform(lambda z:(z-z.mean())/z.std())
    return D
def fit(D): f=sm.OLS(D.y,D.x).fit(cov_type="cluster",cov_kwds={"groups":D.m.astype(str).astype("category").cat.codes}); return f"{f.params.x:6.3f} (t {f.tvalues.x:5.2f}, n {len(D)})"
def gap(A,B): D=pd.concat([A.assign(e=1.),B.assign(e=0.)],ignore_index=True); D["i"]=D.x*D.e; f=sm.OLS(D.y,D[["x","i"]]).fit(cov_type="cluster",cov_kwds={"groups":D.m.astype(str).astype("category").cat.codes}); return round(f.tvalues.i,2)
GG={"Agriculture":GP["Agriculture"],"US crops":["Corn","Wheat","Soybean"],"Energy":GP["Energy"],"Petroleum":GP["Petroleum"],"NGL":NGL}
OUTJ={}
for k,nm in((1,"long pair"),(0,"short pair")):
    for de,dr in((0,0),(1,0),(1,1)):
        X={g:pan(ps,k,de,dr) for g,ps in GG.items()}; OUTJ[f"{nm}|{de}{dr}"]={g:[float(v) for v in(lambda f:(f.params.x,f.tvalues.x))(sm.OLS(D.y,D.x).fit(cov_type="cluster",cov_kwds={"groups":D.m.astype(str).astype("category").cat.codes}))] for g,D in X.items()}|{"gap":float(gap(X["Energy"],X["Agriculture"]))}; print(f"{nm} season removed from curve={de} return={dr}: "+" | ".join(f"{g} {fit(D)}" for g,D in X.items()),"| Energy-Agri t",gap(X["Energy"],X["Agriculture"]))
for g in("Agriculture","US crops","Energy","Petroleum"):
    D=pan(GG[g],1,0,0); print(g,{n:fit(D[D.m.dt.month.isin(v)]) for n,v in(("Apr-Aug",[4,5,6,7,8]),("Sep-Nov",[9,10,11]),("Dec-Mar",[12,1,2,3]))})

json.dump(OUTJ,open(I/"res_follow.json","w"),indent=1)
