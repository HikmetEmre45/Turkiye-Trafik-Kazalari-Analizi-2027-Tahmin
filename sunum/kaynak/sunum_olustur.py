import json, math
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,LogNorm
from matplotlib.patches import Polygon,Patch
from matplotlib.collections import PatchCollection
from matplotlib.ticker import FuncFormatter
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR

P=Path('.');G=P/'gfx';G.mkdir(exist_ok=True)
data=Path('../..')
df=pd.read_csv(data/'veri/TUIK_81_Il_Trafik_Kazalari_2016_2025.csv')
regions={'Marmara':[22,39,59,34,41,54,77,16,11,10,17],'Ege':[35,45,9,48,20,64,43,3],'Akdeniz':[7,32,15,33,1,80,46,31],'İç Anadolu':[6,26,42,70,71,40,50,68,51,38,66,58,18],'Karadeniz':[14,81,67,74,78,37,57,55,5,19,60,52,28,29,61,53,8,69],'Doğu Anadolu':[24,25,36,75,76,4,62,12,49,13,65,30,23,44],'Güneydoğu Anadolu':[27,79,2,63,21,47,72,56,73]}
mapreg={p:r for r,ps in regions.items() for p in ps}
df['bolge']=df.plaka.map(mapreg); assert len(mapreg)==81 and df.bolge.notna().all()
K='olumlu_yaralanmali_kaza_sayisi'; A='Yerleşim Yeri'; B='Yerleşim Yeri Dışı'
r=df.pivot_table(index='bolge',columns='yerlesim_yeri',values=K,aggfunc='sum');r['toplam']=r.sum(axis=1);r=r.sort_values('toplam',ascending=False)
il=df.pivot_table(index=['bolge','plaka','il'],columns='yerlesim_yeri',values=K,aggfunc='sum').reset_index();il['toplam']=il[A]+il[B];il['dis_oran']=il[B]/il.toplam*100
annual=df.groupby('yil')[[K,'olu_sayisi','yarali_sayisi']].sum();a=df.groupby('yerlesim_yeri')[[K,'olu_sayisi','yarali_sayisi']].sum()
score=pd.read_csv(data/'sonuclar/02_model_karsilastirma_il.csv');fut=pd.read_csv(data/'sonuclar/2027_81_il_kaza_tahminleri.csv')
fut['bolge']=fut.plaka.map(mapreg);fy=fut.groupby('bolge')[['2025_gercek_kaza','Gradient Boosting','XGBoost','Geçmiş 2 yıl trendi']].sum()
allpred=pd.read_csv(data/'sonuclar/05_tum_modeller_tahminler.csv')
mgb=allpred[(allpred.hedef_yil==2027)&(allpred.model=='Gradient Boosting')&(allpred.il=='Manisa')].set_index('yerlesim_yeri')
BLUE='#1F65A6'; RED='#D4434B'; NAVY='#122337'; INK='#173249'; MUTED='#5A7185'; BG='#F4F7FA'; WHITE='#FFFFFF'; GRID='#D9E3EB'; SOFT='#E9F0F7'; GOLD='#FFC65B'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':INK,'axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':INK,'axes.facecolor':WHITE,'figure.facecolor':WHITE,'savefig.facecolor':WHITE})
def fmt(n): return f'{int(round(n)):,}'.replace(',','.')
def pct(n,d=1): return f'{n:.{d}f}'.replace('.',',')+'%'
def save(fig,name):
 p=G/(name+'.png');fig.savefig(p,dpi=160,bbox_inches='tight',pad_inches=.1);plt.close(fig);return p
def axis_style(ax):
 ax.grid(axis='x',color=GRID,alpha=.8,linewidth=.7,zorder=0)
 ax.set_axisbelow(True);ax.tick_params(axis='both',length=0)
 ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos:fmt(v)))

def stacked(tbl,labels,name,wide=9.2,height=4.8,fontsize=10.5):
 fig,ax=plt.subplots(figsize=(wide,height));y=np.arange(len(tbl));v1=tbl[A].to_numpy();v2=tbl[B].to_numpy();tot=v1+v2
 ax.barh(y,v1,color=BLUE,height=.68,label='Yerleşim içi',zorder=3)
 ax.barh(y,v2,left=v1,color=RED,height=.68,label='Yerleşim dışı',zorder=3)
 ax.set_yticks(y,labels,fontsize=fontsize);ax.invert_yaxis();axis_style(ax)
 mx=tot.max();ax.set_xlim(0,mx*1.20)
 for p,v in enumerate(tot):ax.text(v+mx*.015,p,fmt(v),va='center',size=fontsize-0.2,color=INK,weight='bold')
 ax.set_xlabel('Ölümlü veya yaralanmalı kaza sayısı',fontsize=9.5)
 ax.legend(loc='lower right',bbox_to_anchor=(1,.99),ncol=2,frameon=False,fontsize=9)
 fig.subplots_adjust(left=.22,right=.97,top=.94,bottom=.12)
 return save(fig,name)

# Graphs
region_g=stacked(r,[f'{i+1}. {n}' for i,n in enumerate(r.index)],'regions',wide=10.3,height=4.55,fontsize=12)
regional_graphs={}
for rank,(b,rr) in enumerate(r.iterrows(),1):
 q=il[il.bolge==b].sort_values('toplam',ascending=False)
 labels=[f'{i+1:02d}  {a}' for i,a in enumerate(q.il)]
 regional_graphs[b]=stacked(q,labels,f'region_{rank}',wide=9.3,height=5.1,fontsize=10.0 if len(q)>14 else 11)
