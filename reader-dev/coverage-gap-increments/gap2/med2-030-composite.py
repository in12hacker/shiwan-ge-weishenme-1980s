from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
D=Path(__file__).parent;W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F9');d=ImageDraw.Draw(im)
reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def t(x,y,s,n=42,c='#193447',b=False,anchor='lt'):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c,anchor=anchor)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=23,fill='#FFFFFF',outline='#DCE4E8',width=2)
def paste_fit(p,x,y,w,h):
 a=Image.open(p).convert('RGBA');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a);return list(a.size)
t(58,42,'感冒时，鼻子为什么容易堵？',60,b=True)
t(61,129,'鼻腔黏膜是空气通道的内层组织。',42,'#4B6270')
box(48,205,744,710);box(809,205,744,710)
t(76,228,'鼻腔正常解剖',47,b=True)
t(838,228,'黏膜炎症示例',47,b=True)
t(838,285,'过敏性鼻炎（不是感冒病例）',39,'#A45235',True)
a=D/'med2-030-upper-respiratory-original.png';b=D/'med2-030-allergic-rhinitis-example-original.png'
sizes=[paste_fit(a,60,300,720,520),paste_fit(b,821,340,720,490)]
# Image 2 specifically is generic inflammation example; not claiming it is same person's paired image.
t(76,846,'鼻甲与鼻腔内壁',40,'#235E85',True)
t(838,846,'可见黏膜红肿的示意',40,'#A45235',True)
t(60,943,'感冒时，病毒引起的免疫炎症可使黏膜水肿、分泌物增多，',42,b=True)
t(60,1000,'空气通道因此变窄。两原图非同一人，也不是感冒前后实测。',40,b=True)
t(60,1073,'两幅原始医学图：Blausen.com staff (2014), CC BY 3.0；等比缩小，未改原图。',28,'#536973')
p=D/'med2-030-science-composite.png';im.save(p,optimize=True);q=D/'med2-030-science-composite-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Hh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();print(p.name,Hh(p),q.name,Hh(q),sizes)
m={'scope':'New professional collage of two independently licensed true professional anatomical illustrations. NOT cold cases, paired subjects, diagnostic evidence or measurements; no treatment or operation.','sources':[{'author':'Blausen.com staff (2014)','doi':'10.15347/wjm/2014.010','license':'CC BY 3.0','url':'https://commons.wikimedia.org/wiki/File:Blausen_0872_UpperRespiratorySystem.png','original':'med2-030-upper-respiratory-original.png','sha256':Hh(a),'native':list(Image.open(a).size),'display':sizes[0],'description':'Normal upper respiratory anatomy.'},{'author':'Blausen.com staff (2014)','doi':'10.15347/wjm/2014.010','license':'CC BY 3.0','url':'https://commons.wikimedia.org/wiki/File:Blausen_0015_AllergicRhinitis.png','original':'med2-030-allergic-rhinitis-example-original.png','sha256':Hh(b),'native':list(Image.open(b).size),'display':sizes[1],'description':'Allergic rhinitis illustration, only an example of general mucosal inflammatory red swelling, NOT common cold.'}],'mechanism_reference':'https://www.ncbi.nlm.nih.gov/books/NBK593205/','changes':'Original two images preserved separately, no crop or upsample; only proportional downsizing, juxtaposition and original Chinese captions. Composite CC BY 3.0.','native_sha256':Hh(p),'mobile_sha256':Hh(q)}
(D/'med2-030-science-composite-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
