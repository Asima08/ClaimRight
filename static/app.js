const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const el = (tag, text, cls) => Object.assign(document.createElement(tag), {textContent: text || '', className: cls || ''});

async function api(url, options) {
  const r = await fetch(url, options);
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || 'Something went wrong. Try again.');
  return d;
}

$('#menu').onclick = () => $('#menu').setAttribute('aria-expanded', $('header').classList.toggle('open'));

let uiLang = localStorage.getItem('lang') || 'en';
if (!['en', 'ta', 'hi'].includes(uiLang)) uiLang = 'en';
const originals = new Map(), ready = new Map(), pending = new Map();
const skip = '#lang, #ta, #log, .brand, script, style';
let timer;

function textNodes() {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const found = [];
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.parentElement.closest(skip)) found.push(n);
  }
  return found;
}

function items() {
  const list = textNodes().map(n => [n.nodeValue, v => n.nodeValue = v, n, 'text']);
  $$('input[placeholder]').forEach(i => list.push([i.placeholder, v => i.placeholder = v, i, 'hint']));
  return list;
}

function apply() {
  items().forEach(([now, set, node, slot]) => {
    const saved = originals.get(node)?.[slot];
    const english = saved && now === saved.shown ? saved.english : now;
    const key = english.trim();
    if (uiLang === 'en') { if (english !== now) set(english); return; }
    if (!/[A-Za-z]{2}/.test(key)) return;
    const cacheKey = `${uiLang}::${key}`;
    if (!ready.has(cacheKey)) {
      if (key.length <= 600) pending.set(cacheKey, {text: key, language: uiLang});
      return;
    }
    const shown = english.replace(key, () => ready.get(cacheKey));
    originals.set(node, {...originals.get(node), [slot]: {english, shown}});
    if (now !== shown) set(shown);
  });
  if (pending.size) { clearTimeout(timer); timer = setTimeout(fetchTranslations, 100); }
}

async function fetchTranslations() {
  const batch = [...pending.entries()].slice(0, 40);
  batch.forEach(([key]) => pending.delete(key));
  const language = batch[0]?.[1].language;
  if (!language) return;
  const texts = batch.filter(([, item]) => item.language === language).map(([, item]) => item.text);
  try {
    const d = await api('/translate-page', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({texts, language})});
    texts.forEach((t, i) => ready.set(`${language}::${t}`, d.texts[i]));
  } catch (e) { return; }
  apply();
}

function language() {
  $$('[data-ta]').forEach(e => {
    e.dataset.en = e.dataset.en || e.textContent;
    e.textContent = uiLang === 'ta' ? e.dataset.ta : e.dataset.en;
  });
  document.documentElement.lang = uiLang;
  apply();
}
$('#lang').value = uiLang;
$('#lang').onchange = () => {
  uiLang = $('#lang').value;
  localStorage.setItem('lang', uiLang);
  language();
};
language();
new MutationObserver(() => uiLang !== 'en' && apply()).observe(document.body, {childList: true, subtree: true, characterData: true});

$$('[data-tamil]').forEach(b => b.onclick = async () => {
  b.disabled = true;
  $('#ta').textContent = '…';
  try {
    const d = await api(`/scheme-translation/${b.dataset.tamil}?language=${uiLang === 'hi' ? 'hi' : 'ta'}${b.dataset.speak ? '&speak=1' : ''}`);
    $('#ta').textContent = d.text;
    if (d.audio) new Audio('data:audio/wav;base64,' + d.audio).play();
  } catch (e) { $('#ta').textContent = e.message; }
  b.disabled = false;
});

if ($('#search')) {
  const filter = () => {
    const q = $('#search').value.trim().toLowerCase();
    $$('.item').forEach(i => i.hidden = !i.dataset.find.includes(q));
    $('#none').hidden = $$('.item').some(i => !i.hidden);
  };
  $('#search').value = new URLSearchParams(location.search).get('q') || '';
  $('#search').oninput = filter;
  filter();
}

