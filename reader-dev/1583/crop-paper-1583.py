from pathlib import Path
import fitz,hashlib,json
here=Path(__file__).resolve().parent
repo=here.parent.parent/'recovery-book-20261224'
spec=[
('气象_1',130,250,264,'weather1-130-paper-p250-high-pressure-historical.png',(.081,.619,.386,.897),'原书高气压常见气流下沉、向外辐散的历史概念图；不是某地天气预报。'),
('气象_1',130,251,265,'weather1-130-paper-p251-low-pressure-historical.png',(.55,.136,.904,.405),'原书低气压附近气流辐合上升及可能成云降雨的历史概念图；不是必然下雨的规律。'),
('物理_1',1,5,18,'phys1-001-paper-p005-gravity-rotation-historical.png',(.56,.443,.904,.653),'原书地心引力与地球自转离心效应的历史合力示意，非精密地球形状或量值。')]
receipt=[]
for v,i,p,z,f,box,caption in spec:
 src=f'《十万个为什么》{v}.pdf';doc=fitz.open(repo/src);pg=doc[z]
 pix=pg.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,clip=fitz.Rect(*(a*b for a,b in zip(box,[pg.rect.width,pg.rect.height]*2))))
 dest=here/f;pix.save(dest)
 receipt.append(dict(volume=v,id=i,printedPage=p,pdfLeaf1=z+1,path=f,box=list(box),pixelWidth=pix.width,pixelHeight=pix.height,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption=caption,role='historical-paper',source=src,oldReplace=[],countModern=False))
(here/'paper-figures-1583-recovery-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
