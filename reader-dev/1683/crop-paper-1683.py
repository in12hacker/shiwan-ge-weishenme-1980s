from pathlib import Path
import fitz,hashlib,json
from PIL import Image,ImageDraw
from io import BytesIO
here=Path(__file__).resolve().parent;repo=here.parent.parent/'recovery-book-20261224'
v='物理_1';src='《十万个为什么》物理_1.pdf';source=repo/src
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
srcsha=sha(source);doc=fitz.open(source)
spec=[
(94,181,'theatre-reflection',(.15,.138,.893,.335),'原书两幅剧场反射声示意，不代表所有剧场同楼层座位音质相同。','p181_0.jpg',94,None),
(95,182,'chime-bells',(.12,.658,.796,.887),'原书编钟单钟与整组静态插画，非音高测量或敲击实验。','p182_0.jpg',95,None),
(97,185,'flute-air-column',(.154,.684,.904,.889),'原书笛子演奏及管内空气振动示意；线条是历史简图，不是实测波形。',None,None,None),
(98,187,'erhu-string',(.635,.15,.887,.504),'原书二胡演奏与琴弦振动的历史插图，非实测。',None,None,None),
(99,188,'stream',(.47,.398,.803,.891),'原书山溪流动的历史画，非临水行动建议；仅遮裁入邻文，原扫描保留。',None,None,[(0,0),(.27,0),(.27,.88),(0,.88)]),
(100,189,'thermos-resonance',(.15,.689,.357,.897),'原书容器中空气共鸣的历史剖面示意，非听声检验保温瓶的方法。',None,None,None),
(101,191,'electronic-organ',(.595,.449,.887,.657),'原书电子琴历史外形插图，非内部电路。','p191_0.jpg',101,None)]
receipt=[]
for i,p,tag,box,caption,old,oldid,mask in spec:
 pg=doc[p+13];pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 name=f'physics1-{i:03}-paper-p{p:03}-{tag}-historical.png';dst=here/name
 if mask:
  raw=pix.tobytes('png');im=Image.open(BytesIO(raw)).convert('RGB')
  # publisher page background is pale white scan; the mask removes only adjacent prose admitted by reviewer
  q=ImageDraw.Draw(im);q.polygon([(round(a*im.width),round(b*im.height)) for a,b in mask],fill='white');im.save(dst)
 else:pix.save(dst)
 mobile=here/(dst.stem+'-390.png')
 with Image.open(dst) as im:
  im.resize((390,round(im.height*390/im.width)),Image.Resampling.LANCZOS).save(mobile)
 r=dict(volume=v,id=i,printedPage=p,pdfLeaf1=p+14,path=name,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=sha(dst),caption=caption,role='historical-paper',source=src,source_sha256=srcsha,oldReplace=[old] if old else [],oldCurrentId=oldid,countModern=False,mobile_path=mobile.name,mobile_sha256=sha(mobile))
 if old:r['old_sha256']=sha(repo/'电子版/assets/illus'/v/old)
 if mask:r.update(mask=[list(x) for x in mask],mask_fill='white',unmasked_crop_sha256=hashlib.sha256(raw).hexdigest(),mask_reason='仅遮裁入邻文，四边原扫描及源PDF字节保留；无新增科学画面。')
 receipt.append(r);print(i,p,pix.width,pix.height,r['sha256'],r['mobile_sha256'])
assert sha(source)==srcsha
(here/'paper-figures-1683-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('receipt',sha(here/'paper-figures-1683-recovery-receipt.json'),'PDF',srcsha)