if ($('#me')) {
  const form = $('#me'), steps = $$('.step');
  let step = 0;
  const profile = () => {
    const p = {};
    new FormData(form).forEach((v, k) => {
      if (v === '' || (k === 'gas' && form.gender.value !== 'female')) return;
      p[k] = k === 'age' ? Number(v) : v === 'true' ? true : v === 'false' ? false : v;
    });
    return p;
  };
  const go = n => {
    step = n;
    steps.forEach((s, i) => s.hidden = i !== n);
    $('#progress').value = n + 1;
    $('#step-label').textContent = '0' + (n + 1);
    $('#back').hidden = n === 0;
    $('#next').textContent = n === 2 ? 'Check my schemes' : 'Next';
    $('[data-key=gas]').hidden = form.gender.value !== 'female';
    $('#review').textContent = '';
    steps.slice(0, 2).forEach(s => s.querySelectorAll('label').forEach(l => {
      const f = l.querySelector('input,select');
      if (!l.hidden) $('#review').append(el('li', `${l.firstChild.textContent.replace('*', '').trim()}: ${f.selectedOptions ? f.selectedOptions[0].text : f.value}`));
    }));
  };
  const badge = {likely: 'Likely Eligible', more: 'More Information Required', no: 'Not Currently Matching'};

  function render(results) {
    const box = $('#results');
    const count = k => results.filter(r => r.status === k).length;
    box.textContent = '';
    box.append(el('span', 'YOUR SCHEME DISCOVERY', 'eyebrow dark-eyebrow'), el('h2', `${results.length} schemes reviewed`), el('p', `${count('likely')} likely matches · ${count('more')} need a closer check · ${count('no')} not currently matching`));
    const grid = el('div', '', 'grid');
    ['likely', 'more', 'no'].forEach(k => results.filter(r => r.status === k).forEach(r => {
      const card = el('article', '', 'card ' + k);
      const why = k === 'likely' ? 'Why this scheme matches you: ' + r.why
        : k === 'more' ? 'Check these conditions: ' + r.why
        : 'Scheme focus / relevant criteria: ' + r.why;
      const view = Object.assign(el('a', 'View Details', 'btn'), {href: '/scheme/' + r.id});
      const site = Object.assign(el('a', 'Official Website', 'btn line'), {href: r.link, target: '_blank', rel: 'noopener'});
      card.append(el('span', badge[k], 'tag ' + k), el('h3', r.name), el('small', `${r.category} · ${r.department}`),
        el('p', r.about), el('p', why), el('p', 'Required documents: ' + r.docs), view, ' ', site);
      grid.append(card);
    }));
    box.append(grid, el('p', 'This is a guide, not a guarantee. The official authority decides eligibility.'));
  }

  async function match(p) {
    $('#error').textContent = '';
    try {
      const d = await api('/check', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(p)});
      render(d.results);
      sessionStorage.setItem('results', JSON.stringify(d.results));
      $('#results').scrollIntoView({behavior: 'smooth'});
    } catch (e) { $('#error').textContent = e.message; }
  }

  form.onsubmit = e => {
    e.preventDefault();
    const age = form.age.value;
    if (age === '' || age < 0 || age > 120 || !Number.isInteger(Number(age))) {
      $('#error').textContent = 'Enter your age as a whole number from 0 to 120.';
      return go(0);
    }
    $('#error').textContent = '';
    step < 2 ? go(step + 1) : match(profile());
  };
  $('#back').onclick = () => go(step - 1);
  const saved = sessionStorage.getItem('results');
  if (saved && location.hash === '#results') render(JSON.parse(saved));

  let rec, known = {}, asked = '', last = null;
  const say = t => $('#msg').textContent = t;
  const busy = on => $$('#voice button').forEach(b => b.disabled = on);

  async function send(audio, text) {
    const data = new FormData();
    audio ? data.append('audio', audio, 'q') : data.append('text', text);
    const before = {known: {...known}, asked};
    data.append('profile', JSON.stringify(known));
    data.append('asked', asked);
    data.append('language', uiLang);
    busy(true);
    say('Thinking…');
    try {
      const d = await api('/talk', {method: 'POST', body: data});
      known = d.profile;
      asked = d.asked || '';
      last = {...before, heard: d.heard, lines: []};
      for (const [cls, t] of [['you', d.heard], ['bot', d.reply]]) {
        if (!t) continue;
        const line = el('p', t, cls);
        $('#log').append(line);
        last.lines.push(line);
      }
      $('#edit').hidden = !d.heard;
      $('#text').value = '';
      $('#player').hidden = !d.audio;
      if (d.audio) {
        $('#player').src = 'data:audio/wav;base64,' + d.audio;
        $('#player').play().catch(() => {});
      }
      say(asked ? 'Answer by voice or text. Press play to hear it again.' : 'Your results are below.');
      if (d.ids) match(known);
    } catch (e) { say(e.message); }
    busy(false);
  }

  $('#typed').onsubmit = e => {
    e.preventDefault();
    if ($('#text').value.trim()) send(null, $('#text').value.trim());
  };
  $('#edit').onclick = () => {
    ({known, asked} = last);
    $('#text').value = last.heard;
    last.lines.forEach(l => l.remove());
    $('#edit').hidden = true;
    $('#text').focus();
  };
  $('#again').onclick = () => { sessionStorage.removeItem('results'); location.href = '/eligibility'; };
  $('#mic').onclick = async () => {
    if (rec && rec.state === 'recording') return rec.stop();
    try {
      const stream = await navigator.mediaDevices.getUserMedia({audio: true});
      const chunks = [];
      $('#player').pause();
      rec = new MediaRecorder(stream);
      rec.ondataavailable = e => chunks.push(e.data);
      rec.onstop = () => {
        stream.getTracks().forEach(t => t.stop());
        $('#mic').classList.remove('on');
        $('#mic').textContent = '🎤 Start speaking';
        send(new Blob(chunks, {type: rec.mimeType}));
      };
      rec.start();
      $('#mic').classList.add('on');
      $('#mic').textContent = '■ Stop listening';
      say('Listening…');
      const current = rec;
      setTimeout(() => current.state === 'recording' && current.stop(), 28000);
    } catch (e) { say('Microphone is blocked. Allow it, or type your answer.'); }
  };
}

// Shine when a feature is touched or clicked
document.addEventListener('pointerdown', e => {
  const item = e.target.closest('.card, button, a');
  if (!item) return;
  item.classList.add('shine');
  setTimeout(() => item.classList.remove('shine'), 800);
});

// Glitter on the home page heading and scheme cards
function glitter(x, y) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  for (let i = 0; i < 14; i++) {
    const s = document.createElement('span');
    s.className = 'spark';
    s.textContent = '✦';
    s.style.cssText = `left:${x}px;top:${y}px;font-size:${10 + Math.random() * 14}px`;
    s.style.setProperty('--x', (Math.random() * 160 - 80) + 'px');
    s.style.setProperty('--y', (Math.random() * 160 - 80) + 'px');
    document.body.append(s);
    setTimeout(() => s.remove(), 900);
  }
}
if (location.pathname === '/') {
  document.addEventListener('pointerdown', e => {
    const item = e.target.closest('h1, .card');
    if (!item) return;
    glitter(e.clientX, e.clientY);
    if (item.tagName === 'H1') {
      item.classList.add('glitter');
      setTimeout(() => item.classList.remove('glitter'), 2000);
    }
  });
}