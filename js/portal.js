/* Portal CONVIVE 360° r2 · Interacción. Sin librerías. Datos: window.CV = {etapas, mapa, indice, padre, paginas} */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const CV = window.CV || {};
  const norma = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const num = v => v.toLocaleString('es-CO', { maximumFractionDigits: v < 1000 ? 1 : 0, minimumFractionDigits: v < 1000 ? 1 : 0 });

  /* ── Navegación por páginas (#pagina o #pagina/seccion) ── */
  function ir() {
    const [k0, sec] = location.hash.slice(1).split('/');
    if (k0 === 'contenido') return;
    const k = document.getElementById('p-' + k0) ? k0 : 'inicio', pag = document.getElementById('p-' + k);
    $$('.pagina').forEach(p => { p.hidden = p !== pag; });
    const mod = CV.padre[k] || k;
    $$('.mn > button').forEach(b => b.classList.toggle('act', b.dataset.m === mod));
    $$('.sub a').forEach(a => a.getAttribute('href') === '#' + k ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    cerrarMenus(true); window.scrollTo(0, 0);
    const h = $('h1', pag); document.title = (k === 'inicio' ? '' : h.textContent + ' · ') + 'CONVIVE 360°';
    const d = sec && document.getElementById(k + '--' + sec);
    if (d) { for (let e = d; e; e = e.parentElement) if (e.tagName === 'DETAILS') e.open = true; d.hidden = false; d.scrollIntoView(); ($('summary', d) || d).focus({ preventScroll: true }); }
    else if (ir.lista) h.focus({ preventScroll: true });
    ir.lista = true;
  }

  /* ── Menú de cinco módulos ── */
  const nav = $('#nav'), hm = $('#hm');
  function cerrarMenus(todo) {
    $$('.mn > button').forEach(b => b.setAttribute('aria-expanded', 'false'));
    if (todo && nav) { nav.classList.remove('ab'); hm.setAttribute('aria-expanded', 'false'); }
  }
  $$('.mn > button').forEach(b => b.onclick = () => { const a = b.getAttribute('aria-expanded') === 'true'; cerrarMenus(); b.setAttribute('aria-expanded', String(!a)); });
  if (hm) hm.onclick = () => hm.setAttribute('aria-expanded', String(nav.classList.toggle('ab')));
  document.addEventListener('click', e => { if (!e.target.closest('.top')) cerrarMenus(true); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { const b = $('.mn > button[aria-expanded=true]'); cerrarMenus(true); if (b) b.focus(); } });

  /* ── Anillo de etapas ── */
  $$('[data-anillo]').forEach(r => {
    const c = $('.centro', r), L = $$('a[data-e]', r);
    const ver = i => { const e = CV.etapas[i]; r.style.setProperty('--c', e.c); c.innerHTML = `<b>${e.r}. ${e.n}</b><span>${e.p}</span>`; L.forEach(a => a.classList.toggle('on', +a.dataset.e === i)); };
    L.forEach(a => { a.onmouseenter = a.onfocus = () => ver(+a.dataset.e); }); ver(0);
  });

  /* ── Mapa de tasas por localidad ── */
  const MC = ['#DCE6EE', '#F9CFA8', '#E36414', '#9B3A0E'], clase = x => x >= 2 ? 3 : x >= 1.25 ? 2 : x >= .8 ? 1 : 0;
  $$('[data-mapa]').forEach(m => {
    const { i: IN, d: D } = CV.mapa, chips = $('.chips', m), det = $('.md', m), tb = $('tbody', m); let ind = 0, loc = 4;
    IN.forEach((n, q) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.onclick = () => { ind = q; pintar(); }; chips.append(b); });
    function pintar() {
      const bog = D[0].v[ind], v = D[loc].v[ind], x = v / bog, dif = Math.round(Math.abs(x - 1) * 100);
      $$('button', chips).forEach((b, q) => b.setAttribute('aria-pressed', String(q === ind)));
      $$('path', m).forEach(p => { p.style.fill = MC[clase(D[p.dataset.l].v[ind] / bog)]; p.classList.toggle('on', +p.dataset.l === loc); });
      det.innerHTML = `<h3>${D[loc].n}</h3><p class="cif">${num(v)}</p><p>${IN[ind].toLowerCase()} por cada 100.000 habitantes</p><p class="cmp">${dif < 1 ? 'Igual que' : dif + ' % ' + (x > 1 ? 'más que' : 'menos que')} la tasa de Bogotá (${num(bog)})</p>`;
      if (tb) {
        const F = Object.keys(D).filter(k => k !== '0').sort((a, b) => D[b].v[ind] - D[a].v[ind]), mx = D[F[0]].v[ind];
        tb.innerHTML = F.map(k => `<tr class="${+k === loc ? 'on' : ''}"><th scope="row"><button type="button" data-l="${k}">${D[k].n}</button></th><td><i style="width:${D[k].v[ind] / mx * 100}%;background:${MC[clase(D[k].v[ind] / bog)]}"></i></td><td>${num(D[k].v[ind])}</td></tr>`).join('');
      }
    }
    $$('path', m).forEach(p => { const t = document.createElementNS('http://www.w3.org/2000/svg', 'title'); t.textContent = D[p.dataset.l].n; p.append(t); });
    m.addEventListener('click', e => { const t = e.target.closest('[data-l]'); if (!t) return; const foco = t.tagName === 'BUTTON'; loc = +t.dataset.l; pintar(); if (foco) $(`button[data-l="${loc}"]`, m).focus(); });
    m.addEventListener('mouseover', e => { if (e.target.tagName === 'path' && +e.target.dataset.l !== loc) { loc = +e.target.dataset.l; pintar(); } });
    pintar();
  });

  /* ── Filtros (indicadores y biblioteca) y glosario ── */
  $$('[data-filtro]').forEach(f => {
    const caja = f.parentElement;
    $$('button', f).forEach(b => b.onclick = () => {
      $$('button', f).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      $$('li[data-f], details[data-f]', caja).forEach(x => { x.hidden = b.dataset.f !== 'todo' && x.dataset.f !== b.dataset.f; });
      $$('.kg', caja).forEach(g => { g.hidden = !$('.kf:not([hidden])', g); });
    });
  });
  $$('[data-glosario]').forEach(c => c.oninput = () => { const t = norma(c.value.trim()); $$('.dt tbody tr', c.closest('.cue')).forEach(r => { r.hidden = !!t && !norma(r.textContent).includes(t); }); });
  $$('[data-abrir]').forEach(b => b.onclick = () => { const L = $$('.sc', b.closest('section')), a = L.some(d => !d.open); L.forEach(d => { d.open = a; }); b.textContent = a ? 'Cerrar todas las secciones' : 'Abrir todas las secciones'; });
  /* Un enlace directo a una ficha oculta por el filtro vuelve a mostrar todo */
  addEventListener('hashchange', () => { if (/^#indicadores\/k/.test(location.hash)) { const b = $('#p-indicadores [data-f=todo]'); if (b) b.click(); } });

  /* ── Buscador ── */
  const bq = $('#bq'), q = $('#q'), rs = $('#rs');
  function textoDe(r) {   // texto completo de una sección, para buscar dentro de ella
    const [k, s] = r.slice(1).split('/'); if (r[0] !== '#' || !s) return '';
    const e = document.getElementById(k + '--' + s); if (!e) return '';
    if (!/^H/.test(e.tagName)) return e.textContent;
    let t = ''; for (let n = e.nextElementSibling; n && !(n.id && /^H/.test(n.tagName)); n = n.nextElementSibling) t += ' ' + n.textContent; return t;
  }
  function buscar() {
    const t = norma(q.value).split(/\s+/).filter(Boolean), pts = x => t.filter(w => norma(x[0]).includes(w)).length;
    const r = t.length ? CV.indice.filter(x => t.every(w => (x[3] ??= norma(x[0] + ' ' + x[2] + ' ' + textoDe(x[1]))).includes(w))).sort((a, b) => pts(b) - pts(a)).slice(0, 20) : CV.indice.slice(0, 6);
    rs.innerHTML = r.length ? r.map(x => `<li><a href="${x[1]}"${x[1][0] === '#' ? '' : ' target="_blank" rel="noopener"'}><b>${x[0]}</b>${x[2]}</a></li>`).join('') : '<li class="nada">No hay resultados. Pruebe con otra palabra, por ejemplo «reporte» o «plan».</li>';
  }
  if (bq) {
    $$('[data-buscar]').forEach(b => b.onclick = () => { q.value = ''; buscar(); cerrarMenus(true); bq.showModal(); q.focus(); });
    q.oninput = buscar; rs.onclick = e => { if (e.target.closest('a')) bq.close(); };
    q.onkeydown = e => { if (e.key === 'Escape') { e.preventDefault(); bq.close(); } if (e.key === 'Enter') { e.preventDefault(); const a = $('a', rs); if (a) a.click(); } };
    bq.onclick = e => { if (e.target === bq) bq.close(); };
  }

  /* ── Imágenes ampliadas y video ── */
  const zo = $('#zo');
  $$('[data-z]').forEach(b => b.onclick = () => { const im = $('img', b).cloneNode(); im.loading = 'eager'; $('b', zo).textContent = im.alt; $('div', zo).replaceChildren(im); zo.showModal(); });
  if (zo) zo.onclick = e => { if (e.target === zo) zo.close(); };
  $$('[data-v]').forEach(a => a.onclick = e => {   // el video solo se incrusta cuando el portal está publicado
    if (!/github\.io$|^localhost$/.test(location.hostname)) return; e.preventDefault();
    const f = document.createElement('iframe'); f.src = `https://www.youtube-nocookie.com/embed/${a.dataset.v}?autoplay=1`; f.allow = 'autoplay; fullscreen'; f.title = 'Video del modelo'; a.replaceChildren(f);
  });

  if (innerWidth < 1000) $$('.toc').forEach(d => { d.open = false; });
  if (CV.padre) { addEventListener('hashchange', ir); ir(); }
})();
