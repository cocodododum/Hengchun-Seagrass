# fig3_split.py - Redraw Figure 3 colorblind-safe: (a) ridgeline, (b) correlation matrix (Okabe-Ito).
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from matplotlib.patches import Patch
df=pd.read_excel("seagrass_all_data.xlsx", sheet_name="year_annual")
df=df[df['year'].notna()].copy(); df['year']=df['year'].astype(int); df=df[df['year']<=2021]
ATTR=[('AB','aboveground biomass'),('Shoot AB','aboveground weight per grass'),('AB Turnover','aboveground cycle'),
('Canopy height','canopy height'),('Leaf Productivity','leaf productivity'),('BB','underground biomass'),
('Shoot BB','underground weight per grass'),('Cover','cover'),('Shoot Density','density'),
('R/S ratio','root-stem ratio'),('Periphyton biomass','epiphytic algae')]
labels=[s for s,_ in ATTR]; years=np.arange(df['year'].min(),df['year'].max()+1)
M=pd.DataFrame({s:df.set_index('year')[c].reindex(years).values for s,c in ATTR},index=years)
Z=(M-M.mean())/M.std(); C=M.corr()
BLUE="#0072B2"; ORANGE="#E69F00"
plt.rcParams.update({'font.family':'DejaVu Sans','axes.linewidth':0.9})

# ---- (a) alone, big fonts ----
fig,axa=plt.subplots(figsize=(11,9),dpi=300); n=len(labels); GAP=1.95; scale=0.42
for i,lab in enumerate(labels):
    base=(n-1-i)*GAP; z=Z[lab].values.astype(float); y=base+np.clip(z,-2.0,2.0)*scale
    axa.axhline(base,color='0.78',lw=0.6,zorder=1)
    axa.fill_between(years,base,y,where=(z>=0),interpolate=False,color=BLUE,alpha=0.9,lw=0,zorder=2)
    axa.fill_between(years,base,y,where=(z<0),interpolate=False,color=ORANGE,alpha=0.9,lw=0,zorder=2)
    axa.plot(years,y,color='0.25',lw=0.8,zorder=3)
axa.set_yticks([k*GAP for k in range(n)]); axa.set_yticklabels(labels[::-1],fontsize=15)
axa.set_xticks(years); axa.set_xticklabels(years,rotation=90,fontsize=12)
axa.set_xlim(years.min()-0.5,years.max()+0.5); axa.set_ylim(-0.95,(n-1)*GAP+0.95)
for sp in ['top','right','left']: axa.spines[sp].set_visible(False)
axa.tick_params(left=False)
axa.set_title("(a) Standardized annual time series",loc='left',fontsize=17,fontweight='bold',pad=10)
axa.legend(handles=[Patch(facecolor=BLUE,label='above mean (+)'),Patch(facecolor=ORANGE,label='below mean (–)')],
           loc='lower left',bbox_to_anchor=(0,-0.11),ncol=2,frameon=False,fontsize=13)
fig.tight_layout(); fig.savefig("Fig3a_colorblind.png",dpi=300,bbox_inches='tight'); plt.close(fig)

# ---- (b) alone, big fonts, lower triangle ----
fig,axb=plt.subplots(figsize=(10.5,9),dpi=300)
Cm=C.values.copy(); mask=np.triu(np.ones_like(Cm,bool),k=1); Cd=np.ma.masked_where(mask,Cm)
cmap=plt.get_cmap('RdBu_r').copy(); cmap.set_bad('white')
im=axb.imshow(Cd,cmap=cmap,vmin=-1,vmax=1)
for i in range(n):
    for j in range(n):
        if j<=i:
            r=Cm[i,j]; axb.text(j,i,f"{r:.2f}",ha='center',va='center',fontsize=11,
                                 color='white' if abs(r)>0.6 else 'black')
axb.set_xticks(range(n)); axb.set_xticklabels(labels,rotation=90,fontsize=13)
axb.set_yticks(range(n)); axb.set_yticklabels(labels,fontsize=13)
axb.set_xticks(np.arange(-.5,n,1),minor=True); axb.set_yticks(np.arange(-.5,n,1),minor=True)
axb.grid(which='minor',color='white',lw=1.5); axb.tick_params(which='minor',length=0)
for sp in axb.spines.values(): sp.set_visible(False)
axb.set_title("(b) Correlation matrix (yearly)",loc='left',fontsize=17,fontweight='bold',pad=10)
cb=fig.colorbar(im,ax=axb,fraction=0.046,pad=0.04,ticks=[-1,-0.5,0,0.5,1]); cb.set_label("Pearson r",fontsize=13); cb.ax.tick_params(labelsize=12)
fig.tight_layout(); fig.savefig("Fig3b_colorblind.png",dpi=300,bbox_inches='tight'); plt.close(fig)
print("saved Fig3a_colorblind.png + Fig3b_colorblind.png (big fonts)")
