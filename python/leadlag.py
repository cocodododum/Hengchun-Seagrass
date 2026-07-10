# leadlag.py - Lead-lag Pearson correlations, 5 sites, leads -4..+4, autocorrelation-adjusted p -> results/leadlag_results.csv.
import numpy as np, pandas as pd
from scipy import stats

XLSX="seagrass_all_data.xlsx"
SHEETS=['WN','DL','DH','NL','NH']
PRED=['PMM0','temp_anom0','rain_anom0','sal_anom','CPENSO0']      # predictors: PMM, temp_anom, rain_anom, sal_anom
RESP=['AB_anom','BB_anom','cover_anom']                       # responses: AB_anom, cover_anom
LAGS=list(range(-4,5))   # k>0 => predictor leads response by k seasons

def lag1_autocorr(s):
    s=pd.Series(s).dropna()
    if len(s)<3: return 0.0
    return s.autocorr(lag=1) if np.isfinite(s.autocorr(lag=1)) else 0.0

rows=[]
for sh in SHEETS:
    df=pd.read_excel(XLSX, sheet_name='anom_'+sh)
    for p in PRED:
        for q in RESP:
            X=df[p].astype(float); Y=df[q].astype(float)
            for k in LAGS:
                Xs=X.shift(k)                      # k>0: X_{t-k} aligned to Y_t  => X leads Y by k
                m=Xs.notna()&Y.notna()
                n=int(m.sum())
                if n<6:
                    rows.append([sh,p,q,k,np.nan,n,np.nan,np.nan,np.nan]); continue
                r,pv=stats.pearsonr(Xs[m],Y[m])
                # effective N (Bretherton et al.) for autocorrelated series
                r1=lag1_autocorr(Xs[m].values); r2=lag1_autocorr(Y[m].values)
                fac=(1-r1*r2)/(1+r1*r2) if (1+r1*r2)!=0 else 1.0
                neff=max(3.0, n*max(0.05,min(1.0,fac)))
                if abs(r)>=1: padj=0.0
                else:
                    t=r*np.sqrt((neff-2)/(1-r**2)); padj=2*stats.t.sf(abs(t),neff-2)
                rows.append([sh,p,q,k,r,n,pv,neff,padj])
res=pd.DataFrame(rows,columns=['site','pred','resp','lag','r','n','p_nominal','n_eff','p_adj'])
res.to_csv("results/leadlag_results.csv",index=False)

# sanity: corr should be symmetric-ish, |r|<=1, lag0 PMM vs PMM not computed (diff vars). spot lag0
print("sanity: max|r|=",round(res['r'].abs().max(),3),"| rows:",len(res))

# peak per (site,pred,resp): max |r|
print("\n=== PEAK lead-lag per pair (by |r|), adj-significant flagged ===")
def lab(k): return f"lead{k}" if k>0 else (f"lag{-k}" if k<0 else "same_season")
for sh in SHEETS:
    sub=res[res.site==sh]
    print(f"\n--- {sh} ---")
    for p in PRED:
        for q in RESP:
            d=sub[(sub.pred==p)&(sub.resp==q)].dropna(subset=['r'])
            if d.empty: continue
            i=d.r.abs().idxmax(); row=d.loc[i]
            sig='*' if row.p_adj<0.05 else ('.' if row.p_adj<0.1 else '')
            print(f"  {p:12}→{q:8}: peak r={row.r:+.3f} @ {lab(int(row.lag)):6} (n={int(row.n)}, p_adj={row.p_adj:.3f}{sig})")

# overall significant (adj) with |r|>=0.3
print("\n=== adj-significant (p_adj<0.05) & |r|>=0.3 ===")
sig=res[(res.p_adj<0.05)&(res.r.abs()>=0.3)].copy().sort_values('r',key=abs,ascending=False)
for _,row in sig.iterrows():
    print(f"  {row.site} {row.pred:12}→{row.resp:8} {lab(int(row.lag)):6}: r={row.r:+.3f} (n={int(row.n)}, p_adj={row.p_adj:.3f})")
print("count:",len(sig))
