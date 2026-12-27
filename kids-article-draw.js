(function () {
  'use strict';
  const panel = document.getElementById('kids-questions'), swap = document.getElementById('kids-shuffle');
  const status = document.getElementById('kids-shuffle-status'), select = document.getElementById('reading-stage');
  const note = document.getElementById('reading-stage-note');
  if (!panel || !swap || !status || !select || !note) return;
  const safeTitle = title => !/咬食|捕杀|捕捉|点火|起火|取火|烧灼|聚光起火|氙灯|太阳上黑子|日食|爆炸|药水|枪|毒|触电|烧伤|导弹|汽油/.test(title);
  const stages = window.SWHY_READING_STAGES || {young:window.SWHY_KIDS_ARTICLES||[], school:[], teen:[]};
  const copy = {
    young:'先听一个短答案，再和大人一起看原文。',
    school:'先猜一猜，再从原文和插图中找线索。',
    teen:'带着进阶问题读原文，分辨观察、解释和证据。原书里的旧解释可以与现代补注对照。'
  };
  const modeKey = 'swhy-reading-stage-v1';
  const key = ([,vol,n]) => vol + ':' + n;
  let mode='young', byKey=new Map(), remaining=[], previous=[];
  try { const x=localStorage.getItem(modeKey); if (Object.hasOwn(copy,x)) mode=x; } catch (_) {}
  function randomOrder(xs) {
    const bag=xs.slice();
    for (let i=bag.length-1;i>0;i--) { const j=Math.floor(Math.random()*(i+1)); [bag[i],bag[j]]=[bag[j],bag[i]]; }
    return bag;
  }
  function tag(name,text,className) {
    const e=document.createElement(name); if (text) e.textContent=text; if (className) e.className=className; return e;
  }
  function makeCard(row) {
    const [title,volume,n,book,icon]=row;
    const card=tag('article','','draw'), heading=tag('h3',icon+' '+title);
    const stage=mode, prompt='先想想：你会去哪里找线索？';
    const answer=tag('p',stage==='school'?prompt:'','draw-answer');
    const topic=stage==='teen'?'进阶提示':'短答';
    let spoken='', loaded='', loadState='loading', retryUsed=false, revealed=false, button=null, hint=null;
    const reveal=tag('button','看短答'); reveal.type='button';
    reveal.hidden=stage!=='school';
    const hasLoader=()=>typeof window.SWHY_KIDS_ANSWER?.load==='function';
    const canRetry=()=>loadState==='failed'&&!retryUsed&&hasLoader();
    function message(){
      if(loadState==='loading') return topic+'正在加载，请稍后再点。';
      if(loadState==='no-approved') return '本篇暂无可朗读的已审核'+topic+'，请点「读原文」。';
      if(loadState==='failed') {
        if(!hasLoader()) return topic+'组件未加载，请刷新页面或点「读原文」。';
        return topic+'加载失败，'+(canRetry()?'可重试一次或点「读原文」。':'请点「读原文」。');
      }
      return '';
    }
    function label(){
      if(canRetry()) return '重试'+topic;
      if(loadState==='no-approved') return '暂无'+topic;
      if(loadState==='failed') return topic+'加载失败';
      return stage==='school'?'听短答':'听朗读';
    }
    function show(){
      answer.textContent=stage==='school'&&!revealed?prompt:(loadState==='ready'?loaded:message());
      if(button)button.textContent=label();
      if(hint)hint.textContent=message();
    }
    reveal.addEventListener('click',()=>{
      revealed=!revealed;reveal.textContent=revealed?'收起短答':'看短答';
      answer.textContent=revealed?(loadState==='ready'?loaded:message()):prompt;
    });
    function loadCard(){
      loadState='loading';loaded='';spoken='';show();
      Promise.resolve().then(()=>{
        if(!card.isConnected)return null;
        if(!hasLoader())throw Error('answer loader unavailable');
        return window.SWHY_KIDS_ANSWER.load(volume,n);
      }).then(data=>{
        if(!card.isConnected)return;
        if(!data||typeof data!=='object')throw Error('answer request failed');
        const text=stage==='teen'?data.lens:data.answer;
        loaded=typeof text==='string'?text.trim():'';
        loadState=loaded?'ready':'no-approved';
        spoken=loaded?title+'\n'+loaded:'';
        show();
        if(loaded&&retryUsed&&hint)hint.textContent='加载成功，再点一次朗读。';
      }).catch(()=>{
        if(!card.isConnected)return;
        loadState='failed';loaded='';spoken='';show();
      });
    }
    const actions=tag('div','','draw-actions'), link=tag('a','读原文');
    link.href='电子版/index.html#v='+encodeURIComponent(volume)+'&n='+n;
    link.setAttribute('aria-label','读原文：'+title); actions.append(link);
    if(stage==='school')actions.append(reveal);
    if(window.SWHY_READ){
      const speech=tag('span'); button=tag('button',label());hint=tag('span');
      button.type='button'; hint.setAttribute('role','status');hint.setAttribute('aria-live','polite');speech.append(button,hint);
      // The existing reader handles only ready, already approved text. Do not tell it empty text is loading after failure.
      button.addEventListener('click',event=>{
        if(loadState==='ready')return;
        event.stopImmediatePropagation();
        if(canRetry()){retryUsed=true;loadCard();}
        else hint.textContent=message();
      });
      actions.append(speech);window.SWHY_READ.install(speech,()=>spoken,label);
    }
    card.append(heading,answer,tag('span','原书 · '+book+' · 电子编号 '+String(n).padStart(3,'0'),'draw-source'),actions);
    loadCard();return card;
  }
  const bagKey=()=> 'swhy-reading-bag-v1-'+mode;
  function useMode(stage,announce) {
    if (!Object.hasOwn(copy,stage)) stage='young';
    mode=stage; select.value=stage; note.textContent=copy[mode];
    byKey=new Map((stages[stage]||[]).filter(([t])=>safeTitle(t)).map(row=>[key(row),row]));
    remaining=[]; previous=[];
    try {
      const state=JSON.parse(localStorage.getItem(bagKey()));
      if(Array.isArray(state?.remaining)) remaining=[...new Set(state.remaining)].filter(k=>byKey.has(k));
      if(Array.isArray(state?.previous)) previous=state.previous.slice(0,3).filter(k=>byKey.has(k));
      if(Array.isArray(state?.known)){ const known=new Set(state.known); remaining=randomOrder([...remaining,...[...byKey.keys()].filter(k=>!known.has(k))]); }
      localStorage.setItem(modeKey,mode);
    } catch(_) {}
    draw(announce);
  }
  function draw(announce) {
    window.SWHY_READ?.stop();
    if(byKey.size<3) {
      panel.textContent='这个阶段还在补题，可以先从下方全书目录选读。'; swap.hidden=true; return;
    }
    swap.hidden=false;
    const picked=remaining.splice(0,3);
    if(picked.length<3){
      const skip=new Set([...picked,...previous]);
      remaining=randomOrder([...byKey.keys()].filter(k=>!skip.has(k)));
      if(picked.length+remaining.length<3) remaining.push(...randomOrder(previous.filter(k=>!picked.includes(k))).splice(0,3-picked.length-remaining.length));
      picked.push(...remaining.splice(0,3-picked.length));
      remaining.push(...randomOrder(previous.filter(k=>!picked.includes(k))));
    }
    previous=picked;
    try { localStorage.setItem(bagKey(),JSON.stringify({remaining,previous,known:[...byKey.keys()]})); } catch(_) {}
    panel.replaceChildren(...picked.map(k=>makeCard(byKey.get(k))));
    if(announce) status.textContent='已更新推荐：'+picked.map(k=>byKey.get(k)[0]).join(' ');
  }
  swap.addEventListener('click',()=>draw(true)); select.addEventListener('change',()=>useMode(select.value,true)); useMode(mode,false);
})();
