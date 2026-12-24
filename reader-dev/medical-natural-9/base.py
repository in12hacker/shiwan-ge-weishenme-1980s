from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from pathlib import Path
import math,random,hashlib
P=Path(__file__).parent
W,HEIGHT=1600,1120
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG='#f2f4ef'; INK='#173b39'; MID='#3b5652'; BLUE='#266b87'; TEAL='#176e72'; ORANGE='#aa562f'; GOLD='#c49b5e'; SKIN='#e9bea6'
def font(s,b=False):return ImageFont.truetype(FB if b else F,s,index=2)
def txt(x,y,s,z=32,c=INK,a='lt',b=False):
 d.text((x,y),s,font=font(z,b),fill=c,anchor=a)
def line(pts,c,w=6):d.line(pts,fill=c,width=w,joint='curve')
def arrow(p,q,c=TEAL,w=7,head=20):
 line([p,q],c,w);u=math.atan2(q[1]-p[1],q[0]-p[0]);d.polygon([q,(q[0]-head*math.cos(u-.53),q[1]-head*math.sin(u-.53)),(q[0]-head*math.cos(u+.53),q[1]-head*math.sin(u+.53))],fill=c)
def patharrow(pts,c=TEAL,w=7,head=22):
 line(pts,c,w);arrow(pts[-2],pts[-1],c,w,head)
def ell(cx,cy,rx,ry,c,edge=None,w=3):d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=c,outline=edge,width=w)
def rr(box,c,rad=22,outline=None,w=2):d.rounded_rectangle(box,radius=rad,fill=c,outline=outline,width=w)
def zone(x,y,X,Y,title):
 rr((x,y,X,Y),'white',24,'#cbd9d2',2);txt((x+X)//2,y+34,title,36,INK,'mt',True)
def H(title,sub,foot):
 global im,d
 im=Image.new('RGB',(W,HEIGHT),BG);d=ImageDraw.Draw(im)
 d.rectangle((0,0,W,14),fill=TEAL);txt(66,43,title,57,INK,b=True);txt(70,132,sub,29,MID)
 d.line((70,190,1530,190),fill='#94b8ad',width=3)
 rr((64,998,1536,1080),'#e1ebe5',16)
 txt(800,1038,foot,28,INK,'mm')
def two(title,sub,foot,la,ra):
 H(title,sub,foot);zone(64,220,765,960,la);zone(787,220,1536,960,ra)
def photo(name,box,fit='contain'):
 src=ImageOps.exif_transpose(Image.open(P/name)).convert('RGB');x,y,X,Y=box
 if fit=='cover':i=ImageOps.fit(src,(X-x,Y-y),Image.Resampling.LANCZOS)
 else:
  i=ImageOps.contain(src,(X-x,Y-y),Image.Resampling.LANCZOS);d.rectangle(box,fill='#e5ebe7')
 im.paste(i,(x+(X-x-i.width)//2,y+(Y-y-i.height)//2))
def S(n):
 f=P/f'medicine1-{n:03}.png';im.save(f,optimize=True);im.resize((390,273),Image.Resampling.LANCZOS).save(P/f'medicine1-{n:03}-390.png');print(n,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
def Bezier(p0,p1,p2,p3,steps=50):
 return [(round((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0]),round((1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1])) for t in (i/steps for i in range(steps+1))]
def glabel(x,y,text,c=INK,z=27):txt(x,y,text,z,c,'mm',True)
def drop(cx,cy,s,c='#589bad'):
 pts=Bezier((cx,cy-s),(cx-s*.22,cy-s*.56),(cx-s*.65,cy-s*.12),(cx-s*.52,cy+s*.32))+Bezier((cx-s*.52,cy+s*.32),(cx-s*.42,cy+s*.92),(cx+s*.42,cy+s*.92),(cx+s*.52,cy+s*.32))+Bezier((cx+s*.52,cy+s*.32),(cx+s*.65,cy-s*.12),(cx+s*.22,cy-s*.56),(cx,cy-s))
 d.polygon(pts,fill=c)
def pill(x,y,X,Y,label,c='#e4ece4',z=29):
 rr((x,y,X,Y),c,20);txt((x+X)//2,(y+Y)//2,label,z,INK,'mm',True)
