#!/usr/bin/env python3
"""Evidence-bound, local-only paper-fidelity renderer for NEW ordinary stable IDs.
No network/publish. Refuses old rejected and previously reconstructed/published scopes.
Preserves unchanged raw HTML, media, old notes/access fields and non-target data.
"""
import argparse,copy,hashlib,html,json,re,subprocess
from pathlib import Path
from html.parser import HTMLParser
CJK=re.compile(r'[\u3400-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\U00030000-\U000323af]')
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
ENC=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
ESC=lambda x:html.escape(str(x),quote=True).replace('&#x27;','&#39;')
SHA=lambda b:hashlib.sha256(b).hexdigest()
BLOB=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
HAN=lambda s:''.join(CJK.findall(s))
N=lambda s:len(HAN(s))
def exact(s,a,b):
 assert s.count(a)==1,('nonunique exact replacement',a[:40],s.count(a));return s.replace(a,b,1)
def jvol(s):return json.loads(s[s.index(']=')+2:s.rindex('};')+1])
def jsearch(s):return json.loads(s[s.index('=')+1:s.rindex(';')])
def search_exact_paragraph_replacements(text,old,new):
 # A historical indexed row may contain all original paragraphs exactly once in a different order.
 # Preserve that prior ordering and every ancillary byte. Only unique exact, non-overlapping
 # old paragraphs may be changed, using their actual offsets (never regenerated search text).
 assert len(old)==len(new) and all(text.count(t)==1 for t in old),'search prior body not uniquely recoverable'
 loc=[(text.index(t),text.index(t)+len(t),i) for i,t in enumerate(old)];ordered=sorted(loc)
 assert all(ordered[i][1]<=ordered[i+1][0] for i in range(len(ordered)-1)),'search prior paragraph overlap'
 out=text
 for begin,end,i in reversed(ordered):
  if old[i]!=new[i]:out=out[:begin]+new[i]+out[end:]
 return out
def pyvec(t,p):
 p=p.split() if isinstance(p,str) else list(p);assert len(p)==N(t),(len(p),N(t),t[:25]);return p
def anchors(a):return {'a':list((a or {}).get('a',[])),'b':list((a or {}).get('b',[]))}
def splitanchors(a,left,right):
 l=anchors(None);r=anchors(None)
 for key in ('a','b'):
  for x in a.get(key,[]):
   (r if x in right and x not in left else l)[key].append(x)
 return l,r
def mergeanchors(a,b):return {k:list(dict.fromkeys(a.get(k,[])+b.get(k,[])))for k in ('a','b')}
def plain(markup):return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<rt\b[^>]*>.*?</rt>','',markup,flags=re.S)))
def ruby(t,p):
 it=iter(pyvec(t,p));out=''.join(f'<ruby>{ESC(c)}<rt>{ESC(next(it))}</rt></ruby><wbr>' if CJK.match(c) else ESC(c) for c in t);assert next(it,None)is None;return out
def phtml(e):return '<p data-anchors="'+ESC(ENC(e['anchors']))+'">'+ruby(e['t'],e['py'])+'</p>'
def card(n,kind,after=None):
 title=n.get('title') or ('现代科学补注' if kind=='correction' else '安全提醒');attr=f'data-paper-correction="{after}"' if kind=='correction' else 'data-paper-safety-tail';src=[u for u in n.get('sources',[]) if u.startswith('https://')];links='<p class="src">来源：'+'；'.join(f'<a href="{ESC(u)}">来源{i+1}</a>' for i,u in enumerate(src))+'</p>' if src else '';return f'<aside class="kids-answer-block" {attr}><h2>{ESC(title)}</h2><p>{ESC(n["text"])}</p>{links}</aside>'
def body_span(s):
 m=re.search(r'<div\b[^>]*class="body"[^>]*>',s);assert m,'body';depth=1
 for z in re.finditer(r'<div\b[^>]*>|</div>',s[m.end():]):
  depth+=(-1 if z[0]=='</div>' else 1)
  if depth==0:return m.end(),m.end()+z.start()
 raise AssertionError('unclosed body')
