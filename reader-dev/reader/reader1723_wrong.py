from pathlib import Path
import json,re,hashlib

def update(get):
 v='物理_2';key='《十万个为什么》'+v;fn='p031_0.jpg';fp=Path('电子版/data/illus.js')
 s=get(fp).decode();head,raw=s.split('=',1);i=json.loads(raw.strip().rstrip(';'));rows=i[key]['22']
 matches=[x for x in rows if x['src'].endswith('/'+fn)]
 assert hashlib.sha256(get(Path('电子版/assets/illus')/v/fn)).hexdigest()=='1cc87b6edb86d8a3f11cfb36a9b640b923748ac3047e1ffb95a5c60c0a15d341'
 def remove(t):
  z=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',t);assert z
  pat=r'<figure\b[^>]*>\s*<img\b[^>]*'+re.escape(fn)+r'"[^>]*>\s*<figcaption>.*?</figcaption>\s*</figure>'
  if not matches:assert fn not in z[0];return t
  assert int(z[1])==len(rows)
  rest,k=re.subn(pat,'',z[2],flags=re.S);assert k==1
  return t[:z.start()]+'<div class="figs"><h2>本篇插图 · '+str(len(rows)-1)+' 幅</h2>'+rest+'</div>'+t[z.end():]
 sp=Path('电子版/export/物理_2/022.html');bp=Path('电子版/export/books/物理_2.html')
 a=remove(get(sp).decode());b,k=re.subn(r'<section class="article" id="a022">[\s\S]*?</section>',lambda z:remove(z[0]),get(bp).decode());assert k==1
 if not matches:return {}
 assert len(matches)==1;rows.remove(matches[0])
 return {fp:(head+'='+json.dumps(i,ensure_ascii=False,separators=(',',':'))+';\n').encode(),sp:a.encode(),bp:b.encode()}
