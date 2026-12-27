// Menú de la cabecera y año del pie, comunes a las páginas del nuevo diseño
(() => {
  const abre = document.querySelector('.abre'), menu = document.querySelector('#menu');
  const cierra = () => {
    menu.classList.remove('abierto');
    abre.setAttribute('aria-expanded', 'false');
    menu.querySelectorAll('details').forEach(d => { d.open = false; });
  };
  abre.addEventListener('click', () => abre.setAttribute('aria-expanded', menu.classList.toggle('abierto')));
  document.addEventListener('click', e => { if (!e.target.closest('.cab')) cierra(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') cierra(); });
  // El atributo name de <details> ya cierra el otro en navegadores recientes; esto cubre el resto
  menu.querySelectorAll('details').forEach((d, i, todos) => d.addEventListener('toggle', () => {
    if (d.open) todos.forEach(o => { if (o !== d) o.open = false; });
  }));
  document.querySelector('.anio').textContent = new Date().getFullYear();
})();
