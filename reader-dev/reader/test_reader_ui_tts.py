"""Controlled DOM/engine test using only ordinary allowlisted pages (not a device audio test)."""
from pathlib import Path
import json, re, subprocess, sys, hashlib
from lxml import html

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import reader1573 as util, reader_ui_tts as patch
ROOT=HERE.parent.parent/'recovery-book-20261224'
LAYERS=[HERE.parent/f'release{n}' for n in ('1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683','1703-safe')]
RECEIPTS=[{Path(x['path']):x for x in json.loads((p/'delta-receipt.json').read_text())} for p in LAYERS]
def get(p):
    p=Path(p)
    for l,d in reversed(list(zip(LAYERS,RECEIPTS))):
        if p in d:return None if d[p]['sha256'] is None else (l/p).read_bytes()
    return (ROOT/p).read_bytes() if (ROOT/p).is_file() else None

def data(e):
    ch=[]
    if e.text:ch.append({'t':3,'text':e.text})
    for x in e:
        ch.append(data(x))
        if x.tail:ch.append({'t':3,'text':x.tail})
    return {'t':1,'tag':e.tag.upper(),'a':dict(e.attrib),'ch':ch}

V='物理_1';K='《十万个为什么》'+V
vol=util.decode(get(Path('电子版/data/vols')/(V+'.js')))
sample=next(a for a in vol['articles'] if a['n']==113)
def ordinary_parts(s,n,single=False):
    # Parse the actual direct paragraph snippets separately: the large ruby-rich
    # documents can exceed libxml's whole-document nesting limit.
    q=next(a for a in vol['articles'] if a['n']==n)
    header=html.fragment_fromstring(re.search(r'<h1>.*?</h1>',s,re.S)[0]);start=s.index('<div class="body">')
    pars=re.findall(r'<p\b[^>]*>.*?</p>',s[start:],re.S)[:len(q['paras'])]
    assert [util.plain(x) for x in pars]==q['paras']
    body={'t':1,'tag':'DIV','a':{'class':'body'},'ch':[data(html.fragment_fromstring(p,parser=html.HTMLParser(huge_tree=True))) for p in pars]}
    answer=html.fragment_fromstring(re.search(r'<aside[^>]*data-kids-answer[^>]*>.*?</aside>',s,re.S)[0]);parts=[data(header)]
    if single:parts.append(data(html.fragment_fromstring(re.search(r'<div[^>]*data-static-read[^>]*>.*?</div>',s,re.S)[0])))
    parts.extend([body,data(answer)])
    return parts,q['title']+''.join(q['paras']),answer.xpath('./p')[0].text_content().strip()
single=get(Path('电子版/export')/V/'113.html').decode()
single_parts,expected_single,short=ordinary_parts(single,113,True)
book=get(Path('电子版/export/books')/(V+'.html')).decode()
sec=[];expected_books=[]
for n in (113,114):
    parts,expected,_=ordinary_parts(re.search(util.section(n),book,re.S)[0],n)
    sec.append({'t':1,'tag':'SECTION','a':{'class':'article','id':f'a{n:03}'},'ch':parts});expected_books.append(expected)
# Archive-safe fixture is deliberately synthetic, not an excluded history page.
safe={'n':113,'title':'公开安全提示','paras':['不应被朗读的占位文本'],'notes':[{'kind':'safety','speakOnly':True,'text':'这里只读安全提示。'}]}
delta=patch.update(get);assert len(delta)==4 and not patch.update(lambda p:delta.get(p,get(p)))
def read(p,updated):return (delta.get(p,get(p)) if updated else get(p)).decode()
def payload(updated):
    a=read(Path('电子版/assets/assist.js'),updated).split('/* 阅读辅助')[0]
    app=read(Path('电子版/assets/app.js'),updated);s=app.index('  var readKey =');e=app.index("    $('vol-name').textContent",s)
    site=read(Path('电子版/assets/site.js'),updated);start=site.index('  if (!isBook && !isArticle && !isIndex) return;');end=site.index("  document.documentElement.classList.add('site-on');",start)
    return {'assist':a,'read':read(Path('电子版/assets/read-aloud.js'),updated),'dynamic':app[s:e]+'\n  }','siteLoader':site[start:end],
            'single':single_parts,'sections':sec,
            'expectedSingle':expected_single,'expectedShort':short,'expectedBooks':expected_books,
            'pool':get(Path('kids-stage-pool.js')).decode(),'sample':sample,'safe':safe,'updated':updated}

