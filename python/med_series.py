# med_series.py - Lagged mediation PMM->(temperature/salinity)->AB on the aggregate series,
# for BOTH the full raw_master and the 2006-start raw_2006 subset. Per sheet it writes a workbook
# with Bootstrap, Sobel and Effect-size sheets. (Merges former med_tnow.py + med06.py + es_tnow.py.)
import numpy as np, pandas as pd
from scipy import stats
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from mediation_core import indirect, ols, paths, boot_abcs, kenny

SRC="seagrass_all_data.xlsx"
MED={'temperature':'temp_anom0','salinity':'sal_anom0'}; L=5; B=5000
JOBS=[("climate_raw_master","raw_master","results/mediation_PMM_master.xlsx"),
      ("climate_raw_2006",  "raw_2006",  "results/mediation_PMM_2006.xlsx")]

thin=Side(style='thin',color='FFB0B0B0'); BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
CENW=Alignment(horizontal='center',vertical='center',wrap_text=True)
HDRF=Font(bold=True,color='FFFFFFFF'); HF=PatternFill('solid',fgColor='FF2E7D7B'); CORNER=PatternFill('solid',fgColor='FF1F6F6B')
GREY=PatternFill('solid',fgColor='FFCBD9D3'); NAF=PatternFill('solid',fgColor='FFF7F7F7')
TITLEF=Font(bold=True,size=12,color='FF0B6B6E'); SMALL=Font(size=10); CEN=Alignment(horizontal='center',vertical='center',wrap_text=True)
SIG=PatternFill('solid',fgColor='FFCBD9D3'); BORD2=Border(left=Side(style='thin',color='FFD9D9D9'),right=Side(style='thin',color='FFD9D9D9'),top=Side(style='thin',color='FFD9D9D9'),bottom=Side(style='thin',color='FFD9D9D9'))

def compute_boot_sobel(df, rng):
    X=df['PMM0'].astype(float); Y=df['AB_anom'].astype(float); boot=[]; sob=[]
    for mn,mc in MED.items():
        M=df[mc].astype(float)
        for i in range(1,L+1):
            for j in range(1,L+1):
                if j>i: boot.append([mn,i,j,np.nan,np.nan,np.nan,np.nan,np.nan,0]); sob.append([mn,i,j,np.nan,np.nan,np.nan,np.nan,np.nan,0]); continue
                d=pd.concat([X.shift(i),M.shift(j),Y],axis=1).dropna(); d.columns=['X','M','Y']; n=len(d)
                if n<15: boot.append([mn,i,j,np.nan,np.nan,np.nan,np.nan,np.nan,n]); sob.append([mn,i,j,np.nan,np.nan,np.nan,np.nan,np.nan,n]); continue
                Xv,Mv,Yv=d.X.values,d.M.values,d.Y.values
                est=float(indirect(Xv[None,:],Mv[None,:],Yv[None,:])[0])
                idx=rng.integers(0,n,size=(B,n)); bd=indirect(Xv[idx],Mv[idx],Yv[idx]); bd=bd[np.isfinite(bd)]
                se_b=float(bd.std(ddof=1)); c95=np.percentile(bd,[2.5,97.5])
                pb=2*min((bd<=0).mean(),(bd>=0).mean()); pb=max(pb,1/(len(bd)+1))
                boot.append([mn,i,j,est,se_b,float(pb),float(c95[0]),float(c95[1]),n])
                ba,sea=ols(np.column_stack([np.ones(n),Xv]),Mv); a,se_a=ba[1],sea[1]
                bb,seb=ols(np.column_stack([np.ones(n),Xv,Mv]),Yv); b,se_bb=bb[2],seb[2]
                se_s=np.sqrt(b**2*se_a**2 + a**2*se_bb**2); z=est/se_s if se_s>0 else np.nan
                ps=2*stats.norm.sf(abs(z)) if np.isfinite(z) else np.nan
                sob.append([mn,i,j,est,float(se_s),float(ps),est-1.96*se_s,est+1.96*se_s,n])
    cols=['mediator','pmm_lag','med_lag','EST','SE','p','CI_lo','CI_hi','n']
    return pd.DataFrame(boot,columns=cols),pd.DataFrame(sob,columns=cols)

