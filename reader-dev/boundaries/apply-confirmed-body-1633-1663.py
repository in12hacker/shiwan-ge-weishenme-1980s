#!/usr/bin/env python3
"""Restore four fresh paper-confirmed paragraph boundaries, one missing character.
Never regenerate full ruby or pinyin. Existing token sequences are split in place.
"""
from pathlib import Path
import argparse,hashlib,json,re,html
V='物理_1'; PDF='《十万个为什么》物理_1.pdf'
PDF_SHA='80f65efe98ed046b7c3fbeca26e43b30798e85dd790202504160b1a1f29118f4'
SPECS={1633:[(48,1,'牛顿第三运动定律向我们指出：',82,None)],1643:[(61,3,'这两种看来似乎是矛盾的材料',107,None)],1663:[(122,0,'手套和袜子在干燥时',130,('这是什么缘故？','这是什么缘故呢？','呢','ne')),(125,3,'石英电子手表的走时一年仅差半分钟',136,None)]}
HAN=re.compile(r'[\u3400-\u9fff]')
P=re.compile(r'<p(?:\s[^>]*?)?>.*?</p>',re.S)
TS=re.compile(r'<ruby>.*?</ruby>(?:<wbr\s*/?>)?|&[^;]+;|[^<]|<[^>]+>',re.S)
ORN=re.compile(r'<p([^>]*)>(.*?)</p>',re.S)
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def readjs(s):
 p,sep,b=s.partition('=');assert sep;body=b.rstrip(';\n\r');return p,json.loads(body),b[len(body):]
def js(t,d,e):return t+'='+compact(d)+e
def plain(x):return html.unescape(re.sub(r'<[^>]*>','',re.sub(r'<rt>.*?</rt>','',x,flags=re.S)))
def rts(x):return [html.unescape(t) for t in re.findall(r'<rt>(.*?)</rt>',x,re.S)]
def toktxt(t):return plain(t)
def tokens(t):z=TS.findall(t);assert ''.join(z)==t;return z
def boundary(ts,offset):
 pos=0
 for i,t in enumerate(ts):
  if pos==offset:return i
  pos+=len(toktxt(t))
 assert pos==offset
 return len(ts)
def splita(a,parts):
 assert isinstance(a,dict)
 out=[{k:[x for x in xs if x in pt] for k,xs in a.items()} for pt in parts]
 assert all(any(x in el[k] for el in out) for k,xs in a.items() for x in xs)
 return out
def block(old,p,anchor,tts):
 opener,inner=ORN.match(old).groups()
 assert not opener or opener.startswith(' data-anchors=')
 # preserve all original ruby tokens; only source-confirmed missing 呢 is separately supplied.
 return '<p'+(' data-anchors="'+html.escape(compact(anchor),quote=True)+'"' if anchor else '')+'>'+''.join(tts)+'</p>'
def bodypars(s,count):
 i=s.index('<div class="body">');m=list(P.finditer(s,i))
 assert len(m)>=count
 return m[:count]
def static_change(s,old,after,spec):
 n,i,target,pg,insertion=spec
 ms=bodypars(s,len(old['paras']));assert [plain(m.group(0)) for m in ms]==old['paras']
 assert [rts(m.group(0)) for m in ms]==[x.split() for x in old['py']]
 m=ms[i];p=m.group(0);op,inner=ORN.match(p).groups();ts=tokens(inner);txt=old['paras'][i]
 if insertion:
  before,expected,char,pron=insertion;assert txt.count(before)==1
  pos=txt.index(before)+len(before)-1
  j=boundary(ts,pos);assert ts[j]=='？';ts.insert(j,f'<ruby>{char}<rt>{pron}</rt></ruby><wbr>');txt=txt.replace(before,expected,1)
 assert ''.join(toktxt(t) for t in ts)==txt
 k=boundary(ts,txt.index(target));parttokens=[ts[:k],ts[k:]]
 p1,p2=after['paras'][i:i+2];a1,a2=after['anchors'][i:i+2]
 blocks=[block(p,p1,a1,parttokens[0]),block(p,p2,a2,parttokens[1])]
 assert [plain(x) for x in blocks]==[p1,p2]
 result=s[:m.start()]+'\n'.join(blocks)+s[m.end():]
 ms=bodypars(result,len(after['paras']))
 assert [plain(x.group(0)) for x in ms]==after['paras']
 assert [rts(x.group(0)) for x in ms]==[x.split() for x in after['py']]
 return result
