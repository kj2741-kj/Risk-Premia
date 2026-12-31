"""Supporting tables for the inventory and seasonality analysis. Reuses the test code; numbers that already exist are asserted equal."""
src=open("p_season.py",encoding="utf-8").read(); exec(src[:src.index("print(\"S1 share")]); exec(src[src.index("def desea"):src.index("print(\"\\ncheck")])
J=json.load(open(I/"res1.json")); K=json.load(open(I/"res2.json")); SH=json.load(open(I/"res_share.json")); HT=json.load(open(I/"res_heat.json")); f=float; O={}
ORD=["WTI","Brent","RBOB","HeatingOil","SingaporeGasoil","NatGas","TTF","UKGas","Ethane","Propane","Butane","NatGasoline","Copper","Aluminium","Lead","Zinc","Gold","Silver","Corn","Wheat","Soybean"]; ALL=ORD[:8]+["EUA"]+ORD[8:18]+["Platinum","Palladium"]+ORD[18:]+["Sugar","Coffee","LiveCattle"]; assert len(ALL)==27==len(set(ALL))
# S2: effect of +1 s.d.; monthly panel for the workbook
O["effect"]={}; M=[]
for p in ORD:
    s=last(C[p]["slope"])
    if p in QX: x=pd.Series(QX[p].values,index=pd.PeriodIndex(QX[p].index,freq="M")); q=g[g.crop==p].sort_values("date"); lv=pd.Series(q.v.values,index=pd.PeriodIndex(q.rel,freq="M")); lv=lv[~lv.index.duplicated(keep="last")]
    else: x=dev(ST[p]); lv=ST[p]
    z=pd.concat([s,x],axis=1,keys="yx").dropna().loc["2012":]; O["effect"][p]=f(np.polyfit(z.x,z.y,1)[0]*z.x.std()); assert len(z)==J["A"][p]["n"] and abs(z.corr().iloc[0,1]-J["A"][p]["r"])<1e-9
    M+=[(p,str(k),f(lv.get(k,np.nan)),f(z.x[k]),f(z.y[k])) for k in z.index]
# S6/S7: Sharpe raw and season removed, product and group
R={}
for p in ALL:
    r=C[p]["r"]; R[p]={"All":C[p]["P"].mean(axis=1)*r}
    for w in("Carry","CarryMom"): d=at(p,sig(p,desea,w),2); ok=d.notna(); R[p][w]=(C[p]["P"][w]*r)[ok]; R[p][w+"_d"]=(d*r)[ok]
O["prod"]={p:{k:f(shp(v)) for k,v in R[p].items()} for p in ALL}
for p in ALL: assert abs(O["prod"][p]["All"]-SH["sr"][p])<.0051,(p,O["prod"][p]["All"],SH["sr"][p])
O["group"]={}
for n,ps in list(GP.items())+[("US crops",["Corn","Wheat","Soybean"])]:
    for w in("Carry","CarryMom"): D=pd.concat([comb([R[p][w] for p in ps]),comb([R[p][w+"_d"] for p in ps])],axis=1,keys="od").dropna(); O["group"][n+"|"+w]=[f(shp(D.o)),f(T(D.o)),f(shp(D.d)),f(T(D.d)),f(T(D.d-D.o)),str(D.index[0].date())]
for a,b,o,x,t in K["S2"]:
    if a+"|"+b in O["group"]: v=O["group"][a+"|"+b]; assert abs(v[0]-o)<.006 and abs(v[2]-x)<.006 and abs(v[4]-t)<.03,(a,b,v,o,x,t)
# S11: winters
h=open("p_heat.py",encoding="utf-8").read(); h=h[h.index("# HDD"):h.index("print(\"winter HDD")]; HEAT=["Propane","NatGas","TTF","UKGas","HeatingOil"]; OTH=["WTI","Brent","RBOB","Ethane","Butane","NatGasoline"]; exec(h)
UA,DA=anom(US),anom(DE); W={}
for y in range(2012,2027):
    ms=[pd.Period(f"{y-1}-11","M"),pd.Period(f"{y-1}-12","M")]+[pd.Period(f"{y}-0{k}","M") for k in(1,2,3)]; G=[]
    for p in HEAT:
        d=((R[p]["Carry"]+R[p]["CarryMom"])/2-(R[p]["Carry_d"]+R[p]["CarryMom_d"])/2).dropna(); m=d.index.to_period("M").isin(ms)
        if m.sum()>90 and not(p in("TTF","UKGas") and ms[-1] not in DA.index): G.append(100*d[m].sum())
    if G: W[f"{y-1}/{str(y)[2:]}"]=[f(US[ms].sum()),f(100*UA[ms].sum()/(US[ms].sum()-UA[ms].sum())),f(DE[ms].sum()) if ms[-1] in DE.index else None,f(100*DA[ms].sum()/(DE[ms].sum()-DA[ms].sum())) if ms[-1] in DA.index else None,f(np.mean(G)),len(G)]
O["winters"]=W
# S12: worked example, WTI stocks of April 2020
q=pd.Period("2020-04","M"); s=ST["WTI"]; H=[s[q-12*j] for j in range(1,6)]; use=(q+1).to_timestamp()+pd.Timedelta(days=9); ix=C["WTI"]["r"].index; d0=ix[ix>=use][0]; sl=C["WTI"]["slope"]; prev=sl.index[sl.index<d0][-1]
O["ex"]=dict(stock=f(s[q]),hist=[f(v) for v in H],x=f(dev(s)[q]),use=str(use.date()),day=str(d0.date()),prev=str(prev.date()),slope=f(sl[prev]),pos={k:f(v) for k,v in C["WTI"]["P"].loc[d0].items()},ret=f(100*C["WTI"]["r"][d0]),side=f(st_s("WTI","A")[d0]),cside=f(st_curve("WTI",ix)[d0])); sp=split("WTI",st_s("WTI","A")).loc[d0]; cp=split("WTI",st_curve("WTI",ix)).loc[d0]; O["ex"].update(w=f(100*sp.w),a=f(100*sp.a),cw=f(100*cp.w),ca=f(100*cp.a))
json.dump(O,open(I/"res_supp.json","w"),indent=1); pd.DataFrame(M,columns=["product","month","stock","x","slope_pct"]).to_csv(I/"panel_monthly.csv",index=False); pd.DataFrame({"US":US,"US_dev":UA,"Germany":DE,"Germany_dev":DA}).to_csv(I/"hdd_monthly.csv")
print("effect",{k:round(v,1) for k,v in O["effect"].items()}); print(json.dumps(O["ex"])); [print(k,[None if v is None else round(v,2) for v in w]) for k,w in W.items()]; print({k:[round(x,2) if isinstance(x,float) else x for x in v] for k,v in O["group"].items()})
