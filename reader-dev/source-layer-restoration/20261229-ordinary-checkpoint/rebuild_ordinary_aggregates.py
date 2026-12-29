"""Rebuild only the approved ordinary source-progress additions from exact frozen parent files. Never publish; no source body restoration."""
from pathlib import Path
import argparse,json,re,hashlib,html,copy,collections
arg=argparse.ArgumentParser();arg.add_argument('--base',required=True);arg.add_argument('--receipts',required=True);arg.add_argument('--out',required=True);a=arg.parse_args();B=Path(a.base).resolve();O=Path(a.out).resolve();Z=Path(a.receipts);assert B!=O and B not in O.parents and O not in B.parents
P=json.loads((Z/'candidate-plan.json').read_text());F={x['path']:x for x in P['filesDataWholeBookPlusGuardedPrint']};H=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest();j=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'));fp=lambda x:H(j(x).encode());norm=lambda s:re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',s)))
def read(path):
 d=F[path];b=(B/path).read_bytes();assert H(b)==d['baseSHA256'] and blob(b)==d['baseBlob'];return b.decode()
def write(path,s):
 d=F[path];b=s.encode();assert H(b)==d['candidateSHA256'] and blob(b)==d['candidateBlob'];q=O/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
def replace(s,a,b):assert s.count(a)==1;return s.replace(a,b,1)
def insert(text,dec):
 cards=[P['sourceCardRegistry'][str(tuple(k))]['originalHTML'] for k in dec['bookInserted']];assert dec['bookAlreadyPresent']==[] and all(text.count(c)==0 for c in cards);t='\n'+'\n'.join(cards)+'\n';head='<h2>当代科学进展 · 按主题补注</h2>'
 if text.count(head)==1:
  pos=text.index(head)+len(head);m=re.match(r'\s*<p class="src">[^<]*</p>',text[pos:]);pos+=m.end() if m else 0
 else:
  assert text.count(head)==0;t=head+t;loc=[];m=re.search(r'<aside\b[^>]*\bdata-paper-safety-tail(?:\s|=|>)',text)
  if m:loc.append(m.start())
  for k in [text.find('<div class="foot">'),text.rfind('</section>')]:
   if k>=0:loc.append(k)
  assert loc;pos=min(loc)
 out=text[:pos]+t+text[pos:];assert H(out.encode())==dec['candidateBookSectionSHA256'];return out
for v,dd in __import__('itertools').groupby(sorted(P['candidates'],key=lambda d:d['vol']),key=lambda d:d['vol']):
 dd=list(dd);dp=f'电子版/data/vols/{v}.js';bp=f'电子版/export/books/{v}.html';s=read(dp);old=json.loads(s.split('=',1)[1].strip().rstrip(';'));ix={x['n']:x for x in old['articles']};b=read(bp);parts=list(re.finditer(r'<section\b[^>]*\bid="a(\d+)"[^>]*>',b));bm={int(m.group(1)):(m.start(),parts[k+1].start() if k+1<len(parts) else len(b)) for k,m in enumerate(parts)};ed=[]
 for d in dd:
  o=ix[d['id']];assert fp(o)==d['baseArticleSHA256'];n=copy.deepcopy(o);n['progress']=d['newProgress'];
  if d['markerPrintAdded']:n.pop('topicProgress',None);n['paperOriginalProgressRestored']=True
  assert fp(n)==d['candidateArticleSHA256'];s=replace(s,j(o),j(n));l,r=bm[d['id']];oldpart=b[l:r];assert H(oldpart.encode())==d['finalBaseBookSectionSHA256'];ed.append((l,r,insert(oldpart,d)))
 for l,r,x in sorted(ed,reverse=True):b=b[:l]+x+b[r:]
 write(dp,s);write(bp,b)
path='电子版/assets/app.js';s=read(path);marker="      }).join('');\n\n    if (cards && cards.answer) html +=";addition="""      }).join('');
    // Restore only the already-approved ordinary source subject card selected by this isolated article marker.
    if (a.paperOriginalProgressRestored && !a.publicSafeView && !a.publicArchiveOnly && !a.topicProgress) {
      var originalSubjectProgress = C.subjects[(CAT[state.v] || {}).subject];
      if (originalSubjectProgress) html += '<div class="pi">' + esc(originalSubjectProgress.year) + ' ' +
        esc(originalSubjectProgress.title) + '：' + esc(originalSubjectProgress.text) +
        '（来源：' + esc(originalSubjectProgress.source) + '）</div>';
    }

    if (cards && cards.answer) html +=""";write(path,replace(s,marker,addition));print('29 aggregate and print wrapper paths hash-exact; no refs changed')
