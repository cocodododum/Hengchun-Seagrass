# build_anomalies.py - Aggregate the 5 site samples -> seasonal anomalies -> merge climate -> 5-sheet Excel.
# Runs twice: impute=True (na_kalman on internal gaps, imputed cells flagged red) -> KT_seagrass_插補.xlsx
#             impute=False (non-imputed, NaN preserved)                            -> KT_seagrass_原始距平.xlsx
# (Merges former build2.py + build_raw.py.)
import numpy as np, pandas as pd, warnings
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
warnings.simplefilter('ignore')
SRC="seagrass_all_data.xlsx"
SHEETS=['WN','DL','DH','NL','NH']
INDICATORS=['cover(%)','leaf_prod(mg shoot-1 day-1)','AB(g100cm-2)','BB(g100cm-2)','shoot_AB(g)','DIP (μM)','DIN (μM)','Salinity']
ANOM={'cover(%)':'cover_anom','leaf_prod(mg shoot-1 day-1)':'leaf_prod_anom','AB(g100cm-2)':'AB_anom','BB(g100cm-2)':'BB_anom','shoot_AB(g)':'shoot_AB_anom','DIP (μM)':'DIP_anom','DIN (μM)':'DIN_anom','Salinity':'sal_anom'}
CLIM_COLS=['PMM0','temp_anom0','rain_anom0','CPENSO0']; SEASON_ORDER=['Winter','Spring','Summer','Autumn']; START_YEAR=1999

def load_climate():
    df=pd.read_excel(SRC,sheet_name='climate_imputed_master'); df=df[df['year'].notna()].copy(); df['year']=df['year'].astype(int)
    df=df[['year','seasonⅠ']+CLIM_COLS].drop_duplicates(['year','seasonⅠ'])
    return df, int(df.loc[df[CLIM_COLS].notna().any(axis=1),'year'].max())
CLIMATE, CLIM_END = load_climate()
def site_raw(sh):
    df=pd.read_excel(SRC,sheet_name='site_raw_'+sh); df=df[df['year'].notna()].copy(); df['year']=df['year'].astype(int); return df
END_YEAR=max(CLIM_END, max(site_raw(sh)['year'].max() for sh in SHEETS))
def grid_df(): return pd.DataFrame([(y,s) for y in range(START_YEAR,END_YEAR+1) for s in SEASON_ORDER],columns=['year','seasonⅠ'])
def aggregate_site(sh):
    raw=site_raw(sh); g=grid_df()
    for ind in INDICATORS:
        a=raw.groupby(['year','seasonⅠ'])[ind].apply(lambda v: np.nanmean(v.values) if v.notna().any() else np.nan).reset_index()
        g=g.merge(a,on=['year','seasonⅠ'],how='left')
    return g
def seasonal_means(x,sidx): return np.array([(x[(sidx==s)&~np.isnan(x)].mean() if np.any((sidx==s)&~np.isnan(x)) else np.nan) for s in range(4)])
def interp_ends(a):
    a=a.astype(float).copy(); idx=np.where(~np.isnan(a))[0]
    return a if len(idx)==0 else np.interp(np.arange(len(a)),idx,a[idx])
def na_seadec(x,sidx):
    x=x.astype(float); sm=seasonal_means(x,sidx); return interp_ends(x-sm[sidx])+sm[sidx]
def na_kalman(x,sidx,period=4):
    x=x.astype(float)
    if np.isnan(x).all(): return x
    try:
        from statsmodels.tsa.statespace.structural import UnobservedComponents
        res=UnobservedComponents(x,level='local linear trend',seasonal=period,stochastic_seasonal=True).fit(disp=False,maxiter=200)
        est=np.asarray(res.smoother_results.smoothed_forecasts).ravel()
        out=x.copy(); m=np.isnan(x); out[m]=est[m]
        if np.isnan(out).any(): out=np.where(np.isnan(out),na_seadec(x,sidx),out)
        return out
    except Exception:
        return na_seadec(x,sidx)
METHODS={'na_seadec':na_seadec,'na_kalman':na_kalman}
def impute_internal(x,sidx,fn):
    x=x.astype(float); sm=seasonal_means(x,sidx); obs=np.where(~np.isnan(x))[0]; out=x.copy(); mask=np.zeros(len(x),bool)
    if len(obs)>=2:
        f,l=obs[0],obs[-1]; filled=fn(x,sidx)
        for i in range(f,l+1):
            if np.isnan(x[i]): out[i]=filled[i]; mask[i]=True
    return out,mask,sm
