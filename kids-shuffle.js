(function () {
  'use strict';
  const panel = document.getElementById('kids-questions');
  const swap = document.getElementById('kids-shuffle');
  const template = document.getElementById('kids-more');
  const status = document.getElementById('kids-shuffle-status');
  if (!panel || !swap || !template || !status) return;
  const pool = [...panel.children, ...template.content.children];
  const storageKey = 'swhy-kids-last-three-v1';
  let previous = [];
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey));
    if (Array.isArray(saved)) previous = saved.filter(Number.isInteger).slice(0, 3);
  } catch (_) {}
  function draw() {
    const eligible = pool.map((_, i) => i).filter(i => !previous.includes(i));
    for (let i = eligible.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [eligible[i], eligible[j]] = [eligible[j], eligible[i]];
    }
    previous = eligible.slice(0, 3);
    try { sessionStorage.setItem(storageKey, JSON.stringify(previous)); } catch (_) {}
    panel.querySelectorAll('audio').forEach(player => player.pause());
    panel.replaceChildren(...previous.map(i => pool[i].cloneNode(true)));
    panel.querySelectorAll('audio').forEach(player => {
      player.addEventListener('play', () => panel.querySelectorAll('audio').forEach(other => { if (other !== player) other.pause(); }));
      player.closest('details').addEventListener('toggle', event => { if (!event.currentTarget.open) player.pause(); });
    });
  }
  swap.addEventListener('click', () => {
    draw();
    status.textContent = '已换好三个新问题：' + [...panel.querySelectorAll('summary')].map(n => n.textContent.trim()).join('；');
  });
  draw();
  swap.hidden = false;
})();
