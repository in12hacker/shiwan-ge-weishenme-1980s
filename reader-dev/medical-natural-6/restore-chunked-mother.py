from pathlib import Path
import hashlib,json
P=Path(__file__).parent
M=json.loads((P/'asset-061-grayhair.jpg.chunks.json').read_text())
data=[]
for r in M['parts']:
 b=(P/r['path']).read_bytes();assert len(b)==r['length'] and hashlib.sha256(b).hexdigest()==r['sha256'];data.append(b)
raw=b''.join(data);assert len(raw)==M['original_bytes'] and hashlib.sha256(raw).hexdigest()==M['original_sha256']
out=P/M['filename']
if out.exists():assert out.read_bytes()==raw
else:out.write_bytes(raw)
print(out.name, len(raw), hashlib.sha256(raw).hexdigest())
