import json, sys, os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as _fm
import glob as _g
for _f in _g.glob(os.environ.get('FONT_DIR', '.') + '/*.ttf'): _fm.fontManager.addfont(_f)
BF = 'Arial' if any(f.name == 'Arial' for f in _fm.fontManager.ttflist) else 'Liberation Sans'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); BASE = os.path.join(ROOT, 'data', 'figure_data'); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'figures', 'assembled'); os.makedirs(OUT, exist_ok=True)
FS,FT,FC,FL=12,11.5,10.5,14
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Liberation Sans'],'font.size':FT,'axes.labelsize':FS,'xtick.labelsize':FT,'ytick.labelsize':FT,'legend.fontsize':FT,'axes.linewidth':0.7,'xtick.major.width':0.7,'ytick.major.width':0.7,'xtick.major.size':3,'ytick.major.size':3,'pdf.fonttype':42,'hatch.linewidth':0.6})
D=json.load(open(f'{BASE}/outcomes_and_mechanisms.json')); C=json.load(open(f'{BASE}/country_counts.json'))
BLUE,LBLUE,ORANGE='#1F4E79','#7FA7D0','#D55E00'
MECHS=['Nutrient retention','Sorption and complexation','Nutrient supply','Microbial promotion','Liming and pH buffering','Aggregation and structure','Cation exchange','Water holding','Redox and electron transfer']
MSHORT=['Nutrient retention','Sorption','Nutrient supply','Microbial promotion','Liming','Aggregation','Cation exchange','Water holding','Redox']
SOILS=['Contaminated','Degraded, low organic matter','Acidic','Paddy, flooded','Neutral','Coarse-textured','Arid, water-stressed','Medium-textured','Alkaline, calcareous','Saline-sodic','Fine-textured']
SSHORT=['Contaminated','Degraded','Acidic','Paddy','Neutral','Coarse','Arid','Medium','Alkaline','Saline-sodic','Fine']
FW,FH=11.6,8.6; fig=plt.figure(figsize=(FW,FH))
def axi(l,t,w,h): return fig.add_axes([l/FW,1-(t+h)/FH,w/FW,h/FH])
ROW=0.215
axa=axi(1.55,0.45,4.1,12*ROW*2+1.75); axb=axi(8.0,0.45,3.45,12*ROW); axc=axi(8.0,0.45+12*ROW+1.75,3.45,12*ROW)
top=C['top10']; y=np.arange(len(top))[::-1]; h=0.3
for i,(name,key,col) in enumerate([('All contributing authors','all',BLUE),('First corresponding author','corresponding',LBLUE),('Study site read by the LLM','study_site',ORANGE)]):
    vals=[C[key].get(k,0) for k in top]; axa.barh(y+(1-i)*h,vals,height=h,color=col,hatch=['', '////', '....'][i], edgecolor='white', linewidth=0, label=name)
    for yy,v in zip(y+(1-i)*h,vals): axa.text(v+90,yy,f'{v:,}',va='center',fontsize=FC,color='#222222')
axa.set_yticks(y); axa.set_yticklabels(top); axa.set_xlim(0,9600); axa.set_xticks([0,2000,4000,6000,8000]); axa.set_xlabel('Records'); axa.set_ylim(-0.58,len(top)-0.42)
axa.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f'{v:,.0f}')); axa.legend(loc='center right',bbox_to_anchor=(1.0,0.38),frameon=False,handlelength=1.4,labelspacing=0.5)
for s in ('top','right'): axa.spines[s].set_visible(False)
def heat(ax,M,rows,cols,cmap,vmax,thresh):
    ax.imshow(M,cmap=cmap,vmin=0,vmax=vmax,aspect='auto')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): v=M[i,j]; ax.text(j,i,f'{v:.0f}',ha='center',va='center',fontsize=FC,color='white' if v>thresh else 'black')
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(cols,rotation=40,ha='right',rotation_mode='anchor'); ax.set_yticks(range(M.shape[0])); ax.set_yticklabels(rows); ax.tick_params(length=2.5,pad=5)
cm=pd.DataFrame(D['country_mech']); cmp_=cm.pivot(index='country',columns='mechanism',values='pct').loc[[c for c,_ in D['top12_aff']],MECHS]
heat(axb,cmp_.values,[f'{c}  ({n:,})' for c,n in D['top12_aff']],MSHORT,'Blues',70,42)
ss=pd.DataFrame(D['site_soil']); ssp=ss.pivot(index='country',columns='soil',values='pct').loc[[c for c,_ in D['top12_site']],SOILS]
heat(axc,ssp.values,[f'{c}  ({n:,})' for c,n in D['top12_site']],SSHORT,'Oranges',60,36)
for ch,(lx,ty) in zip('abc',[(0.05,0.1),(5.95,0.1),(5.95,0.1+12*ROW+1.75)]): fig.text(lx/FW,1-ty/FH,ch,fontsize=FL,fontweight='bold', fontfamily=BF,ha='left',va='top')
kw=dict(bbox_inches='tight',pad_inches=0.08)
fig.savefig(f'{OUT}/Fig1.png',dpi=600,**kw); fig.savefig(f'{OUT}/Fig1.pdf',**kw); fig.savefig(f'{OUT}/Fig1.tif',dpi=600,pil_kwargs={'compression':'tiff_lzw'},**kw)