fig,ax=plt.subplots(figsize=(10.4,4.0))
ax.plot(annual.index,annual[K],lw=3,color=BLUE,marker='o',markersize=5);ax.fill_between(annual.index,annual[K],alpha=.12,color=BLUE)
ax.axvspan(2019.7,2020.3,color=RED,alpha=.10)
for y in [2016,2020,2025]:
 v=annual.loc[y,K];ax.annotate(fmt(v),(y,v),xytext=(0,12),textcoords='offset points',ha='center',fontsize=11,fontweight='bold',color=RED if y==2020 else BLUE)
ax.set_xticks(annual.index);ax.set_ylim(0,annual[K].max()*1.16);ax.grid(axis='y',color=GRID);ax.set_axisbelow(True);ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v)));ax.tick_params(length=0)
ax.set_ylabel('Kaza sayısı');fig.subplots_adjust(left=.10,right=.96,top=.92,bottom=.13)
trend_g=save(fig,'trend')

# Map: original publicly available geometry, province aggregation, log color scale.
geo=json.load(open('tr-iller.json'));assert len(geo['features'])==81
vmap=il.set_index('plaka').toplam.to_dict()
def drawmap(vmap,name,cbarlabel):
 fig,ax=plt.subplots(figsize=(10.5,4.25))
 polygons=[];values=[]
 for ft in geo['features']:
  code=int(ft['properties']['plaka']);coords=ft['geometry']['coordinates'];typ=ft['geometry']['type']
  if typ=='Polygon': coords=[coords]
  for poly in coords:
   if len(poly[0])<3:continue
   polygons.append(Polygon(poly[0],closed=True));values.append(vmap[code])
 cmap=LinearSegmentedColormap.from_list('traffic',['#E6EEF8','#75AAD6','#1B5B9B','#E65A5D','#A42135'])
 pc=PatchCollection(polygons,cmap=cmap,norm=LogNorm(vmin=max(1,min(vmap.values())),vmax=max(vmap.values())),edgecolor='white',linewidth=.45)
 pc.set_array(np.asarray(values,dtype=float));ax.add_collection(pc);ax.autoscale_view();ax.set_aspect(1/np.cos(np.deg2rad(39)));ax.set_axis_off()
 c=fig.colorbar(pc,ax=ax,orientation='horizontal',fraction=.06,pad=.05,aspect=42)
 c.set_label(cbarlabel,color=MUTED,fontsize=10);c.ax.tick_params(labelsize=9);c.formatter=FuncFormatter(lambda v,p:fmt(v));c.update_ticks();c.outline.set_visible(False)
 fig.subplots_adjust(left=.015,right=.985,top=.99,bottom=.13)
 return save(fig,name)
map_g=drawmap(vmap,'map_history','10 yıllık kaza sayısı (logaritmik renk ölçeği)')
fmap=drawmap(fut.set_index('plaka')['Gradient Boosting'].to_dict(),'map_forecast','2027 Gradient Boosting kaza tahmini (logaritmik renk ölçeği)')

fig,axs=plt.subplots(1,2,figsize=(10.6,4.25),gridspec_kw={'width_ratios':[1,1.15]})
a0=axs[0];p=a[K].to_numpy();a0.pie(p,colors=[BLUE,RED],startangle=90,wedgeprops={'width':.34,'edgecolor':'white'},autopct=lambda x:pct(x),pctdistance=.82,textprops={'fontweight':'bold','color':'white','fontsize':12});a0.text(0,0,'2,05 milyon\nkaza',ha='center',va='center',color=INK,fontsize=16,fontweight='bold');a0.legend([A,B],loc='lower center',bbox_to_anchor=(.5,-.12),frameon=False,fontsize=10);a0.set_title('Kaza sayısı dağılımı',weight='bold',color=INK)
a1=axs[1];rates=100*a.olu_sayisi/a[K];bars=a1.bar(['Yerleşim içi','Yerleşim dışı'],rates,color=[BLUE,RED],width=.56);a1.set_ylim(0,9.0);a1.grid(axis='y',color=GRID);a1.set_axisbelow(True);a1.set_title('100 kaza başına ölü sayısı',weight='bold',color=INK)
for v,bb in zip(rates,bars):a1.text(bb.get_x()+bb.get_width()/2,v+.24,f'{v:.2f}'.replace('.',','),ha='center',fontweight='bold',fontsize=17)
fig.subplots_adjust(wspace=.28)
sev_g=save(fig,'severity')

# National cause counts (2025 TÜİK; counts of recorded faults, not accident counts).
cause_names=['Hızı yol/hava/trafiğe\nuydurmamak','Kavşakta geçiş\nönceliğine uymamak','Arkadan çarpmak']
ca=[114636,52974,29735];fig,ax=plt.subplots(figsize=(10.1,3.6))
pos=np.arange(3);ax.barh(pos,ca,color=[RED,BLUE,'#7FA9CA'],height=.58);ax.set_yticks(pos,cause_names,fontsize=12);ax.invert_yaxis();ax.set_xlim(0,max(ca)*1.20);axis_style(ax)
for j,x in enumerate(ca):ax.text(x+1500,j,fmt(x),va='center',weight='bold',fontsize=12)
ax.set_xlabel('Kayda geçen sürücü kusuru sayısı');fig.subplots_adjust(left=.29,right=.97,top=.97,bottom=.16);cause_g=save(fig,'causes')

