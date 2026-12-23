from pathlib import Path
import fitz,hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';source=repo/src
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
srcsha=sha(source);doc=fitz.open(source)
spec=[
(87,169,'water-wave',(.456,.145,.877,.328),'原书水波剖面历史示意，非实验。',None,None),
(88,170,'floating-object-wave',(.209,.802,.711,.884),'原书叶片与水波轨迹历史示意，非实测或绝对无漂移。',None,None),
(90,173,'sloshing-comparison',(.235,.521,.493,.647),'原书双容器历史对照，非浮物必减晃或操作建议。','p173_0.jpg',90),
(91,175,'avalanche',(.493,.139,.875,.494),'原书自然雪崩历史画，不支持人声触发说法或预警。','p175_0.jpg',91)]
receipt=[]
for i,p,tag,box,caption,old,oldid in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name;pix.save(dst)
 mobile=here/(dst.stem+'-390.png')
 with Image.open(dst) as im:
  im.resize((390,round(im.height*390/im.width)),Image.Resampling.LANCZOS).save(mobile)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=sha(dst),caption=caption,role='historical-paper',source=src,source_sha256=srcsha,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False,mobile_path=mobile.name,mobile_sha256=sha(mobile))
 if old:r['old_sha256']=sha(repo/'电子版/assets/illus'/v/old)
 receipt.append(r);print(i,p,pix.width,pix.height,r['sha256'],r['mobile_sha256'])
assert sha(source)==srcsha
(here/'paper-figures-1673-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('receipt',sha(here/'paper-figures-1673-recovery-receipt.json'),'PDF',srcsha)
