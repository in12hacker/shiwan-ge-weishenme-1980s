from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,hashlib
D=Path(__file__).parent;W,H=1600,1120
im=Image.new("RGB",(W,H),"#F4F7F8");d=ImageDraw.Draw(im)
regular="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc";bold="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(n,b=False):return ImageFont.truetype(bold if b else regular,n,index=2)
def text(x,y,t,n=44,c="#1A3042",b=False,anchor="lt"):
 d.text((x,y),t,font=font(n,b),fill=c,anchor=anchor,stroke_width=0)
def box(x,y,w,h,fill,border=None,r=28):d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=border,width=2)
def line(x1,y1,x2,y2,c,width=3):d.line((x1,y1,x2,y2),fill=c,width=width)
ink="#132D3D";teal="#197F86";gold="#B56426";blue="#1D5D8C";muted="#506471";grid="#D2E1E6"
# Title and final takeaway
text(68,40,"为什么水中的声音传得更快？",63,ink,True)
text(72,124,"20 ℃、常压附近｜比较同一物理量的近似值",40,muted)
# Two driving properties, common log ratio axis (not a linear length scale).
box(52,202,1496,475,"#FFFFFF","#DEE8EB")
text(84,224,"决定声速的两个因素",49,ink,True)
text(1514,235,"以空气为 1 倍 · 对数轴",36,muted,False,"rt")
x0,x1=470,1494
lo,hi=0,math.log10(25000)
def X(v):return x0+(x1-x0)*(math.log10(v)-lo)/(hi-lo)
for t in [1,10,100,1000,10000]:
 x=X(t);line(x,325,x,583,grid,3);text(x,591,f"{t:,}",36,muted,False,"mt")
# Rounded rails and dots: common ratio display, labels directly show comparing unit values.
density_ratio=1000/1.20;stiff_ratio=2190/.142
for y,name,detail,ratio,accent,lab in [
 (376,"密度","同体积水更重",density_ratio,gold,"约 830 倍"),
 (508,"抗压缩能力","水更难压缩",stiff_ratio,teal,"约 1.5 万倍")]:
 text(87,y-49,name,45,ink,True);text(88,y+3,detail,34,muted);text(88,y+43,"单独使声速降低" if name=="密度" else "单独使声速升高",34,accent,True)
 line(x0,y,X(ratio),y,accent,10)
 d.ellipse((x0-13,y-13,x0+13,y+13),fill="#FFFFFF",outline=accent,width=6)
 d.ellipse((X(ratio)-15,y-15,X(ratio)+15,y+15),fill=accent)
 # labels above marker, right aligned if near edge
 text(X(ratio)-8,y-48,lab,43,accent,True,"rt")
text(88,635,"抗压缩能力的增幅比密度增幅更大，声速因此提高。",44,ink,True)
# One-second travel distance, exact proportional lengths.
box(52,698,1496,365,"#FFFFFF","#DEE8EB")
text(84,719,"同样 1 秒，声音传播的距离",50,ink,True)
text(1514,732,"线性长度比例",34,muted,False,"rt")
bx=380;full=1010
for y,label,v,c in [(846,"空气",343,gold),(950,"淡水",1480,blue)]:
 text(88,y-20,label,47,ink,True)
 d.rounded_rectangle((bx,y-23,bx+full,y+23),radius=23,fill="#E6EDF0")
 d.rounded_rectangle((bx,y-23,bx+full*v/1480,y+23),radius=23,fill=c)
 # value label beside bar or near right edge
 if v==1480:text(bx+full-24,y-27,"1,480 米",44,"#FFFFFF",True,"rt")
 else:text(bx+full*v/1480+25,y-25,"343 米",44,c,True)
text(1510,1020,"约 4.3 倍",41,blue,True,"rt")
text(65,1080,"20℃附近估算，声速由体积弹性与密度共同决定。",31,muted)
p=D/"physics111-real-data-main.png";im.save(p,optimize=True)
mobile=im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS);q=D/"physics111-real-data-main-390.png";mobile.save(q)
Hh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
print(p.name,im.size,Hh(p),q.name,mobile.size,Hh(q))
data={"scope":"原创专业科学数据可视化，非科研照片/原刊图；不用AI文字示图或既往未获准图。","values":{"air":{"density_kg_m3":1.2,"bulk_modulus_MPa_adiabatic_approx":0.142,"sound_speed_m_s":343},"water":{"density_kg_m3_approx":1000,"bulk_modulus_MPa_adiabatic_approx":2190,"sound_speed_m_s":1480},"density_ratio":density_ratio,"bulk_modulus_ratio":stiff_ratio,"speed_ratio":1480/343},"sources":[{"url":"https://engineering.purdue.edu/~wassgren/teaching/ME30900/NotesAndReading/CompressibleFlow_SpeedOfSound_Reading.pdf#page=4","claim":"Water adiabatic bulk modulus 2.19 GPa, density approx1000kg/m3 and sound speed1480m/s."},{"url":"https://www.nist.gov/system/files/documents/2019/05/29/section-9-reference-tables-20190506.pdf#page=11","claim":"Table9.9 near 20C and101.32kPa air at 50% relative humidity density~1.20 kg/m3; approximate air."},{"url":"https://openstax.org/books/college-physics-2e/pages/17-2-speed-of-sound-frequency-and-wavelength","claim":"20C air343m/s and fresh water1480m/s, rigidity/compressibility and density jointly determine speed. Facts only, no art copied."}],"air_bulk_modulus":"Derived approx rho*c^2 = 1.2*343^2 Pa ≈0.1412MPa; using standard air adiabatic ~1.4 times 101.3kPa ≈0.142MPa; rounded values, not direct experiment.","license":"Original chart, CC BY 4.0; underlying scientific numerical facts cited, no third party artwork copied.","native_sha256":Hh(p),"mobile_sha256":Hh(q)}
(D/"physics111-data-manifest.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
