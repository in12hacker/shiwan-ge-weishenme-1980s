from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(23,42,'rail-profile',(.11,.152,.295,.284),'原书历史钢轨静态截面，非工程设计。',None,None),
(23,42,'bending-and-sections',(.64,.436,.837,.678),'原书历史弯曲与截面对照，非工程设计。',None,None),
(25,45,'bus-dust',(.257,.345,.797,.451),'原书公交车后尘的旧画，非行车指导。','p045_0.jpg',26),
(27,47,'flow-inset',(.65,.552,.87,.636),'原书旧水流拐弯概念，非涉水操作。',None,None),
(27,47,'river-eddy',(.45,.69,.886,.903),'原书自然河旋涡示意，非涉水观察或安全依据。','p047_1.jpg',27),
(29,50,'floating-ship',(.18,.687,.69,.88),'原书旧船浮水示意，非船舶设计。','p050_0.jpg',29),
(29,51,'buoyancy-balance',(.58,.353,.9,.509),'原书旧浮力天平静态概念，非操作指南。','p051_0.jpg',30),
(30,52,'aircraft-car-drag',(.17,.248,.523,.397),'原书旧飞机与汽车阻力示意，非实测。',None,None),
(30,52,'ship-drag',(.235,.665,.69,.761),'原书旧轮船阻力示意，非航行指南。',None,None),
(31,54,'hovercraft',(.15,.44,.75,.617),'原书静态历史气垫船外形，非结构或操作指南。','p054_0.jpg',31)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dest=here/name;pix.save(dest)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1613-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
