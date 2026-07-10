# mediation.py - Compute 5-site lagged mediation PMM->(temp/rain/salinity)->AB, bootstrap 5000 -> results/mediation_results.csv.
import numpy as np, pandas as pd, time
from mediation_core import indirect
XLSX="seagrass_all_data.xlsx"   # non-imputed
SHEETS=['WN','DL','DH','NL','NH']; X_COL='PMM0'; Y_COL='AB_anom'
MED={'temperature':'temp_anom0','rainfall':'rain_anom0','salinity':'sal_anom'}; LMAX=5; B=5000
rng=np.random.default_rng(20260629)


t0=time.time(); rows=[]
for sh in SHEETS:
    df=pd.read_excel(XLSX,sheet_name='anom_'+sh)
    X=df[X_COL].astype(float); Y=df[Y_COL].astype(float)
    for mn,mc in MED.items():
        M=df[mc].astype(float)
        for i in range(1,LMAX+1):
            for j in range(1,LMAX+1):
                if j>i: rows.append([sh,mn,i,j]+[np.nan]*7+[0]); continue
                d=pd.concat([X.shift(i),M.shift(j),Y],axis=1).dropna(); d.columns=['X','M','Y']; n=len(d)
                if n<15: rows.append([sh,mn,i,j]+[np.nan]*7+[n]); continue
                Xv=d.X.values; Mv=d.M.values; Yv=d.Y.values
                est=float(indirect(Xv[None,:],Mv[None,:],Yv[None,:])[0])
                idx=rng.integers(0,n,size=(B,n))
                bd=indirect(Xv[idx],Mv[idx],Yv[idx]); bd=bd[np.isfinite(bd)]
                se=float(bd.std(ddof=1))
                c90=np.percentile(bd,[5,95]); c95=np.percentile(bd,[2.5,97.5])
                p=2*min((bd<=0).mean(),(bd>=0).mean()); p=max(p,1/(len(bd)+1))
                rows.append([sh,mn,i,j,est,se,float(p),float(c90[0]),float(c90[1]),float(c95[0]),float(c95[1]),n])
res=pd.DataFrame(rows,columns=['site','mediator','pmm_lag','med_lag','EST','SE','p','CI90_lo','CI90_hi','CI95_lo','CI95_hi','n'])
res.to_csv("results/mediation_results.csv",index=False)
print(f"done in {time.time()-t0:.1f}s | rows={len(res)} computed={res.EST.notna().sum()} | B={B}")
# sanity: WN temperature PMM-2/Temp-2
r=res[(res.site=='WN')&(res.mediator=='temperature')&(res.pmm_lag==2)&(res.med_lag==2)].iloc[0]
print(f"WN temperature PMM-2×T-2: EST={r.EST:.4f} SE={r.SE:.4f} p={r.p:.4f} 90%CI[{r.CI90_lo:.3f},{r.CI90_hi:.3f}] 95%CI[{r.CI95_lo:.3f},{r.CI95_hi:.3f}]")
# significant counts by 95% and 90%
print("\nsignificantindirect paths(site×mediation): 95%CIexcludes0 / 90%CIexcludes0")
for sh in SHEETS:
    line=f"  {sh}: "
    for m in ['temperature','rainfall','salinity']:
        d=res[(res.site==sh)&(res.mediator==m)].dropna(subset=['EST'])
        s95=int(((d.CI95_lo>0)|(d.CI95_hi<0)).sum()); s90=int(((d.CI90_lo>0)|(d.CI90_hi<0)).sum())
        line+=f"{m} {s95}/{s90}  "
    print(line)
