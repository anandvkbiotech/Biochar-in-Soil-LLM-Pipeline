from PIL import Image, ImageDraw, ImageFont
import os, glob
from matplotlib import font_manager as fm
Image.MAX_IMAGE_PIXELS=None
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); DPI=600; P=os.path.join(ROOT,'figures','panels','')+''; OUT=os.path.join(ROOT,'figures','assembled','')+''; os.makedirs(OUT,exist_ok=True)
for f in glob.glob(os.environ.get('FONT_DIR','.')+'/*.ttf'): fm.fontManager.addfont(f)
BOLD=ImageFont.truetype(fm.findfont(fm.FontProperties(family=['Times New Roman','serif'],weight='bold')),int(18/72*DPI))
N={'2a':'Fig2a_scale_by_year','2b':'Fig2b_feedstock_by_scale','2c':'Fig2c_crops','2d':'Fig2d_completeness','3a':'Fig3a_direction','3b':'Fig3b_soil_mechanism','3c':'Fig3c_soil_feedstock_bubbles','4a':'Fig4a_modified_vs_pristine','4b':'Fig4b_coamendments','4c':'Fig4c_pH_by_soil','5a':'Fig5a_screening_rerun','5b':'Fig5b_extraction_by_confidence'}
LAY={'Fig2':[['2a','2b'],['2c','2d']],'Fig3':[['3a','3b'],['3c']],'Fig4':[['4a'],['4b','4c']],'Fig5':[['5a','5b']]}
GX,GY,LH,LW=int(0.45*DPI),int(0.3*DPI),int(0.3*DPI),int(0.28*DPI)
for fig,rows in LAY.items():
    R=[[Image.open(P+N[k]+'.png').convert('RGB') for k in row] for row in rows]
    widths=[sum(i.size[0]+LW for i in r)+GX*(len(r)-1) for r in R]; heights=[max(i.size[1] for i in r)+LH for r in R]
    W=max(widths); H=sum(heights)+GY*(len(R)-1); can=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(can); y=0
    for row,r,w,h in zip(rows,R,widths,heights):
        extra=(W-w)//max(len(r),1) if len(r)>1 else 0; x=0 if len(r)>1 else (W-w)//2
        gap=GX+((W-w)//(len(r)-1) if len(r)>1 else 0)
        for k,im in zip(row,r):
            d.text((x,y),k[1],font=BOLD,fill='black'); can.paste(im,(x+LW,y+LH)); x+=im.size[0]+LW+gap
        y+=h+GY
    can.save(OUT+fig+'.png',dpi=(DPI,DPI)); can.save(OUT+fig+'.tif',dpi=(DPI,DPI),compression='tiff_lzw'); can.save(OUT+fig+'.pdf',resolution=DPI)
    print(fig,can.size,f'{W/DPI:.1f}x{H/DPI:.1f} in')
