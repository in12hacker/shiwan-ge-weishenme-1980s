#!/usr/bin/env python3
"""New scan-verified author/page corrections; archive-sensitive IDs only metadata updates."""
import argparse,json,re,html,hashlib,copy
from pathlib import Path
S={1693:('物理_1',{109:('', '王燮山',207)},{}),1743:('物理_2',{38:('冷北和','周扃',56)},{}),1753:('物理_2',{49:('山边石》','张秉德',75)},{}),1793:('物理_2',{89:('', '林瑞五',150),90:('', '朱鸿鹗',152)},{}),1803:('物理_2',{95:('朱章','周扃',159),100:('贡光禹','朱鸿鹗',167)},{}),1829:('物理_2',{126:('','吴桂刚',222),127:('','吴桂刚',224)},{125:(220,219,126)})}
SHAS={'物理_1':'80f65efe98ed046b7c3fbeca26e43b30798e85dd790202504160b1a1f29118f4','物理_2':'572cd189df74f9dfa6f6fd309a6296df8f16496161e054ec05a2c760add022f4'}
P=re.compile(r'<p(?:\s[^>]*?)?>.*?</p>',re.S);TS=re.compile(r'<ruby>.*?</ruby>(?:<wbr\s*/?>)?|&[^;]+;|[^<]|<[^>]+>',re.S)
def plain(z):return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<rt>.*?</rt>','',z,flags=re.S)))
def rts(z):return re.findall(r'<rt>(.*?)</rt>',z,re.S)
def parts(s,N):
 m=re.search(r'<div class="body"(?: [^>]*)?>',s);assert m
 return list(P.finditer(s,m.end()))[:N]
def jsread(s):
 p,sep,b=s.partition('=');assert sep;q=b.rstrip(';\n\r');return p,json.loads(q),b[len(q):]
def js(p,d,e):return p+'='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+e
def section(s,n):
 i=s.index(f'<section class="article" id="a{n:03}">');j=s.index('</section>',i)+len('</section>');return i,j,s[i:j]
def static(s,original,new,oldauth,newauth,n):
 ms=parts(s,len(original['paras']));assert len(ms)==len(original['paras']);assert [plain(m.group(0)) for m in ms]==original['paras']
 assert [rts(m.group(0)) for m in ms]==[x.split() for x in original['py']]
 a=f'<div class="author">（{oldauth}）</div>';b=f'<div class="author">（{newauth}）</div>'
 if oldauth:
  assert (s.count(a),s.count(b)) in ((1,0),(0,1));q=s.replace(a,b,1)
 elif b in s:q=s
 else:
  assert '<div class="author">' not in s
  m=ms[-1];z=m.group(0)
  if n==89:
   opener,inner=re.match(r'(<p[^>]*>)(.*?)</p>',z,re.S).groups();ts=TS.findall(inner);assert ''.join(ts)==inner
   suffix=[];t=''
   while t!='（林瑞五）':
    suffix.insert(0,ts.pop());t=''.join(plain(x) for x in suffix)
    assert '（林瑞五）'.endswith(t)
   z=opener+''.join(ts)+'</p>'
   assert plain(z)==new['paras'][-1]
  q=s[:m.start()]+z+'\n'+b+s[m.end():]
 ms2=parts(q,len(new['paras']));assert [plain(x.group(0)) for x in ms2]==new['paras'];assert [rts(x.group(0)) for x in ms2]==[x.split() for x in new['py']]
 return q
def transform(files,V,A,E,key,vol,book):
 out=files.copy();q,d,suffix=jsread(files[vol]);MP={a['n']:a for a in d['articles']};IX={a['n']:j for j,a in enumerate(d['articles'])}
 for n,(old,new,pg) in A.items():
  a=MP[n];before=copy.deepcopy(a);assert a['end']==pg and a['author'] in (old,new)
  if n==89 and a['author']==old:
   assert a['paras'][-1].endswith('（林瑞五）') and a['py'][-1].split()[-3:]==['lín','ruì','wǔ']
   a['paras'][-1]=a['paras'][-1][:-5];a['py'][-1]=' '.join(a['py'][-1].split()[:-3]);a['chars']-=5
   assert len(''.join(a['paras']))==a['chars']
  a['author']=new
  assert {k:v for k,v in before.items() if k not in ('author','chars','paras','py')}=={k:v for k,v in a.items() if k not in ('author','chars','paras','py')}
  if n!=89:assert all(a[k]==before[k] for k in ('chars','paras','py'))
  k=key(n);out[k]=static(out[k],before,a,old,new,n)
  i,j,z=section(out[book],n);out[book]=out[book][:i]+static(z,before,a,old,new,n)+out[book][j:]
 for n,(old,new,nextn) in E.items():
  a=MP[n];assert a['last']==a['end'] and a['end'] in (old,new);a['last']=a['end']=new
  assert d['pageMap'][old] in (IX[n],IX[nextn]);d['pageMap'][old]=IX[nextn]
  prev=f"印刷页 {a['page']}—{old}";nxt=f"印刷页 {a['page']}—{new}"
  def end(z):
   assert (z.count(prev),z.count(nxt)) in ((1,0),(0,1));return z.replace(prev,nxt,1)
  k=key(n);out[k]=end(out[k]);i,j,z=section(out[book],n);out[book]=out[book][:i]+end(z)+out[book][j:]
 out[vol]=js(q,d,suffix);return out
def main():
 p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('--batch',type=int,choices=S,required=True);p.add_argument('--apply',action='store_true');args=p.parse_args();r=args.checkout.resolve();V,A,E=S[args.batch]
 pdf=r/('《十万个为什么》'+V+'.pdf');assert hashlib.sha256(pdf.read_bytes()).hexdigest()==SHAS[V]
 key=lambda n:f'电子版/export/{V}/{n:03}.html';vol=f'电子版/data/vols/{V}.js';book=f'电子版/export/books/{V}.html'
 files={k:(r/k).read_text() for k in [vol,book,*[key(n) for n in sorted(set(A)|set(E))]]};assert js(*jsread(files[vol]))==files[vol]
 out=transform(files,V,A,E,key,vol,book);assert transform(out,V,A,E,key,vol,book)==out
 ch=[k for k in out if out[k]!=files[k]]
 print(json.dumps({'count':len(ch),'batch':args.batch,'changes':ch,'author':A,'end':E,'repeatInMemory':0,'paperSHA':SHAS[V],'actualPath':str(r),'dryRun':not args.apply},ensure_ascii=False,indent=2))
 if args.apply:
  for k in ch:(r/k).write_text(out[k])
if __name__=='__main__':main()
