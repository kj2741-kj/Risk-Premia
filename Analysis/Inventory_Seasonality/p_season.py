"""Is it seasonality? Tests S1-S4."""
from p_groups import *
CV=load_curves()
def base(c,a,b): return ((c[a]-c[b])/c[a]).dropna()
def pairs(p): return CV[p]["pairs"] or [("F1","F2")]
def share(s):   # adjusted share of variance from 12 month dummies
    s=s.dropna(); k=s.groupby(s.index.month).transform("mean"); n=len(s); r=1-((s-k)**2).sum()/((s-s.mean())**2).sum(); return max(0,1-(1-r)*(n-1)/(n-12))
AG=GP["Agriculture"]; EN=GP["Energy"]
print("S1 share of variance explained by month of year, %  (short curve pair, long curve pair, log stocks after trend, monthly return, monthly volatility)")
S1={}
for p in AG+EN+["SingaporeGasoil","TTF","UKGas"]+NGL:
    c=CV[p]["curve"]; pr=pairs(p); r=C[p]["r"]; m=r.groupby(r.index.to_period("M")); st=None
    if p in QX: q=g[g.crop==p].sort_values("date"); st=pd.Series(np.log(q.v.values),index=pd.PeriodIndex(q.date,freq="M"))
    elif p in ST: st=np.log(ST[p].astype(float).where(lambda v:v>0).dropna())
    if st is not None: st=st.loc["2011":]; yr=st.groupby(st.index.year).transform("mean"); 
    ss=np.nan if st is None else 100*(1-((st-st.groupby(st.index.month).transform("mean"))**2).sum()/((st-st.mean())**2).sum())
    S1[p]=[100*share(last(base(c,*pr[0])).loc["2012":]),100*share(last(base(c,*pr[-1])).loc["2012":]),ss,100*share(m.sum()),100*share(m.std())]; print(f"{p:16s} pairs {pr}",[round(v,0) for v in S1[p]])
pd.DataFrame(S1,index=["short","long","stocks","ret","vol"]).T.to_csv(I/"s1_share.csv")
def desea(b):   # subtract mean of same calendar month in previous 5 years (min 2)
    mm=b.groupby(b.index.to_period("M")).mean(); n={q:np.mean(h) for q in mm.index if len(h:=[mm[q-12*j] for j in range(1,6) if q-12*j in mm.index])>=2}; return (b-pd.Series([n.get(q,np.nan) for q in b.index.to_period("M")],index=b.index)).dropna()
def sig(p,f,which,use=None):
    c=CV[p]["curve"]; o=[]
    for a,b in (use or pairs(p)):
        b_=f(base(c,a,b)); o.append((b_-b_.rolling(252).mean())/b_.rolling(252).std() if which=="Carry" else b_-b_.shift(20))
    Z=pd.concat(o,axis=1); Z.columns=range(len(o)); bad=pd.Series(False,index=Z.index)
    for k in Z: bad|=Z[k].isna()&(Z.index>=Z[k].first_valid_index())      # a joined pair missing: carry the last signal forward
    return np.sign(Z.sum(axis=1,min_count=1)).where(~bad).ffill()
idn=lambda b:b; ix_=lambda p:C[p]["r"].index
def at(p,s,L): v=s.reindex(s.index.union(ix_(p))).ffill().shift(L).reindex(ix_(p)); return v
print("\ncheck: my rebuild of the paper's signal v the paper's positions, % of days equal, by lag")
LAG={}
for w in("Carry","CarryMom"):
    M_={L:np.mean([ (at(p,sig(p,idn,w),L)==C[p]["P"][w])[250:].mean() for p in AG+EN]) for L in(0,1,2,3)}; print(w,{k:round(100*v,1) for k,v in M_.items()}); LAG[w]=max(M_,key=M_.get)
