from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent
doc=fitz.open(here.parent.parent/'recovery-book-20261224/《十万个为什么》气象_1.pdf')
spec=[
(121,231,'satellite-ionosphere',(0.425,0.108,0.93,0.505),'原书以电离层及太阳辐射解释气象观测的历史概念图，不是当代精确轨道、层高或卫星操作图。','p231_0.jpg'),
(122,234,'global-observation',(0.075,0.115,0.865,0.482),'原书全球大气试验中各类观测平台的历史示意，非当前实际布站、工程部署或操作指南。','p234_0.jpg'),
(143,239,'weather-map',(0.24,0.13,0.84,0.4),'原书天气图中的高低气压及天气系统历史示意，无实际日期，不作今天的预报或行动依据。','p239_0.jpg'),
(124,241,'computer',(0.355,0.135,0.90,0.405),'原书电子计算机与天气预报工作的历史场景，不表示今天的设备、操作或预测准确度。','p241_0.jpg')]
receipt=[]
for i,p,tag,box,caption,old in spec:
 pg=doc[p+14]; pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 f=f'weather1-{i:03}-paper-p{p:03}-{tag}-historical.png';dest=here/f;pix.save(dest)
 original=here.parent.parent/'recovery-book-20261224/电子版/assets/illus/气象_1'/old
 receipt.append(dict(volume='气象_1',id=i,printedPage=p,pdfLeaf1=p+15,path=f,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source='《十万个为什么》气象_1.pdf',oldReplace=[old],oldCurrentId=i,old_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),countModern=False))
(here/'paper-figures-1573-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
