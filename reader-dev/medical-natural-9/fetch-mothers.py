from pathlib import Path
import urllib.request,hashlib
from PIL import Image
from io import BytesIO
P=Path(__file__).parent
assets={
 'asset-135-goosebumps.jpg':'https://upload.wikimedia.org/wikipedia/commons/f/f1/2003-09-17_Goose_bumps.jpg',
 'asset-092-tastebuds.jpg':'https://upload.wikimedia.org/wikipedia/commons/4/40/Taste_Buds.jpg',
 'asset-088-olfactory.jpg':'https://upload.wikimedia.org/wikipedia/commons/1/12/Green_fluorescent_protein_expressed_in_ciliated_olfactory_sensory_neurons.jpg',
 'asset-085-cochlea.jpg':'https://upload.wikimedia.org/wikipedia/commons/5/52/Cochlea_showing_hair_cells_%2818598699365%29.jpg'
}
for name,u in assets.items():
 p=P/name
 if p.exists():print('retained',name);continue
 req=urllib.request.Request(u,headers={'User-Agent':'OpenAI science educational publication (source attribution and verification)'})
 with urllib.request.urlopen(req,timeout=45) as response:raw=response.read()
 with Image.open(BytesIO(raw)) as im:sz=im.size;im.verify()
 p.write_bytes(raw);print(name,sz,len(raw),hashlib.sha256(raw).hexdigest())
