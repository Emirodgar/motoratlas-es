// Buscador por presupuesto. Los precios salen de las filas de la tabla, que genera scripts/genera_home.py
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const eur = n => n.toLocaleString('es-ES', { useGrouping: 'always' }) + '\u00a0€';
  const filas = $$('.precios tbody tr'), presu = $('#presu'), portada = $('.portada'), tabla = $('.precios');
  const flecha = $('.herr li svg').outerHTML;
  const min = +tabla.dataset.min, max = +tabla.dataset.max;

  function pinta() {
    const v = +presu.value;
    $('#valor').textContent = $('#valor2').textContent = eur(v);
    presu.style.setProperty('--lleno', (v - presu.min) / (presu.max - presu.min) * 100 + '%');
    presu.setAttribute('aria-valuetext', eur(v));
    tabla.style.setProperty('--tope', Math.log(v / min) / Math.log(max / min) * 100 + '%');
    filas.forEach(f => f.classList.toggle('fuera', +f.dataset.precio > v));
    const dentro = filas.filter(f => +f.dataset.precio <= v);
    // Con menos de 10 anuncios la mediana baila demasiado para recomendarla
    const top = dentro.filter(f => +f.dataset.n >= 10).slice(-3).reverse();
    $('#cuantas').textContent = !top.length ? 'Con este presupuesto no hay ninguna generación con anuncios suficientes.'
      : dentro.length === 1 ? 'Una generación tiene su precio mediano dentro. Es esta:'
      : `${dentro.length} de ${filas.length} generaciones tienen su precio mediano dentro. Las más cercanas:`;
    $('#encajan').innerHTML = top.map(f => {
      const a = f.querySelector('a');
      return `<li><a href="${a.getAttribute('href')}"><span>${a.textContent}</span><b>${eur(+f.dataset.precio)}</b>${flecha}</a></li>`;
    }).join('');
    if (!top.length || portada.dataset.modelo === top[0].dataset.modelo) return;
    portada.dataset.modelo = top[0].dataset.modelo;
    $$('.foto img').forEach(i => {
      const on = i.dataset.foto === portada.dataset.modelo;
      i.classList.toggle('on', on);
      if (on) $('#pie').textContent = 'En la foto, ' + i.dataset.pie;
    });
  }
  presu.addEventListener('input', pinta);
  pinta(); // el navegador puede restaurar otro valor al volver atrás

  $$('.filtros button').forEach((b, i, todos) => b.addEventListener('click', () => {
    todos.forEach(x => x.setAttribute('aria-pressed', x === b));
    filas.forEach(f => { f.hidden = !!b.dataset.f && f.dataset.modelo !== b.dataset.f; });
  }));
})();
