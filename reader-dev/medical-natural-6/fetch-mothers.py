from pathlib import Path
import urllib.request,hashlib
from PIL import Image
from io import BytesIO
P=Path(__file__).parent
assets={
 'asset-059-follicle.jpg':'https://upload.wikimedia.org/wikipedia/commons/0/0b/Humanhairfollicle40x2.jpg',
 'asset-136-freckles.jpg':'https://upload.wikimedia.org/wikipedia/commons/8/82/FrecklesCloseup.jpg',
 'asset-061-grayhair.jpg':'https://upload.wikimedia.org/wikipedia/commons/6/69/Blond_hair_going_gray_01.jpg'
}
for name,u in assets.items():
 p=P/name
 if p.exists():print('retained',name,flush=True);continue
 req=urllib.request.Request(u,headers={'User-Agent':'OpenAI science educational publication (source attribution and verification)'})
 with urllib.request.urlopen(req,timeout=55) as response:raw=response.read()
 with Image.open(BytesIO(raw)) as im:sz=im.size;im.verify()
 p.write_bytes(raw);print(name,sz,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