def sr1(D): return np.expm1(252*D.mean())/(np.expm1(D).std()*252**.5)
print("\nS2 deseasonalised signals"); S2=[]
for n,ps in list(GP.items())+[("US crops",AG[:3]),("Crops ex cattle",AG[:5])]:
    if n in("Base Metals","Precious Metals"): continue
    for w in("Carry","CarryMom"):
        F=[]
        for p in ps:
            r=C[p]["r"]; d=at(p,sig(p,desea,w),LAG[w]); o=C[p]["P"][w]; F.append(pd.DataFrame({"o":o*r,"d":d*r,"same":(o==d)*1.0,"short":at(p,sig(p,desea,w,[pairs(p)[0]]),LAG[w])*r,"short_o":at(p,sig(p,idn,w,[pairs(p)[0]]),LAG[w])*r})[d.notna()])
        D=pd.DataFrame({k:comb([f[k] for f in F]) for k in F[0]}); S2.append((n,w,sr1(D.o),sr1(D.d),T(D.d-D.o))); print(f"{n:18s} {w:9s} original {sr1(D.o):5.2f} (t {T(D.o):5.2f})  season removed {sr1(D.d):5.2f} (t {T(D.d):5.2f})  change t {T(D.d-D.o):5.2f}  positions unchanged {100*np.mean([f.same.mean() for f in F]):.0f}% | short pair only: {sr1(D.short_o):5.2f} -> {sr1(D.short):5.2f}  from {D.index[0].date()}")
pd.DataFrame(S2,columns=["g","s","orig","des","t"]).to_csv(I/"s2_deseason.csv",index=False)
J3={}; print("\nS3 five-signal Sharpe by season"); mo={"Apr-Aug":[4,5,6,7,8],"Sep-Nov":[9,10,11],"Dec-Mar":[12,1,2,3]}
for n,ps in(("US crops",AG[:3]),("Agriculture",AG),("Energy",EN)):
    D=comb([C[p]["P"].mean(axis=1)*C[p]["r"] for p in ps]); J3[n]={k:(sr1(D[D.index.month.isin(v)]),float(T(D[D.index.month.isin(v)]))) for k,v in mo.items()}; print(n,{k:(round(sr1(D[D.index.month.isin(v)]),2),"t",round(T(D[D.index.month.isin(v)]),2)) for k,v in mo.items()})
print("\nS4 USDA Grain Stocks release days"); ev=[]
for p,x in QX.items():
    r=C[p]["r"]; dx=x.diff().dropna()
    for d,v in dx.items():
        if d<pd.Timestamp("2012-01-01"): continue
        k=r.index.searchsorted(d)
        if k<len(r) and r.index[k]==d and k+21<=len(r): ev.append((p,d,abs(r.iloc[k])/r.abs().median(),-np.sign(v)*r.iloc[k]*100,-np.sign(v)*r.iloc[k+1:k+21].sum()*100))
E=pd.DataFrame(ev,columns=["p","d","abs","d0","d20"]); G_=E.groupby("d")[["abs","d0","d20"]].mean(); print("events",len(E),"release dates",len(G_),"abs move v median day: median ratio",round(E["abs"].median(),2),"mean",round(E["abs"].mean(),2)); [print(k,"mean %.2f%% t %.2f"%(G_[k].mean(),G_[k].mean()/G_[k].std()*len(G_)**.5)) for k in("d0","d20")]

json.dump(dict(S1={k:[None if v!=v else float(v) for v in x] for k,x in S1.items()},S2=[[a,b,float(c),float(d),float(e)] for a,b,c,d,e in S2],S3=J3,S4=dict(n=len(E),days=len(G_),med=float(E["abs"].median()),d0=[float(G_.d0.mean()),float(G_.d0.mean()/G_.d0.std()*len(G_)**.5)],d20=[float(G_.d20.mean()),float(G_.d20.mean()/G_.d20.std()*len(G_)**.5)])),open(I/"res2.json","w"),indent=1)
