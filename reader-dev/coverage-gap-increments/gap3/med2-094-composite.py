from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
D=Path(__file__).parent; W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F9');d=ImageDraw.Draw(im);reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def t(x,y,s,n=44,c='#20384B',b=False):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill='#FFFFFF',outline='#DDE5E8',width=2)
def fit(p,x,y,w,h):
 a=Image.open(p).convert('RGB');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2));return list(a.size)
t(58,37,'眼白为什么有时会显黄色？',60,b=True)
t(61,123,'认识胆红素的正常代谢与眼球表面组织',42,'#4C6270')
box(48,205,971,693);box(1038,205,516,693)
t(76,229,'胆红素从哪里来，又到哪里去？',45,b=True)
a=D/'med2-094-bilirubin-xref22.jpeg';b=D/'med2-094-eye-original.jpg'
sz=[fit(a,71,303,925,563),fit(b,1050,303,490,420)]
t(1060,229,'眼球的正常结构',42,b=True)
t(1060,741,'结膜覆盖眼白表面',40,'#216783',True)
t(1060,801,'正常结构示意，不是病例',33,'#546A78')
t(60,927,'血红蛋白分解产生胆红素，经血液到肝脏处理，再随胆汁进入肠道。',40,b=True)
t(60,983,'胆红素生成过多或代谢、排泄异常时，可能使结膜显黄，不能据图判断原因。',39,b=True)
t(60,1073,'真实科研 Fig.1: Yi 等 2025 CC BY4；眼眶教材原图 OpenStax College 2013 CC BY3；仅缩小拼版。',28,'#586D7B')
p=D/'med2-094-real-metabolism-main.png';im.save(p,optimize=True);q=D/'med2-094-real-metabolism-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Hh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();print(p.name,Hh(p),q.name,Hh(q),sz)
m={'scope':'Normal bilirubin physiology and normal eye anatomy educational composition; no disease diagnosis, inspection, procedures or treatment. No patient photograph.','sources':[{'author':'Yi F, Tao S, Wu H 2025','license':'CC BY4','url':'https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1570288/pdf','figure':'Fig1 original PDF p2','mother':a.name,'mother_sha':Hh(a),'pdf_sha':Hh(D/'med2-094-bilirubin-original.pdf'),'native':list(Image.open(a).size),'display':sz[0]},{'author':'OpenStax College 2013','license':'CC BY3','url':'https://commons.wikimedia.org/wiki/File:1411_Eye_in_The_Orbit.jpg','mother':b.name,'mother_sha':Hh(b),'native':list(Image.open(b).size),'display':sz[1]}],'mechanism_source':'https://pmc.ncbi.nlm.nih.gov/articles/PMC6490280/','changes':'Two complete original scientific figures only proportionally downsampled, original Chinese captions; original mothers retained, no upsample. Original layout CC BY4; source individual licenses retained.','native_sha256':Hh(p),'mobile_sha256':Hh(q)}
(D/'med2-094-real-metabolism-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
