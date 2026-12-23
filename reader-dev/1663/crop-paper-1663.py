from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(121,129,'oil-water-molecule-cartoon',(.209,.710,.520,.899),'原书拟人化分子历史艺术示意，非真实分子形态或实验。',None,None),
(124,134,'automatic-watch-movement',(.100,.520,.408,.737),'原书自动表静态历史示意，不作拆装指南。','p134_0.jpg',124),
(126,137,'station-clock-tower',(.150,.302,.466,.552),'原书钟楼历史外观，非铁路或钟表维修操作。','p137_0.jpg',126),
(126,137,'station-clock-cabinet',(.625,.635,.875,.884),'原书钟柜历史静物，不作接线或操作说明。','p137_1.jpg',126),
(127,141,'helicopter-exterior',(.190,.096,.606,.297),'原书历史民用飞行器外观，非操作或设计指南。','p141_0.jpg',127),
(75,143,'bird-flight',(.208,.143,.862,.342),'原书自然鸟类飞行姿态历史示意，非实测或设备设计依据。',None,None)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name;pix.save(dst)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1663-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