class DirectP(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=False);self.s=s;self.lines=[0]+[m.end() for m in re.finditer('\n',s)];self.stack=[];self.start=None;self.ps=[];self.feed(s);self.close()
 def pos(self):l,c=self.getpos();return self.lines[l-1]+c
 def handle_starttag(self,tag,attrs):
  if tag=='p' and not self.stack:self.start=(self.pos(),dict(attrs))
  if tag not in VOID:self.stack.append(tag)
 def handle_startendtag(self,tag,attrs):pass
 def handle_endtag(self,tag):
  if tag in VOID:return
  if not self.stack or self.stack[-1]!=tag:raise AssertionError(('invalid body tag nesting',self.stack[-3:],tag))
  self.stack.pop()
  if tag=='p' and not self.stack and self.start:
   end=self.s.index('>',self.pos())+1;self.ps.append((self.start[0],end,self.start[1]));self.start=None
 def close(self):super().close();assert not self.stack,('unclosed body tags',self.stack)
def body_paras(s):
 b,e=body_span(s);return [(b+i,b+j,a)for i,j,a in DirectP(s[b:e]).ps]
def old_card_records(s):
 # existing public cards already in static; never infer or generate new access restrictions.
 out=[]
 for m in re.finditer(r'<aside\b[^>]*\bdata-(?:safety-note|paper-safety-tail)\b[^>]*>.*?</aside>',s,re.S):
  x=m[0];title=re.search(r'<h2[^>]*>(.*?)</h2>',x,re.S);paras=re.findall(r'<p(\s[^>]*)?>(.*?)</p>',x,re.S);body=[t for at,t in paras if not (re.search(r'class="[^"]*\bsrc\b[^"]*"',at or '') or (plain(t).strip().startswith('来源：') and re.search(r'href="https://',t)))];assert title and len(body)==1, 'existing safety card has multiple or missing body paragraphs; exact dedicated mapping required';out.append((x,{'title':plain(title[1]),'text':plain(body[0]),'sources':[html.unescape(u)for u in re.findall(r'href="([^"]+)"',x)]}))
 return out
def keycard(x):return (x.get('title') or '安全提醒',x.get('text'),tuple(x.get('sources',[])))
def bodykey(x):return (x.get('text'),tuple(x.get('sources',[])))
def scopes(scope):return {(r['vol'],r['id']):r for r in scope['stableRows']}
def scope_allowed(r,stable,dec,explicit_revisions):
 status=r['paperPublicationState'];e=r['electronicStatus'];q=r['scopeStatus']
 if 'rejected' in status:return False
 if q=='processed_type_unknown' and e=='no_exact_electronic_decision_reconstructed':return True
 if stable not in explicit_revisions:return False
 # Only a genuinely new paper discrepancy on a previously approved ordinary article, or an old unrendered ordinary draft, with new complete paper evidence.
 if q=='processed_type_unknown' and ('confirmed_online_decision' in status or (e=='draft_only_pending_candidate' and status=='not_in_these_confirmed_paper_batches')):return bool(dec.get('changes')or dec.get('corrections')or dec.get('safetyTail'))
 # Separately independently re-proved historical author discrepancy, not a repeated rejected candidate.
 if q=='whole_explicit'and status=='B87_author_uncertain_deferred' and dec.get('mode')=='verified-paper-author-only':return True
 return False
