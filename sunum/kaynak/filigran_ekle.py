from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from PIL import Image
P='Hikmet_Emre_Gultekin_Trafik_Kazalari_Analiz_Sunumu.pptx'
prs=Presentation(P)
def add_logo(slide,kind,x,y,w,h,opacity=.28,before=None):
 path='logos/'+kind+'.png'
 with Image.open(path) as im: iw,ih=im.size
 r=min(w/iw,h/ih);pw=iw*r;ph=ih*r
 shp=slide.shapes.add_picture(path,Inches(x+(w-pw)/2),Inches(y+(h-ph)/2),width=Inches(pw),height=Inches(ph))
 shp.name=kind.upper()+' — kaynak kurum amblemi'
 blip=shp._element.blipFill.blip
 alpha=OxmlElement('a:alphaModFix');alpha.set('amt',str(int(opacity*100000)));blip.append(alpha)
 if before is not None:
  el=shp._element;el.getparent().remove(el);before._element.addprevious(el)
 return shp
def txt(slide,t,x,y,w,h,size=10,color='BFD2E6',bold=False):
 box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=box.text_frame;tf.clear();tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 p=tf.paragraphs[0];p.alignment=PP_ALIGN.CENTER;run=p.add_run();run.text=t;run.font.name='Aptos';run.font.size=Pt(size);run.font.color.rgb=RGBColor.from_string(color);run.font.bold=bold
 return box
s=prs.slides[0];sh=list(s.shapes)
for i in range(4,11):
 e=sh[i]._element;e.getparent().remove(e)
# Place the ministry emblem prominently in the panel, behind the existing title.
add_logo(s,'icisleri',9.95,.76,2.98,3.05,.50,before=sh[25])
# Move year/label below ministry; lower police and gendarmerie marks are visual references.
sh[25].top=Inches(2.43);sh[26].top=Inches(3.49)
add_logo(s,'polis',10.09,4.72,1.17,1.19,.82)
add_logo(s,'jandarma',11.53,4.72,1.18,1.19,.82)
txt(s,'POLİS',10.04,5.98,1.27,.22,10,bold=True)
txt(s,'JANDARMA',11.47,5.98,1.31,.22,10,bold=True)
# Header watermarks on each interior slide. Logos not added to charts; actual data stays untouched.
for idx,s in enumerate(list(prs.slides)[1:],1):
 shapes=list(s.shapes)
 add_logo(s,'polis',10.65,.20,.76,.79,.28,before=shapes[3])
 add_logo(s,'icisleri',11.42,.19,.82,.82,.29,before=shapes[3])
 add_logo(s,'jandarma',12.22,.20,.76,.79,.27,before=shapes[3])
# Additional soft background marks in the city/outside transport interventions comparison.
s=prs.slides[19];sh=list(s.shapes)
# find first body title below the two panels so that images are behind text, above background.
first=next(x for x in sh if x.has_text_frame and x.text.startswith('1  Kavşak'))
add_logo(s,'polis',2.00,2.57,3.21,3.65,.10,before=first)
add_logo(s,'jandarma',8.28,2.57,3.21,3.65,.105,before=first)
# Source slide: retain links and add exact official logo source details in the footnote.
s=prs.slides[22];sh=list(s.shapes)
old=next(a for a in sh if a.has_text_frame and a.text.startswith('Kullanılan modeller:'))
old.top=Inches(6.11);old.height=Inches(.28)
txt(s,'Amblemler: egm.gov.tr  |  jandarma.gov.tr/kurumsal-kimlik  |  nvi.gov.tr/kurumsal-kimlik-klavuzu',.86,6.44,11.59,.18,9,'5A7185')
prs.save(P)
q=Presentation(P);assert len(q.slides)==23
print('Slaytlar:',len(q.slides),'Amblem içeren resimler:',sum(1 for s in q.slides for shape in s.shapes if 'kaynak kurum amblemi' in shape.name))
