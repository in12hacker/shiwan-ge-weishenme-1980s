from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(20,37,'wheel-bearing',(.145,.66,.37,.885),'原书车轮轴承静态放大示意，非装配指导。','p037_1.jpg',20),
(21,39,'wheel-rail',(.618,.307,.872,.501),'原书轮轨外形历史示意，非铁路操作指导。','p039_0.jpg',21),
(22,40,'ballast-section',(.105,.383,.421,.474),'原书道床承力示意，非建设尺寸或施工指南。',None,None),
(22,41,'train-ballast',(.180,.15,.86,.41),'原书火车轨道静景，非进入线路建议。',None,None)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dest=here/name;pix.save(dest)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1603-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
