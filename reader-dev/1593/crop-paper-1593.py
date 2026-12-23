from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(3,9,'air-vacuum',(.495,.533,.91,.902),'原书等重与真空比较的历史漫画，不是实际称量数据。','p009_0.jpg',3),
(4,11,'meter-bar',(.57,.315,.90,.446),'原书X形米原器示意，不表示现代米的定义。','p011_0.jpg',4),
(5,13,'filmstrip',(.665,.132,.850,.888),'原书体育电影逐帧历史图，不按此图确定实际时间。',None,None),
(7,16,'dam-landscape',(.13,.263,.635,.494),'原书坝体景观历史示意，不是工程设计。','p016_0.jpg',7),
(7,16,'dam-sections',(.175,.775,.805,.895),'原书静态坝体截面历史示意，不作为工程设计。','p016_1.jpg',7),
(8,18,'skis',(.49,.139,.85,.274),'原书滑雪静态漫画，非滑雪指导。','p018_0.jpg',9),
(9,19,'wheel-mud',(.545,.132,.88,.443),'原书车轮陷泥的历史示意，非骑行指导。','p019_0.jpg',10),
(10,20,'load-traction',(.14,.42,.82,.535),'原书历史车辆载荷与附着对照，非通用车制或驾驶指导。','p020_0.jpg',10),
(11,22,'tractor-side',(.10,.151,.40,.26),'原书侧面历史受力静态对照，非操作指导。','p022_0.jpg',11),
(11,22,'tractor-rear',(.106,.291,.388,.454),'原书后面历史受力静态对照，非操作指导。','p022_1.jpg',11)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dest=here/name;pix.save(dest)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1593-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
