from pathlib import Path
import re
import reader1573 as m
sha=m.sha
V='物理_2';K='《十万个为什么》'+V;F=Path('电子版/data/illus.js');B=Path('电子版/export/books')/(V+'.html');L=Path('电子版/data/vols')/(V+'.js');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
def update(get):
 import html as ht
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 raw=get(F);reg=m.decode(raw);book=get(B).decode();rows=reg[K]['24'];fn='p034_0.jpg';hit=[x for x in rows if Path(x['src']).name==fn]
 assert sha(get(Path('电子版/assets/illus')/V/fn))=='486b4ce42d142e045a2e68974b165993d7b5d45b6ade17993698bc35c5628b93'
 def remove(t):
  z=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',t);assert z
  if not hit:assert fn not in z[0];return t
  pat=r'<figure\b[^>]*>\s*<img\b[^>]*'+re.escape(fn)+r'"[^>]*>\s*<figcaption>.*?</figcaption>\s*</figure>'
  assert len(hit)==1 and int(z[1])==len(rows)
  rest,k=re.subn(pat,'',z[2],flags=re.S);assert k==1
  assert len(rows)>1
  return t[:z.start()]+'<div class="figs"><h2>本篇插图 · '+str(len(rows)-1)+' 幅</h2>'+rest+'</div>'+t[z.end():]
 save(P(24),remove(get(P(24)).decode()).encode());book,k=re.subn(m.section(24),lambda z:remove(z[0]),book,flags=re.S);assert k==1
 if hit:rows.remove(hit[0])
 name='physics2-027-breath-original.webp';cap='原书印40冬日自然呼气白雾历史画，非实际测量或观察操作指南。'
 assert sha(get(Path('电子版/assets/supplement-figures')/name))=='4965554724346e565e918fed4f47abd279f96eaa46a3d523ee578e25d8f9dec4'
 q=next(x for x in m.decode(get(L))['articles'] if x['n']==27);assert len(q['paras'])==5
 fig=f'<figure data-after-paragraph="4"><img src="../../assets/supplement-figures/{name}" width="1050" height="960" loading="lazy" alt="{ht.escape(cap)}"><figcaption>{ht.escape(cap)} · 原页第 40 页</figcaption></figure>'
 def restore(s):
  old=[x[0] for x in re.finditer(r'<figure\b.*?</figure>',s,re.S) if name in x[0]];assert len(old)<=1
  if old:
   if old[0]!=fig:
    assert 'data-new-illustration' in old[0] and 'data-after-paragraph="4"' in old[0];s=s.replace(old[0],fig,1)
  else:
   ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if m.plain(x[0])==q['paras'][3]];assert len(ps)==1;s=s[:ps[0].end()]+'\n'+fig+s[ps[0].end():]
  assert s.count(name)==1 and s.count(fig)==1;return s
 save(P(27),restore(get(P(27)).decode()).encode());book,k=re.subn(m.section(27),lambda z:restore(z[0]),book,flags=re.S);assert k==1
 entry={'src':'assets/supplement-figures/'+name,'page':40,'caption':cap,'reviewedCaption':True};figs=reg[K].setdefault('27',[]);old=[x for x in figs if Path(x['src']).name==name];assert old in ([],[entry])
 if not old:figs.append(entry)
 save(F,m.encode(raw,reg));save(B,book.encode());return out
