from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(55,95,'bridge-types',(.50,.145,.918,.548),'原书四种桥梁类型历史静态图，非工程选型。',None,None),
(56,97,'moveable-bridge-shapes',(.585,.148,.88,.405),'原书两种桥梁外形静态图，不作操作说明。','p097_0.jpg',57),
(57,98,'stone-arch',(.59,.606,.837,.724),'原书抽象石块拱受力历史示意，非施工指导。',None,None),
(58,101,'foundation-section',(.57,.145,.895,.479),'原书房屋与地基概念历史示意，非施工或深度建议。','p101_0.jpg',59),
(59,102,'curved-shell-force',(.492,.397,.882,.515),'原书弯曲壳面受力历史概念示意，非承载保证。','p102_0.jpg',59),
(59,102,'domed-building',(.09,.728,.895,.90),'原书穹顶建筑历史外观示意，非工程设计。','p102_1.jpg',59),
(59,103,'double-roof-building',(.22,.15,.80,.30),'原书双层屋顶外观历史图，非工程设计。','p103_0.jpg',60),
(59,103,'shell-load-distribution',(.52,.31,.88,.523),'原书薄壳受力分布历史概念图，非工程承载数据。','p103_1.jpg',60),
(60,104,'eaves-rain-light',(.095,.135,.42,.45),'原书屋檐与雨水静态历史画，非工程设计。','p104_0.jpg',60),
(60,104,'palace-panorama',(.085,.73,.85,.895),'原书宫殿建筑外观历史插画。',None,None),
(62,109,'crystal-dislocation',(.47,.34,.876,.429),'原书静态晶体位错示意，非分子实拍或真实承载数值。',None,None)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name;pix.save(dst)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1643-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
