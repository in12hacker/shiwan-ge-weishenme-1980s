from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
D=Path(__file__).parent;W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F9');d=ImageDraw.Draw(im)
reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def t(x,y,s,n=44,c='#22394D',b=False,anchor='lt'):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c,anchor=anchor)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill='#FFFFFF',outline='#DDE6EA',width=2)
ink='#19374A';muted='#536B7B';teal='#267D82';orange='#B7642D'
t(55,35,'零食提供的营养并不都一样',60,ink,True)
t(60,117,'真实调查：美国2–19岁在调查日吃零食的儿童与青少年',38,muted)
box(53,190,1494,627)
t(83,212,'零食贡献当天全部摄入的百分比',45,ink,True)
t(1505,225,'统一 0–100% 标尺',36,muted,False,'rt')
x0=370;x1=1430;ww=x1-x0
for v in [0,20,40,60,80,100]:
 x=x0+ww*v/100;d.line((x,304,x,748),fill='#DCE5E9',width=2);t(x,763,str(v)+'%',34,muted,False,'mt')
rows=[('能量',27,'#607D91'),('添加糖',42,orange),('碳水化合物',31,teal),('蛋白质',16,teal),('膳食纤维',26,teal),('维生素C',33,teal)]
for i,(name,v,color) in enumerate(rows):
 y=330+70*i;t(86,y-18,name,41,ink,True);d.rounded_rectangle((x0,y-17,x1,y+17),radius=17,fill='#E8EEF0');d.rounded_rectangle((x0,y-17,x0+ww*v/100,y+17),radius=17,fill=color)
 t(x0+ww*v/100+18,y-23,f"{v}%",42,color,True)
box(53,839,1494,213)
t(80,860,'怎样理解这些差别？',46,ink,True)
t(83,922,'一些含较多添加糖的零食反复被摄入，口腔细菌产酸可使牙齿矿物流失。',38,ink)
t(83,978,'但零食也能提供纤维、维生素等；种类和整体膳食不同，不能一概而论。',38,ink)
t(58,1080,'USDA FSRG 2024 简报52 图5；2017–2020年3月的一日调查，非中国儿童或个人定量建议。',30,muted)
p=D/'med1-111-snacks-real-data-main.png';im.save(p,optimize=True);q=D/'med1-111-snacks-real-data-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Hh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();print(p.name,Hh(p),q.name,Hh(q))
m={'scope':'Original professional visualization of real official population survey facts, no calorie goals, dietary restrictions or individual advice.','source':'USDA ARS FSRG Dietary Data Brief No.52, April 2024, Fig5, WWEIA NHANES 2017–Mar2020 day1 U.S. ages2–19 who reported snacks that day.','source_url':'https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/DBrief/52_Snacks_Consumption_by_Children_1720.pdf#page=5','values_percent':{n:v for n,v,c in rows},'definition':'Share of total daily intake of each nutrient contributed by snacks among snack consumers; not composition of each food, serving-size suggestion, or personal cause.','scientific_reference':'https://www.nidcr.nih.gov/health-info/tooth-decay','license':'Original professional data visualization CC BY4, underlying public government numerical facts; no figure artwork copied.','native_sha256':Hh(p),'mobile_sha256':Hh(q)}
(D/'med1-111-snacks-data-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
