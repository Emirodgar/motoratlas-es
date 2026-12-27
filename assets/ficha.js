// Ficha de modelo: selector de generación, vistas de la foto, menú de secciones y noticias
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const marca = (lista, b) => lista.forEach(x => x.setAttribute('aria-pressed', String(x === b)));

  // --- Selector de generación: todo sale de las filas de la tabla ---
  const filas = $$('.tabla tbody tr').map(tr => ({
    tr, corto: tr.dataset.corto, nombre: tr.querySelector('.g-nombre').textContent,
    fia: +tr.dataset.fiabilidad || null, precio: +tr.dataset.precio || null, nuevo: +tr.dataset.lanzamiento || null,
  }));
  const elige = $('.elige'), mapa = $('.mapa');

  function detalle(f) {
    const q = s => { const e = f.tr.querySelector(s); return e ? e.innerHTML : ''; };
    const d = f.tr.dataset, gravedad = f.tr.querySelector('.grave').textContent;
    const caja = (t, v) => `<div><dt>${t}</dt><dd>${v}</dd></div>`;
    $('.detalle').innerHTML = `<h3>${q('.g-nombre')}</h3><p class="anos">${q('.g-anos')}</p><dl>`
      + caja('Precio hoy (mediana de anuncios)', q('.g-precio') || 'Sin precio de anuncios todavía')
      + caja('Fiabilidad', f.fia ? f.fia + '/100' : 'Sin datos')
      + caja('Qué vigilar', q('.g-fallo') + (f.fia ? `<small>Gravedad: ${esc(gravedad.toLowerCase())}. ${q('.g-reparacion')}</small>` : ''))
      + (d.opinion ? caja('Opiniones de propietarios', `${esc(d.opinion)}<small>${esc(d.opinionN)}</small>`) : '') + '</dl>';
  }

  function plano(pts) {
    const min = Math.min(...pts.map(p => p.precio)) * .8, max = Math.max(...pts.map(p => p.precio)) * 1.6;
    const x = v => 100 * Math.log(v / min) / Math.log(max / min), y = v => 100 * (v - 40) / 60;
    // La etiqueta va a la izquierda si a la derecha hay otro punto o se acaba el gráfico
    const izq = p => x(p.precio) > 85 || pts.some(q => q !== p && x(q.precio) >= x(p.precio) && x(q.precio) - x(p.precio) < 18 && Math.abs(q.fia - p.fia) < 7);
    return `<p class="eje">Índice de fiabilidad (sobre 100)</p>
      <div class="plano" role="group" aria-label="Generaciones por precio y fiabilidad">
      ${[60, 80, 100].map(v => `<i style="--y:${y(v)}%"><span>${v}</span></i>`).join('')}
      ${[20, 50, 100, 200].filter(v => v * 1000 > min && v * 1000 < max).map(v => `<u style="--x:${x(v * 1000)}%">${v}k</u>`).join('')}
      ${pts.map(p => `<button type="button" data-g="${esc(p.corto)}"${izq(p) ? ' class="izq"' : ''} style="--x:${x(p.precio)}%;--y:${y(p.fia)}%" aria-label="${esc(p.nombre)}: fiabilidad ${p.fia} de 100, ${p.precio.toLocaleString('es-ES')} €"><span aria-hidden="true">${esc(p.corto)}</span></button>`).join('')}
      </div><p class="eje">${esc(elige.dataset.eje)}, en miles de euros</p>`;
  }

  function barras(fs) {
    const max = Math.max(...fs.flatMap(f => [f.nuevo || 0, f.precio || 0]));
    const w = v => v ? `<i style="--w:${100 * v / max}%"></i>` : '';
    return `<p class="leyenda"><span>Precio de lanzamiento</span><span class="hoy">Mediana hoy en anuncios</span></p>
      <div class="opciones">${fs.map(f => `<button type="button" data-g="${esc(f.corto)}"><b>${esc(f.nombre)}</b>${w(f.nuevo)}${w(f.precio)}</button>`).join('')}</div>`;
  }

  const comparables = filas.filter(f => f.fia && f.precio);
  mapa.innerHTML = comparables.length >= 3 ? plano(comparables) : barras(filas);
  const botones = [...mapa.querySelectorAll('button')];
  const pulsa = b => { marca(botones, b); detalle(filas.find(f => f.corto === b.dataset.g)); };
  botones.forEach(b => b.addEventListener('click', () => pulsa(b)));
  pulsa(botones.find(b => b.dataset.g === elige.dataset.destacada) || botones[0]);
  elige.hidden = false;

  // --- Vistas de la foto y sección activa en el menú fijo ---
  $$('.vistas button').forEach((b, i, todos) => b.addEventListener('click', () => {
    marca(todos, b);
    $$('.cabeza .foto img').forEach((f, j) => f.classList.toggle('on', i === j));
  }));
  const ver = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) $$('.saltos a').forEach(a => {
      if (a.getAttribute('href') === '#' + e.target.id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
  }), { rootMargin: '-30% 0px -65%' });
  $$('main section[id]').forEach(s => ver.observe(s));

  // --- Noticias: archivo editorial etiquetado por modelo; si falla, tarjetas de /porsche/tendencias ---
  const lista = $('#lista-noticias'), modelo = document.body.dataset.newsModel;
  const claves = document.body.dataset.newsKeywords.toLowerCase().split(',').map(k => k.trim()).filter(Boolean);
  const fecha = iso => {
    const d = new Date(iso);
    return isNaN(d) ? '' : d.toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' });
  };
  async function editorial() {
    const r = await fetch('/porsche/tendencias-editorial.json');
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const items = (await r.json()).filter(i => (i.models || []).includes(modelo))
      .sort((a, b) => new Date(b.published) - new Date(a.published)).slice(0, 3);
    if (items.length) $('#ver-noticias').href = '/porsche/tendencias?modelo=' + encodeURIComponent(modelo);
    return items.map(i => `<li><time datetime="${esc(i.published)}">${esc([i.source, fecha(i.published)].filter(Boolean).join(', '))}</time>
      <h3><a href="${esc(i.url)}" target="_blank" rel="noopener">${esc(i.headline)}</a></h3><p>${esc(i.excerpt)}</p>
      ${i.impact ? `<p><b>Nuestra lectura:</b> ${esc(i.impact)}</p>` : ''}</li>`);
  }
  async function tarjetas() {
    const r = await fetch('/porsche/tendencias');
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
    const t = (c, s) => { const e = c.querySelector(s); return esc(e ? e.textContent : ''); };
    return [...doc.querySelectorAll('#news-container .news-card')]
      .filter(c => claves.some(k => c.textContent.toLowerCase().includes(k))).slice(0, 3)
      .map(c => `<li><time>${t(c, '.source')}</time><h3>${t(c, 'h3')}</h3><p>${t(c, '.excerpt')}</p></li>`);
  }
  (async () => {
    let items = await editorial().catch(() => []);
    if (!items.length) items = await tarjetas().catch(() => []);
    lista.innerHTML = items.join('') || '<li><p>Por ahora no hay noticias específicas sobre este modelo.</p></li>';
  })();
})();
