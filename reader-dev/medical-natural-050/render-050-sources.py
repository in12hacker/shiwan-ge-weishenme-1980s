from pathlib import Path
import argparse,hashlib,io,json
from PIL import Image
import fitz
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--restore-missing',action='store_true');args=a.parse_args()
main=json.loads((P/'manifest-medicine1-050.json').read_text())[0]
aux=json.loads((P/'manifest-medicine1-050-auxiliary.json').read_text())[0]
for m in (main,aux):
 for s in m['media_attribution']:assert H((P/s['path']).read_bytes())==s['sha256']
doc=fitz.open(P/'corniani-saal-2020-original.pdf')
pix=doc[3].get_pixmap(matrix=fitz.Matrix(5,5),alpha=False,clip=fitz.Rect(82,70,338,342))
raw=pix.tobytes('png')
def encode(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
photo=encode(Image.open(P/'wbensmith-meissner-original.jpg').convert('RGB').resize((1600,1200),Image.Resampling.BICUBIC))
def mobile(data,size):
 with Image.open(io.BytesIO(data)) as im:return encode(im.resize(size,Image.Resampling.LANCZOS))
for m,data in ((main,raw),(aux,photo)):
 for path,h,b in [(m['path'],m['sha256'],data),(m['mobile_path'],m['mobile_sha256'],mobile(data,(m['mobile_width'],m['mobile_height'])))]:
  assert H(b)==h,(path,H(b))
  f=P/path
  if f.exists():assert f.read_bytes()==b
  elif args.restore_missing:f.write_bytes(b)
  print(path,h)
