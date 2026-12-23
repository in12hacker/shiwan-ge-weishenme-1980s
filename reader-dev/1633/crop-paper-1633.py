from pathlib import Path
import fitz,hashlib,json,io
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';doc=fitz.open(repo/src)
spec=[
(44,76,'bicycle',(.54,.594,.824,.79),'原书普通自行车历史形态，不作骑行或平衡教学。','p076_0.jpg',44),
(46,79,'tumbler-observation',(.62,.372,.89,.505),'原书儿童观察不倒翁的静态场景，非实测。',None,None),
(51,88,'shears',(.105,.116,.498,.217),'原书静态工具类型历史画，不作利器操作指导。',None,None),
(51,88,'scissors-variety',(.11,.23,.29,.667),'原书静态剪具类型历史画，不作操作指导。',None,None),
(52,89,'saws-variety',(.30,.278,.90,.60),'原书工具外形历史静态画，非切割方法。','p089_0.jpg',52)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name
 if i==52:
  im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB');w,h=im.size
  ImageDraw.Draw(im).rectangle((0,round(h*.41),round(w*.63),h),fill='white');im.save(dst)
 else:pix.save(dst)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False)
 if i==52:r['treatment']='仅遮去邻文，无工具图形被遮去；原书扫描完整保留。';r['caption']+='（去除邻文，原书扫描保留。）'
 if old:r['old_sha256']=hashlib.sha256((repo/'电子版/assets/illus'/v/old).read_bytes()).hexdigest()
 receipt.append(r)
(here/'paper-figures-1633-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