models=['Geçmiş 2 yıl trendi','Son gözlem','Gradient Boosting','Random Forest','XGBoost']
s2=score[score.ufuk.eq(2)].pivot(index='model',columns='donem',values='WAPE_yuzde').reindex(models)
fig,ax=plt.subplots(figsize=(10.0,4.1));pos=np.arange(len(models));bars1=ax.barh(pos-.18,s2.Dogrulama_2023_2024,.33,color=BLUE,label='2023–24 doğrulama');bars2=ax.barh(pos+.18,s2.Test_2025,.33,color=RED,label='2025 test')
ax.set_yticks(pos,models,fontsize=11);ax.invert_yaxis();ax.set_xlim(0,44);ax.grid(axis='x',color=GRID);ax.set_axisbelow(True);ax.tick_params(length=0)
for bars in [bars1,bars2]:
 for bb in bars:ax.text(bb.get_width()+.6,bb.get_y()+bb.get_height()/2,pct(bb.get_width(),2),va='center',fontsize=9)
ax.legend(loc='lower right',bbox_to_anchor=(1,1),frameon=False,ncol=2,fontsize=10);ax.set_xlabel('WAPE (%) — düşük daha iyi');fig.subplots_adjust(left=.27,top=.87,bottom=.14,right=.98);score_g=save(fig,'model')

top=fut.nlargest(10,'Gradient Boosting').sort_values('Gradient Boosting');fig,ax=plt.subplots(figsize=(9.4,5.0));pos=np.arange(len(top));ax.barh(pos-.18,top['2025_gercek_kaza'],.33,color=BLUE,label='2025 gerçek');ax.barh(pos+.18,top['Gradient Boosting'],.33,color=RED,label='2027 tahmin')
ax.set_yticks(pos,top.il,fontsize=10.5);axis_style(ax);ax.set_xlim(0,top['Gradient Boosting'].max()*1.17)
for j,v in enumerate(top['Gradient Boosting']):ax.text(v+500,j+.18,fmt(v),va='center',fontsize=10,weight='bold')
ax.legend(loc='lower right',bbox_to_anchor=(1,1),ncol=2,frameon=False);fig.subplots_adjust(left=.17,top=.89,right=.97,bottom=.10);forecast_g=save(fig,'forecast')
fy=fy.sort_values('Gradient Boosting',ascending=False);fig,ax=plt.subplots(figsize=(9.8,4.6));pos=np.arange(len(fy));ax.barh(pos-.18,fy['2025_gercek_kaza'],.33,color=BLUE,label='2025 gerçek');ax.barh(pos+.18,fy['Gradient Boosting'],.33,color=RED,label='2027 tahmin')
ax.set_yticks(pos,fy.index,fontsize=11);ax.invert_yaxis();axis_style(ax);ax.set_xlim(0,fy['Gradient Boosting'].max()*1.18)
for j,v in enumerate(fy['Gradient Boosting']):ax.text(v+fy['Gradient Boosting'].max()*.012,j+.18,fmt(v),va='center',fontsize=10,weight='bold')
ax.legend(loc='lower right',bbox_to_anchor=(1,1),ncol=2,frameon=False);fig.subplots_adjust(left=.25,top=.90,right=.97,bottom=.10);future_region_g=save(fig,'future_regions')

man=df[df.il.eq('Manisa')].groupby('yil')[K].sum()
fig,ax=plt.subplots(figsize=(9.0,4.1));ax.plot(man.index,man,marker='o',lw=3,color=BLUE,label='TÜİK gerçek')
value=int(fut[fut.il=='Manisa']['Gradient Boosting'].iloc[0]);tr=int(fut[fut.il=='Manisa']['Geçmiş 2 yıl trendi'].iloc[0]);xg=int(fut[fut.il=='Manisa']['XGBoost'].iloc[0])
ax.plot([2025,2027],[man.iloc[-1],value],'o--',lw=2.8,color=RED,label='2027 Gradient Boosting')
ax.scatter([2027],[tr],marker='D',s=46,color='#B0813F',label='Trend referansı');ax.scatter([2027],[xg],marker='s',s=46,color='#648FBC',label='XGBoost')
ax.axvline(2025.6,ls=':',color=MUTED);ax.set_xticks(range(2016,2028));ax.set_ylabel('Kaza sayısı');ax.set_ylim(0,10000);ax.grid(axis='y',color=GRID);ax.tick_params(length=0);ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v)));ax.legend(loc='upper left',ncol=2,frameon=False,fontsize=9);fig.subplots_adjust(left=.10,right=.96,top=.96,bottom=.13);man_g=save(fig,'manisa')

# Presentation building: native text, editable cards, clear headings and graph images
prs=Presentation();prs.slide_width=Inches(13.3333);prs.slide_height=Inches(7.5)
W=13.3333;H=7.5
def col(s): return RGBColor.from_string(s.replace('#',''))
def rect(s,x,y,w,h,fill,line=None,radius=False):
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
 sh.fill.solid();sh.fill.fore_color.rgb=col(fill);sh.line.fill.background() if not line else None
 if line:sh.line.color.rgb=col(line);sh.line.width=Pt(.65)
 return sh
