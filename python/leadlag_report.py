# leadlag_report.py - Format leadlag_results.csv into paper-style per-site Excel -> results/KT_leadlag_correlation.xlsx.
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

res=pd.read_csv("results/leadlag_results.csv")
OUT="results/KT_leadlag_correlation.xlsx"
SHEETS=['WN','DL','DH','NL','NH']
PRED=['PMM0','temp_anom0','rain_anom0','sal_anom','CPENSO0']
RESP=['AB_anom','BB_anom','cover_anom']
PN={'PMM0':'PMM','temp_anom0':'temp_anom','rain_anom0':'rain_anom','sal_anom':'sal_anom','CPENSO0':'CP-ENSO'}
LAGS=list(range(-4,5))
def laglab(k): return "same_season" if k==0 else (f"lead{k}" if k>0 else f"lag{-k}")
LAGHDR=[laglab(k) for k in LAGS]
def stars(p):
    if pd.isna(p): return ""
    return "***" if p<0.001 else "**" if p<0.01 else "*" if p<0.05 else "-" if p<0.10 else ""
def rcolor(r):
    if pd.isna(r): return "FFF2F2F2"
    t=min(abs(r)/0.66,1.0)
    if r>=0: R,G,B=255,int(255-145*t),int(255-145*t)
    else:    R,G,B=int(255-145*t),int(255-150*t),255
    return "FF%02X%02X%02X"%(R,G,B)

thin=Side(style='thin',color='FFD9D9D9'); BORD=Border(left=thin,right=thin,top=thin,bottom=thin)
CEN=Alignment(horizontal='center',vertical='center'); CENW=Alignment(horizontal='center',vertical='center',wrap_text=True)
HDRF=Font(bold=True,color='FFFFFFFF'); HDRFILL=PatternFill('solid',fgColor='FF2E7D7B'); TITLEF=Font(bold=True,size=13,color='FF0B6B6E')
sigBORD=Border(left=Side(style='medium',color='FF000000'),right=Side(style='medium',color='FF000000'),top=Side(style='medium',color='FF000000'),bottom=Side(style='medium',color='FF000000'))

wb=Workbook()
# ---------- Notes ----------
ws=wb.active; ws.title="Notes"
notes=[("Lead-lag correlation report (with p-values and significance)",TITLEF),("",None),
 ("Data: non-imputed deseasonalized anomalies (KT_seagrass_raw_anom.xlsx; gaps kept as NA, pairwise complete observations); climate = observed indices",None),
 ("Definition: r(k)=corr(predictor at t-k season, response at t season). k>0 = predictor LEADS response; k<0 = predictor LAGS.",None),
 ("Predictor(5): PMM0, temp_anom0(temperature), rain_anom0(rainfall), sal_anom(salinity), CPENSO0(CP-ENSO)",None),
 ("Response(3): AB_anom, BB_anom, cover_anom",None),
 ("",None),
 ("Significance (based on autocorrelation-adjusted p, p_adj):",Font(bold=True)),
 ("    ***  p<0.001     **  p<0.01     *  p<0.05     -  p<0.10",None),
 ("Per-site matrix: number = r with stars; bold + thick border = p_adj<0.05; red = positive, blue = negative, shade ~ |r|.",None),
 ("Detail sheet: every (site x predictor x response x lag) with r, n, p_nominal (raw), p_adj (adjusted), and significance stars.",None),
 ("",None),
 ("Note: p_nominal is not autocorrelation-adjusted and overstates significance; use p_adj. Correlations use the non-imputed series (pairwise, n varies by lag); adjacent lags are often jointly significant; correlation != causation.",Font(bold=True,color='FFB1483A')),
]
for i,(t,f) in enumerate(notes,1):
    c=ws.cell(row=i,column=1,value=t)
    if f: c.font=f
ws.column_dimensions['A'].width=104

