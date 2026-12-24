from pathlib import Path
import argparse,hashlib,io,json
from PIL import Image
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--restore-missing',action='store_true');args=a.parse_args()
m=json.loads((P/'manifest-medicine1-061.json').read_text())[0]
s=m['media_attribution'][0];assert H((P/s['path']).read_bytes())==s['sha256']
def enc(im):
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
with Image.open(P/s['path']) as original: im=original.convert('RGB')
assert im.size==(m['width'],m['height'])
for path,h,b in [(m['path'],m['sha256'],enc(im)),(m['mobile_path'],m['mobile_sha256'],enc(im.resize((m['mobile_width'],m['mobile_height']),Image.Resampling.LANCZOS)))]:
 assert H(b)==h,(path,H(b))
 f=P/path
 if f.exists():assert f.read_bytes()==b
 elif args.restore_missing:f.write_bytes(b)
 print(path,h)