def text(s,txt,x,y,w,h,size=18,color=INK,bold=False,align=PP_ALIGN.LEFT,font='Aptos',valign=MSO_ANCHOR.TOP,margin=0):
 box=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h));tf=box.text_frame;tf.clear();tf.word_wrap=True
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=Inches(margin);tf.vertical_anchor=valign
 for i,ln in enumerate(txt.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.alignment=align;p.space_after=Pt(3)
  run=p.add_run();run.text=ln;run.font.name=font;run.font.size=Pt(size);run.font.bold=bold;run.font.color.rgb=col(color)
 return box
def section(s,n,title,subtitle,tag='ANALİZ'):
 rect(s,0,0,W,H,BG);rect(s,0,0,W,.12,BLUE);rect(s,W-2.3,0,2.3,.12,RED)
 text(s,tag.upper(),.52,.25,9,.27,11,BLUE,True)
 text(s,title,.52,.58,12.27,.57,30,INK,True)
 text(s,subtitle,.54,1.24,12.18,.35,14,MUTED)
 rect(s,.52,7.08,12.3,.025,GRID)
 text(s,'HİKMET EMRE GÜLTEKİN  |  BAĞIMSIZ ÖĞRENCİ ÇALIŞMASI',.55,7.17,10.2,.18,9,MUTED)
 text(s,f'{n:02d}',12.1,7.12,.65,.25,12,BLUE,True,PP_ALIGN.RIGHT)
def slide(title,subtitle,tag='ANALİZ'):
 s=prs.slides.add_slide(prs.slide_layouts[6]);section(s,len(prs.slides),title,subtitle,tag);return s
def box(s,x,y,w,h,fill=WHITE):return rect(s,x,y,w,h,fill,GRID,True)
def pic(s,p,x,y,w,h):
 from PIL import Image
 with Image.open(p) as im:iw,ih=im.size
 scale=min(w/iw,h/ih);width=iw*scale;height=ih*scale
 s.shapes.add_picture(str(p),Inches(x+(w-width)/2),Inches(y+(h-height)/2),Inches(width),Inches(height))
def card(s,x,y,w,h,number,label,sub='',accent=BLUE):
 box(s,x,y,w,h);rect(s,x+.08,y+.16,.08,h-.32,accent);text(s,number,x+.27,y+.22,w-.45,.58,28,accent,True)
 text(s,label,x+.27,y+.84,w-.52,.45,15,INK,True); 
 if sub:text(s,sub,x+.27,y+1.26,w-.52,h-1.32,12,MUTED)
def callout(s,x,y,w,h,title,body,accent=BLUE):
 box(s,x,y,w,h);rect(s,x+.05,y+.08,.06,h-.16,accent);text(s,title,x+.2,y+.16,w-.38,.40,15,accent,True);text(s,body,x+.2,y+.65,w-.39,h-.72,14,INK)
def footer_source(s,txt):
 text(s,txt,.61,6.80,12.05,.22,9,MUTED)
def foot(s,txt):
 text(s,txt,.62,6.67,12.08,.37,11,MUTED)
def chip(s,x,y,w,txt,accent=BLUE):
 rect(s,x,y,w,.46,accent,radius=True);text(s,txt,x+.05,y+.085,w-.10,.31,12,WHITE,True,PP_ALIGN.CENTER)
def card_number(s,x,y,w,h,heading,number,body,c=BLUE):
 box(s,x,y,w,h);text(s,heading,x+.18,y+.17,w-.34,.34,13,MUTED,True);text(s,number,x+.18,y+.57,w-.34,.65,29,c,True);text(s,body,x+.18,y+1.30,w-.34,h-1.3,13,INK)
def source(s,txt): text(s,txt,.6,6.83,12,.18,8.5,MUTED)

# 1. Cover
s=prs.slides.add_slide(prs.slide_layouts[6]);rect(s,0,0,W,H,NAVY);rect(s,0,0,.14,H,BLUE);rect(s,0,0,W,.12,RED);rect(s,9.55,.12,3.78,7.38,'#172C43')
# subtle lane-divider motif
for yy in [0.4,1.35,2.3,3.25,4.2,5.15,6.1]:rect(s,11.45,yy,.11,.58,'#446078')
rect(s,9.80,0,.07,H,RED);rect(s,13.05,0,.07,H,BLUE)
text(s,'TRAFİK GÜVENLİĞİ  •  VERİ ANALİTİĞİ',.65,.52,8.5,.38,15,'#A4C9ED',True)
text(s,'Türkiye’de trafik\nkazaları',.65,1.15,8.6,2.1,48,WHITE,True)
text(s,'10 yıllık il analizi ve 2027 öngörüsü',.67,3.55,8.5,.62,25,'#D9E9F8')
text(s,'Gerçek TÜİK verisi • Makine öğrenmesi • Müdahale önerileri',.69,4.35,8.35,.70,18,'#BFD2E6')
chip(s,.72,5.30,1.65,'81 İL',BLUE);chip(s,2.55,5.30,1.75,'7 BÖLGE',RED);chip(s,4.48,5.30,2.4,'2016–2025',BLUE)
text(s,'Hikmet Emre Gültekin',.72,6.17,8,.40,21,WHITE,True)
text(s,'Manisa Celal Bayar Üniversitesi  |  Büyük Veri Analistliği',.74,6.63,8.5,.36,13,'#C8D9E8')
text(s,'2027',9.92,2.34,2.93,.92,45,WHITE,True,PP_ALIGN.CENTER)
text(s,'TAHMİN\nVE ÖNERİ',10,3.40,2.74,1.16,21,'#A4C9ED',True,PP_ALIGN.CENTER)
text(s,'BAĞIMSIZ ÖĞRENCİ ÇALIŞMASI\nResmî kurum raporu değildir.',9.96,6.45,2.87,.7,11,'#D4E4F4',False,PP_ALIGN.CENTER)

# 2 data
s=slide('Araştırmanın kapsamı','10 yıllık gerçek verideki ölçümler: ölümlü veya yaralanmalı trafik kazaları.','VERİ')
card(s,.58,1.78,4.05,1.92,fmt(annual[K].sum()),'Kaza','2016–2025 toplam',BLUE)
card(s,4.79,1.78,3.9,1.92,fmt(annual.olu_sayisi.sum()),'Hayatını kaybeden','Kaza sonrası 30 günlük tanım dahil',RED)
card(s,8.86,1.78,3.90,1.92,fmt(annual.yarali_sayisi.sum()),'Yaralı','TÜİK kayıtlarının toplamı',BLUE)
callout(s,.58,3.94,6.0,2.49,'VERİ SETİ','81 il × 10 yıl × 2 yerleşim türü = 1.620 satır.\nKaza, ölü ve yaralı sayıları ayrı sütunlar olarak alınmıştır.\nMaddi hasarlı kazalar kapsam dışıdır.',BLUE)
callout(s,6.80,3.94,5.96,2.49,'NE ÖLÇÜYORUZ?','Yerleşim içi/dışı, kaza tutanağındaki konum sınıfıdır. İdari kırsal veya polis/jandarma görev sınırı ile birebir aynı değildir.',RED)
source(s,'Kaynak: TÜİK MEDAS — Trafik Kaza İstatistikleri, 2016–2025.')

# 3 trend
s=slide('Kazalar on yılda arttı','2025, incelenen dönemde en yüksek kaza sayısının kaydedildiği yıl.','TÜRKİYE')
box(s,.57,1.76,9.03,4.75);pic(s,trend_g,.74,1.93,8.72,4.42)
card_number(s,9.78,1.78,2.96,1.76,'2016 → 2025','%55,7','Kaza sayısındaki değişim',RED)
card_number(s,9.78,3.71,2.96,2.60,'2025',fmt(288321),'Ölümlü/yaralanmalı kaza; yıllık verideki en yüksek seviye.',BLUE)
source(s,'Kaynak: TÜİK MEDAS, 2016–2025. 2020 düşüşünün nedenini veri tek başına göstermez.')

# 4 region
s=slide('En çok kaza Marmara’da','2016–2025 toplamı; iller coğrafi bölgelerine göre gruplandırılmıştır.','7 BÖLGE')
box(s,.58,1.76,9.25,4.82);pic(s,region_g,.68,1.91,9.05,4.56)
card_number(s,10.0,1.76,2.75,1.9,'Marmara','%24,49','Türkiye toplamındaki pay',BLUE)
card_number(s,10.0,3.79,2.75,2.79,'Ege','349.278','Kaza ile 3. sırada. İç Anadolu ikinci, Akdeniz dördüncü.',RED)
source(s,'Kaynak: TÜİK MEDAS. İl merkezlerine dayalı 7 bölge eşlemesi, resmî İBBS sınıflaması değildir.')

# 5 map
s=slide('Kaza sayısının Türkiye haritası','10 yıllık il toplamları: koyulaşan renk daha yüksek kayıtlı kaza sayısını gösterir.','81 İL')
box(s,.57,1.76,10.1,4.76);pic(s,map_g,.72,1.87,9.8,4.46)
card_number(s,10.80,1.78,1.96,2.13,'İstanbul','224.019','İl toplamı',RED)
callout(s,10.80,4.06,1.96,2.42,'DİKKAT','Nüfus veya trafik hacmine göre kişi başı risk değildir.',BLUE)
source(s,'Veri: TÜİK MEDAS. Harita: Turkey-Maps-GeoJSON / Trafik Kaza Analiz Paneli; renkler il toplamlarını gösterir.')

# 6–12 All seven regions, entire lists.
for rank,(b,rr) in enumerate(r.iterrows(),1):
 q=il[il.bolge==b].sort_values('toplam',ascending=False);lead=q.iloc[0];outlead=q.loc[q[B].idxmax()];sharelead=q.loc[q.dis_oran.idxmax()];share=100*rr[B]/rr.toplam
 s=slide(f'{rank:02d}  |  {b} Bölgesi',f'{len(q)} ilin tamamı — 2016–2025 kaza sayısına göre büyükten küçüğe.','BÖLGE İÇİ SIRALAMA')
 box(s,.58,1.73,9.15,4.98);pic(s,regional_graphs[b],.65,1.84,9.0,4.78)
 card_number(s,9.89,1.73,2.88,1.70,'Bölge toplamı',fmt(rr.toplam),f'Türkiye payı: {pct(rr.toplam/annual[K].sum()*100,2)}',BLUE)
 card_number(s,9.89,3.57,2.88,1.66,'En fazla kaza',lead.il,fmt(lead.toplam)+' kaza',RED)
 # small but informative area split
 text(s,'Yerleşim dışı',10.05,5.45,2.45,.3,13,MUTED,True);text(s,pct(share,1),10.05,5.76,2.45,.55,25,RED,True)
 text(s,f'En çok dış kaza: {outlead.il} ({fmt(outlead[B])})',10.05,6.30,2.60,.38,11,INK)
 source(s,'Kaynak: TÜİK MEDAS 2016–2025. Mavi: yerleşim içi; kırmızı: yerleşim dışı; sayı: toplam.')

# 13 difference
s=slide('Yerleşim dışında kazalar daha ağır sonuçlanıyor','Kazaların çoğu yerleşim içinde, ancak dışarıda kaza başına ölü sayısı daha yüksek.','ŞİDDET VE KONUM')
box(s,.58,1.76,9.4,4.84);pic(s,sev_g,.72,1.93,9.12,4.48)
card_number(s,10.13,1.76,2.64,2.25,'Şiddet oranı','3,84 kat','100 kaza başına ölü sayısı dışarıda daha yüksek.',RED)
callout(s,10.13,4.20,2.64,2.4,'ÖNERİ','Yerleşim dışındaki yolları yalnızca kaza adediyle değil, can kaybı ve trafik hacmiyle birlikte incele.',BLUE)
source(s,'Kaynak: TÜİK MEDAS, 2016–2025. Ölüm/kaza oranı kişi başına risk değildir.')

# 14 fault graph
s=slide('Hız ve kavşak kusurları öne çıkıyor','2025 Türkiye geneli; üç yüksek sürücü kusuru, müdahale adayları için ipucu.','MÜDAHALEYE DAYANAK')
box(s,.60,1.77,8.94,4.77);pic(s,cause_g,.71,2.00,8.71,4.23)
callout(s,9.73,1.77,3.03,2.12,'HIZ YÖNETİMİ','En sık görülen kusur, hızın yol ve trafik koşullarına uygun olmamasıdır.',RED)
callout(s,9.73,4.03,3.03,2.51,'KAVŞAK ETÜDÜ','Geçiş önceliği kusuru, kavşak denetimi ve güvenli tasarımın değerlendirilmesine gerekçe olabilir.',BLUE)
source(s,'Kaynak: TÜİK Karayolu Trafik Kaza İstatistikleri, 2025. Kusur sayıları kaza sayısı değildir; il/konum ayrımı yoktur.')

# 15 ML
s=slide('Hangi tahmin yöntemi daha iyi?','2023–24 doğrulama ve 2025 bağımsız test; iki yıl ileriye tahmin.','MAKİNE ÖĞRENMESİ')
box(s,.59,1.76,9.24,4.83);pic(s,score_g,.69,1.91,9.04,4.53)
callout(s,9.98,1.75,2.78,2.36,'2025 TESTİ','Gradient Boosting %8,74; Random Forest %8,81; XGBoost %21,67 WAPE.',RED)
callout(s,9.98,4.24,2.78,2.36,'DOĞRULAMA','Basit 2 yıllık trend %12,46 ile en iyi genel yöntem. ML içinde XGBoost önde.',BLUE)
source(s,'WAPE = toplam mutlak hata / gerçek toplam. Düşük daha iyi; 2025 testine bakarak model yeniden seçilmedi.')

# 16 forecast top
s=slide('2027: en yüksek tahminler hangi illerde?','Gradient Boosting senaryosu; 2025 gerçek kayıtlarıyla karşılaştırılmıştır.','2027 ÖNGÖRÜSÜ')
box(s,.58,1.74,9.20,4.96);pic(s,forecast_g,.67,1.88,9.01,4.71)
card_number(s,9.93,1.74,2.83,2.04,'Türkiye tahmini',fmt(fut['Gradient Boosting'].sum()),'Gradient Boosting senaryosu',RED)
callout(s,9.93,3.94,2.83,2.70,'KARŞILAŞTIRMA','Trend: 362.200.\nXGBoost: 339.220.\nFarklı yöntemler farklı sonuç üretir; bunlar kesin sayı değildir.',BLUE)
source(s,'2027 tahmini 2025 sonuna kadar bilinen verilerle, doğrudan iki yıl ileriye hesaplanmıştır.')

# 17 forecast regions map and chart
s=slide('2027 bölge bazlı kaza öngörüsü','Gradient Boosting tahminleri: il sonuçları coğrafi bölgelere toplanmıştır.','2027 ÖNGÖRÜSÜ')
box(s,.56,1.74,7.03,4.97);pic(s,future_region_g,.65,1.9,6.85,4.73)
box(s,7.76,1.74,4.99,4.97);pic(s,fmap,7.88,2.05,4.75,3.28)
text(s,'Tahmin haritası',8.11,5.45,4.3,.36,15,INK,True);text(s,'Koyu renk: yüksek tahmini kaza adedi. Bireysel risk veya belirli yol kesimi değildir.',8.11,5.85,4.35,.72,12,MUTED)
source(s,'Model çıktısı: Gradient Boosting. TÜİK 2016–2025; harita geometrisi aynı kaynak.')

# 18 Manisa
s=slide('Manisa: 2027 için örnek değerlendirme','2025 gerçek: 6.528 kaza. 2027 Gradient Boosting: 8.365 kaza tahmini.','YEREL ÖRNEK')
box(s,.57,1.76,8.15,4.89);pic(s,man_g,.68,1.96,7.93,4.49)
card_number(s,8.87,1.76,3.87,1.84,'Yerleşim içi',fmt(mgb.loc[A,'tahmin_kaza']),'2027 tahmin • 2025 gerçek: 5.580',BLUE)
card_number(s,8.87,3.77,3.87,1.84,'Yerleşim dışı',fmt(mgb.loc[B,'tahmin_kaza']),'2027 tahmin • 2025 gerçek: 948',RED)
text(s,'2027 trend referansı: 8.322  |  XGBoost: 7.650',8.99,5.88,3.55,.60,12,MUTED,True)
source(s,'Tahmin, trafik güvenliği yönünden inceleme önceliği verir; Manisa’da hangi kavşağa radar gerektiğini göstermez.')

# 19 decision matrix with condition/data required (built as native text)
s=slide('Ne zaman hangi müdahale düşünülmeli?','Müdahalenin seçimi yerel kaza türü ve saha incelemesine bağlıdır.','KARAR MATRİSİ')
xs=[.62,3.65,7.94];ws=[2.91,4.15,4.76]
headers=['ÖLÇÜLEN SORUN','ADAY MÜDAHALE','GEREKLİ EK VERİ']
for x,w,h in zip(xs,ws,headers):rect(s,x,1.8,w,.51,NAVY);text(s,h,x+.13,1.91,w-.27,.28,12,WHITE,True)
rows=[
 ('Kavşakta çarpışma','Kavşak geometrisi ve sinyalizasyon etüdü; geçiş önceliği düzenlemesi.','Kaza noktası, çarpışma türü, trafik akımı, yaya hareketi.'),
 ('Gece yoğunlaşan kazalar','Aydınlatma, yol işaretleri ve görüş mesafesi iyileştirmesi.','Saat, gün ışığı durumu, mevcut aydınlatma ölçümü, yol türü.'),
 ('Hız ihlali yoğunluğu','Hız sınırı ve yol tasarımının gözden geçirilmesi; uygun yerde radar/EDS.','Ölçülen hız dağılımı, hız ihlali oranı, yol sınıfı.'),
 ('Davranış kaynaklı ihlaller','Yetkili birimlerin emniyet kemeri, dikkat ve alkol gibi konularda trafik denetimi.','Yerel kusur kayıtları, ihlal türleri, maruziyet; mevzuata uygunluk.')]
for j,row in enumerate(rows):
 y=2.38+j*1.03
 for i,(x,w,t) in enumerate(zip(xs,ws,row)):
  rect(s,x,y,w,.96,WHITE if j%2==0 else SOFT,GRID)
  text(s,t,x+.13,y+.11,w-.26,.80,13 if i else 14,INK, i==0)
source(s,'Kaynaklar: WHO Speed Management (2023), WHO Global Plan 2021–2030, KGM Kara Nokta Elkitabı. Koşullu öneriler.')

# 20 city/rural two columns
s=slide('Yerleşim içi ve dışı için öneri çerçevesi','Kaza sayılarına göre inceleme önceliği; müdahale kararını ek yerel veri belirler.','TRAFİK GÜVENLİĞİ')
box(s,.58,1.75,6.05,4.81);rect(s,.60,1.77,6.01,.59,BLUE);text(s,'YERLEŞİM İÇİ',.84,1.91,5.5,.32,17,WHITE,True)
box(s,6.80,1.75,5.95,4.81);rect(s,6.82,1.77,5.91,.59,RED);text(s,'YERLEŞİM DIŞI',7.07,1.91,5.5,.32,17,WHITE,True)
left=[('1  Kavşak ve yaya geçidi','Yaya yoğunluğu veya geçiş önceliği kusuru doğrulanırsa tasarım ve sinyal etüdü.'),('2  Aydınlatma','Gece yoğunluğunun ve yetersiz görüşün tespit edildiği yerlerde inceleme.'),('3  Hız ve trafik denetimi','Ölçülen hız/ihlal durumuna göre hız yönetimi ve yetkili birim denetimi.')]
right=[('1  Hız yönetimi','Ölçülen hız ihlalleri ve yol işlevine göre uygun hız tedbiri.'),('2  Yol ve görüş güvenliği','Viraj/çıkış/çarpışma kayıtları varsa çizgi, bariyer, görüş ve kavşak etüdü.'),('3  Hedefli denetim ve görünürlük','Yerel kusur ve gece verisine dayalı trafik denetimi, işaretleme ve aydınlatma.')]
for x,items,c in [(.86,left,BLUE),(7.07,right,RED)]:
 for j,(h,b) in enumerate(items):
  y=2.64+j*1.22;text(s,h,x,y,5.35,.34,16,c,True);text(s,b,x,y+.40,5.33,.74,13.5,INK)
source(s,'İl/yerleşim verisinden doğrudan radar, çevirme ya da kavşak yeri belirlenemez; karar yetkili birimlere aittir.')

# 21 roadmap
s=slide('Veriyi sahaya dönüştürmek','Önerilen çalışma yöntemi: yüksek kaza sayısı ve ağır sonuçlardan hareketle inceleme.','UYGULAMA PLANI')
steps=[('01','ÖNCELİKLENDİR','İl/yerleşim sayıları ile ağır sonuçları karşılaştır.','İl toplamı + şiddet'),('02','YEREL VERİYİ TOPLA','Nokta, zaman, kaza türü, yol türü, hız, trafik hacmi.','Kara nokta etüdü'),('03','ADAY ÖNLEMİ SEÇ','Kavşak, ışıklandırma, radar veya denetim seçeneklerini ölçüme göre değerlendir.','Yetkili kurumlarla'),('04','ETKİYİ ÖLÇ','Önce-sonra kaza ve ağır sonuç karşılaştırması; araç-km ve benzer yolları dikkate al.','İyileşme kanıtı')]
for j,(num,head,body,val) in enumerate(steps):
 x=.58+j*3.11;box(s,x,1.82,2.94,4.52);rect(s,x+.07,1.92,2.80,.62,BLUE if j%2==0 else RED)
 text(s,num,x+.18,2.03,.52,.40,19,WHITE,True);text(s,head,x+.76,2.04,1.95,.40,12,WHITE,True)
 text(s,body,x+.20,2.89,2.55,2.27,16,INK);text(s,val,x+.21,5.56,2.53,.62,12,MUTED,True)
source(s,'Ölçüm yaklaşımı: WHO Safe System ve KGM yol güvenliği inceleme prensipleri; öğrenci çalışması öneri çerçevesidir.')

# 22 conclusion
s=slide('Sonuç: veri güvenli yola dönüşebilir','Çalışmanın bulguları ve sınırlamaları.','SONUÇ')
callout(s,.62,1.84,6.0,2.02,'01  BÖLGELER','Marmara 503.283 kaza ile ilk sırada; Ege 349.278 ile üçüncü. En yüksek il toplamı İstanbul’dadır.',BLUE)
callout(s,6.80,1.84,5.92,2.02,'02  AĞIRLIK','Yerleşim dışında her 100 kazaya düşen ölüm sayısı yaklaşık 3,84 kat. Kaza sayısı tek başına yeterli değildir.',RED)
callout(s,.62,4.02,6.0,2.36,'03  MODEL','Gradient Boosting 2025 testinde en düşük ML hatasını verdi. Doğrulamada basit trend daha iyi olduğu için karşılaştırmalı tahmin esastır.',RED)
callout(s,6.80,4.02,5.92,2.36,'04  ÖNERİ','2027 tahminini inceleme önceliğine dönüştür. İlçe/yol noktası ve kusur bilgisi olmadan kesin müdahale atama.',BLUE)
source(s,'Kaynak: TÜİK MEDAS 2016–2025 ve analiz çıktıları. Her tahmin belirsizlik içerir.')

# 23 sources — accessible hyperlinks
s=slide('Kaynaklar ve yöntem notu','Veri, trafik güvenliği kılavuzları ve harita kaynakları.','KAYNAKÇA')
links=[
('1  TÜİK MEDAS — Trafik Kaza İstatistikleri','https://biruni.tuik.gov.tr/medas/?kn=156&locale=tr'),
('2  TÜİK — Karayolu Trafik Kaza İstatistikleri 2025','https://veriportali.tuik.gov.tr/tr/press/58133'),
('3  WHO — Speed management manual, 2. baskı (2023)','https://www.who.int/publications/m/item/speed-management--a-road-safety-manual-for-decision-makers-and-practitioners.-2nd-edition'),
('4  WHO — Global Plan for the Decade of Action for Road Safety 2021–2030','https://cdn.who.int/media/docs/default-source/documents/health-topics/road-traffic-injuries/global-plan-for-road-safety.pdf'),
('5  KGM — Kara Nokta Elkitabı / Trafik Güvenliği','https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Trafik/UzmanRaporlari/Karanoktaelkitabi.pdf'),
('6  Harita — Trafik Kaza Analiz Paneli, Turkey-Maps-GeoJSON','https://github.com/gorkemguler/kaza-analiz-paneli'),
('7  Coğrafi bölge gruplama — MEB Türkiye haritası/il merkezleri','https://yyegm.meb.gov.tr/meb_iys_dosyalar/2022_06/01110519_TTKD_HAZIRLIK_OYretmen_El_KitabY_1.pdf')]
box(s,.58,1.76,12.16,4.92)
for i,(name,url) in enumerate(links):
 y=1.97+i*.60;textbox=text(s,name,.85,y,11.58,.38,15,BLUE,True)
 textbox.text_frame.paragraphs[0].runs[0].hyperlink.address=url
text(s,'Kullanılan modeller: scikit-learn RandomForestRegressor, GradientBoostingRegressor; XGBoost XGBRegressor.',.85,6.17,11.67,.36,12,MUTED)
source(s,'Not: 81 il ve 10 yıl; gerçek kayıtlarla tahminler ayrı tutulmuştur. Resmî kurum raporu değildir.')

prs.core_properties.title='Türkiye’de Trafik Kazaları: 10 Yıllık İl Analizi ve 2027 Öngörüsü'
prs.core_properties.author='Hikmet Emre Gültekin'
prs.core_properties.subject='TÜİK trafik kazaları, bölgesel analiz ve makine öğrenmesi'
dest=P/'Hikmet_Emre_Gultekin_Trafik_Kazalari_Analiz_Sunumu.pptx';prs.save(dest)
print('Slides:',len(prs.slides),'size',dest.stat().st_size)
