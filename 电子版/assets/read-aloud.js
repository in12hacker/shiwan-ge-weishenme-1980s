(function(){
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
    })].join('\n');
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
