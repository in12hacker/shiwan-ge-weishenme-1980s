"""Deterministic isolated source-card restoration; never writes a repository or changes article body."""
import argparse, hashlib, html, json, pathlib, re
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',s)))
def apply(raw,decision,plan):
 assert blob(raw)==decision['finalBaseSingleGitBlob'],('base Git blob mismatch',decision['vol'],decision['id'])
 s=raw.decode();cards=[];retained=[]
 for key in decision['sourceOrdinaryProgressKeys']:
  rec=plan['sourceCardRegistry'][str(tuple(key))];card=rec['originalHTML'];assert h(card.encode())==rec['sha256']
  title=re.search(r'<b>(.*?)</b>',card,re.S).group(1);text=re.search(r'<br>(.*?)<br><span class="src">',card,re.S).group(1)
  if s.count(card)>1:raise ValueError('old exact card duplicated')
  if s.count(card)==1 or norm(text) in norm(s):retained.append(key);continue
  if title in s:raise ValueError('existing source title has other presentation; require independent check')
  cards.append((key,card))
 if not cards:return raw,{'beforeSHA256':h(raw),'afterSHA256':h(raw),'inserted':[],'alreadyPresent':retained,'inverseExact':True}
 head='<h2>当代科学进展 · 按主题补注</h2>'
 t='\n'+'\n'.join(card for _,card in cards)+'\n'
 if s.count(head)==1:
  pos=s.index(head)+len(head);m=re.match(r'\s*<p class="src">[^<]*</p>',s[pos:])
  if m:pos+=m.end()
 elif s.count(head)>1:raise ValueError('duplicate science progress heading')
 else:
  t=head+t;loc=[]
  for m in re.finditer(r'<aside\b[^>]*\bdata-paper-safety-tail(?:\s|=|>)|<div class="foot">',s):loc.append(m.start())
  if not loc:raise ValueError('no verified footer insertion position')
  pos=min(loc)
 out=s[:pos]+t+s[pos:]
 assert out[:pos]+out[pos+len(t):]==s
 for _,card in cards:assert out.count(card)==1
 # Existing image elements, origin ruby tags, and all content outside exact insertion remain byte-identical.
 assert re.findall(r'<img\b[^>]*>',s)==re.findall(r'<img\b[^>]*>',out)
 assert re.findall(r'<ruby>.*?</ruby>',s,re.S)==re.findall(r'<ruby>.*?</ruby>',out,re.S)
 b=out.encode()
 return b,{'beforeSHA256':h(raw),'afterSHA256':h(b),'beforeGitBlob':blob(raw),'afterGitBlob':blob(b),'inserted':[k for k,_ in cards],'alreadyPresent':retained,'inverseExact':True,'oldImageMarkupAndRubyUnchanged':True,'insertCharOffset':pos,'insertTextSHA256':h(t.encode())}
def main():
 arg=argparse.ArgumentParser();arg.add_argument('--base',required=True);arg.add_argument('--output',required=True);arg.add_argument('--plan',required=True);args=arg.parse_args()
 base=pathlib.Path(args.base).resolve();out=pathlib.Path(args.output).resolve();assert base!=out and base not in out.parents, 'output must be separate, not within source checkout';p=json.loads(pathlib.Path(args.plan).read_text());receipts=[]
 for d in p['candidates']:
  rel=pathlib.Path(d['finalBaseSinglePath']);raw=(base/rel).read_bytes();after,r=apply(raw,d,p);dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(after);receipts.append({'vol':d['vol'],'id':d['id'],'path':str(rel),**r})
 (out/'single-exact-insertion-receipt.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
