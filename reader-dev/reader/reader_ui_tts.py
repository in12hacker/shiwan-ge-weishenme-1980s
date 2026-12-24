"""Reversible UI-only reading controls. No original paragraph, image, age pool, or PDF changes."""
from pathlib import Path

ASSETS = Path('电子版/assets')

READ_ALOUD = '''(function(){
'use strict';
if(window.SWHY_READ)return;
let active=null;
const installed=new WeakSet();
function stop(){window.SWHY_LOCAL_TTS?.stop();}
function install(root,getText,getLabel){
  if(!root||installed.has(root))return;
  const button=root.querySelector('button'),status=root.querySelector('[role=status]');
  if(!button||!status)return;
  installed.add(root);
  const idle=button.textContent||'听阅读版';
  function release(msg){if(active===button)active=null;button.textContent=getLabel?getLabel():idle;status.textContent=msg||'';}
  button.addEventListener('click',()=>{
    if(active===button){stop();return;}
    const text=getText().trim();if(!text){status.textContent='文字还在加载，请稍后再点。';return;}
    if(!window.SWHY_LOCAL_TTS){status.textContent='文字朗读未加载，请刷新再试。';return;}
    // Stop an earlier reading before assigning the new active button.
    stop();active=button;button.textContent='停止朗读';
    window.SWHY_LOCAL_TTS.play(text,{rate:.85,start(){status.textContent='正在朗读';},waiting(){status.textContent='正在查找本机普通话语音…';},cancel(){release('已停止');},end(){release('读完了');},error:release});
  });
}
window.SWHY_READ={install,stop};
function bind(root,article,heading){
  if(!article||!heading||installed.has(root))return;
  const safe=article.hasAttribute('data-safe-narration')||article.hasAttribute('data-public-archive-only');
  const label=safe?'听安全提示':'听阅读版';
  const button=root.querySelector('button');if(button)button.textContent=label;
  install(root,()=>{
    if(safe)return article.dataset.safeNarration||'本篇只提供安全阅读提醒。';
    return [heading.textContent,...Array.from(article.children).filter(p=>p.tagName==='P').map(p=>{
      const clone=p.cloneNode(true);clone.querySelectorAll('rt,rp').forEach(n=>n.remove());return clone.textContent;
    })].join('\\n');
  },()=>label);
}
function mountStatic(){
  document.querySelectorAll('[data-static-read]').forEach(root=>bind(root,root.nextElementSibling,root.previousElementSibling));
  // Full-book pages continue to read only the current public reading body.
  document.querySelectorAll('section.article[id^="a"]').forEach(section=>{
    const article=section.querySelector(':scope > .body'),heading=section.querySelector(':scope > h1');
    if(!article||!heading||section.querySelector(':scope > [data-static-read]'))return;
    const root=document.createElement('div'),button=document.createElement('button'),status=document.createElement('span');
    root.className='swhy-speech';root.setAttribute('data-static-read','');
    button.type='button';status.setAttribute('role','status');status.setAttribute('aria-live','polite');
    root.append(button,status);section.insertBefore(root,article);bind(root,article,heading);
  });
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mountStatic,{once:true});else mountStatic();
})();
'''

SITE_OLD = '  if (!isBook && !isArticle && !isIndex) return;\n'
SITE_NEW = SITE_OLD + '''
  // Full-book exports share the same local TTS controller and print-hidden controls.
  if (isBook) {
    if (!document.querySelector('link[href*="/read-aloud.css"]')) {
      var speechStyle=document.createElement('link');speechStyle.rel='stylesheet';
      speechStyle.href=new URL('assets/read-aloud.css',base).href;document.head.appendChild(speechStyle);
    }
    if (!document.querySelector('script[src*="/read-aloud.js"]')) {
      var speechScript=document.createElement('script');speechScript.src=new URL('assets/read-aloud.js',base).href;
      document.head.appendChild(speechScript);
    }
  }
'''

def update(get):
    out={}
    def save(path,text):
        b=text.encode();
        if get(path)!=b:out[path]=b
    def replace(path,old,new):
        s=get(path).decode()
        if new not in s:
            assert s.count(old)==1,(path,old)
            s=s.replace(old,new,1)
        assert s.count(new)==1,(path,new)
        save(path,s)
    p=ASSETS/'read-aloud.js';s=get(p).decode()
    if s!=READ_ALOUD:
        assert s.count("?'听安全提示':'听原文'")==1 and s.count('window.SWHY_READ={install,stop};')==1
        save(p,READ_ALOUD)
    p=ASSETS/'app.js';s=get(p).decode();new=s.replace("readLabel = '听原文'", "readLabel = '听阅读版'")
    old=("    readText = safeNote ? (safeNote.text || '本篇只提供安全阅读提醒。') : (a ? [a.title].concat(a.paras, a.originalFootnotes || []).join('\\n') : '');\n"
         "    readLabel = safeNote ? '听安全提示' : '听原文';")
    replacement=("    var safeRead = !!(safeNote || (a && (a.publicArchiveOnly || a.publicSafeView)));\n"
                 "    readText = safeRead ? ((safeNote && safeNote.text) || '本篇只提供安全阅读提醒。') : (a ? [a.title].concat(a.paras, a.originalFootnotes || []).join('\\n') : '');\n"
                 "    readLabel = safeRead ? '听安全提示' : '听阅读版';")
    if replacement not in new:
        assert new.count(old)==1
        new=new.replace(old,replacement,1)
    old_attr="    if (safeNote) content.setAttribute('data-safe-narration', readText);"
    new_attr="    if (safeRead) content.setAttribute('data-safe-narration', readText);"
    if new_attr not in new:
        assert new.count(old_attr)==1
        new=new.replace(old_attr,new_attr,1)
    assert new.count("readLabel = '听阅读版'")==1 and new.count(replacement)==1 and new.count(new_attr)==1
    save(p,new)
    replace(ASSETS/'site.js',SITE_OLD,SITE_NEW)
    # A repeated mount must not invalidate the already-existing short-answer control token.
    replace(ASSETS/'assist.js',"  if(!root||!engine||!Number.isInteger(n)||!volume)return;\n  const token={};tokens.set(root,token);", "  if(!root||!engine||!Number.isInteger(n)||!volume)return;\n  if(root.querySelector('[data-short-answer-tts]'))return;\n  const token={};tokens.set(root,token);")
    return out
