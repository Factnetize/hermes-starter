/* Hermes Error Finder by Factnetize. Built by tools/error_finder.py; data: data.json next to this file. */
(function(){
fetch('https://factnetize.github.io/hermes-starter/error-finder/data.json').then(function(r){return r.json();}).then(function(DATA){
const q = document.getElementById('hef-q'), res = document.getElementById('hef-results'), bar = document.getElementById('hef-areas');
let area = 'all';
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const words = s => s.toLowerCase().replace(/<…>|<[^>]*>/g,' ').match(/[a-z0-9_@.']{3,}/g) || [];
// A message template becomes a pattern: placeholders such as <…>, <time>, <N> match anything.
DATA.forEach(d => {
  d.re = d.messages.map(m => {
    const parts = m.split(/<[^>]*>|\bNs\b/);
    try { return new RegExp(parts.map(p => p.trim().replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/\s+/g,'\\s+')).filter(Boolean).join('[\\s\\S]*?'), 'i'); }
    catch (e) { return null; }
  });
  d.w = new Set(words(d.messages.join(' ') + ' ' + d.area + ' ' + (d.code || '')));
});
function score(d, text, tw) {
  if (!text) return 1;
  let s = 0;
  if (d.re.some(r => r && r.test(text))) s += 100;
  if (d.messages.some(m => m.toLowerCase().includes(text.toLowerCase().trim()))) s += 60;
  let hit = 0; tw.forEach(w => { if (d.w.has(w)) hit++; });
  if (tw.length) s += 40 * hit / tw.length;
  return s;
}
function card(d, best) {
  const cmds = d.commands && d.commands.length ? '<pre>' + d.commands.map(esc).join('\n') + '</pre>' : '';
  const tag = d.source === 'article' ? 'Full fix on Factnetize' : 'Where Hermes raises it';
  const retry = d.retryable === 'True' ? ' · retries by itself' : (d.retryable === 'False' ? ' · needs you' : '');
  return `<div class="card${best ? ' best' : ''}"><div class="meta">${esc(d.area)}${d.code ? ' · ' + esc(d.code) : ''}${retry}</div>`
    + d.messages.map(m => `<p class="msg">${esc(m)}</p>`).join('')
    + (d.meaning ? `<p class="meaning">${esc(d.meaning)}</p>` : '') + cmds
    + `<a href="${d.link}" ${d.source === 'source' ? 'rel="nofollow"' : ''}>${tag}</a>`
    + (d.source === 'source' ? ` <span class="empty">(${esc(d.link_title)})</span>` : '') + '</div>';
}
function render() {
  const text = q.value.trim(), tw = words(text);
  let list = DATA.filter(d => area === 'all' || d.area === area).map(d => [score(d, text, tw), d]);
  if (text) list = list.filter(x => x[0] >= 25);
  list.sort((a, b) => b[0] - a[0] || (a[1].source === 'article' ? -1 : 1));
  res.innerHTML = list.length ? list.slice(0, 40).map((x, i) => card(x[1], text && i === 0 && x[0] >= 60)).join('')
    : '<p class="empty">No match. Try a shorter piece of the message, or <a href="https://github.com/Factnetize/hermes-starter/issues/new?title=Error%20Finder%3A%20missing%20message">tell us which message you see</a>.</p>';
  document.querySelector('#hef .count').textContent = (text ? list.length + ' matches' : DATA.length + ' messages');
}
const areas = ['all', ...[...new Set(DATA.map(d => d.area))].sort((a, b) => DATA.filter(d => d.area === b).length - DATA.filter(d => d.area === a).length)];
bar.innerHTML = areas.map(a => `<button class="chip" aria-pressed="${a === 'all'}" data-a="${esc(a)}">${esc(a)}</button>`).join('') + '<span class="count"></span>';
bar.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return; area = b.dataset.a; bar.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); render(); });
q.addEventListener('input', render);
const p = new URLSearchParams(location.search).get('q'); if (p) q.value = p;
render();

}).catch(function(){var r=document.getElementById('hef-results');if(r)r.innerHTML='<p class="empty">The Error Finder could not load its data. Reload the page, or use <a href="https://factnetize.github.io/hermes-starter/error-finder/">the mirror on GitHub</a>.</p>';});
})();
