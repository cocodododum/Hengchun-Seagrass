# leadlag_LOOCV_report.py - Build the LOOCV Excel (Table S1) in English from python/inputs/leadlag_loocv.csv.
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
R=pd.read_csv("python/inputs/leadlag_loocv.csv")
OUT="results/leadlag_LOOCV_master.xlsx"
preds=['PMM','Temp','Sal','CP-ENSO','Rain']
thin=Side(style='thin',color='FFBBBBBB'); BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
CEN=Alignment(horizontal='center',vertical='center'); HF=Font(bold=True); HDR=PatternFill('solid',fgColor='FFECECEC')
POS=PatternFill('solid',fgColor='FFE7F0E7'); TITLE=Font(bold=True,size=13)
wb=Workbook()
ws=wb.active; ws.title="Notes"
notes=[("Leave-One-Out cross-validation (LOOCV) of the raw_master lead-lag correlations",TITLE),("",None),
("Data: T_NO_W_season.xlsx raw_master single series (2001-2021); y = AB_anom (aboveground biomass).",None),
("Method: each 'climate (leading k seasons) -> AB' lead-lag correlation is treated as a simple regression",None),
("    AB ~ climate_(lead k), cross-validated point-by-point (leave-one-out).",None),
("    Closed form: PRESS = sum((e_i/(1-h_ii))^2), h_ii = 1/n + (x_i-xbar)^2/sum((x-xbar)^2).",None),
("Columns: r = in-sample correlation; R2(in-sample) = r^2; LOOCV-RMSE = sqrt(PRESS/n); Q2 = 1 - PRESS/SST (cross-validated R2).",None),
("Interpretation: Q2 > 0 means the correlation predicts AB better than the mean, i.e. it has out-of-sample skill.",None),
("",None),
("Key results:",Font(bold=True)),
("- PMM, temperature, CP-ENSO, salinity: Q2 > 0 at nearly all leads, strongest at ~4 seasons (about one year); PMM best Q2 = 0.26.",None),
("- Rainfall: Q2 mostly <= 0 (only lead-2 marginally positive, 0.02) -> no out-of-sample skill, consistent with its weak correlation.",None),
("- R2 and Q2 differ only slightly (e.g. PMM lead-4: 0.30 vs 0.26) -> the correlations are robust, not overfitted.",None),
("",None),
("Two caveats:",Font(bold=True,color='FFB1483A')),
("- This is a bivariate (climate-only) LOOCV. It shows climate alone tracks AB out-of-sample; but once AB's own autoregression is",None),
("  controlled (see the Granger analysis), PMM adds no skill beyond AB's own past.",None),
("- Time-series LOOCV is optimistic (leave-one-out keeps temporal neighbors in the training set); rolling-origin / h-block CV is stricter.",None)]
for i,(t,f) in enumerate(notes,1):
    c=ws.cell(row=i,column=1,value=t)
    if f: c.font=f
ws.column_dimensions['A'].width=120
# results table
ws=wb.create_sheet("LOOCV_results")
hdr=['Predictor','Climate lead (seasons)','n','r','R2(in-sample)','LOOCV-RMSE','Q2(cross-validated)','Verdict']
for j,h in enumerate(hdr,1):
    c=ws.cell(row=1,column=j,value=h); c.font=HF; c.fill=HDR; c.alignment=CEN; c.border=BORD
r=2
for _,row in R.iterrows():
    v="out-of-sample skill" if row.Q2_CV>0 else "none (Q2<=0)"
    for j,val in enumerate([row.predictor,int(row.lead),int(row.n),row.r,row.R2_insample,row.LOOCV_RMSE,row.Q2_CV,v],1):
        c=ws.cell(row=r,column=j,value=val); c.alignment=(CEN if j>1 else Alignment(horizontal='left',vertical='center')); c.border=BORD
        if j==7 and row.Q2_CV>0: c.fill=POS; c.font=HF
    r+=1
for j,w in zip(range(1,9),[12,20,6,8,13,12,18,18]): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='A2'
# r & Q2 pivot
ws=wb.create_sheet("r_and_Q2")
ws.cell(row=1,column=1,value="Each cell: top = r (in-sample), bottom = Q2 (cross-validated); Q2>0 shaded").font=TITLE
head=['Predictor \\ lead','','lead 0','lead 1','lead 2','lead 3','lead 4']
for j,h in enumerate(head,1):
    c=ws.cell(row=3,column=j,value=h); c.font=HF; c.fill=HDR; c.alignment=CEN; c.border=BORD
rr=4
for name in preds:
    d=R[R.predictor==name].set_index('lead')
    ws.cell(row=rr,column=1,value=name).font=HF; ws.merge_cells(start_row=rr,start_column=1,end_row=rr+1,end_column=1)
    ws.cell(row=rr,column=2,value="r").alignment=CEN; ws.cell(row=rr+1,column=2,value="Q2").alignment=CEN
    for L in range(5):
        cr=ws.cell(row=rr,column=3+L,value=d.loc[L,'r']); cq=ws.cell(row=rr+1,column=3+L,value=d.loc[L,'Q2_CV'])
        for c in (cr,cq): c.alignment=CEN; c.border=BORD
        ws.cell(row=rr,column=1).border=BORD; ws.cell(row=rr,column=2).border=BORD; ws.cell(row=rr+1,column=2).border=BORD
        if d.loc[L,'Q2_CV']>0: cq.fill=POS; cq.font=HF
    rr+=2
for j,w in zip(range(1,8),[14,5,9,9,9,9,9]): ws.column_dimensions[get_column_letter(j)].width=w
wb.save(OUT); print("rebuilt",OUT)