def transform(old,dec):
 assert not old.get('publicSafeView') and not old.get('publicArchiveOnly'),'existing access protection untouched; requires separate scope';a=copy.deepcopy(old);ps=old['paras'];py=old['py'];an=old.get('anchors')or[];assert len(ps)==len(py)
 E=[{'orig':[i+1],'t':t,'py':pyvec(t,py[i]),'anchors':anchors(an[i] if i<len(an)else None)}for i,t in enumerate(ps)]
 origE=copy.deepcopy(E);title_changed=False
 def candidates(p):return [e for e in E if p in e['orig']]
 for op in dec.get('changes',[]):
  kind=op['kind'];p=op.get('p')
  if kind=='title':assert a['title']==op['old'];a['title']=op['new'];title_changed=True;continue
  if kind in ('insert_before','insert_after'):
   c=candidates(p);assert c;tag='insertBefore' if kind=='insert_before' else 'insertAfter';e={'orig':[],tag:p,'t':op['text'],'py':pyvec(op['text'],op['py']),'anchors':anchors(None)}
   if kind=='insert_before':E.insert(E.index(c[0]),e)
   else:
    pos=max(i for i,x in enumerate(E) if p in x['orig'] or x.get('insertAfter')==p);E.insert(pos+1,e)
   continue
  if kind=='merge':
   c=candidates(p);q=op.get('next',p+1);d=candidates(q);assert len(c)==len(d)==1 and E.index(d[0])==E.index(c[0])+1;one,two=c[0],d[0];one['t']+=two['t'];one['py']+=two['py'];one['anchors']=mergeanchors(one['anchors'],two['anchors']);one['orig']+=two['orig'];E.remove(two);continue
  if kind=='split':
   marks=op['after'] if isinstance(op['after'],list) else [op['after']];assert marks and all(isinstance(m,str)and m for m in marks)
   for mark in marks:
    match=[e for e in candidates(p)if e['t'].count(mark)==1];assert len(match)==1,('split anchor',p,mark[:30]);e=match[0];cut=e['t'].index(mark)+len(mark);l,r=e['t'][:cut],e['t'][cut:];assert l and r;nl=N(l);la,ra=splitanchors(e['anchors'],l,r);i=E.index(e);E[i:i+1]=[{'orig':e['orig'][:],'t':l,'py':e['py'][:nl],'anchors':la},{'orig':e['orig'][:],'t':r,'py':e['py'][nl:],'anchors':ra}]
   continue
  if kind=='replace':
   match=[e for e in candidates(p)if e['t'].count(op['old'])==1];assert len(match)==1,('replace anchor',p,op['old'][:30]);e=match[0];i=e['t'].index(op['old']);pre=N(e['t'][:i]);n=N(op['old']);newpy=pyvec(op['new'],op['py'])if 'py'in op else e['py'][pre:pre+n];assert 'py'in op or HAN(op['old'])==HAN(op['new']),('new Han requires exact provided pinyin',p);e['t']=exact(e['t'],op['old'],op['new']);e['py'][pre:pre+n]=newpy
   for k in ('a','b'):e['anchors'][k]=[x.replace(op['old'],op['new']) if op['old'] in x else x for x in e['anchors'][k]]
   continue
  raise AssertionError(('unsupported operation',kind))
 for e in E:pyvec(e['t'],e['py'])
 mapping={i:max(j+1 for j,e in enumerate(E)if i in e['orig'] or e.get('insertAfter')==i) for i in range(1,len(ps)+1)};layout=any(mapping[i]!=i for i in mapping)or len(E)!=len(ps)
 if old.get('paperTables')and(layout or any(x['kind']=='replace' for x in dec.get('changes',[]))):raise AssertionError('existing paper table requires dedicated verified renderer')
 if layout and old.get('paperCorrections'):raise AssertionError('existing paper correction layout remap requires dedicated evidence')
 a['paras']=[e['t']for e in E];a['py']=[' '.join(e['py'])for e in E];a['anchors']=[e['anchors']for e in E];a['chars']=sum(map(len,a['paras']));a['paperLayoutV1']=True
 newcor=copy.deepcopy(dec.get('corrections')or[]);assert all(isinstance(x.get('after'),int)and 1<=x['after']<=len(E) for x in newcor);a['paperCorrections']=copy.deepcopy(old.get('paperCorrections')or[])+newcor if newcor or old.get('paperCorrections')else a.get('paperCorrections',[])
 tail=copy.deepcopy(old.get('paperSafetyTail')or[]);tail.extend(copy.deepcopy(dec.get('safetyTail')or[]));a['paperSafetyTail']=tail
 # protect all old fields besides exact orthography/layout, original title, explicit adjacent notes and anchor map.
 allow={'title','paras','py','anchors','chars','paperLayoutV1','paperCorrections','paperSafetyTail'};assert all(old[k]==a[k]for k in old if k not in allow)
 return a,E,origE,mapping,layout,title_changed,newcor

def move_existing_correction(old,op):
 # Anchor-only, independently established original-paper correction position; preserve the original card and all body bytes.
 assert not old.get('publicSafeView') and not old.get('publicArchiveOnly');i=op['index'];a=copy.deepcopy(old);z=a['paperCorrections'][i];assert SHA(ENC(z).encode())==op['record_sha256'] and z['after']==op['old_after'];n=op['new_after'];assert 1<=n<=len(a['paras']) and n!=z['after']
 assert SHA(a['paras'][z['after']-1].encode())==op['old_paragraph_sha256'] and SHA(a['paras'][n-1].encode())==op['new_paragraph_sha256'];z['after']=n;return a

