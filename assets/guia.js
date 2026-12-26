/* Comportamiento común de las guías: plazos caducados, filtros de tabla y lectura de gráficos. */
(function () {
    // Avisa si un plazo citado ya ha pasado, por si la página aún no se ha revisado
    document.querySelectorAll('[data-caduca]').forEach(function (el) {
        if (new Date() > new Date(el.dataset.caduca + 'T23:59:59')) {
            var s = document.createElement('small');
            s.textContent = 'Este plazo ya ha pasado: comprueba si hay prórroga en la fuente.';
            el.appendChild(s);
        }
    });
    // <div class="filtro" data-filtra="id-tabla"> con radios; las filas llevan data-g="valor"
    document.querySelectorAll('[data-filtra]').forEach(function (f) {
        var filas = document.querySelectorAll('#' + f.dataset.filtra + ' tbody tr');
        f.addEventListener('change', function (ev) {
            filas.forEach(function (r) { r.hidden = ev.target.value !== '' && r.dataset.g !== ev.target.value; });
        });
    });
    // Gráficos de líneas: <figure class="graf" data-puntos='{"x":[...],"l":[...],"s":[["Nombre",[...]]],"u":" €"}'>
    document.querySelectorAll('.graf[data-puntos]').forEach(function (g) {
        var d = JSON.parse(g.dataset.puntos), svg = g.querySelector('svg'), tip = g.querySelector('.graf-tip'), cur = g.querySelector('.cursor');
        var i = d.x.length - 1;
        function pinta(n) {
            i = Math.max(0, Math.min(d.x.length - 1, n));
            cur.setAttribute('x1', d.x[i]); cur.setAttribute('x2', d.x[i]); cur.style.opacity = 1;
            tip.textContent = d.l[i] + ' · ' + d.s.map(function (s) { return s[0] + ' ' + s[1][i].toLocaleString('es-ES') + d.u; }).join(' · ');
            tip.hidden = false;
            var k = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width, x = d.x[i] * k;
            tip.style.left = Math.max(0, Math.min(x - tip.offsetWidth / 2, svg.getBoundingClientRect().width - tip.offsetWidth)) + 'px';
            tip.style.top = '0px';
        }
        svg.parentNode.scrollLeft = 1e4; // en móvil, empezar por lo más reciente
        function quita() { tip.hidden = true; cur.style.opacity = 0; }
        svg.addEventListener('pointermove', function (ev) {
            var r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) * svg.viewBox.baseVal.width / r.width, m = 0;
            d.x.forEach(function (v, n) { if (Math.abs(v - x) < Math.abs(d.x[m] - x)) m = n; });
            pinta(m);
        });
        svg.addEventListener('pointerleave', quita);
        svg.addEventListener('focus', function () { pinta(i); });
        svg.addEventListener('blur', quita);
        svg.addEventListener('keydown', function (ev) {
            if (ev.key === 'ArrowLeft') { pinta(i - 1); ev.preventDefault(); }
            if (ev.key === 'ArrowRight') { pinta(i + 1); ev.preventDefault(); }
        });
    });
    window.eur = function (v) { return Math.round(v).toLocaleString('es-ES', { useGrouping: 'always' }) + ' €'; };
})();
