from pathlib import Path
import fitz,hashlib,json,io
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(34,58,'surface-waves',(.072,.145,.83,.237),'原书自然海浪与小型水面船只历史静态图，非海况或航行动依据。',None,None),
(38,64,'pen-capillary',(.095,.55,.183,.902),'原书静态旧笔示意，非拆装或器件操作。',None,None),
(38,65,'fountain-pen',(.803,.621,.895,.895),'原书静态旧自来水笔外形，不是操作指南。',None,None),
(38,65,'writing',(.32,.757,.615,.899),'原书普通书写静态场景，不当作实验。',None,None),
(40,68,'watering',(.111,.245,.365,.401),'原书旧花园日常浇水插画，非供水工程。','p068_0.jpg',40),
(40,69,'water-tower',(.173,.247,.886,.514),'原书水塔与供水日常静态示意，非水压或配管施工判断。','p069_0.jpg',41),
(42,72,'table-tennis',(.095,.695,.459,.893),'原书普通体育活动历史插画。',None,None),
(42,73,'racket-surface-comparison',(.715,.148,.917,.735),'原书五种旧球拍与胶粒截面静态对照。',None,None)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name
 if i==40 and p==69:
  im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB');w,h=im.size
  ImageDraw.Draw(im).rectangle((0,0,round(w*.638),round(h*.677)),fill='white');im.save(dst)
 else:pix.save(dst)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if i==40 and p==69:r['treatment']='仅遮去左上角与画无关的邻文，原纸完整保留。';r['caption']+='（去除邻文，原书扫描保留。）'
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1623-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