def move_existing_correction_static(s,old,op):
 old_after=op['old_after'];new_after=op['new_after'];ps=body_paras(s);assert len(ps)==len(old['paras'])
 for i,(a,b,_) in enumerate(ps):assert plain(s[a:b])==old['paras'][i] and [html.unescape(x)for x in re.findall(r'<rt>(.*?)</rt>',s[a:b],re.S)]==pyvec(old['paras'][i],old['py'][i])
 cards=[z.group(0)for z in re.finditer(r'<aside\b[^>]*\bdata-paper-correction="'+str(old_after)+r'"[^>]*>.*?</aside>',s,re.S)if SHA(z.group(0).encode())==op['static_card_sha256']];assert len(cards)==1,'exact old card not uniquely found';raw=cards[0];new=exact(raw,f'data-paper-correction="{old_after}"',f'data-paper-correction="{new_after}"');s=exact(s,raw,'');ps=body_paras(s);end=ps[new_after-1][1];s=s[:end]+new+s[end:];assert len(body_paras(s))==len(old['paras']) and s.count(new)==1;return s

def sync_safety(a,single,section):
 s=old_card_records(single);b=old_card_records(section);assert [keycard(x[1])for x in s]==[keycard(x[1])for x in b], 'existing safety cards differ between single/book'
 assert len({keycard(x[1])for x in s})==len(s),'pre-existing duplicate safety card needs separate evidence'
 # preserve exact old static cards and map only if equivalent dynamic text/source was absent.
 dynamic=[x for x in a.get('notes',[])if x.get('kind')=='safety']+a.get('paperSafetyTail',[])
 for _,x in s:
  if bodykey(x) not in [bodykey(z)for z in dynamic]:
   assert not any(z.get('title')==x['title'] and z.get('text')==x['text'] for z in dynamic),'existing safety reference mismatch'
   a['paperSafetyTail'].append({**x,'static_existing':True});dynamic.append(x)
 assert len({bodykey(x)for x in dynamic})==len(dynamic),'duplicate dynamic safety card'
 return dynamic

def edit_static(s,old,a,E,origE,mapping,layout,title_changed,newcor,dynamic,surface):
 # Existing body and ruby must correspond to the currently approved data before editing.
 ps=body_paras(s);assert len(ps)==len(origE),('static body count',surface,len(ps),len(origE))
 replacements=[];new_index={id(e):i+1 for i,e in enumerate(E)}
 for i,(start,end,attrs)in enumerate(ps,1):
  raw=s[start:end];o=origE[i-1];assert plain(raw)==o['t'],('static/data source mismatch',surface,i);rts=[html.unescape(t)for t in re.findall(r'<rt>(.*?)</rt>',raw,re.S)];assert rts==o['py'],('static/data source ruby mismatch',surface,i,len(rts),len(o['py']))
  group=[x for x in E if (x.get('insertBefore')==i or x.get('insertAfter')==i or (x['orig'] and min(x['orig'])==i))]
  out=[]
  for e in group:
   unchanged=(e['orig']==[i] and e['t']==o['t'] and e['py']==o['py'] and e['anchors']==o['anchors']);
   if unchanged:out.append(raw)
   else:
    assert all(k=='data-anchors' for k in attrs),'non-standard original P needs dedicated renderer';out.append(phtml(e))
   j=new_index[id(e)]
   out.extend(card(x,'correction',j)for x in newcor if x['after']==j)
  replacements.append((start,end,'\n'.join(out)))
 for start,end,z in reversed(replacements):s=s[:start]+z+s[end:]
 if layout:
  def remap(m):n=int(m.group(2));assert n in mapping,('figure source anchor out of range',n);return m.group(1)+str(mapping[n])+m.group(3)
  s=re.sub(r'(<figure\b[^>]*\bdata-after-paragraph=")(\d+)("[^>]*>)',remap,s)
 # Move existing safety cards raw, not regenerate; render only new unique dynamic equivalents.
 old_cards=old_card_records(s);tail=[raw for raw,_ in old_cards];existing={bodykey(x)for _,x in old_cards}
 for raw,_ in old_cards:s=exact(s,raw,'')
 tail.extend(card(x,'safety')for x in dynamic if bodykey(x) not in existing)
 if tail:
  z=s.find('<div class="foot"');assert z>=0,'static foot';s=s[:z]+''.join(tail)+s[z:]
 if title_changed:
  s=exact(s,f'<h1>{ESC(old["title"])}</h1>',f'<h1>{ESC(a["title"])}</h1>')
  if surface=='single':
   oldpart=re.search(r'<title>'+re.escape(ESC(old['title']))+r' · [^<]+</title>',s);assert oldpart;s=exact(s,oldpart[0],oldpart[0].replace(ESC(old['title']),ESC(a['title']),1))
 # verify transformed output direct body + ruby + all original figure source/markup independent of anchor only
 ps2=body_paras(s);assert len(ps2)==len(E),(surface,len(ps2),len(E))
 for (start,end,_),e in zip(ps2,E):
  assert plain(s[start:end])==e['t'] and [html.unescape(t)for t in re.findall(r'<rt>(.*?)</rt>',s[start:end],re.S)]==e['py'],('generated static mismatch',surface)
 return s

