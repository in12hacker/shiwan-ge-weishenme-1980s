from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
D=Path(__file__).parent;W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F9');d=ImageDraw.Draw(im);reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def t(x,y,s,n=44,c='#20384B',b=False):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill='#FFFFFF',outline='#DDE5E8',width=2)
def fit(p,x,y,w,h):
 a=Image.open(p).convert('RGB');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2));return list(a.size)
t(57,38,'牙齿出现龋洞，为什么不能自己长好？',56,b=True)
t(61,121,'牙釉质、牙本质缺失的自然科学机制',42,'#4C6270')
box(50,202,742,702);box(808,202,742,702)
t(80,226,'正常牙齿结构',47,b=True);t(838,226,'龋洞造成组织缺失',47,b=True)
a=D/'med2-041-blausen-original.png';b=D/'med2-034-blausen-decay-original.png'
sz=[fit(a,61,302,720,520),fit(b,819,302,720,520)]
t(80,845,'牙冠外的硬组织保护内部',40,'#286C8B',True);t(838,845,'严重进展也可能影响牙髓',39,'#9E5B34',True)
t(58,931,'口腔细菌产生的酸可使矿物流失；形成实质龋洞后，缺损组织不能自行长回。',38,b=True)
t(58,984,'两幅不同牙结构示意，不代表每个龋洞都会严重发展，也不能用图判断个人。',38,b=True)
t(58,1070,'两原图 Blausen.com staff (2014)，CC BY 3.0；完整原图等比缩小，未改动。',29,'#536973')
p=D/'med2-034-decay-structure-main.png';im.save(p,optimize=True);q=D/'med2-034-decay-structure-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Hh=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();print(p.name,Hh(p),q.name,Hh(q),sz)
m={'scope':'Two different professional normal/decay physical anatomical diagrams, only ordinary natural mineral/tissue loss mechanism; no diagnosis or filling procedure, no individual inference.','sources':[{'author':'Blausen.com staff (2014)','license':'CC BY3','url':'https://commons.wikimedia.org/wiki/File:Blausen_0863_ToothAnatomy_02.png','mother':a.name,'sha256':Hh(a),'native':list(Image.open(a).size),'display':sz[0]},{'author':'Blausen.com staff (2014)','license':'CC BY3','url':'https://commons.wikimedia.org/wiki/File:Blausen_0864_ToothDecay.png','mother':b.name,'sha256':Hh(b),'native':list(Image.open(b).size),'display':sz[1]}],'science':'https://www.nidcr.nih.gov/health-info/tooth-decay','changes':'Full original two diagrams proportionally downsampled; added Chinese educational captions; no source graphic alteration, no upsample, new composition CC BY3.','native_sha256':Hh(p),'mobile_sha256':Hh(q)}
(D/'med2-034-decay-structure-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