# ---------- per-site matrices ----------
for site in SHEETS:
    ws=wb.create_sheet(site)
    ws.cell(row=1,column=1,value=f"site {site} Lead-Lag correlation(r with stars; thick border=p_adj<0.05; k>0=predictorsleadresponses)").font=TITLEF
    sub=res[res.site==site]
    hdr=['Predictor -> Response']+LAGHDR+['peak_r','peak_lag','n','p_adj']
    for j,h in enumerate(hdr,1):
        c=ws.cell(row=3,column=j,value=h); c.font=HDRF; c.fill=HDRFILL; c.alignment=CEN; c.border=BORD
    r=4
    for p in PRED:
        for q in RESP:
            d=sub[(sub.pred==p)&(sub.resp==q)]
            ws.cell(row=r,column=1,value=f"{PN[p]} → {q}").alignment=Alignment(horizontal='left',vertical='center')
            ws.cell(row=r,column=1).border=BORD
            dd=d.dropna(subset=['r']); peak=dd.loc[dd.r.abs().idxmax()] if not dd.empty else None
            for j,k in enumerate(LAGS,2):
                row=d[d.lag==k]; val=float(row.r.iloc[0]) if len(row) and pd.notna(row.r.iloc[0]) else None
                padj=float(row.p_adj.iloc[0]) if len(row) and pd.notna(row.p_adj.iloc[0]) else np.nan
                c=ws.cell(row=r,column=j,value=None if val is None else f"{val:.2f}{stars(padj)}")
                c.fill=PatternFill('solid',fgColor=rcolor(val)); c.alignment=CEN
                c.border=sigBORD if (pd.notna(padj) and padj<0.05) else BORD
                if pd.notna(padj) and padj<0.05: c.font=Font(bold=True)
            if peak is not None:
                ws.cell(row=r,column=2+len(LAGS),value=round(float(peak.r),3)).alignment=CEN
                ws.cell(row=r,column=3+len(LAGS),value=laglab(int(peak.lag))).alignment=CEN
                ws.cell(row=r,column=4+len(LAGS),value=int(peak.n)).alignment=CEN
                ws.cell(row=r,column=5+len(LAGS),value=round(float(peak.p_adj),4)).alignment=CEN
            r+=1
    ws.column_dimensions['A'].width=22
    for j in range(2,2+len(LAGS)): ws.column_dimensions[get_column_letter(j)].width=9
    for j in range(2+len(LAGS),6+len(LAGS)): ws.column_dimensions[get_column_letter(j)].width=9
    ws.freeze_panes='B4'

# ---------- Detail (full p-values) ----------
ws=wb.create_sheet("Detail")
hdr=['site','Predictor','Response','lag(season)','Direction','r','n','p_nominal','p_adj','Significant(p_adj)']
for j,h in enumerate(hdr,1):
    c=ws.cell(row=1,column=j,value=h); c.font=HDRF; c.fill=HDRFILL; c.alignment=CEN; c.border=BORD
rr=2
for site in SHEETS:
    for p in PRED:
        for q in RESP:
            for k in LAGS:
                d=res[(res.site==site)&(res.pred==p)&(res.resp==q)&(res.lag==k)]
                if d.empty: continue
                row=d.iloc[0]
                vals=[site,PN[p],q,k,laglab(k),
                      None if pd.isna(row.r) else round(float(row.r),3),
                      int(row.n) if pd.notna(row.n) else None,
                      None if pd.isna(row.p_nominal) else round(float(row.p_nominal),4),
                      None if pd.isna(row.p_adj) else round(float(row.p_adj),4),
                      stars(row.p_adj)]
                for j,v in enumerate(vals,1):
                    c=ws.cell(row=rr,column=j,value=v); c.alignment=CEN
                    if j==6 and v is not None: c.fill=PatternFill('solid',fgColor=rcolor(v))
                    if j==9 and pd.notna(row.p_adj) and row.p_adj<0.05: c.font=Font(bold=True)
                rr+=1
ws.auto_filter.ref=f"A1:J{rr-1}"; ws.freeze_panes='A2'
for j,w in enumerate([7,12,12,8,8,8,6,11,10,12],1): ws.column_dimensions[get_column_letter(j)].width=w

# ---------- Summary ----------
ws=wb.create_sheet("Summary"); ws.cell(row=1,column=1,value="Per pair: peak |r| with lag and p_adj (bold = p_adj<0.05); right column = cross-site direction consistency").font=TITLEF
hdr=['Predictor -> Response']+SHEETS+['Cross-site consistency']
for j,h in enumerate(hdr,1):
    c=ws.cell(row=3,column=j,value=h); c.font=HDRF; c.fill=HDRFILL; c.alignment=CEN; c.border=BORD
r=4
for p in PRED:
    for q in RESP:
        ws.cell(row=r,column=1,value=f"{PN[p]} → {q}"); signs=[]
        for jj,site in enumerate(SHEETS,2):
            d=res[(res.site==site)&(res.pred==p)&(res.resp==q)].dropna(subset=['r'])
            if d.empty: continue
            pk=d.loc[d.r.abs().idxmax()]
            c=ws.cell(row=r,column=jj,value=f"{pk.r:+.2f}{stars(pk.p_adj)}@{laglab(int(pk.lag))}\n(p={pk.p_adj:.3f})")
            c.alignment=CENW; c.fill=PatternFill('solid',fgColor=rcolor(float(pk.r)))
            if pk.p_adj<0.05: c.font=Font(bold=True); signs.append(np.sign(pk.r))
        cons="—"
        if len(signs)>=3:
            cons=(f"consistent negative ({len(signs)}/5 sites sig.)" if all(s<0 for s in signs)
                  else f"consistent positive ({len(signs)}/5 sites sig.)" if all(s>0 for s in signs) else "inconsistent direction")
        ws.cell(row=r,column=2+len(SHEETS),value=cons).alignment=Alignment(horizontal='left',vertical='center'); r+=1
ws.column_dimensions['A'].width=22
for j in range(2,2+len(SHEETS)): ws.column_dimensions[get_column_letter(j)].width=14
ws.column_dimensions[get_column_letter(2+len(SHEETS))].width=22
for rr2 in range(4,r): ws.row_dimensions[rr2].height=30

wb.save(OUT); print("saved:",OUT,"| sheets:",wb.sheetnames)
