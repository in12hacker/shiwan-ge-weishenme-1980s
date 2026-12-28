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
// Independently reviewed, ordinary public bodies whose original full-text narration was replaced by a safety-only voice note.
const reviewedOriginalSpeech = {"医学_1":[12,14,15,16,20,25,29,30,33,35,36,37,50,52,53,54,56,61,62,63,66,69,70,71,81,86,87,99,102,105,106,114,119,124,132,137],"医学_2":[18,19,20,33,40,47,54,63,70,73,88,89,91,106,108,122,124,128],"地学_1":[12,19,57,86,104,109,110,113,116,118],"天文_1":[12,31,54,55,87,96],"物理_2":[21,29,31,32,46,69,75,76,79,82,88,90,93,95,99,100,104,109,114,119],"动物_1":[142],"植物_1":[7,11,18,27,28,39,43,52,59,60,69,80,83,84,90,91,92,94,97,98,99,101,102,103,106,108,109,116,118,120,125,126,130,131,133,134,142,147,148,152],"植物_2":[4,14,23,33,43,49,84,86,117,118,119,124,144,145,151],"化学_1":[6,7,8,9,13,15,19,21,22,23,27,28,29,34,36,45,74,93,97,101,102,104,114,120,121,124,132,133],"化学_2":[2,3,24,46,47,61,62,63,67,74,79,85,104,105,107,108,112,113,115,116],"气象_1":[26,38,54,109]};
function reviewedOrdinary(volume,number) {
  const v=String(volume||'').replace(/^《十万个为什么》/,'');
  const list=reviewedOriginalSpeech[v];
  return Array.isArray(list) && list.includes(Number(number));
}
function staticReviewedOrdinary(article) {
  if(article.hasAttribute('data-public-archive-only') || article.hasAttribute('data-public-historical-view') || article.hasAttribute('data-public-history-notice'))return false;
  let path;try{path=decodeURIComponent(location.pathname);}catch(_){return false;}
  const one=path.match(/\/export\/([^/]+)\/(\d{3})\.html$/);
  if(one)return reviewedOrdinary(one[1],one[2]);
  const book=path.match(/\/export\/books\/([^/]+)\.html$/),section=article.closest('section.article[id^="a"]');
  if(!book||!section)return false;
  const n=String(section.id).match(/^a(\d{3})$/);
  return !!n&&reviewedOrdinary(book[1],n[1]);
}
window.SWHY_READ={install,stop,reviewedOrdinary};
function bind(root,article,heading){
  if(!article||!heading||installed.has(root))return;
  // Clear a stale speech-only override for the verified current ordinary body, including paragraph assist.
  if(staticReviewedOrdinary(article))article.removeAttribute('data-safe-narration');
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
