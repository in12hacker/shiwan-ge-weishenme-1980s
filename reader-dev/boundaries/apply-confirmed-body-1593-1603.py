#!/usr/bin/env python3
"""Newly re-observed original text fixes 1683/1693/1703, and source search sync.
Chinese/ruby/pinyin tokens reused; only independently verified missing characters added.
"""
import argparse,hashlib,html,re,json,copy,collections
from pathlib import Path
V='物理_1';PID='《十万个为什么》'+V;PDF_SHA='80f65efe98ed046b7c3fbeca26e43b30798e85dd790202504160b1a1f29118f4'
SP={
 1593:{3:[('prepend','1吨木头和1吨铁，哪一个重？',{'吨':'dūn','木':'mù','头':'tóu','和':'hé','铁':'tiě','哪':'nǎ','一':'yī','个':'gè','重':'zhòng'})],5:[('split','“欲穷千里目”，看来还需“更上一层楼”。')],8:[('split','然而，我们有办法对付。')]},
 1603:{13:[('split','火车和汽车比起来')],16:[('split','这是人们设计飞轮的时候')],20:[('replace','北京故宫⋯今天','北京故宫……今天',{})]}
}
HAN=re.compile(r'[\u3400-\u9fff]');P=re.compile(r'<p(?:\s[^>]*?)?>.*?</p>',re.S);TS=re.compile(r'<ruby>.*?</ruby>(?:<wbr\s*/?>)?|&[^;]+;|[^<]|<[^>]+>',re.S);ORN=re.compile(r'<p([^>]*)>(.*?)</p>',re.S)
def plain(x):return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<rt>.*?</rt>','',x,flags=re.S)))
def rts(x):return [html.unescape(y) for y in re.findall(r'<rt>(.*?)</rt>',x,re.S)]
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def jsread(s):
 p,sep,b=s.partition('=');assert sep;q=b.rstrip(';\n\r');return p,json.loads(q),b[len(q):]
def js(p,d,e):return p+'='+compact(d)+e
def parts(s,N):
 m=re.search(r'<div class="body"(?:\s[^>]*)?>',s);assert m
 return list(P.finditer(s,m.end()))[:N]
def section(s,n):
 i=s.index(f'<section class="article" id="a{n:03}">');j=s.index('</section>',i)+len('</section>');return i,j,s[i:j]
def tokens(x):
 v=TS.findall(x);assert ''.join(v)==x;return v
def boundary(ts,k):
 p=0
 for i,t in enumerate(ts):
  if p==k:return i
  p+=len(plain(t))
 assert p==k,(p,k)
 return len(ts)
def replace(tokens_,old,new,m):
 txt=''.join(plain(t) for t in tokens_)
 if old not in txt:return None
 assert txt.count(old)==1
 i=txt.index(old);a=boundary(tokens_,i);b=boundary(tokens_,i+len(old))
 src=tokens_[a:b];assert ''.join(plain(t) for t in src)==old
 q=collections.defaultdict(collections.deque)
 for t in src:
  c=plain(t);assert len(c)==1,c;q[c].append(t)
 newts=[]
 for c in new:
  if q[c]:newts.append(q[c].popleft())
  elif HAN.fullmatch(c):assert c in m,c;newts.append(f'<ruby>{c}<rt>{m[c]}</rt></ruby><wbr>')
  else:newts.append(html.escape(c,quote=False))
 ret=tokens_[:a]+newts+tokens_[b:]
 assert ''.join(plain(t) for t in ret)==txt.replace(old,new,1)
 return ret
def splitanchors(a,txts):
 aa=[{k:[] for k in a} for t in txts]
 for k,xs in a.items():
  for x in xs:
   hits=[i for i,t in enumerate(txts) if x in t]
   # Preserve even a historically nonliteral anchor rather than silently losing it.
   if not hits:hits=[0]
   for i in hits:aa[i][k].append(x)
 return aa
