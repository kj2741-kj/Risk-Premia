from p_groups import *; from scipy.stats import spearmanr
CV=load_curves()
def past(s): return pd.Series({q:s[q]-np.mean(h) for q in s.index if len(h:=[s[q-12*j] for j in range(1,6) if q-12*j in s.index])>=2})
def share(s): 
    s=s.dropna(); m=s.index.month; f=sm.OLS(s.values,pd.get_dummies(m).astype(float).values).fit(); return 100*max(f.rsquared_adj,0)
R=[]
for p in CV:
    c=CV[p]["curve"]; prs=CV[p]["pairs"] or [("F1","F2")]; sl=[last((100*np.log(c[a]/c[b])).dropna()) for a,b in(prs[0],prs[-1])]
    x=C[p]["r"]; tot=None
    row=dict(p=p,short=share(sl[0].loc["2012":]),long=share(sl[1].loc["2012":]))
    s=sl[1]; sd=past(s)
    if p in QX: ix=pd.PeriodIndex(QX[p].index,freq="M"); xx=pd.Series(QX[p].values,index=ix); xx=xx[~xx.index.duplicated()]
    elif p in ST: xx=dev(ST[p])
    else: xx=None
    if xx is not None:
        for n,y in(("r_paper",s),("r_noseason",sd)):
            z=pd.concat([y,xx],axis=1,keys="yx").dropna().loc["2012":]; row[n]=z.corr().iloc[0,1]; f=sm.OLS(z.y,sm.add_constant(z.x)).fit(cov_type="HAC",cov_kwds={"maxlags":4 if p in QX else 12}); row["t"+n[1:]]=f.tvalues.x
    R.append(row)
R=pd.DataFrame(R).set_index("p"); print(R.round(2).to_string()); R.to_csv("p_link.csv")
