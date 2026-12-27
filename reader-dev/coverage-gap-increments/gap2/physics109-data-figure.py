from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import hashlib,json
D=Path(__file__).parent;W,H=1600,1120
im=Image.new("RGB",(W,H),"#F5F7F8");d=ImageDraw.Draw(im)
reg="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc";bold="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def text(x,y,t,n=44,c="#172F43",b=False,a="lt"):d.text((x,y),t,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c,anchor=a)
def box(x,y,w,h,fill,border=None,r=24):d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=border,width=2)
def line(x,y,z,t,c,width=3):d.line((x,y,z,t),fill=c,width=width)
ink="#152D40";muted="#4D6370";teal="#176D83";warm="#C8813B";cool="#367CA0";grid="#D7E3E6"
text(62,42,"夜间为什么有时听声更清楚？",61,ink,True)
text(65,127,"空气层的温度差，改变自然声音的传播",41,muted)
box(54,205,758,764,"#FFFFFF","#DDE6EA")
text(84,232,"真实夜间气温剖面",49,ink,True)
text(85,292,"一次公开气象观测 · 原始表格4点",36,muted)
# Actual temperature x-axis, height y-axis. No implied measured continuous curve.
L,R,T,B=175,772,414,813
def X(t):return L+(R-L)*(t-7)/7
def Y(h):return B-(B-T)*h/100
for h in [0,25,50,75,100]:
 yy=Y(h);line(L,yy,R,yy,grid,3);text(L-15,yy,str(h),36,muted,False,"rm")
for t in [8,10,12,14]:
 xx=X(t);line(xx,T,xx,B,grid,2);text(xx,B+13,str(t),35,muted,False,"mt")
line(L,T,L,B,ink,3);line(L,B,R,B,ink,3)
text(82,354,"距地高度（米）",37,muted,True)
text(758,878,"温度（℃）",37,muted,True,"rt")
points=[(7.8,2),(10.0,10),(12.6,60),(13.3,100)]
xy=[(X(t),Y(h)) for t,h in points]
d.line(xy,fill=teal,width=9,joint="curve")
for (t,h),(x,y) in zip(points,xy):
 d.ellipse((x-11,y-11,x+11,y+11),fill=teal,outline="#FFFFFF",width=2)
 # labels near each point, keep axis and each other clear
 dx,dy,anch= (16,-42,"lt") if h in [2,10] else (-11,-45,"rt")
 if h==10:dx,dy=42,-5
 if h==2:dx,dy=16,-62
 text(x+dx,y+dy,f"{t:.1f}℃",39,teal,True,anch)
text(85,919,"本例：越靠地面越冷（逆温）",40,teal,True)
# Qualitative comparison. No sound path simulation or distance.
box(837,205,709,764,"#FFFFFF","#DDE6EA")
text(867,232,"为什么会影响听声？",48,ink,True)
text(868,294,"声音在冷空气中速度较慢，",40,ink)
text(868,346,"自然声波会偏向较冷的空气层。",40,ink,True)
def layers(y,title,upper,lower,uc,lc,end,ec):
 text(873,y,title,44,ink,True)
 box(875,y+62,630,60,uc,None,12);text(903,y+68,upper,37,"#FFFFFF",True)
 box(875,y+129,630,60,lc,None,12);text(903,y+135,lower,37,"#FFFFFF",True)
 text(879,y+196,end,37,ec,True)
layers(414,"夜间逆温时","较高处偏暖","近地偏冷",warm,cool,"冷侧在下，声波趋向近地",teal)
layers(682,"常见白天情况（定性）","较高处偏冷","近地偏暖",cool,warm,"冷侧在上，声波趋向上方",gold if False else "#9D5925")
text(60,1003,"原温度数据不是钟声实测；并非每次昼夜都如此。",39,ink,True)
text(60,1057,"风、天气与环境噪声也影响能否听清。连线仅帮助读图。资料：NSW EPA（2014）表1。",31,muted)
p=D/'physics109-real-temperature-main.png';im.save(p,optimize=True);q=D/'physics109-real-temperature-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();print(p.name,im.size,Sha(p),q.name,Sha(q))
manifest={"scope":"原创真实气象数据科普图，非原研究图或测声实验照片；不做声路预测、不示技术操作。","data":{"height_m":[2,10,60,100],"temperature_c":[7.8,10.0,12.6,13.3],"type":"One published real near-ground evening temperature profile, 4 points; connection guide only, no continuous measurement implied.","source":"NSW EPA 2014 report Table 1, historical 2010-07-19 evening 15-minute observation; chart does not present location or practical sound guidance."},"sources":[{"url":"https://www.epa.nsw.gov.au/sites/default/files/140011invstrength.pdf#page=11","claim":"Table1 actual four height-temperature observations; original report also discusses physical temperature refraction principles, no operational details reused."},{"url":"https://www.weather.gov/lmk/inversion","claim":"Natural nocturnal inversion, ground cools and lower atmosphere may be cooler than above; no forecast or instructions."},{"url":"https://medienportal.siemens-stiftung.org/en/sound-refraction-102397","claim":"General acoustic temperature dependence/refraction explanation. No original image copied."}],"qualifications":"Day panel qualitative only; no invented measured values, no measurement of sound, no generalization to every night; wind, weather, environment noise matter.","license":"Original chart CC BY4; no third-party artwork reproduced; facts cited.","native_sha256":Sha(p),"mobile_sha256":Sha(q)}
(D/'physics109-data-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
