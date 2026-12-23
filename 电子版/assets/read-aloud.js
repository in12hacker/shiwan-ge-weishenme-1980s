(function(){
'use strict';
let active=null;
function stop(){window.SWHY_LOCAL_TTS?.stop();}
function install(root,getText,getLabel){
  const button=root.querySelector('button'),status=root.querySelector('[role=status]');
  if(!button||!status)return;
  const idle=button.textContent||'听朗读';
  function release(msg){if(active===button)active=null;button.textContent=getLabel?getLabel():idle;status.textContent=msg||'';}
  button.addEventListener('click',()=>{
    if(active===button){stop();return;}
    const text=getText().trim();if(!text){status.textContent='文字还在加载，请稍后再点。';return;}
    if(!window.SWHY_LOCAL_TTS){status.textContent='文字朗读未加载，请刷新再试。';return;}
    active=button;button.textContent='停止朗读';
    window.SWHY_LOCAL_TTS.play(text,{rate:.85,start(){status.textContent='正在朗读';},waiting(){status.textContent='正在查找本机普通话语音…';},cancel(){release('已停止');},end(){release('读完了');},error:release});
  });
}
window.SWHY_READ={install,stop};
document.querySelectorAll('[data-static-read]').forEach(root=>{
  const article=root.nextElementSibling,heading=root.previousElementSibling;
  const label=article?.hasAttribute('data-safe-narration')?'听安全提示':'听原文';
  const original=root.querySelector('button');if(original)original.textContent=label;
  install(root,()=>{
    if(!article||!heading)return '';
    if(article.hasAttribute('data-safe-narration'))return article.dataset.safeNarration||'本篇只提供安全阅读提醒。';
    return [heading.textContent,...Array.from(article.children).filter(p=>p.tagName==='P').map(p=>{
      const clone=p.cloneNode(true);clone.querySelectorAll('rt,rp').forEach(n=>n.remove());return clone.textContent;
    })].join('\n');
  });
});
})();
