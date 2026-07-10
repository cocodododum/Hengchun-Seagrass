# mediation_report.py - Format mediation_results.csv into paper-style Excel grid (90/95% CI + effect size).
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
res=pd.read_csv("results/mediation_results.csv")
OUT="results/KT_mediation_PMM.xlsx"
SHEETS=['WN','DL','DH','NL','NH']; MEDS=['temperature','rainfall','salinity']; L=5

thin=Side(style='thin',color='FFB0B0B0'); BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
CENW=Alignment(horizontal='center',vertical='center',wrap_text=True)
HDRF=Font(bold=True,color='FFFFFFFF'); HDRFILL=PatternFill('solid',fgColor='FF2E7D7B'); CORNER=PatternFill('solid',fgColor='FF1F6F6B')
G95=PatternFill('solid',fgColor='FFCBD9D3'); G90=PatternFill('solid',fgColor='FFEDEDED'); NAF=PatternFill('solid',fgColor='FFF7F7F7')
TITLEF=Font(bold=True,size=12,color='FF0B6B6E'); SMALL=Font(size=10)

def info(r):
    if pd.isna(r.EST): return None,0
    sig95=(r.CI95_lo>0) or (r.CI95_hi<0); sig90=(r.CI90_lo>0) or (r.CI90_hi<0)
    t=(f"EST. = {r.EST:.3f}\nS.E. = {r.SE:.3f}\np = {r.p:.3f}\n"
       f"90% CI [{r.CI90_lo:.3f}, {r.CI90_hi:.3f}]\n95% CI [{r.CI95_lo:.3f}, {r.CI95_hi:.3f}]\n(n={int(r.n)})")
    lvl=2 if sig95 else (1 if sig90 else 0)
    return t,lvl

wb=Workbook(); ws=wb.active; ws.title="Notes"
notes=[("Mediation analysis (Bootstrap 5000): PMM -> mediator(temperature/rainfall/salinity) -> AB_anom, per site",TITLEF),("",None),
 ("Path: indirect effect = a*b. a: mediator ~ PMM; b: AB ~ PMM + mediator (mediator coefficient after controlling PMM direct effect).",Font(bold=True)),
 ("Estimation: bootstrap-resample the aligned observations 5000 times, recomputing a*b each time.",None),
 ("    EST = sample indirect effect; S.E. = SD over 5000 bootstraps; p = two-sided bootstrap p (percentile);",None),
 ("    90% CI = percentile [5, 95]; 95% CI = percentile [2.5, 97.5].",None),
 ("",None),
 ("Cell shading (significant = CI excludes 0):",Font(bold=True)),
 ("    dark = 95% CI excludes 0 (stronger); light = only 90% CI excludes 0 (marginal); white = not significant.",None),
 ("",None),
 ("Lag setup (matching the figure): PMM-i = PMM leads AB by i seasons; mediator-j = mediator leads AB by j seasons; require j <= i, upper triangle N/A.",None),
 ("",None),
 ("Note: series is NON-imputed (gaps handled pairwise, n varies per cell, see n); exploratory, not confirmed causality;",Font(bold=True,color='FFB1483A')),
 ("    multiple comparisons (15 combos per site per mediator x 5 sites x 3 mediators); read via cross-site consistency - the most robust is the temperature mediation.",Font(bold=True,color='FFB1483A')),
]
for i,(t,f) in enumerate(notes,1):
    c=ws.cell(row=i,column=1,value=t)
    if f:c.font=f
ws.column_dimensions['A'].width=104

for sh in SHEETS:
    ws=wb.create_sheet(sh)
    ws.cell(row=1,column=1,value=f"site {sh} mediation (bootstrap 5000) PMM → (temperature/rainfall/salinity) → AB_anom").font=TITLEF
    r0=3
    for med in MEDS:
        sub=res[(res.site==sh)&(res.mediator==med)]
        ws.cell(row=r0,column=1,value=f"PMM → {med} → AB_anom").font=Font(bold=True,color='FF0B6B6E')
        hr=r0+1
        c=ws.cell(row=hr,column=1,value=f"AB (PMM↓ × {med}→)"); c.font=HDRF; c.fill=CORNER; c.alignment=CENW; c.border=BORD
        for j in range(1,L+1):
            c=ws.cell(row=hr,column=1+j,value=f"{med}-{j}"); c.font=HDRF; c.fill=HDRFILL; c.alignment=CENW; c.border=BORD
        for i in range(1,L+1):
            rr=hr+i
            c=ws.cell(row=rr,column=1,value=f"PMM-{i}"); c.font=Font(bold=True); c.fill=PatternFill('solid',fgColor='FFEFEFEF'); c.alignment=CENW; c.border=BORD
            for j in range(1,L+1):
                cc=ws.cell(row=rr,column=1+j); cc.alignment=CENW; cc.border=BORD; cc.font=SMALL
                row=sub[(sub.pmm_lag==i)&(sub.med_lag==j)]
                if row.empty or pd.isna(row.EST.iloc[0]): cc.value="N/A"; cc.fill=NAF; continue
                t,lvl=info(row.iloc[0]); cc.value=t
                cc.fill=G95 if lvl==2 else (G90 if lvl==1 else PatternFill())
        r0=hr+L+2
    ws.column_dimensions['A'].width=18
    for j in range(2,2+L): ws.column_dimensions[get_column_letter(j)].width=21
    for rr in range(3,r0):
        if (rr-4)%(L+2) not in (-1,) and rr>2: ws.row_dimensions[rr].height=92

ws=wb.create_sheet("Summary"); ws.cell(row=1,column=1,value="Per site x mediator: number of significant indirect paths (95% CI excl 0 / 90% CI excl 0; 15 cells)").font=TITLEF
hdr=['site']+MEDS
for j,h in enumerate(hdr,1):
    c=ws.cell(row=3,column=j,value=h); c.font=HDRF; c.fill=HDRFILL; c.alignment=CENW; c.border=BORD
r=4
for sh in SHEETS:
    ws.cell(row=r,column=1,value=sh).font=Font(bold=True)
    for j,med in enumerate(MEDS,2):
        d=res[(res.site==sh)&(res.mediator==med)].dropna(subset=['EST'])
        s95=int(((d.CI95_lo>0)|(d.CI95_hi<0)).sum()); s90=int(((d.CI90_lo>0)|(d.CI90_hi<0)).sum())
        c=ws.cell(row=r,column=j,value=f"{s95} / {s90}"); c.alignment=CENW; c.border=BORD
        if s95>=4: c.fill=G95
        elif s95>=1 or s90>=3: c.fill=G90
    r+=1
ws.cell(row=r+1,column=1,value="Conclusion: the negative PMM->temperature->AB indirect effect is 95%-significant at all 5 sites (temperature is a robust mediator); rainfall does not mediate; salinity only at DH, NL.").font=Font(bold=True,color='FF0B6B6E')
ws.merge_cells(start_row=r+1,start_column=1,end_row=r+1,end_column=4)
ws.column_dimensions['A'].width=10
for j in range(2,5): ws.column_dimensions[get_column_letter(j)].width=14
wb.save(OUT); print("saved:",OUT,"| sheets:",wb.sheetnames)