def compute_es(df, rng):
    X=df['PMM0'].astype(float); Y=df['AB_anom'].astype(float); rows=[]
    for mn,mc in MED.items():
        M=df[mc].astype(float)
        for i in range(1,L+1):
            for j in range(1,i+1):
                d=pd.concat([X.shift(i),M.shift(j),Y],axis=1).dropna(); d.columns=['X','M','Y']; n=len(d)
                if n<15: continue
                P=paths(d.X.values,d.M.values,d.Y.values); lo,hi=boot_abcs(d.X.values,d.M.values,d.Y.values,rng,B)
                rows.append([mn,i,j,n,P['ab'],P['ab_cs'],lo,hi,P['a_std'],P['b_std'],P['c_std'],P['cP_std'],
                             (P['PM']*100 if np.isfinite(P['PM']) else np.nan), kenny(P['ab_cs'])])
    return pd.DataFrame(rows,columns=['mediation','PMM_lag','mediation_lag','n','ab(raw)','ab_cs (effect size)','CIlo','CIhi',
                                      'a_std','b_std','total_effect_c_std','direct_c_std','PM(%)','magnitude'])

def build_grid_sheet(wb,name,data,method,tag):
    ws=wb.create_sheet(name)
    ws.cell(row=1,column=1,value=f"{tag} mediation({method}) PMM → (temperature/salinity) → AB_anom [grey=95% CI excludes 0]").font=TITLEF
    r0=3
    for med in ['temperature','salinity']:
        sub=data[data.mediator==med]
        ws.cell(row=r0,column=1,value=f"PMM → {med} → AB_anom").font=Font(bold=True,color='FF0B6B6E')
        hr=r0+1; c=ws.cell(row=hr,column=1,value=f"AB (PMM↓ × {med}→)"); c.font=HDRF; c.fill=CORNER; c.alignment=CENW; c.border=BORD
        for j in range(1,L+1):
            c=ws.cell(row=hr,column=1+j,value=f"{med}-{j}"); c.font=HDRF; c.fill=HF; c.alignment=CENW; c.border=BORD
        for i in range(1,L+1):
            rr=hr+i; c=ws.cell(row=rr,column=1,value=f"PMM-{i}"); c.font=Font(bold=True); c.fill=PatternFill('solid',fgColor='FFEFEFEF'); c.alignment=CENW; c.border=BORD
            for j in range(1,L+1):
                cc=ws.cell(row=rr,column=1+j); cc.alignment=CENW; cc.border=BORD; cc.font=SMALL
                row=sub[(sub.pmm_lag==i)&(sub.med_lag==j)]
                if row.empty or pd.isna(row.EST.iloc[0]): cc.value="N/A"; cc.fill=NAF; continue
                x=row.iloc[0]; sig=(x.CI_lo>0) or (x.CI_hi<0)
                cc.value=f"EST. = {x.EST:.3f}\nS.E. = {x.SE:.3f}\np = {x.p:.3f}\n95% CI [{x.CI_lo:.3f}, {x.CI_hi:.3f}]\n(n={int(x.n)})"
                if sig: cc.fill=GREY
        r0=hr+L+2
    ws.column_dimensions['A'].width=18
    for j in range(2,2+L): ws.column_dimensions[get_column_letter(j)].width=20
    for rr in range(4,r0): ws.row_dimensions[rr].height=80

