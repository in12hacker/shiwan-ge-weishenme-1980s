from pathlib import Path
import fitz,hashlib,json
from PIL import Image,ImageDraw
from io import BytesIO
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
spec=[
(2,53,79,'magic-mirror-back',(.577,.648,.891,.889),'原书透光镜背面的历史图像及原签，非实际光路或制作方法。','p079_0.jpg',53,None),
(2,54,84,'surface-reflection',(.128,.420,.402,.640),'原书粗糙面与光滑面反射历史示意，非反射率测量或擦鞋操作。',None,None,None),
(2,55,85,'room',(.574,.303,.896,.478),'原书房间内静态陈设历史画，不作装修或照明布置建议。',None,None,None),
(2,61,94,'soft-shadow',(.553,.338,.782,.557),'原书日光灯下人物阴影的历史静态画，非实测影边或灯具操作。',None,None,None),
(2,61,94,'sharp-shadow',(.049,.586,.268,.858),'原书普通电灯下人物阴影的历史静态画，非实测影边或灯具操作。',None,None,None)]
docs={};source={}
for v in (2,):
 src=repo/f'《十万个为什么》物理_{v}.pdf';source[v]=(src,sha(src));docs[v]=fitz.open(src)
receipt=[]
for vv,i,p,tag,box,caption,old,oldid,mask in spec:
 src,srcsha=source[vv];v=f'物理_{vv}'
 pg=docs[vv][p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics{vv}-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name
 if mask:
  raw=pix.tobytes('png');im=Image.open(BytesIO(raw)).convert('RGB');a,b,c,d=box
  re=mask
  q=ImageDraw.Draw(im);q.rectangle(tuple(round(x*y) for x,y in zip(re,[im.width,im.height]*2)),fill='white');im.save(dst)
 else:pix.save(dst)
 mobile=here/(dst.stem+'-390.png')
 with Image.open(dst) as im:
  w=min(390,im.width);hh=round(im.height*w/im.width);im.resize((w,hh),Image.Resampling.LANCZOS).save(mobile)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=sha(dst),caption=caption,role='historical-paper',source=src.name,source_sha256=srcsha,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False,mobile_path=mobile.name,mobile_sha256=sha(mobile),mobilePixelWidth=w,mobilePixelHeight=hh)
 if old:r['old_sha256']=sha(repo/'电子版/assets/illus'/v/old)
 if mask:r.update(mask_crop_normalized=list(re),mask_fill='white',unmasked_crop_sha256=hashlib.sha256(raw).hexdigest(),mask_reason='仅遮邻图残角或邻墨点，原扫描及源PDF字节保留；无新增科学画面。')
 receipt.append(r);print(v,i,p,pix.width,pix.height,r['sha256'],r['mobile_sha256'])
for src,s in source.values():assert sha(src)==s
(here/'paper-figures-1763-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('receipt',sha(here/'paper-figures-1763-recovery-receipt.json'),'PDFs',[s for _,s in source.values()])