def patch_app(s,need_layout,need_extb):
 def rep(a,b):
  nonlocal s;s=exact(s,a,b)
 if need_extb and 'function paperHan(ch)' in s:
  for marker in ['var points = Array.from(text);','var points = Array.from(t);','Array.from(cell).filter(paperHan).length']:
   assert s.count(marker)==1,('existing shared Unicode support has drifted',marker)
  return s
 if need_extb:
  rep('  function rich(text, py, rare) {','  function paperHan(ch) { return /[\\u3400-\\u9fff\\uf900-\\ufaff\\u{20000}-\\u{2fa1f}\\u{30000}-\\u{323af}]/u.test(ch); }\n  function rich(text, py, rare) {')
  rep("for (var k = 0; k < text.length; k++) {\n      var ch = text[k];\n      if (/[\\u3400-\\u9fff]/.test(ch)) {","var points = Array.from(text);\n    for (var k = 0; k < points.length; k++) {\n      var ch = points[k];\n      if (paperHan(ch)) {")
  rep("for (var j = 0; j < t.length; j++) {\n        if (/[\\u3400-\\u9fff]/.test(t[j])) {\n          if (a.rare.indexOf(t[j]) >= 0 && !map[t[j]]) map[t[j]] = syl[k];","var points = Array.from(t);\n      for (var j = 0; j < points.length; j++) {\n        var ch = points[j];\n        if (paperHan(ch)) {\n          if (a.rare.indexOf(ch) >= 0 && !map[ch]) map[ch] = syl[k];")
  rep('var n=(cell.match(/[\\u3400-\\u9fff]/g)||[]).length,py=', 'var n=Array.from(cell).filter(paperHan).length,py=')
 # Figure loader reads after from already remapped static HTML; never map it again in dynamic/print.
 return s

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--scope',type=Path,required=True);ap.add_argument('--decisions',nargs='+',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--base-ref',required=True);ap.add_argument('--previous-version',required=True);ap.add_argument('--version',required=True);ap.add_argument('--only',nargs='*');ap.add_argument('--allow-revisions',nargs='*',default=[]);ap.add_argument('--allow-extb',action='store_true');ap.add_argument('--strict',action='store_true');args=ap.parse_args();scope=scopes(json.loads(args.scope.read_text()));repo=args.repo;O=args.out;assert not O.exists() or not any(O.iterdir()), 'output must be fresh empty directory';cache={};changes={};decisions=[];blocks=[];verified=[]
 def load(p):
  if p not in cache:
   f=repo/p;raw=f.read_bytes();expected=subprocess.check_output(['git','-C',str(repo),'rev-parse',f'{args.base_ref}:{p}']).decode().strip();assert BLOB(raw)==expected,('baseline Git blob mismatch',p);cache[p]=raw.decode('utf-8')
  return changes.get(p,cache[p])
 def write(p,s):changes[p]=s
 def stage_item(dec,source):
  v,n=dec['vol'],dec['id'];key=(v,n);stable=f'{v}/{n:03d}';r=scope[key];assert scope_allowed(r,stable,dec,set(args.allow_revisions)),('not new independent scope or explicitly new prior-approved correction',stable);assert 'partial' not in dec.get('mode','') and not dec.get('scopeLimitation'),'partial paper not eligible for this minimal generator'
  vp=f'电子版/data/vols/{v}.js';bp=f'电子版/export/books/{v}.html';sp=f'电子版/export/{v}/{n:03d}.html';sr='电子版/data/search.js';cur=load(vp);vol=jvol(cur);old=next(x for x in vol['articles']if x['n']==n);assert not dec.get('title') or dec['title']==old['title'];title_only=bool(dec.get('changes')) and all(x['kind']=='title' for x in dec['changes']) and not (dec.get('corrections')or dec.get('safetyTail'))
  author_only=dec.get('mode')=='verified-paper-author-only' and len(dec.get('changes',[]))==1 and dec['changes'][0]['kind']=='author' and not(dec.get('corrections')or dec.get('safetyTail'))
  anchor_only=dec.get('mode')=='verified-paper-existing-correction-anchor-only' and len(dec.get('changes',[]))==1 and dec['changes'][0]['kind']=='move_correction_anchor' and not(dec.get('corrections')or dec.get('safetyTail'))
  if anchor_only:
   op=dec['changes'][0];a=move_existing_correction(old,op);E=[];origE=[];mapping={};layout=False;title_changed=False;newcor=[]
  elif author_only:
   assert not old.get('publicSafeView') and not old.get('publicArchiveOnly');op=dec['changes'][0];assert old['author']==op['old'];a=copy.deepcopy(old);a['author']=op['new'];E=[];origE=[];mapping={};layout=False;title_changed=False;newcor=[]
  elif title_only:
   assert not old.get('publicSafeView') and not old.get('publicArchiveOnly');assert len(dec['changes'])==1;op=dec['changes'][0];assert old['title']==op['old'];a=copy.deepcopy(old);a['title']=op['new'];E=[];origE=[];mapping={};layout=False;title_changed=True;newcor=[]
  else:a,E,origE,mapping,layout,title_changed,newcor=transform(old,dec)
  extb=any(ord(c)>0xffff for t in a['paras']for c in HAN(t));assert not extb or args.allow_extb,'Ext-B requires explicit shared renderer tests';single0=load(sp);book0=load(bp);m=re.search(r'<section class="article" id="a'+f'{n:03d}'+r'">.*?</section>',book0,re.S);assert m;section0=m[0]
  if anchor_only:
   dynamic=[z[1]for z in old_card_records(single0)];new_single=move_existing_correction_static(single0,old,op);section=move_existing_correction_static(section0,old,op)
  elif author_only:
   dynamic=[z[1]for z in old_card_records(single0)];oldmark=f'<div class="author">（{ESC(old["author"])}）</div>';newmark=f'<div class="author">（{ESC(a["author"])}）</div>';new_single=exact(single0,oldmark,newmark);section=exact(section0,oldmark,newmark)
  elif title_only:
   dynamic=[z[1] for z in old_card_records(single0)];mark=f'<h1>{ESC(old["title"])}</h1>';newmark=f'<h1>{ESC(a["title"])}</h1>';new_single=exact(single0,mark,newmark);mt=re.search(r'<title>'+re.escape(ESC(old['title']))+r' · [^<]+</title>',new_single);assert mt;new_single=exact(new_single,mt[0],mt[0].replace(ESC(old['title']),ESC(a['title']),1));section=exact(section0,mark,newmark)
  else:
   dynamic=sync_safety(a,single0,section0);new_single=edit_static(single0,old,a,E,origE,mapping,layout,title_changed,newcor,dynamic,'single');section=edit_static(section0,old,a,E,origE,mapping,layout,title_changed,newcor,dynamic,'book')
  newbook=book0[:m.start()]+section+book0[m.end():];newvol=exact(cur,ENC(old),ENC(a));extra={}
  figs=lambda s:[re.sub(r'data-after-paragraph="\d+"','data-after-paragraph="@"',x)for x in re.findall(r'<figure\b[^>]*>.*?</figure>',s,re.S)];assert figs(single0)==figs(new_single) and figs(section0)==figs(section),'original figure identity/order changed'
  if title_changed:
   row=next(x for x in vol['toc']if x[0]==n);z=row[:];assert z[1]==old['title'];z[1]=a['title'];newvol=exact(newvol,ENC(row),ENC(z));x=re.search(r'<a href="#a'+f'{n:03d}'+r'">[^<]*'+re.escape(ESC(old['title']))+r'</a>',newbook);assert x;newbook=exact(newbook,x[0],x[0].replace(ESC(old['title']),ESC(a['title']),1));dp=f'电子版/export/{v}/index.html';st=load(dp);x=f'<a href="{n:03d}.html">{ESC(old["title"])}</a>';extra[dp]=exact(st,x,x.replace(ESC(old['title']),ESC(a['title']),1))
  cursearch=load(sr);search=jsearch(cursearch);row=next(x for x in search if x[0]=='《十万个为什么》'+v and x[4]==n);newrow=row[:];assert row[2]==old['title'];newrow[2]=a['title']
  # A pure original paragraph-boundary correction changes no indexed characters; retain that prior search row exactly.
  if ''.join(old['paras'])!=''.join(a['paras']):
   forms=list(dict.fromkeys((sep.join(old['paras']),sep.join(a['paras'])) for sep in ('','\n')))
   direct=[(x,y)for x,y in forms if row[3]==x];matches=direct or [(x,y)for x,y in forms if row[3].count(x)==1]
   if len(matches)==1:
    x,y=matches[0];newrow[3]=exact(row[3],x,y)
   else:
    # Some older search rows include a separate existing ancillary chunk between original paragraphs.
    # Exactly one ordered occurrence of EACH original paragraph is required; replace only changed full paragraphs.
    assert not layout and len(old['paras'])==len(a['paras']) and all(row[3].count(t)==1 for t in old['paras']), 'search prior body not uniquely recoverable; no overwrite'
    newrow[3]=search_exact_paragraph_replacements(row[3],old['paras'],a['paras'])
  newsearch=cursearch if newrow==row else exact(cursearch,ENC(row),ENC(newrow));assert newsearch.count('本站不展示')==cursearch.count('本站不展示') and newvol.count('本站不展示')==cur.count('本站不展示'),'no access restriction text may be introduced or removed'
  for p,s in {vp:newvol,bp:newbook,sp:new_single,sr:newsearch,**extra}.items():write(p,s)
  verified.append({'id':stable,'sourceDecision':str(source),'sourceSHA256':SHA(source.read_bytes()),'oldParagraphs':len(old['paras']),'newParagraphs':len(a['paras']),'ruby':sum(N(t)for t in a['paras']),'paperCorrections':len(a.get('paperCorrections',[])),'safetyTail':len(dynamic),'figureCount':len(figs(new_single)),'layoutChanged':layout,'extB':extb,'titleChanged':title_changed,'authorChanged':author_only,'revisionOfPriorScope':stable in args.allow_revisions,'previousPaperPublicationState':r['paperPublicationState'],'existingNoteAnchorsDeferred':len(dec.get('existingNoteAnchors',[])),'existingSafetyTitleAliasesPreserved':sum(1 for _,x in old_card_records(single0) for z in dynamic if bodykey(x)==bodykey(z) and keycard(x)!=keycard(z))})
 for p in args.decisions:
  d=json.loads(p.read_text())
  for dec in d['items']:
   stable=f"{dec['vol']}/{dec['id']:03d}"
   if args.only and stable not in args.only:continue
   if not (dec.get('changes')or dec.get('corrections')or dec.get('safetyTail')):continue
   decisions.append((dec,p))
 assert len({(d['vol'],d['id'])for d,_ in decisions})==len(decisions),'duplicate stable ID'
 for dec,p in decisions:
  try:stage_item(dec,p)
  except Exception as e:
   blocks.append({'id':f"{dec['vol']}/{dec['id']:03d}",'reason':str(e)});print('BLOCK',blocks[-1]);
   if args.strict:raise
 assert verified,'no accepted independent candidates'
 if any(x['extB']for x in verified):
  path='电子版/assets/app.js';write(path,patch_app(load(path),False,True))
 for p in ['index.html','电子版/index.html','电子版/data/manifest.js']:write(p,exact(load(p),args.previous_version,args.version))
 delta=[]
 for p,after in sorted(changes.items()):
  before=cache[p];
  if before==after:continue
  f=O/'base'/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(before);f=O/'ready'/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(after);b=before.encode();a=after.encode();delta.append({'path':p,'before_blob':BLOB(b),'after_blob':BLOB(a),'before_sha256':SHA(b),'after_sha256':SHA(a),'before_bytes':len(b),'after_bytes':len(a)})
 O.mkdir(parents=True,exist_ok=True);(O/'delta-receipt.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2)+'\n');(O/'verification.json').write_text(json.dumps({'base':args.base_ref,'version':args.version,'scopeSHA256':SHA(args.scope.read_bytes()),'verified':verified,'blocked':blocks,'state':'local candidate only; independent reader and formal approval still required'},ensure_ascii=False,indent=2)+'\n');print('local',len(verified),'BLOCK',len(blocks),'paths',len(delta))
if __name__=='__main__':main()
