// Movie Recommender: search, autocomplete and results
const q = document.getElementById('q'), suggest = document.getElementById('suggest');
const grid = document.getElementById('grid'), statusEl = document.getElementById('status'), btn = document.getElementById('btn');
let timer, searchId = 0;

function esc(s) { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }

q.addEventListener('input', () => {
  clearTimeout(timer);
  const text = q.value.trim();
  if (!text) { suggest.hidden = true; return; }
  const id = ++searchId;
  timer = setTimeout(async () => {
    const res = await fetch(`/api/movies/search?q=${encodeURIComponent(text)}&limit=8`);
    if (!res.ok || id !== searchId) return;   // ignore old answers
    const data = await res.json();
    suggest.innerHTML = data.results.map(t => `<div data-t="${esc(t)}">${esc(t)}</div>`).join('');
    suggest.hidden = data.results.length === 0;
  }, 200);
});

suggest.addEventListener('click', e => {
  const t = e.target.dataset.t;
  if (t) { q.value = t; suggest.hidden = true; recommend(); }
});
document.addEventListener('click', e => { if (!e.target.closest('.search')) suggest.hidden = true; });
document.getElementById('form').addEventListener('submit', e => { e.preventDefault(); suggest.hidden = true; recommend(); });

function card(m, extra) {
  const img = m.poster_url
    ? `<img class="poster" src="${esc(m.poster_url)}" alt="${esc(m.title)} poster" loading="lazy">`
    : `<div class="noposter">${esc(m.title)}</div>`;
  return `<div class="card">${img}<div class="info"><div class="title">${esc(m.title)}</div>${extra}</div></div>`;
}

function hideSuggest() { clearTimeout(timer); searchId++; suggest.hidden = true; }

async function recommend() {
  hideSuggest();
  const title = q.value.trim();
  if (!title) return;
  btn.disabled = true; statusEl.textContent = 'Finding similar movies...'; grid.innerHTML = '';
  try {
    const res = await fetch(`/api/recommend?title=${encodeURIComponent(title)}&n=12`);
    const data = await res.json();
    if (!res.ok) { statusEl.textContent = data.detail || 'Something went wrong.'; return; }
    statusEl.textContent = `Because you liked “${data.query.title}”:`;
    grid.innerHTML = data.recommendations.map(m =>
      card(m, `<div class="meta">⭐ ${m.vote_average.toFixed(1)} · match ${(m.similarity * 100).toFixed(0)}%</div>`)).join('');
  } catch (err) {
    statusEl.textContent = 'Could not reach the server. Please try again.';
  } finally {
    btn.disabled = false;
  }
}
