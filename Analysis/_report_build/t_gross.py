import sys, pickle, os
os.environ["RP_PRICES_DIR"]="Prices_0930"
sys.path[:0]=["research","research/configs","scripts","scripts/final_dashboard"]
import numpy as np, pandas as pd
from netting import sleeve_costs
from engine import log_return_daily, momentum_composite_position
import energy as cfg
nets, meta = pickle.load(open("outputs/final_dashboard_0930/products_nets.pkl","rb"))
pos, ph = pickle.load(open("outputs/final_dashboard_0930/products_pos.pkl","rb"))
k=("energy","WTI")
raw=cfg.load_f1_series_logret("WTI"); lp,f1r,phs=raw["log_price"],raw["F1_raw"],raw["Phase"]
p=momentum_composite_position(f1r,cfg.MOMENTUM_PAIRS,shift_n=cfg.MOMENTUM_SHIFT_N)
g0=log_return_daily(p,lp,0,phs)[1]
n=nets[k]["Momentum"]
c=sleeve_costs({"Momentum":pos[k]["Momentum"]},ph[k],5,n.index)["Momentum"]
rec=n+c
print(len(g0),len(n), g0.index.equals(n.index))
j=g0.dropna().index.intersection(rec.dropna().index)
print("max diff", float((g0.loc[j]-rec.loc[j]).abs().max()), "n", len(j), "cost min", float(c.min()))
