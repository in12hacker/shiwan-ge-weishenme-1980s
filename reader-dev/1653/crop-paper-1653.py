from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(63,111,'solid-hollow-cylinders',(.669,.450,.886,.580),'原书两种柱体截面历史示意，体积关系为视觉概念，非实测。'),
(66,116,'cloth-tear-force',(.142,.716,.476,.867),'原书织物裂口及分力历史概念示意，非实际裂口形状或操作指导。'),
(66,118,'weave-direction',(.070,.430,.373,.590),'原书织物经纬受力的历史概念图，非实测。'),
(67,119,'hole-stress',(.445,.702,.910,.899),'原书孔边应力线的历史概念图，非实际计算结果。'),
(70,124,'square-hexagonal-nuts',(.085,.255,.337,.450),'原书四边与六边外形的历史静态图，非工具操作说明。'),
(71,126,'surface-tension-ring',(.699,.149,.834,.230),'原书液面小圆内向箭头历史概念，非真实微观力图或实验。'),
(71,126,'bubble-surface-ring',(.294,.340,.430,.445),'原书内外双圆与表面作用历史概念，非微观实测或实验。'),
(72,128,'convex-liquid',(.100,.134,.355,.327),'原书静态杯口与拟人分子历史艺术示意，非真实分子结构或实验。')]
receipt=[]
for i,p,tag,box,caption in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name;pix.save(dst)
 receipt.append(dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[],countModern=False))
(here/'paper-figures-1653-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