def cross_validate(frac=0.15,seed=42,reps=5):
    rng=np.random.default_rng(seed); errs={m:[] for m in METHODS}
    for sh in SHEETS:
        agg=aggregate_site(sh); sidx=np.array([SEASON_ORDER.index(s) for s in agg['seasonⅠ']])
        for ind in INDICATORS:
            x=agg[ind].values.astype(float); known=np.where(~np.isnan(x))[0]; sd=np.nanstd(x)
            if len(known)<12 or not np.isfinite(sd) or sd==0: continue
            for _ in range(reps):
                mask=rng.choice(known,size=max(1,int(len(known)*frac)),replace=False); xm=x.copy(); xm[mask]=np.nan
                if not all(np.any(~np.isnan(xm[sidx==s])) for s in range(4)): continue
                for mn,fn in METHODS.items():
                    p=fn(xm,sidx); errs[mn].append(np.sqrt(np.mean(((p[mask]-x[mask])/sd)**2)))
    return {m:float(np.mean(v)) for m,v in errs.items() if v}

RED=Font(color='FFC00000'); HDRF=Font(bold=True,color='FFFFFFFF')
HDRFILL=PatternFill('solid',fgColor='FF2E7D7B'); CLIMFILL=PatternFill('solid',fgColor='FF6B8E23')
CEN=Alignment(horizontal='center'); thin=Side(style='thin',color='FFD9D9D9'); BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
clim_lookup={(int(r['year']),r['seasonⅠ']):{c:r[c] for c in CLIM_COLS} for _,r in CLIMATE.iterrows()}

def build(impute, out):
    if impute:
        scores=cross_validate(); order=sorted(scores,key=scores.get)
        winner='na_seadec' if abs(scores['na_seadec']-scores['na_kalman'])<0.02 else order[0]
        print("grid %d-%d | CV nRMSE:"%(START_YEAR,END_YEAR),{k:round(v,4) for k,v in scores.items()},"| chosen:",winner)
        fn=METHODS[winner]
    wb=Workbook(); wb.remove(wb.active); total_imp={}
    for sh in SHEETS:
        agg=aggregate_site(sh); sidx=np.array([SEASON_ORDER.index(s) for s in agg['seasonⅠ']])
        data={}; mask={}
        for ind in INDICATORS:
            x=agg[ind].values.astype(float)
            if impute:
                imp,mk,sm=impute_internal(x,sidx,fn); data[ind]=imp; data[ANOM[ind]]=imp-sm[sidx]; mask[ind]=mk; mask[ANOM[ind]]=mk
            else:
                sm=seasonal_means(x,sidx); data[ind]=x; data[ANOM[ind]]=x-sm[sidx]
        hdr=['year','seasonⅠ']+[c for ind in INDICATORS for c in (ind,ANOM[ind])]+CLIM_COLS
        nind=len(hdr)-len(CLIM_COLS)
        ws=wb.create_sheet(sh); ws.append(hdr)
        for j,c in enumerate(ws[1],1):
            c.font=HDRF; c.alignment=CEN; c.fill=CLIMFILL if j>nind else HDRFILL
            if impute: c.border=BORD
        for r in range(len(agg)):
            yr=int(agg['year'][r]); se=agg['seasonⅠ'][r]; row=[yr,se]
            for ind in INDICATORS:
                for col in (ind,ANOM[ind]):
                    v=data[col][r]; row.append(None if (v is None or (isinstance(v,float) and np.isnan(v))) else round(float(v),4))
            cl=clim_lookup.get((yr,se),{})
            for cc in CLIM_COLS:
                cv=cl.get(cc,np.nan); row.append(None if pd.isna(cv) else round(float(cv),4))
            ws.append(row)
            if impute:
                er=r+2; ci=2
                for ind in INDICATORS:
                    for col in (ind,ANOM[ind]):
                        ci+=1
                        if mask[col][r]: ws.cell(row=er,column=ci).font=RED
        if impute: total_imp[sh]=int(sum(mask[ind].sum() for ind in INDICATORS))
        ws.freeze_panes='C2'; ws.column_dimensions['A'].width=7; ws.column_dimensions['B'].width=9
        w=15 if impute else 14
        for j in range(3,len(hdr)+1): ws.column_dimensions[get_column_letter(j)].width=w
        if impute:
            for row in ws.iter_rows(min_row=2):
                for c in row: c.alignment=CEN
    wb.save(out)
    print(("saved imputed: %s | imputed site cells: %s" % (out,total_imp)) if impute else ("saved non-imputed: %s" % out))

build(True,  "results/KT_seagrass_imputed.xlsx")
build(False, "results/KT_seagrass_raw_anom.xlsx")