def update_d(a,spec):
 n,i,key,page,ins=spec
 # idempotence: the true new paragraph already exists independently.
 if i+1<len(a['paras']) and a['paras'][i+1].startswith(key):
  if ins:assert ins[1] in a['paras'][i] and ins[0] not in a['paras'][i]
  return False
 p=a['paras'][i];assert p.count(key)==1 and p.index(key)>0;py=a['py'][i].split();assert len(py)==len(HAN.findall(p));anchor=a['anchors'][i]
 if ins:
  before,after,char,pron=ins;assert p.count(before)==1
  loc=p.index(before)+len(before)-1;py.insert(len(HAN.findall(p[:loc])),pron);p=p.replace(before,after,1);a['chars']+=len(after)-len(before)
 idx=p.index(key);pieces=[p[:idx],p[idx:]];k=len(HAN.findall(pieces[0]));assert len(py)==len(HAN.findall(p))
 a['paras'][i:i+1]=pieces;a['py'][i:i+1]=[' '.join(py[:k]),' '.join(py[k:])];a['anchors'][i:i+1]=splita(anchor,pieces)
 assert a['chars']==len(''.join(a['paras']))
 return True
def section(s,n):
 q=f'<section class="article" id="a{n:03}">';i=s.index(q);j=s.index('</section>',i)+len('</section>');return i,j,s[i:j]
def process(files,specs,vol,book,single):
 import copy
 out=files.copy();tag,d,tail=readjs(files[vol]);am={a['n']:a for a in d['articles']}
 for spec in specs:
  n=spec[0];a=am[n];old=copy.deepcopy(a);k=single(n);i,j,z=section(out[book],n)
  if update_d(a,spec):
   assert {k:v for k,v in old.items() if k not in ('paras','py','anchors','chars')}=={k:v for k,v in a.items() if k not in ('paras','py','anchors','chars')}
   out[k]=static_change(out[k],old,a,spec);out[book]=out[book][:i]+static_change(z,old,a,spec)+out[book][j:]
  else:
   for s in [out[k],z]:
    ms=bodypars(s,len(a['paras']));assert [plain(x.group(0)) for x in ms]==a['paras'];assert [rts(x.group(0)) for x in ms]==[x.split() for x in a['py']]
 out[vol]=js(tag,d,tail)
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('checkout',type=Path);ap.add_argument('--batch',type=int,choices=SPECS,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();r=a.checkout.resolve();S=SPECS[a.batch]
 assert hashlib.sha256((r/PDF).read_bytes()).hexdigest()==PDF_SHA
 vol=f'电子版/data/vols/{V}.js';book=f'电子版/export/books/{V}.html';single=lambda n:f'电子版/export/{V}/{n:03}.html'
 files={k:(r/k).read_text() for k in [vol,book,*[single(s[0]) for s in S]]};assert js(*readjs(files[vol]))==files[vol]
 out=process(files,S,vol,book,single);assert process(out,S,vol,book,single)==out
 changes=[k for k in files if out[k]!=files[k]]
 print(json.dumps({'batch':a.batch,'changes':changes,'count':len(changes),'secondInMemoryChangeCount':0,'sourcePaperSHA':PDF_SHA,'actualSource':str(r),'freshPaperPages':[[n,p] for n,i,k,p,ins in S],'charsAdded':sum(1 for s in S if s[4]),'isDry':not a.apply},ensure_ascii=False,indent=2))
 if a.apply:
  for k in changes:(r/k).write_text(out[k])
if __name__=='__main__':main()