def process_paras(s,a,ops):
 ms=parts(s,len(a['paras']))
 assert [plain(m.group(0)) for m in ms]==a['paras']
 assert [rts(m.group(0)) for m in ms]==[x.split() for x in a['py']]
 parsed=[]
 for ix,(m,anc) in enumerate(zip(ms,a['anchors'])):
  op,inner=ORN.match(m.group(0)).groups();assert not op or op.startswith(' data-anchors=')
  sep=s[m.end():ms[ix+1].start()] if ix+1<len(ms) else ''
  assert not sep.strip() or re.fullmatch(r'\s*<figure class="swhy-added-fig" data-new-illustration data-after-paragraph="\d+">.*?</figure>\s*',sep,re.S)
  parsed.append([tokens(inner),copy.deepcopy(anc),m.group(0),sep])
 changed=False
 def txt(i):return ''.join(plain(t) for t in parsed[i][0])
 for spec in ops:
  kind=spec[0]
  if kind=='prepend':
   _,phrase,py=spec
   if txt(0)==phrase:continue
   assert all(phrase!=txt(i) for i in range(len(parsed)))
   t=[]
   for c in phrase:
    if HAN.fullmatch(c):assert c in py;t.append(f'<ruby>{c}<rt>{py[c]}</rt></ruby><wbr>')
    else:t.append(html.escape(c,quote=False))
   parsed.insert(0,[t,{'a':[],'b':[]},None,'\n']);changed=True
  elif kind=='replace':
   _,old,new,pinyin=spec
   flat=''.join(txt(i) for i in range(len(parsed)))
   if new and new in flat:
    assert flat.count(new)==1 and old not in flat.replace(new,'',1),(old,new)
    continue
   ids=[i for i in range(len(parsed)) if old in txt(i)]
   if not ids:
    assert not new,(old,new)
    continue
   assert len(ids)==1,(old,ids)
   j=ids[0];fresh=replace(parsed[j][0],old,new,pinyin);assert fresh is not None
   parsed[j][0]=fresh;parsed[j][2]=None;changed=True
  else:
   _,phrase=spec
   ids=[i for i in range(len(parsed)) if phrase in txt(i)];assert len(ids)==1,(phrase,ids)
   j=ids[0]
   if txt(j).startswith(phrase):continue
   t,anc,_,sep=parsed[j];k=boundary(t,txt(j).index(phrase));sp=[t[:k],t[k:]];anchors=splitanchors(anc,[''.join(plain(x) for x in p) for p in sp]);parsed[j:j+1]=[[sp[0],anchors[0],None,'\n'],[sp[1],anchors[1],None,sep]];changed=True
 if not changed:return s,copy.deepcopy(a)
 newa=copy.deepcopy(a);nblocks=[]
 newa['paras']=[''.join(plain(x) for x in t) for t,_,_,_ in parsed];newa['py']=[' '.join(sum([rts(x) for x in t],[])) for t,_,_,_ in parsed];newa['anchors']=[anc for _,anc,_,_ in parsed];assert a['chars']==len(''.join(a['paras']));newa['chars']=len(''.join(newa['paras']))
 for ix,(t,anc,orig,sep) in enumerate(parsed,1):
  b=orig if orig is not None else '<p'+(' data-anchors="'+html.escape(compact(anc),quote=True)+'"' if anc else '')+'>'+''.join(t)+'</p>'
  if 'data-after-paragraph' in sep:sep=re.sub(r'data-after-paragraph="\d+"',f'data-after-paragraph="{ix}"',sep)
  nblocks.append(b+sep)
 out=s[:ms[0].start()]+''.join(nblocks)+s[ms[-1].end():]
 assert re.findall(r'<img\b[^>]*src="([^"]+)"',s)==re.findall(r'<img\b[^>]*src="([^"]+)"',out)
 assert [plain(m.group(0)) for m in parts(out,len(newa['paras']))]==newa['paras']
 assert [rts(m.group(0)) for m in parts(out,len(newa['paras']))]==[x.split() for x in newa['py']]
 return out,newa
def searchfix(oldrow,ops,before,after):
 z=oldrow
 assert z.replace('\n','') in (''.join(before['paras']),''.join(after['paras']))
 for spec in ops:
  if spec[0]=='prepend':
   if not z.startswith(spec[1]):z=spec[1]+z
   continue
  if spec[0]!='replace':continue
  _,old,new,_=spec
  if new and new in z:
   assert z.count(new)==1 and old not in z.replace(new,'',1)
   continue
  if old in z:
   assert z.count(old)==1;z=z.replace(old,new,1)
 assert z.replace('\n','')==''.join(after['paras'])
 return z
def transform(files,number,key,vol,book,search):
 out=files.copy();p,d,end=jsread(files[vol]);i,idx,tail=jsread(files[search]);A={x['n']:x for x in d['articles']}
 for n,ops in SP[number].items():
  current=A[n];a,b,z=section(out[book],n);ks=key(n)
  so,after=process_paras(out[ks],current,ops);bo,other=process_paras(z,current,ops);assert after==other
  assert {k:v for k,v in current.items() if k not in ('chars','paras','py','anchors')}=={k:v for k,v in after.items() if k not in ('chars','paras','py','anchors')}
  out[ks]=so;out[book]=out[book][:a]+bo+out[book][b:]
  c=[r for r in idx if r[0]==PID and len(r)>=5 and r[4]==n];assert len(c)==1 and c[0][2]==after['title']
  c[0][3]=searchfix(c[0][3],ops,current,after)
  current.update(after)
 out[vol]=js(p,d,end);out[search]=js(i,idx,tail)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('checkout',type=Path);ap.add_argument('--batch',type=int,required=True,choices=SP);ap.add_argument('--apply',action='store_true');a=ap.parse_args();r=a.checkout.resolve()
 assert hashlib.sha256((r/(PID+'.pdf')).read_bytes()).hexdigest()==PDF_SHA
 key=lambda n:f'电子版/export/{V}/{n:03}.html';vol=f'电子版/data/vols/{V}.js';book=f'电子版/export/books/{V}.html';search='电子版/data/search.js'
 files={k:(r/k).read_text() for k in [vol,book,search,*[key(n) for n in SP[a.batch]]]};assert js(*jsread(files[vol]))==files[vol] and js(*jsread(files[search]))==files[search]
 out=transform(files,a.batch,key,vol,book,search);assert transform(out,a.batch,key,vol,book,search)==out
 ch=[k for k in out if out[k]!=files[k]]
 print(json.dumps({'batch':a.batch,'count':len(ch),'changes':ch,'newPaperSHA':PDF_SHA,'repeatInMemory':0,'actualInput':str(r),'dry':not a.apply},ensure_ascii=False,indent=2))
 if a.apply:
  for k in ch:(r/k).write_text(out[k])
if __name__=='__main__':main()