def build_es_sheet(wb,ES,tag):
    ws=wb.create_sheet("Effect size")
    notes=[(f"mediation Effect size ({tag}; PMM → temperature/salinity → AB_anom)",TITLEF),
     ("ab_cs (effect size) = completely standardized indirect effect = ab*(SDx/SDy), comparable, in SD units; 95% CI is the bootstrap-5000 percentile.",None),
     ("magnitude = Kenny rough reference: |ab_cs| 0.01 small, 0.09 medium, 0.25 large. a_std/b_std = standardized paths; total_effect_c_std = X->Y, direct_c_std = X->Y controlling for M.",None),
     ("PM = ab/total_effect_c (proportion mediated). Note: when the total effect c is weak/not significant, PM is unstable (>100% or negative = suppression/inconsistent mediation); rely on ab_cs, not PM.",Font(bold=True,color='FFB1483A')),
     ("grey = ab_cs 95% CI excludes 0.",None)]
    r=1
    for t,f in notes:
        c=ws.cell(row=r,column=1,value=t)
        if f: c.font=f
        ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=14); r+=1
    r+=1
    hdr=['mediation','PMM_lag','mediation_lag','n','ab(raw)','ab_cs (effect size)','ab_std 95%CI','a_std','b_std','total_effect_c_std','direct_c_std','PM(%)','magnitude']
    for j,h in enumerate(hdr,1):
        c=ws.cell(row=r,column=j,value=h); c.font=HDRF; c.fill=HF; c.alignment=CEN; c.border=BORD2
    r0=r+1
    for _,row in ES.iterrows():
        sig=(row.CIlo>0) or (row.CIhi<0)
        vals=[row['mediation'],int(row['PMM_lag']),int(row['mediation_lag']),int(row['n']),round(row['ab(raw)'],4),
              round(row['ab_cs (effect size)'],3),f"[{row.CIlo:.3f}, {row.CIhi:.3f}]",round(row.a_std,3),round(row.b_std,3),
              round(row['total_effect_c_std'],3),round(row['direct_c_std'],3),
              ("" if not np.isfinite(row['PM(%)']) else round(row['PM(%)'],0)),row['magnitude']]
        for j,v in enumerate(vals,1):
            c=ws.cell(row=r0,column=j,value=v); c.alignment=CEN; c.border=BORD2
            if sig: c.fill=SIG
        r0+=1
    ws.column_dimensions['A'].width=7
    for j,w in zip(range(2,14),[8,8,5,9,14,16,8,8,11,11,8,7]): ws.column_dimensions[get_column_letter(j)].width=w

for sheet,tag,out in JOBS:
    df=pd.read_excel(SRC,sheet_name=sheet)
    BT,SB=compute_boot_sobel(df, np.random.default_rng(20260629))   # fresh RNG -> matches former med_tnow order
    ES   =compute_es       (df, np.random.default_rng(20260629))   # fresh RNG -> matches former es_tnow order
    wb=Workbook(); ws=wb.active; ws.title="Notes"
    for i,(t,f) in enumerate([
     (f"Mediation analysis ({tag}) PMM → (temperature / salinity) → AB_anom — 95% CI",TITLEF),("",None),
     (f"Data: seagrass_all_data.xlsx {sheet} (non-imputed; pairwise). Indirect effect = a*b.",None),
     ("  a: mediator ~ PMM; b: AB ~ PMM + mediator (mediator coefficient after controlling PMM direct effect).",None),
     ("Sheets: Bootstrap (5000, percentile 95% CI), Sobel (delta-method 95% CI), Effect size (completely standardized ab_cs + PM).",None),
     ("Grey = that method 95% CI excludes 0. Lags: PMM-i leads AB by i seasons, mediator-j by j seasons, require j<=i (upper triangle N/A).",None),
     ("Note: non-imputed, autocorrelation not specially corrected, exploratory.",Font(bold=True,color='FFB1483A')),
    ],1):
        c=ws.cell(row=i,column=1,value=t)
        if f: c.font=f
    ws.column_dimensions['A'].width=104
    build_grid_sheet(wb,"Mediation table (Bootstrap)",BT,"Bootstrap 5000, 95% CI",tag)
    build_grid_sheet(wb,"Mediation table (Sobel)",SB,"Sobel delta-method, 95% CI",tag)
    build_es_sheet(wb,ES,tag)
    wb.save(out)
    if tag=="raw_master":
        BT.to_csv("results/med_tnow_boot.csv",index=False); SB.to_csv("results/med_tnow_sobel.csv",index=False); ES.to_csv("results/es_tnow.csv",index=False)
    print(f"saved {out} | sheets: {wb.sheetnames}")