JS=r'''
const vm=require('vm'),assert=require('assert');const d=JSON.parse(require('fs').readFileSync(0,'utf8'));
class Node {
 constructor(x={},p=null){this.nodeType=x.t||1;this.tagName=x.tag||'DIV';this.attrs={...(x.a||{})};this.parent=p;this.val=x.text||'';this.childrenAll=(x.ch||[]).map(z=>new Node(z,this));this.listeners={};this.hidden=false;this.type='';}
 get childNodes(){return this.childrenAll;} get children(){return this.childrenAll.filter(x=>x.nodeType===1)}
 get textContent(){return this.nodeType===3?this.val:this.childrenAll.length?this.childrenAll.map(x=>x.textContent).join(''):this.val;}set textContent(t){this.val=String(t);this.childrenAll=[];}
 get className(){return this.attrs.class||''}set className(x){this.attrs.class=x}get id(){return this.attrs.id||''}
 get href(){return this.attrs.href||''}set href(x){this.attrs.href=x}get src(){return this.attrs.src||''}set src(x){this.attrs.src=x}
 get dataset(){const r={};for(let [k,v] of Object.entries(this.attrs))if(k.startsWith('data-'))r[k.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]=v;return r}
 get previousElementSibling(){let a=this.parent?.children||[],i=a.indexOf(this);return i>0?a[i-1]:null}get nextElementSibling(){let a=this.parent?.children||[],i=a.indexOf(this);return i>=0?a[i+1]||null:null}
 getAttribute(k){return this.attrs[k]??null}hasAttribute(k){return k in this.attrs}setAttribute(k,v){this.attrs[k]=String(v)}removeAttribute(k){delete this.attrs[k]}
 matches(s){let m=/^([A-Za-z][A-Za-z0-9]*)?(?:\.([A-Za-z0-9_-]+))?(?:\[([^\]^*=]+)(?:([*^]?=)"?([^"\]]*)"?)?\])?$/.exec(s);if(!m||this.nodeType!==1)return false;if(m[1]&&this.tagName!==m[1].toUpperCase())return false;if(m[2]&&!this.className.split(' ').includes(m[2]))return false;if(m[3]){if(!this.hasAttribute(m[3]))return false;let a=this.getAttribute(m[3]);if(m[4]==='='&&a!==m[5])return false;if(m[4]==='^='&&!a.startsWith(m[5]))return false;if(m[4]==='*='&&!a.includes(m[5]))return false;}return true;}
 querySelectorAll(s){const result=[];if(s.startsWith(':scope > '))return this.children.filter(x=>x.matches(s.slice(9)));
 const matches=x=>s.split(',').some(z=>{let parts=z.trim().split(/\s+/),p=x;if(!p.matches(parts.pop()))return false;while(parts.length){let v=parts.pop();p=p.parent;while(p&&!p.matches(v))p=p.parent;if(!p)return false}return true;});
 const rec=x=>{for(let c of x.children){if(matches(c))result.push(c);rec(c)}};rec(this);return result;}
 querySelector(s){return this.querySelectorAll(s)[0]||null}closest(s){for(let x=this;x;x=x.parent)if(x.matches(s))return x;return null}
 append(...nodes){for(let x of nodes){x.parent=this;this.childrenAll.push(x)}}appendChild(n){this.append(n);return n}insertBefore(n,ref){n.parent=this;this.childrenAll.splice(this.childrenAll.indexOf(ref),0,n);return n}
 remove(){if(this.parent){this.parent.childrenAll=this.parent.childrenAll.filter(x=>x!==this);this.parent=null}}
 cloneNode(deep){const x=new Node({t:this.nodeType,tag:this.tagName,a:{...this.attrs},text:this.val});if(deep)for(let a of this.childrenAll)x.append(a.cloneNode(true));return x}
 addEventListener(k,fn){(this.listeners[k]??=[]).push(fn)}click(){for(let fn of this.listeners.click||[])fn({target:this})}
}
const tick=()=>new Promise(r=>setImmediate(r));
function fixture(parts,path){
 const dom=new Node({tag:'DOC',ch:parts});const events=[],requests=[],state={pending:null,spoken:[],cancel:0};
 const synth={getVoices(){return [{localService:true,lang:'zh-CN'},{localService:false,lang:'zh-CN'}]},speak(u){assert.equal(u.voice.localService,true);state.spoken.push(u.text);state.pending=u},cancel(){state.pending=null;state.cancel++},addEventListener(){},removeEventListener(){}};
 const location=new URL('https://fixture.invalid/fork/'+encodeURI(path));
 dom.readyState='complete';dom.createElement=tag=>new Node({tag:tag.toUpperCase()});dom.addEventListener=(type,fn)=>events.push([type,fn]);
 const w={speechSynthesis:synth,SpeechSynthesisUtterance:class{constructor(t){this.text=t}},addEventListener(){}};
 const c={window:w,document:dom,location,URL,fetch:async url=>{requests.push(url);return {ok:true,text:async()=>d.pool}},setTimeout,clearTimeout,console};vm.createContext(c);
 const drain=()=>{for(let i=0;i<300&&state.pending;i++){let u=state.pending;state.pending=null;u.onend?.()}assert(!state.pending)};
 vm.runInContext(d.assist,c);vm.runInContext(d.read,c);
 return {dom,c,w,state,drain,requests};
}
(async()=>{
 const s=fixture(d.single,'电子版/export/物理_1/113.html');await tick();await tick();
 const full=s.dom.querySelector('[data-static-read] button'),short=s.dom.querySelector('[data-short-answer-tts] button');assert(full&&short);assert.equal(s.requests.length,1);assert(s.requests[0].endsWith('/fork/kids-stage-pool.js'));
 assert.equal(full.textContent,d.updated?'听阅读版':'听原文');assert.equal(short.textContent,'听短答');
 full.click();s.drain();assert.equal(s.state.spoken.join('').replace(/\n/g,''),d.expectedSingle);s.state.spoken=[];
 short.click();s.drain();assert.equal(s.state.spoken.join(''),d.expectedShort);s.state.spoken=[];
 // Idempotent repeated static mount (simulates a subsequent component mount).
 const box=s.dom.querySelector('[data-kids-answer]');s.w.SWHY_SHORT_TTS.mount(box,'《十万个为什么》物理_1',113);await tick();
 assert.equal(box.querySelectorAll('[data-short-answer-tts]').length,1);
 if(d.updated){short.click();s.drain();assert.equal(s.state.spoken.join(''),d.expectedShort);}
 console.log('single full/short + exact local engine input + one control PASS');
 const b=fixture(d.sections,'电子版/export/books/物理_1.html');await tick();await tick();
 const fs=b.dom.querySelectorAll('[data-static-read] button'),ss=b.dom.querySelectorAll('[data-short-answer-tts] button');assert.equal(ss.length,2);if(d.updated&&fs.length!==2)console.log('book DOM diagnostic',b.dom.querySelectorAll('section.article[id^="a"]').map(x=>({id:x.id,body:!!x.querySelector(':scope > .body'),h1:!!x.querySelector(':scope > h1'),children:x.children.map(c=>[c.tagName,c.attrs])})));assert.equal(fs.length,d.updated?2:0);
 if(d.updated){for(let i=0;i<2;i++){b.state.spoken=[];fs[i].click();b.drain();assert.equal(b.state.spoken.join('').replace(/\n/g,''),d.expectedBooks[i]);}fs[0].click();ss[1].click();assert.equal(fs[0].textContent,'听阅读版');assert.equal(ss[1].textContent,'停止短答');b.drain();assert.equal(ss[1].textContent,'听短答');}
 console.log('book controls full='+fs.length+' short='+ss.length+(d.updated?' exact input and switching PASS':''));
 // Real site.js loader fragment, using the actual book DOM predicate and local base.
 const siteDoc=new Node({tag:'DOC',ch:[{tag:'HEAD'},{tag:'BODY'}]});siteDoc.head=siteDoc.children[0];siteDoc.createElement=tag=>new Node({tag:tag.toUpperCase()});
 const sc={document:siteDoc,isBook:true,isArticle:false,isIndex:false,URL,base:new URL('https://fixture.invalid/fork/电子版/')};vm.createContext(sc);vm.runInContext('(function(){'+d.siteLoader+'})();',sc);vm.runInContext('(function(){'+d.siteLoader+'})();',sc);
 assert.equal(siteDoc.querySelectorAll('script[src*="/read-aloud.js"]').length,d.updated?1:0);assert.equal(siteDoc.querySelectorAll('link[href*="/read-aloud.css"]').length,d.updated?1:0);
 if(d.updated){assert(siteDoc.querySelector('script').src.startsWith('https://fixture.invalid/fork/'));console.log('book loader idempotent, local same-origin script and stylesheet once PASS')}
 // No assessed eligibility: even a visible card may not get a child-short control.
 const negative=fixture(d.single,'电子版/export/物理_1/999.html');await tick();await tick();assert.equal(negative.dom.querySelectorAll('[data-short-answer-tts]').length,0);
 // Synthetic archive marker: ensures a missing narration never reads body content.
 const ar=fixture([{tag:'H1',text:'档案测试'},{tag:'DIV',a:{'data-static-read':''},ch:[{tag:'BUTTON'},{tag:'SPAN',a:{role:'status'}}]},{tag:'DIV',a:{class:'body','data-public-archive-only':'','data-safe-narration':'只读安全提示。'},ch:[{tag:'P',text:'不应读'}]}],'电子版/export/物理_1/999.html');const ab=ar.dom.querySelector('[data-static-read] button');assert.equal(ab.textContent,'听安全提示');ab.click();ar.drain();assert.equal(ar.state.spoken.join(''),'只读安全提示。');
 if(d.updated){const no=fixture([{tag:'H1',text:'档案测试'},{tag:'DIV',a:{'data-static-read':''},ch:[{tag:'BUTTON'},{tag:'SPAN',a:{role:'status'}}]},{tag:'DIV',a:{class:'body','data-public-archive-only':''},ch:[{tag:'P',text:'不应读'}]}],'电子版/export/物理_1/999.html');no.dom.querySelector('[data-static-read] button').click();no.drain();assert.equal(no.state.spoken.join(''),'本篇只提供安全阅读提醒。');}
 // Execute the actual app render prefix with one allowed ordinary object, then synthetic safe object.
 const dy=fixture([{tag:'DIV',a:{id:'reader-speech'},ch:[{tag:'BUTTON',text:'听朗读'},{tag:'SPAN',a:{role:'status'}}]}],'电子版/index.html');const c=dy.c;c.state={v:'《十万个为什么》物理_1',n:113};c.volCache={[c.state.v]:{}};c.CAT={[c.state.v]:{name:'物理'}};c.currentArticle=()=>c.activeArticle;c.activeArticle=d.sample;c.$=id=>dy.dom.querySelector('[id="'+id+'"]');vm.runInContext(d.dynamic+';render();',c);
 const db=dy.dom.querySelector('button');assert.equal(db.textContent,d.updated?'听阅读版':'听原文');db.click();dy.drain();assert.equal(dy.state.spoken.join('').replace(/\n/g,''),[d.sample.title,...d.sample.paras,...(d.sample.originalFootnotes||[])].join(''));
 dy.state.spoken=[];c.activeArticle=d.safe;vm.runInContext('render();',c);assert.equal(db.textContent,'听安全提示');db.click();dy.drain();assert.equal(dy.state.spoken.join(''),d.safe.notes[0].text);
 if(d.updated){dy.state.spoken=[];c.activeArticle={...d.safe,publicArchiveOnly:true,notes:[]};vm.runInContext('render();',c);assert.equal(db.textContent,'听安全提示');db.click();dy.drain();assert.equal(dy.state.spoken.join(''),'本篇只提供安全阅读提醒。');}
 // Dynamic short-answer component uses the same eligibility and clears between articles.
 const dyBox=new Node({tag:'ASIDE',ch:[{tag:'P',text:d.expectedShort}]});dy.w.SWHY_SHORT_TTS.mount(dyBox,'《十万个为什么》物理_1',113);await tick();await tick();assert.equal(dyBox.querySelectorAll('[data-short-answer-tts]').length,1);dyBox.querySelector('button').click();assert.equal(dyBox.querySelector('button').textContent,'停止短答');dy.w.SWHY_SHORT_TTS.clear(dyBox);assert.equal(dyBox.querySelectorAll('[data-short-answer-tts]').length,0);dy.w.SWHY_SHORT_TTS.mount(dyBox,'《十万个为什么》物理_1',999);await tick();assert.equal(dyBox.querySelectorAll('[data-short-answer-tts]').length,0);
 console.log('unassessed short withheld + safe-only input + actual dynamic render label/input PASS');
})().catch(e=>{console.error(e);process.exit(1)});
'''

for updated in (False,True):
    p=subprocess.run(['node','-e',JS],input=json.dumps(payload(updated),ensure_ascii=False),text=True,capture_output=True)
    print(('patched' if updated else 'baseline'),p.stdout,p.stderr);assert p.returncode==0

css=get(Path('电子版/assets/read-aloud.css')).decode();assert '@media print{.swhy-speech{display:none!important}}' in css
site=delta[Path('电子版/assets/site.js')].decode();assert "new URL('assets/read-aloud.css',base)" in site and "new URL('assets/read-aloud.js',base)" in site
app=delta[Path('电子版/assets/app.js')].decode();pr=app[app.index('  function printArticle'):app.index('  /* ---------- 事件 ---------- */')];assert 'data-short-answer-tts' not in pr and 'reader-speech' not in pr
print('actual print CSS hides controls once loaded; print composer does not copy control DOM; source patch SHA',hashlib.sha256(Path(patch.__file__).read_bytes()).hexdigest())
