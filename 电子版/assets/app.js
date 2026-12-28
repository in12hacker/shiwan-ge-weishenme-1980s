/* 十万个为什么 · 电子版阅读器：目录 / 拼音 / 注记分层 / 跨学科关联 / 当代科学进展 */
(function () {
  'use strict';
  var M = window.SWHY_MANIFEST, C = window.SWHY_CONCEPTS, CAT = window.SWHY_CATALOG;
  var $ = function (id) { return document.getElementById(id); };
  var state = { v: M.builtIds[0], n: 22, py: 1, size: 2, notes: 1, kids: 1, toc: 1 };
  var legacyPage = 0;
  var conceptMap = {};
  C.concepts.forEach(function (c) { conceptMap[c.id] = c; });
  var volCache = {}, searchData = null, loadingSearch = null, progressOpen = false;

  /* 阅读主题：纸 / 白，记忆在本机（与静态书页共用同一个键） */
  var THEME_KEY = 'swhy-site-theme', themeBtn = null;
  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    if (themeBtn) themeBtn.textContent = t === 'paper' ? '白' : '纸';
    try { localStorage.setItem(THEME_KEY, t); } catch (e) { /* 隐私模式等 */ }
  }
  try { applyTheme(localStorage.getItem(THEME_KEY) === 'paper' ? 'paper' : 'white'); }
  catch (e) { applyTheme('white'); }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function loadScript(src, force) {
    return new Promise(function (res, rej) {
      var s = document.createElement('script');
      s.src = src + (force ? '?v=' + Date.now() : (window.SWHY_VER ? '?v=' + window.SWHY_VER : ''));
      s.onload = res;
      s.onerror = function () { rej(new Error('无法加载 ' + src)); };
      document.head.appendChild(s);
    });
  }
  function volFile(v) {
    var m = /《十万个为什么》(.+)_([12])/.exec(v);
    return 'data/vols/' + (m ? m[1] + '_' + m[2] : v) + '.js';
  }
  function getVol(v) {
    if (volCache[v]) return Promise.resolve(volCache[v]);
    return loadScript(volFile(v)).then(function () {
      volCache[v] = window.SWHY_VOL[v];
      if (!volCache[v]) throw new Error('册数据为空：' + v);
      return volCache[v];
    });
  }
  function volName(v) { return (CAT[v] || {}).name || v; }
  function pdfUrl(v, p) {
    var c = CAT[v]; if (!c || !c.pdf) return ''; /* pdf-public-unavailable */
    return 'https://mazingyu.github.io/shiwan-ge-weishenme-1980s/' + encodeURIComponent(c.pdf) + '#page=' + (Number(p) + c.offset);
  }
  function openPdf(v, p) { var u=pdfUrl(v,p); if (u) window.open(u, '_blank'); }
  // 长期开着的标签页可能还停留在旧数据上：回到页面时核对构建指纹
  var checking = false, stampAtLoad = M.stamp || '';
  function checkUpdate() {
    if (checking) return;  // 旧页面可能没有 stamp，也要能检测
    checking = true;
    loadScript('data/manifest.js', true).then(function () {
      checking = false;
      var fresh = window.SWHY_MANIFEST;
      if (!fresh || (fresh.stamp || '') === stampAtLoad) return;
      var b = document.getElementById('update-bar');
      if (!b) {
        b = document.createElement('div'); b.id = 'update-bar';
        b.textContent = '数据已更新，点击刷新到最新版';
        b.onclick = function () { location.reload(); };
        document.body.appendChild(b);
      }
    }).catch(function () { checking = false; /* 离线或尚未构建，忽略 */ });
  }
  function toast(msg) {
    var t = $('toast'); t.textContent = msg; t.classList.add('show');
    clearTimeout(toast._t); toast._t = setTimeout(function () { t.classList.remove('show'); }, 1900);
  }
  function parseHash() {
    var h = location.hash.replace(/^#/, '');
    if (!h) return;
    h.split('&').forEach(function (kv) {
      var i = kv.indexOf('='), k = kv.slice(0, i), v = decodeURIComponent(kv.slice(i + 1));
      if (i < 0) return;
      if (k === 'p') { legacyPage = +v || 0; return; }  // 旧链接里的印刷页码
      if (!(k in state)) return;
      if (k === 'v') { if (M.builtIds.indexOf(v) >= 0) state.v = v; }
      else state[k] = /^\d+$/.test(v) ? +v : v;
    });
  }
  function writeHash() {
    var q = [];
    for (var k in state) if (k !== 'toc') q.push(k + '=' + encodeURIComponent(state[k]));
    history.replaceState(null, '', '#' + q.join('&'));
  }

  /* ---------- 拼音（逐字对齐） ---------- */
  function paperHan(ch) { return /[\u3400-\u9fff\uf900-\ufaff\u{20000}-\u{2fa1f}\u{30000}-\u{323af}]/u.test(ch); }
  function rich(text, py, rare) {
    if (!py) return esc(text);
    var syl = py ? py.split(' ') : [], i = 0, out = '';
    var points = Array.from(text);
    for (var k = 0; k < points.length; k++) {
      var ch = points[k];
      if (paperHan(ch)) {
        var rt = syl[i++] || '';
        // 相邻 ruby 之间没有天然断点，补 wbr 保证各引擎都能逐字换行
        out += '<ruby>' + esc(ch) + '<rt>' + esc(rt) + '</rt></ruby><wbr>';
      } else out += esc(ch);
    }
    return out;
  }

  /* ---------- 无拼音时的难字读音（读音唯一来源仍是逐字拼音，只是不铺在正文里） ---------- */
  function rareHtml(a) {
    if (!a || !a.rare || !a.rare.length) return '';
    var map = {};
    a.paras.forEach(function (t, i) {
      var syl = (a.py[i] || '').split(' '), k = 0;
      var points = Array.from(t);
      for (var j = 0; j < points.length; j++) {
        var ch = points[j];
        if (paperHan(ch)) {
          if (a.rare.indexOf(ch) >= 0 && !map[ch]) map[ch] = syl[k];
          k++;
        }
      }
    });
    var items = a.rare.filter(function (c) { return map[c]; }).map(function (c) {
      return '<span class="rare-item">' + esc(c) + '<small>' + esc(map[c]) + '</small></span>';
    });
    return items.length ? '<div class="rare-list">本篇难字读音：' + items.join('') + '</div>' : '';
  }

  // Historical printed orthography and its present-day spelling are equivalent for search only.
  function searchMatch(text, q) {
    if (!q) return '';
    var forms = [q, q.replace(/菠萝/g, '波罗'), q.replace(/波罗/g, '菠萝')];
    for (var i = 0; i < forms.length; i++) {
      if (text.indexOf(forms[i]) >= 0) return forms[i];
    }
    return '';
  }

  /* ---------- 渲染 ---------- */
  function renderToc(data, q) {
    var cur = currentArticle(data);
    var list = data.toc.filter(function (t) { return !q || !!searchMatch(t[1], q); });
    $('toc-count').textContent = data.toc.length + ' 篇';
    $('toc-list').innerHTML = list.map(function (t) {
      return '<div class="toc-item' + (cur && cur.n === t[0] ? ' active' : '') + '" data-n="' + t[0] + '">' +
        '<span class="t">' + esc(t[1]) + '</span><span class="p">' + t[2] + '</span></div>';
    }).join('') || '<div class="global-head">本册没有匹配的题目</div>';
    Array.prototype.forEach.call($('toc-list').querySelectorAll('.toc-item'), function (el) {
      el.onclick = function () { go(+el.dataset.n); };
    });
    // 目录跟随当前篇：只调整侧栏滚动，不动正文滚动位置
    if (!q && state.toc) {
      var box = $('toc-list'), act = box.querySelector('.toc-item.active');
      if (act) {
        var r = act.getBoundingClientRect(), b = box.getBoundingClientRect();
        if (r.top < b.top + 8 || r.bottom > b.bottom - 8) {
          box.scrollTop += (r.top - b.top) - (box.clientHeight - r.height) / 2;
        }
      }
    }
  }
  /* printed-order-labels v1 */
  function readingRank(d,n) { return d.toc.findIndex(function(t){ return t[0] === n; })+1; }
  function orderLabel(d,n) { return '原书顺序 第 '+readingRank(d,n)+'/'+d.toc.length+' 篇 · 电子编号 '+String(n).padStart(3,'0'); }
  function inputStableId(d, raw) {
    var m = String(raw).trim().match(/^(#?)([0-9]+)$/);
    if (!m) return null;
    var number = Number(m[2]); if (!Number.isInteger(number) || number < 1 || number > d.toc.length) return null;
    return m[1] === '#' ? number : d.toc[number-1][0];
  }
  function goFromInput(raw) {
    var n=inputStableId(volCache[state.v], raw);
    if (n != null) go(n);
    else { $('page-no').value = readingRank(volCache[state.v],state.n); toast('请输入本册顺序号，或用 # 加电子编号'); }
  }
  function currentArticle(data) { return data.articles[state.n - 1] || null; }
  function articleAtPage(data, p) {
    var aid = (data.pageMap || [])[p];
    if (aid >= 0) return aid + 1;
    for (var i = data.toc.length - 1; i >= 0; i--) {
      if (data.toc[i][2] <= p) return data.toc[i][0];
    }
    return 1;
  }
  function paperCorrectionHtml(a, after) {
    return (!a || a.publicSafeView || a.publicArchiveOnly ? [] : (a.paperCorrections || [])).filter(function(n){return n.after===after;}).map(function(n){
      return paperNoteCard(n,'data-paper-correction="'+after+'"','现代科学补注');
    }).join('');
  }
  function paperNoteCard(n, attr, title) {
    var links=(n.sources||[]).filter(function(u){return /^https:\/\//.test(u);}).map(function(u,i){return '<a href="'+esc(u)+'">来源'+(i+1)+'</a>';});
    return '<aside class="kids-answer-block" '+attr+'><h2>'+esc(n.title||title)+'</h2><p>'+esc(n.text)+'</p>'+(links.length?'<p class="src">来源：'+links.join('；')+'</p>':'')+'</aside>';
  }
  function paperSafetyHtml(a) {
    if (!a || !a.paperLayoutV1 || a.publicSafeView || a.publicArchiveOnly) return '';
    return (a.notes||[]).filter(function(n){return n.kind==='safety';}).concat(a.paperSafetyTail||[]).map(function(n){
      return paperNoteCard(n,'data-paper-safety-tail','安全提醒');
    }).join('');
  }
  function readerProgressNotes(a) {
    return (a.notes||[]).filter(function(n){return !a.paperLayoutV1 || a.publicSafeView || a.publicArchiveOnly || n.kind!=='safety';});
  }
  function ownNotesHtml(a) {
    return readerProgressNotes(a).map(function (x) {
      var host = (x.sources || []).map(function (u) {
        var m = /^https?:\/\/([^/]+)/.exec(u); return m ? m[1] : u;
      }).join('、');
      return '<div class="progress-item own"><div><span class="yr">' + esc(x.year || '今天') + '</span>' +
        '<span class="pt">' + (x.kind === 'correction' ? '今天的认识（更正）：' : '') + esc(x.title) + '</span></div>' +
        (x.kind === 'correction' && x.quote ? '<div class="src">原文：「' + esc(x.quote) + '」</div>' : '') +
        '<div class="ptext">' + esc(x.text) + '</div>' +
        (state.kids ? '' : '<div class="src">来源：' + esc(host) + '</div>') + '</div>';
    }).join('');
  }
  function progressHtml(a, v) {
    var items = (a.progress || []).map(function (cid) { return conceptMap[cid]; }).filter(Boolean);
    var sub = a.topicProgress ? null : C.subjects[(CAT[v] || {}).subject];
    var own = readerProgressNotes(a).length;
    var total = own + items.length + ((sub && !state.kids) ? 1 : 0);
    var html = '<div class="progress-card"><div class="note-head"><span>当代科学进展 · 按主题补注</span>' +
      '<button class="prog-toggle" id="prog-toggle">' + (progressOpen ? '收起' : '展开 ' + total + ' 条补注') + '</button></div>';
    if (!progressOpen) {
      var c = items[0], n = own ? readerProgressNotes(a)[0] : (c && c.note);
      html += '<div class="progress-intro">本书成书于 1980 年代，此处按本篇主题补入此后确立的科学进展。</div>' +
        (n ? '<div class="progress-item compact"><span class="yr">' + esc(n.year || '今天') + '</span>' +
          '<span class="pt">' + esc(n.title) + '</span><span class="ptext"> ' +
          esc((state.kids ? n.text.split('。')[0] + '。' : n.text).slice(0, 64)) + '…</span></div>' : '');
      return html + '</div>';
    }
    html += '<div class="progress-intro">本书成书于 1980 年代，以下按本篇主题补入此后确立的科学与医学进展。</div>';
    html += ownNotesHtml(a);
    items.forEach(function (c) {
      var n = c.note;
      var text = state.kids ? n.text.split('。')[0] + '。' : n.text;
      html += '<div class="progress-item"><div><span class="yr">' + esc(n.year) + '</span>' +
        '<span class="pt">' + esc(n.title) + '</span> <span class="src">· ' + esc(c.name) + '</span></div>' +
        '<div class="ptext">' + esc(text) + '</div>' +
        (state.kids ? '' : '<div class="src">来源：' + esc(n.source) + '</div>') + '</div>';
    });
    if (sub && !state.kids) {
      html += '<div class="progress-item"><div><span class="yr">' + esc(sub.year) + '</span>' +
        '<span class="pt">' + esc(sub.title) + '</span></div><div class="ptext">' + esc(sub.text) +
        '</div><div class="src">来源：' + esc(sub.source) + '</div></div>';
    }
    return html + '</div>';
  }
  function notesHtml(data, a) {
    if (!a) return '';
    var html = '<div class="note-card"><div class="note-head"><span>知识导读 <span class="who">' +
      orderLabel(data,a.n) + ' · ' + esc(a.title) + '</span></span><span class="badge' + (a.easy ? '' : ' warn') + '">' +
      (a.easy ? '低频友好' : '低频提示') + '</span></div>' +
      '<p class="guide-text">' + esc(a.summary) + '</p>' +
      '<div class="kv"><span class="k">核心概念</span><span class="tags">' +
      a.core.map(function (t) { return '<span class="tag">' + esc(t) + '</span>'; }).join('') + '</span></div>';
    if (a.links && a.links.length) {
      html += '<div class="readmore"><div class="lab">延伸阅读 · 相关篇目（点击直达）</div>';
      a.links.forEach(function (l, i) {
        html += '<div class="link-row" data-i="' + i + '"><span class="lt">' + esc(l.t) +
          '</span><span class="lm">另见《' + esc(volName(l.v)) + '》· ' +
          (l.n ? '电子编号 ' + String(l.n).padStart(3,'0') : '第 ' + l.p + ' 页') + ' · 关联「' + esc(l.c) + '」</span></div>';
      });
      html += '</div>';
    }
    html += '</div>';
    if (state.kids) {
      html += '<div class="kids-card"><b>一句话说清：</b>' + esc(a.summary) +
        (a.rare && a.rare.length ? '<br><b>难字提示：</b>' + a.rare.slice(0, 6).map(function (c) {
          return '<span class="rare">' + esc(c) + '</span>';
        }).join('') + '（打开拼音就能读出它们）' : '') + '</div>';
    }
    if (state.notes) html += progressHtml(a, state.v);
    return html;
  }
  function illusOf(a) {
    var m = window.SWHY_ILLUS || {};
    return (m[state.v] || {})[a ? a.n : 0] || [];
  }
  function cleanCaption(s) {
    // 图注是扫描小字的 OCR，只保留可读的中文词
    return String(s || '').split(' · ').filter(function (t) {
      return /^[\u4e00-\u9fff]{2,8}$/.test(t);
    }).slice(0, 4).join(' · ');
  }
  function readerCaption(x) {
    return x.reviewedCaption === true ? String(x.caption || '').trim() : cleanCaption(x.caption);
  }
  function illusHtml(list) {
    if (!list.length) return '';
    return '<div class="illus-head"><span>本篇插图 · ' + list.length + ' 幅</span>' +
      '<span>按印刷页归集</span></div><div class="illus-grid">' +
      list.map(function (x) {
        var cap = readerCaption(x);
        return '<figure><img loading="lazy" src="' + esc(x.src) + '" alt="' + esc(cap || '插图') + '">' +
          '<figcaption>' + (cap ? (x.reviewedCaption === true ? '' : '图注（识别）：') + esc(cap) + '<br>' : '') +
          '原页第 ' + x.page + ' 页</figcaption></figure>';
      }).join('') + '</div>';
  }
  function paperTableHtml(a,i,pyOn) {
    var table=(a.paperTables||[]).find(function(t){return t.paragraph===i+1;});
    if(!table || a.publicSafeView || a.publicArchiveOnly) return '';
    var tokens=(a.py[i]||'').split(/\s+/),at=0;
    return '<p class="paper-original-table" role="table" style="display:table;width:100%;border-collapse:collapse;font-size:.9em;text-indent:0">'+table.rows.map(function(row){
      return '<span role="row" style="display:table-row">'+row.map(function(cell){
        var n=Array.from(cell).filter(paperHan).length,py=tokens.slice(at,at+n).join(' ');at+=n;
        return '<span role="cell" style="display:table-cell;padding:.22em .28em;border-bottom:1px solid #b9c6b9;text-align:left">'+rich(cell,pyOn?py:null)+'</span>';
      }).join(' ')+'</span>';
    }).join('\n')+'</p>';
  }
  function contentHtml(a) {
    if (!a || !a.paras || !a.paras.length)
      return '<p style="text-indent:0;color:#999">这一篇没有可用的文字。</p>';
    var pyOn = state.py || state.kids;
    var out = '';
    a.paras.forEach(function (txt, i) {
      out += (paperTableHtml(a,i,pyOn) || ('<p>' + rich(txt, pyOn ? a.py[i] : null) + '</p>')) + paperCorrectionHtml(a,i+1);
    });
    if (a.author) out += '<div class="author">（' + esc(a.author) + '）</div>';
    if (!pyOn) out += rareHtml(a);
    return out;
  }
  var readKey = '', readText = '', readLabel = '听阅读版';
  var readBound = false;
  function render() {
    var v = state.v, data = volCache[v];
    if (!data) return;
    var cat = CAT[v], a = currentArticle(data);
    var nextReadKey = a ? v + ':' + a.n : '';
    if (window.SWHY_READ) {
      if (!readBound) {
        window.SWHY_READ.install($('reader-speech'), function () { return readText; }, function () { return readLabel; });
        readBound = true;
      }
      if (readKey !== nextReadKey) window.SWHY_READ.stop();
    }
    var readChanged = readKey !== nextReadKey;
    readKey = nextReadKey;
    var safeNote = a && (a.notes || []).find(function(n){ return n.kind === 'safety' && n.speakOnly; });
    var ordinaryReviewed = !!(a && !a.publicArchiveOnly && !a.publicSafeView && window.SWHY_READ && window.SWHY_READ.reviewedOrdinary && window.SWHY_READ.reviewedOrdinary(v,a.n));
    var safeRead = !!((safeNote && !ordinaryReviewed) || (a && (a.publicArchiveOnly || a.publicSafeView)));
    readText = safeRead ? ((safeNote && safeNote.text) || '本篇只提供安全阅读提醒。') : (a ? [a.title].concat(a.paras, a.originalFootnotes || []).join('\n') : '');
    readLabel = safeRead ? '听安全提示' : '听阅读版';
    var originalSpeech = $('reader-speech').querySelector('button');
    if (readChanged || originalSpeech.textContent !== '停止朗读') originalSpeech.textContent = readLabel;
    $('vol-name').textContent = cat.name;
    var sel = $('vol-select');
    if (!sel.options.length) {
      M.volumes.forEach(function (m) {
        var o = document.createElement('option');
        o.value = m.id;
        o.textContent = '《' + m.name + '》' + (M.builtIds.indexOf(m.id) < 0 ? ' · 目录' : '');
        sel.appendChild(o);
      });
      sel.onchange = function () {
        var v = sel.value;
        if (M.builtIds.indexOf(v) >= 0) switchVol(v, 1);
        else { window.open('export/' + volFile(v).split('/').pop().replace('.js', '') + '/index.html', '_blank');
               sel.value = state.v; toast('该册尚未电子化，已打开它的目录（可跳扫描原页）'); }
      };
    }
    sel.value = v;
    document.title = '十万个为什么 · ' + cat.name + ' · ' + orderLabel(data,state.n);
    renderToc(data, ($('search').value || '').trim());
    $('page-title').textContent = a ? orderLabel(data,a.n) + ' · ' + a.title : cat.name;
    $('article-title').textContent = a ? a.title : '';
    $('article-title').style.display = a ? '' : 'none';
    $('page-no').value = readingRank(data,state.n);
    $('page-total').textContent = ' / ' + data.articles.length;
    var i = M.builtIds.indexOf(v), nb = M.builtIds.length;
    var readingPosition = data.toc.findIndex(function(t){return t[0]===state.n;});
    $('btn-prev').disabled = $('btn-prev2').disabled = (readingPosition <= 0 && i <= 0);
    $('btn-next').disabled = $('btn-next2').disabled = (readingPosition >= data.toc.length-1 && i >= nb - 1);
    $('notes').innerHTML = state.notes ? notesHtml(data, a) : '';
    var content = $('content');
    if (safeRead) content.setAttribute('data-safe-narration', readText);
    else content.removeAttribute('data-safe-narration');
    content.className = 'content' + (state.size === 2 ? ' size2' : '') + (state.kids ? ' kids' : '') + ((state.py || state.kids) ? ' pinyin' : '');
    content.innerHTML = contentHtml(a);
    if (a && Array.isArray(a.originalFootnotes)) {
      a.originalFootnotes.forEach(function (note) {
        var aside = document.createElement('aside');
        aside.className = 'paper-footnote rare-hint';
        aside.textContent = '原书脚注：' + note;
        content.appendChild(aside);
      });
    }
    if (window.SWHY_KIDS_ANSWER) {
      var kidsAnswer = $('reader-kids-answer'), extraNote = $('reader-new-note'), lens = $('reader-deep-question');
      window.SWHY_SHORT_TTS?.clear(kidsAnswer);
      kidsAnswer.hidden = true;
      extraNote.hidden = true;
      if (lens) lens.hidden = true;
      if (a) window.SWHY_KIDS_ANSWER.load(v, a.n).then(function (data) {
        if (readKey !== nextReadKey || !data) return;
        if (data.answer) {
          kidsAnswer.querySelector('p').textContent = data.answer;
          kidsAnswer.hidden = false;
          window.SWHY_SHORT_TTS?.mount(kidsAnswer, v, a.n);
        }
        if (data.images && data.images.length && !content.querySelector('.swhy-added-fig')) {
          var paras = Array.prototype.filter.call(content.children, function (el) { return el.tagName === 'P'; });
          var placed = {};
          data.images.forEach(function (picture) {
            var anchor = placed[picture.after] || paras[picture.after - 1];
            if (anchor && new URL(picture.src).origin === location.origin) {
              while(anchor.nextElementSibling && anchor.nextElementSibling.hasAttribute && anchor.nextElementSibling.hasAttribute('data-paper-correction')) anchor=anchor.nextElementSibling;
              var fig = document.createElement('figure'), img = document.createElement('img'), caption = document.createElement('figcaption');
              fig.className = 'swhy-added-fig'; img.src = picture.src; img.alt = picture.alt; img.loading = 'lazy';
              if (picture.width && picture.height) { img.width = picture.width; img.height = picture.height; }
              caption.innerHTML = mediaCaption(picture); fig.append(img, caption); anchor.after(fig); placed[picture.after] = fig;
            }
          });
        }
        if (lens && data.lens) { lens.querySelector('p').textContent = data.lens; lens.hidden = false; }
        if (data.note && data.note.text) {
          var h = document.createElement('h2'), p = document.createElement('p'), link = document.createElement('a');
          h.textContent = '新增补注'; p.textContent = data.note.text; extraNote.replaceChildren(h,p);
          if (data.note.source.indexOf('https://') === 0) {
            link.href = data.note.source; link.textContent = data.note.label; extraNote.append(link);
          }
          extraNote.hidden = false;
        }
      });
    }
    if (a && window.SWHY_ASSIST) SWHY_ASSIST.decorate(content, a.anchors || []);
    var imgs = illusOf(a);
    $('illus').innerHTML = illusHtml(imgs);
    $('illus').style.display = imgs.length ? '' : 'none';
    var pages = a ? '印刷页 ' + a.page + ((a.last || a.page) > a.page ? '—' + a.last : '') : '';
    var paperTail=$('paper-safety-tail');
    if(!paperTail){paperTail=document.createElement('div');paperTail.id='paper-safety-tail';$('page-foot').before(paperTail);}
    paperTail.innerHTML=paperSafetyHtml(a);paperTail.hidden=!paperTail.innerHTML;
    $('page-foot').innerHTML = '<span>《' + esc(cat.name) + '》· ' + orderLabel(data,state.n) + ' · ' + pages + '</span>' +
      (a && pdfUrl(v, a.page) ? '<a href="' + pdfUrl(v, a.page) + '" target="_blank">对照扫描原页 ↗</a>' : '');
    $('bottom-label').textContent = a ? orderLabel(data,a.n) : cat.name;
    $('side-foot').textContent = '文本由扫描件识别生成' + (a && pdfUrl(v, a.page) ? ' · 可对照原页' : '') + ' · 版本 ' + (M.stamp || '—');
    $('layout').className = 'layout' + (state.toc ? '' : ' no-toc');
    $('btn-pinyin').className = 'tool' + ((state.py || state.kids) ? ' on' : '');
    $('btn-notes').className = 'tool' + (state.notes ? ' primary' : '');
    $('btn-kids').className = 'tool' + (state.kids ? ' on' : '');
    Array.prototype.forEach.call(document.querySelectorAll('.size-btn'), function (b) {
      b.classList.toggle('active', +b.dataset.size === state.size);
    });
    var pt = $('prog-toggle');
    if (pt) pt.onclick = function () { progressOpen = !progressOpen; render(); };
    Array.prototype.forEach.call($('notes').querySelectorAll('.link-row'), function (el) {
      el.onclick = function () {
        var l = a.links[+el.dataset.i];
        if (l.built) switchVol(l.v, l.p, l.n || null);
        else openPdf(l.v, l.p);
      };
    });
    var paper = $('paper');
    paper.classList.remove('fade'); void paper.offsetWidth; paper.classList.add('fade');
    if (window.SWHY_ASSIST) SWHY_ASSIST.refresh();
  }
  function go(n) {
    var d = volCache[state.v]; if (!d) return;
    n = Number(n); if (!Number.isFinite(n)) n = 1;
    var ids = M.builtIds, i = ids.indexOf(state.v);
    if (n < 1 && i > 0) { switchVol(ids[i - 1], 1, 0); return; }   // 上一篇跨到上一册末篇
    if (n > d.articles.length && i < ids.length - 1) { switchVol(ids[i + 1], 1); return; }
    state.n = Math.max(1, Math.min(d.articles.length, n));
    progressOpen = false;
    writeHash(); render(); $('main').scrollTop = 0;
  }
  // Stable article identifiers may be appended when the source scanner missed a
  // heading. Next/previous follow actual TOC reading order, not ID arithmetic.
  function goRelative(delta) {
    var d=volCache[state.v]; if(!d)return;
    var pos=d.toc.findIndex(function(t){return t[0]===state.n;})+delta;
    if(pos>=0 && pos<d.toc.length){go(d.toc[pos][0]);return;}
    go(delta<0?0:d.articles.length+1);
  }
  function switchVol(v, p, nOverride) {
    if (M.builtIds.indexOf(v) < 0) { openPdf(v, p); return; }
    state.v = v; writeHash();
    getVol(v).then(function (d) {
      state.n = nOverride === 0 ? d.toc[d.toc.length-1][0] :
                (nOverride != null ? nOverride : articleAtPage(d, +p || 1));
      progressOpen = false;
      writeHash(); render(); $('main').scrollTop = 0;
    }).catch(function (e) { toast(e.message); });
  }

  /* ---------- 全库检索 ---------- */
  function ensureSearch() {
    if (searchData) return Promise.resolve(searchData);
    if (loadingSearch) return loadingSearch;
    loadingSearch = loadScript('data/search.js').then(function () {
      searchData = window.SWHY_SEARCH || []; return searchData;
    });
    return loadingSearch;
  }
  function snippet(text, q) {
    var i = text.indexOf(q); if (i < 0) return '';
    var s = text.slice(Math.max(0, i - 22), i + 46);
    return esc(s).split(esc(q)).join('<em>' + esc(q) + '</em>');
  }
  function globalSearch(q) {
    if (!q) { render(); return; }
    var list = $('toc-list');
    list.insertAdjacentHTML('beforeend', '<div class="global-head">全库检索中…</div>');
    ensureSearch().then(function (rows) {
      var hits = [];
      for (var i = 0; i < rows.length && hits.length < 18; i++) {
        var r = rows[i];
        var titleTerm = searchMatch(r[2], q), bodyTerm = r[3] ? searchMatch(r[3], q) : '';
        if (titleTerm) hits.push({ r: r, s: '' , k: 2 });
        else if (bodyTerm) hits.push({ r: r, s: snippet(r[3], bodyTerm), k: 1 });
      }
      hits.sort(function (x, y) { return y.k - x.k; });
      var d = volCache[state.v];
      renderToc(d, q);
      list.insertAdjacentHTML('beforeend', '<div class="global-head">全库检索 · ' + hits.length + ' 条（含未上线册的篇名）</div>');
      list.insertAdjacentHTML('beforeend', hits.map(function (h, i) {
        return '<div class="global-item" data-v="' + esc(h.r[0]) + '" data-p="' + h.r[1] + '" data-n="' + (h.r[4] || '') + '">' +
          esc(h.r[2]) + '<span class="meta">《' + esc(volName(h.r[0])) + '》· 第 ' + h.r[1] + ' 页' +
          (M.builtIds.indexOf(h.r[0]) < 0 ? ' · 跳转扫描原页' : '') + '</span>' +
          (h.s ? '<span class="snip">…' + h.s + '…</span>' : '') + '</div>';
      }).join('') || '<div class="global-head">没有找到相关内容</div>');
      Array.prototype.forEach.call(list.querySelectorAll('.global-item'), function (el) {
        el.onclick = function () { switchVol(el.dataset.v, +el.dataset.p, el.dataset.n ? +el.dataset.n : null); };
      });
    }).catch(function () {
      var h = list.querySelector('.global-head:last-child'); if (h) h.textContent = '检索数据加载失败';
    });
  }

  /* ---------- 打印本篇 ---------- */
  // Same escaped, inert markup for both reader and print; never pass through source HTML.
  function mediaCaption(item) {
    var parts=item.captionParts; if (!Array.isArray(parts)||!parts.length) return esc(item.caption||'');
    return parts.map(function (x) {
      if (x.href && /^https?:\/\//i.test(x.href)) return '<a href="'+esc(x.href)+'">'+esc(x.text||'')+'</a>';
      return esc(x.text||'');
    }).join('');
  }
  function printArticle() {
    var d = volCache[state.v], a = currentArticle(d);
    if (!a) { toast('当前页没有可打印的篇目'); return; }
    var v = state.v, num = a.n;
    var archiveAsset1673 = a.publicArchiveOnly && v==='《十万个为什么》物理_1' && {"83":"review-physics1-083-safety-aux-72077effc91b.webp","84":"review-physics1-084-safety-aux-06c18bf59594.webp","86":"review-physics1-086-safety-aux-f4232732a143.webp"}[String(num)];
    if (archiveAsset1673 && !a.publicSafeView && window.SWHY_KIDS_ANSWER) return window.SWHY_KIDS_ANSWER.load(v,num).then(function(data) {
      var cur=currentArticle(volCache[state.v]); if (state.v!==v || !cur || cur.n!==num) return;
      return compose(((data && data.images)||[]).filter(x=>x.safeAux1673===true && new URL(x.src,location.href).pathname.endsWith('/'+archiveAsset1673)));
    });
    var archive045 = !!a.publicArchiveOnly && v==='《十万个为什么》物理_1' && num===45;
    if (archive045 && !a.publicSafeView && window.SWHY_KIDS_ANSWER) return window.SWHY_KIDS_ANSWER.load(v,num).then(function(data) {
      var cur=currentArticle(volCache[state.v]); if (state.v!==v || !cur || cur.n!==num) return;
      return compose(((data && data.images)||[]).filter(x=>x.safeAux045===true && new URL(x.src,location.href).pathname.endsWith('/review-physics1-045-safety-aux-c731a6b11d31.webp')));
    });
    var archive132 = !!a.publicArchiveOnly && v==='《十万个为什么》气象_1' && num===132;
    if (a.publicSafeView || (a.publicArchiveOnly && !archive132) || !window.SWHY_KIDS_ANSWER) return compose([]);
    return window.SWHY_KIDS_ANSWER.load(v,num).then(function (data) {
      var cur = currentArticle(volCache[state.v]);
      if (state.v!==v || !cur || cur.n!==num) return;
      if (!data) { if (archive132) return compose([]); toast('本篇尚未读入，请稍后再试打印'); return; }
      if (archive132) return compose((data.images || []).filter(x=>x.safeAux132===true && new URL(x.src,location.href).pathname.endsWith('/review-weather1-132-safety-aux-f960b2fe61b7.webp')));
      return compose(data.images || [], data);
    });
    function compose(approvedPictures, cards) { /* print-approved-science; print-paragraph-anchored */
    var html = '<div class="meta">十万个为什么 · 《' + esc(volName(state.v)) + '》 · ' + orderLabel(d,a.n) +
      ' · 印刷页 ' + a.page + ((a.last || a.page) > a.page ? '—' + a.last : '') + ' · 电子版整理</div>' +
      '<h1>' + esc(a.title) + '</h1>' +
      '<h2>正文</h2>';
    var directory = new URL('assets/supplement-figures/',location.href), shown = new Set(), byParagraph = new Map();
    approvedPictures.forEach(function (item) {
      var u = new URL(item.src,location.href), filename = u.pathname.slice(directory.pathname.length);
      if (u.origin!==directory.origin || !u.pathname.startsWith(directory.pathname) ||
          !/^[A-Za-z0-9._-]+$/.test(filename) || u.search || u.hash || shown.has(u.href)) return;
      var n=Number(item.after); if (!Number.isInteger(n)||n<1||n>a.paras.length) return;
      shown.add(u.href);
      var markup='<figure class="pfig"><img src="'+esc(u.href)+'" alt="'+esc(item.alt||'')+'"><figcaption>'+mediaCaption(item)+'</figcaption></figure>';
      byParagraph.set(n,(byParagraph.get(n)||'')+markup);
    });
    a.paras.forEach(function (txt, i) {
      html += (paperTableHtml(a,i,state.py || state.kids) || ('<p>' + rich(txt, (state.py || state.kids) ? a.py[i] : null) + '</p>')) + paperCorrectionHtml(a,i+1) + (byParagraph.get(i+1)||'');
    });
    if (a.author) html += '<p style="text-align:right;text-indent:0">（' + esc(a.author) + '）</p>';
    var imgs = illusOf(a);
    if (imgs.length) {
      html += '<h2>本篇插图</h2>' + imgs.map(function (x) {
        var cap = readerCaption(x);
        return '<div class="pfig"><img src="' + esc(x.src) + '"><div>' +
          (cap ? (x.reviewedCaption === true ? '' : '图注（识别）：') + esc(cap) + ' · ' : '') + '原页第 ' + x.page + ' 页</div></div>';
      }).join('');
    }
    html += '<h2>知识导读</h2><div class="pi">' + esc(a.summary) + '</div>' +
      '<div class="pi">核心概念：' + a.core.map(esc).join(' / ') + '</div>' +
      (a.links && a.links.length ? '<div class="pi">延伸阅读：' + a.links.map(function (l) {
        return '《' + esc(volName(l.v)) + '》第 ' + l.p + ' 页 ' + esc(l.t) + '（关联「' + esc(l.c) + '」）';
      }).join('；') + '</div>' : '') +
      '<h2>当代科学进展</h2>' + readerProgressNotes(a).map(function (x) {
        return '<div class="pi">' + esc(x.year || '') + ' ' + esc(x.title) + '：' + esc(x.text) +
          '（来源：' + (x.sources || []).map(esc).join('；') + '）</div>';
      }).join('') + (a.progress || []).map(function (cid) {
        var c = conceptMap[cid]; return c ? '<div class="pi">' + esc(c.note.year) + ' ' +
          esc(c.note.title) + '：' + esc(c.note.text) + '（来源：' + esc(c.note.source) + '）</div>' : '';
      }).join('');

    if (cards && cards.answer) html += '<section><h2>讲给孩子听</h2><p>'+esc(cards.answer)+'</p></section>';
    if (cards && cards.lens) html += '<section><h2>想深一层</h2><p>'+esc(cards.lens)+'</p></section>';
    if (a.publicSafeView) { /* print-safe-edition */
      var e=a.publicEdition;
      (e.images||[]).forEach(function(f){html+='<figure class="pfig"><img src="'+esc(f.src)+'" alt=""><figcaption>'+esc(f.caption)+'</figcaption></figure>';});
      html+='<section><h2>讲给孩子听</h2><p>'+esc(e.kid)+'</p></section><section><h2>想深一层</h2><p>'+esc(e.lens)+'</p></section>';
    }
    html += paperSafetyHtml(a);
    $('print-area').innerHTML = html;
    // 等插图加载完再打印，保证「另存为 PDF」时不丢图
    var pics = [].slice.call($('print-area').querySelectorAll('img'));
    var left = pics.filter(function (i) { return !i.complete; }).length, done = false;
    function doPrint() { if (!done) { done = true; window.print(); } }
    if (!left) { setTimeout(doPrint, 30); return; }
    pics.forEach(function (i) {
      i.onload = i.onerror = function () { if (--left <= 0) setTimeout(doPrint, 60); };
    });
    setTimeout(doPrint, 3000);
    }
  }

  /* ---------- 事件 ---------- */
  function buildTools() {
    themeBtn = document.createElement('button');
    themeBtn.className = 'tool';
    themeBtn.id = 'btn-theme';
    themeBtn.title = '切换纸色 / 白底阅读主题';
    themeBtn.textContent = document.documentElement.dataset.theme === 'paper' ? '白' : '纸';
    themeBtn.onclick = function () {
      applyTheme(document.documentElement.dataset.theme === 'paper' ? 'white' : 'paper');
    };
    var tools = document.querySelector('.tools');
    var wrap = document.createElement('div');
    wrap.className = 'more-wrap';
    var more = document.createElement('button');
    more.className = 'tool';
    more.id = 'btn-more';
    more.textContent = '更多';
    more.title = '更多阅读设置';
    var menu = document.createElement('div');
    menu.className = 'more-menu';
    var assistBtn = document.createElement('button');
    assistBtn.className = 'tool';
    assistBtn.id = 'btn-assist';
    assistBtn.textContent = '阅读辅助';
    assistBtn.title = 'ADHD 友好：字体间距、行聚焦、语义着色、朗读同步高亮';
    assistBtn.onclick = function () { if (window.SWHY_ASSIST) SWHY_ASSIST.togglePanel(); };
    [themeBtn, $('btn-notes'), $('btn-kids'), assistBtn, $('btn-print'), $('btn-share')].forEach(function (el) {
      menu.appendChild(el);
    });
    wrap.appendChild(more);
    wrap.appendChild(menu);
    tools.appendChild(wrap);
    function close() { menu.classList.remove('open'); }
    more.onclick = function (e) {
      e.stopPropagation();
      menu.classList.toggle('open');
    };
    menu.addEventListener('click', function (e) {
      if (e.target.closest('button')) close();
    });
    document.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    if (window.SWHY_ASSIST) {
      SWHY_ASSIST.mount({
        roots: function () { return [document.getElementById('content')]; },
        scrollEl: function () { return document.getElementById('main'); }
      });
    }
  }
  function setToc(v) {
    state.toc = v ? 1 : 0;
    $('layout').className = 'layout' + (state.toc ? '' : ' no-toc');
  }
  function bind() {
    buildTools();
    $('btn-prev').onclick = $('btn-prev2').onclick = function () { goRelative(-1); };
    $('btn-next').onclick = $('btn-next2').onclick = function () { goRelative(1); };
    $('page-no').onchange = function () { goFromInput(this.value); };
    $('page-no').onkeydown = function (e) { if (e.key === 'Enter') { goFromInput(this.value); this.blur(); } };
    $('btn-toc').onclick = function () { setToc(!state.toc); };
    $('btn-pinyin').onclick = function () { state.py = state.py ? 0 : 1; writeHash(); render(); };
    $('btn-notes').onclick = function () { state.notes = state.notes ? 0 : 1; writeHash(); render(); };
    $('btn-kids').onclick = function () {
      state.kids = state.kids ? 0 : 1; if (state.kids) state.notes = 1;
      writeHash(); render();
      toast(state.kids ? '已切换到少儿版：自动标注拼音、放大字号、给出一句话说清' : '已退出少儿版');
    };
    Array.prototype.forEach.call(document.querySelectorAll('.size-btn'), function (b) {
      b.onclick = function () { state.size = +b.dataset.size; writeHash(); render(); };
    });
    $('btn-print').onclick = printArticle;
    $('btn-share').onclick = function () {
      var url = location.href;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { toast('链接已复制，可分享本页'); },
          function () { fallbackCopy(url); });
      } else fallbackCopy(url);
    };
    var timer;
    $('search').oninput = function () {
      clearTimeout(timer); var q = this.value.trim();
      timer = setTimeout(function () { renderToc(volCache[state.v], q); globalSearch(q); }, 180);
    };
    $('search').onkeydown = function (e) {
      if (e.key !== 'Escape') return;
      this.value = ''; renderToc(volCache[state.v], ''); globalSearch(''); this.blur();
    };
    document.addEventListener('keydown', function (e) {
      if (/INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
      if (e.key === '/') { e.preventDefault(); $('search').focus(); $('search').select(); }
      else if (e.key === 'ArrowLeft') goRelative(-1);
      else if (e.key === 'ArrowRight') goRelative(1);
      else if (e.key === 'p' || e.key === 'P') $('btn-pinyin').click();
    });
    // 窄屏下侧栏是浮层，点正文即可收起
    $('main').addEventListener('click', function () {
      if (window.innerWidth < 900 && state.toc) setToc(0);
    });
    var prog = document.createElement('div');
    prog.id = 'read-progress'; prog.appendChild(document.createElement('i'));
    document.body.appendChild(prog);
    var ticking = false;
    $('main').addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var m = $('main'), h = m.scrollHeight - m.clientHeight;
        prog.firstChild.style.width = (h > 0 ? Math.min(100, m.scrollTop / h * 100) : 0) + '%';
        ticking = false;
      });
    }, { passive: true });
    window.addEventListener('focus', checkUpdate);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) checkUpdate(); });
    var wasNarrow = window.innerWidth < 900;
    window.addEventListener('resize', function () {
      var narrow = window.innerWidth < 900;
      if (narrow !== wasNarrow) { wasNarrow = narrow; setToc(!narrow); }
    });
    window.addEventListener('hashchange', function () {
      var old = state.v; legacyPage = 0; parseHash();
      if (legacyPage && volCache[state.v]) state.n = articleAtPage(volCache[state.v], legacyPage);
      if (old !== state.v) getVol(state.v).then(function () { render(); $('main').scrollTop = 0; });
      else render();
    });
  }
  function fallbackCopy(text) {
    var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t);
    t.select(); try { document.execCommand('copy'); toast('链接已复制，可分享本页'); }
    catch (e) { toast('链接：' + text); } document.body.removeChild(t);
  }

  parseHash();
  if (window.innerWidth < 900) state.toc = 0;
  getVol(state.v).then(function (d) {
    if (legacyPage) state.n = articleAtPage(d, legacyPage);
    state.n = Math.max(1, Math.min(d.articles.length, state.n));
    writeHash(); bind(); render(); checkUpdate();
  }).catch(function (e) {
    document.getElementById('content').innerHTML = '<p>数据加载失败：' + esc(e.message) + '</p>';
  });
})();
