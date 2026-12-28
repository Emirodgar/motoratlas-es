/* Lo inyecta scripts/prerender_porsche.py en su servidor temporal; nunca se publica.
   Cada función devuelve el HTML de un bloque <!-- estatico:ID --> ... <!-- /estatico:ID -->
   con los datos que en la página solo aparecen al interactuar (otra generación, otro modelo…). */
(function () {
    const $ = id => document.getElementById(id);
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const txt = id => $(id).textContent.trim();
    const eur = n => Math.round(n).toLocaleString('es-ES', { useGrouping: 'always' }) + ' €';
    const json = url => fetch(url).then(r => { if (!r.ok) throw new Error(url); return r.json(); });
    const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
    const mes = m => MESES[+m.slice(5, 7) - 1] + ' ' + m.slice(0, 4);
    const fecha = iso => new Date(iso + 'T12:00:00').toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' });
    const nombre = s => esc(s.replace(/\s+\)/g, ')'));
    // filas: listas de HTML ya escapado; la primera celda es la cabecera de la fila
    const tabla = (titulo, cab, filas) => '<div class="chart-data-scroll"><table>\n<caption>' + titulo + '</caption>\n<thead><tr>' +
        cab.map(c => '<th scope="col">' + c + '</th>').join('') + '</tr></thead>\n<tbody>\n' +
        filas.map(f => '<tr>' + f.map((c, i) => i ? '<td>' + String(c).replace(/ €/g, '\u00a0€') + '</td>' : '<th scope="row">' + c + '</th>').join('') + '</tr>').join('\n') + '\n</tbody></table></div>';
    const plegable = (resumen, cuerpo) => '<details class="chart-data">\n<summary>' + resumen + '</summary>\n' + cuerpo + '\n</details>';
    const elige = (sel, valor) => { sel.value = valor; sel.dispatchEvent(new Event('change', { bubbles: true })); };
    const opciones = id => [...$(id).options].filter(o => o.value !== '');

    window.__bloques = {
        checklist() {
            const lista = (t, a) => a.length ? '<p><strong>' + t + '</strong></p>\n<ul>' + a.map(x => '<li>' + esc(x) + '</li>').join('') + '</ul>\n' : '';
            return Object.entries(inspectionData).map(([modelo, gens]) => plegable('Qué revisar en un Porsche ' + esc(modelo) + ' usado',
                Object.entries(gens).map(([g, d]) => '<h3>' + esc(modelo) + ' ' + nombre(g) + '</h3>\n' +
                    lista('Puntos críticos', d.critical) + lista('Problemas comunes', d.common)).join(''))).join('\n');
        },
        asistente() {
            const motor = { combustion: 'gasolina', electrico: 'eléctrico', hibrido_electrico: 'híbrido enchufable' };
            return tabla('Encaje de cada modelo según el uso, de 0 a 10', ['Modelo', 'Plazas', 'Motor', 'Nuevo desde', 'Circuito', 'Viajes', 'Día a día', 'Familia', 'En qué destaca'],
                models.map(m => ['<a href="/porsche/modelos/' + m.modeloSlug + '">' + esc(m.name) + '</a>', m.seats, m.engines.map(e => motor[e]).join(', '), eur(m.newRange[0]),
                    m.scores.circuito, m.scores.viajes, m.scores.dia_a_dia, m.scores.familia, esc(m.blurb)]));
        },
        dimensiones() {
            const m = v => (v / 1000).toFixed(2).replace('.', ',') + ' m';
            return tabla('Medidas, peso y maletero de cada Porsche', ['Modelo', 'Longitud', 'Anchura', 'Altura', 'Batalla', 'Peso', 'Maletero'],
                Object.values(carData).map(({ name, dims: d }) => [nombre(name), m(d.length), m(d.width), m(d.height), m(d.wheelbase), d.weight.toLocaleString('es-ES') + ' kg', d.boot + ' l']));
        },
        caracter() {
            return tabla('Carácter de cada modelo, de 0 a 10', ['Modelo'].concat(personalityData.labels.map(esc)),
                Object.values(personalityData.models).map(m => [esc(m.name)].concat(m.scores)));
        },
        financiacion() {
            const v = id => +$(id).value, filas = opciones('model-select').map(o => {
                elige($('model-select'), o.value);
                return [esc(o.textContent.replace(/ \([\d.]+ €\)$/, '')), eur(+o.value), txt('result-monthly'), txt('result-interest'), txt('result-total')];
            });
            return tabla('Cuota de cada Porsche con ' + eur(v('downpayment-input')) + ' de entrada, ' + $('term-select').value + ' meses, un TIN del ' +
                v('tin-input').toLocaleString('es-ES') + ' % y ' + (v('balloon-input') ? 'una cuota final de ' + eur(v('balloon-input')) : 'sin cuota final'),
                ['Modelo', 'Precio nuevo', 'Cuota al mes', 'Intereses', 'Total pagado'], filas);
        },
        importacion() {
            return tabla('Emisiones, tramo del impuesto de matriculación y precio en España', ['Modelo', 'CO₂ (WLTP)', 'Impuesto de matriculación', 'Precio nuevo en España'],
                opciones('model-select').map(o => {
                    elige($('model-select'), o.value);
                    const m = referenceModels[+o.value];
                    return [esc(m.label), m.co2 + ' g/km', txt('bracket-note').match(/: ([\d,]+%)/)[1].replace('%', ' %'), eur(m.spainPrice)];
                }));
        },
        vender() {
            const filas = opciones('model-select').map(o => {
                elige($('model-select'), o.value);
                const n = +txt('line-n'), r = txt('trend-detail').match(/entre (.+?) y (.+?)\.$/);
                return [esc(o.textContent), txt('line-now'), n < 10 || !r ? 'Muy pocos anuncios' : r[1] + ' a ' + r[2], n,
                    txt('verdict-note').replace(/^Compara tu coche con anuncios.*/, '–')];
            });
            return tabla('Precio que se pide por cada Porsche usado (' + txt('label-now').replace('Mediana en ', '') + ')',
                ['Modelo', 'Precio mediano', 'La mitad de los anuncios', 'Anuncios', 'Consejo al vender'], filas);
        },
        async anuncios() {
            const { series } = await json('/porsche/precios-anuncios.json'), ops = opciones('anuncios-modelo');
            const meses = [...new Set(ops.flatMap(o => series[o.value].map(p => p.mes)))].sort().slice(-12);
            return plegable('Ver el precio mediano de cada generación, mes a mes', tabla('Precio mediano de anuncio por generación (* menos de 5 anuncios)', ['Generación'].concat(meses.map(mes)),
                ops.map(o => [esc(o.textContent)].concat(meses.map(m => { const p = series[o.value].find(x => x.mes === m); return p ? eur(p.precio) + (p.n < 5 ? '*' : '') : '–'; })))));
        },
        async menciones() {
            const tono = { positive: 'Positivo', negative: 'Negativo', neutral: 'Neutro' };
            const d = (await json('/porsche/menciones-historico.json')).slice().reverse();
            return plegable('Ver las ' + d.length + ' menciones en una tabla', tabla('Histórico de menciones de Porsche en la prensa', ['Fecha', 'Medio', 'Tono', 'Mención'],
                d.map(m => [fecha(m.date), '<a href="' + esc(m.url) + '" target="_blank" rel="noopener">' + esc(m.source) + '</a>', tono[m.sentiment] || 'Neutro', esc(m.text)])));
        },
        async opiniones() {
            const d = await json('/porsche/analisis-reddit.json');
            const lista = a => a.map(x => esc(d.aspects_es[x.aspect] || x.aspect) + ' (' + Math.round(x.users) + ')').join(', ') || 'Sin suficientes menciones';
            return tabla('Lo que más valoran y de lo que más se quejan los propietarios (entre paréntesis, usuarios que lo mencionan)', ['Modelo', 'Usuarios', '% positivo', 'Valoran', 'Se quejan de'],
                d.models.filter(m => m.confidence !== 'insuficiente').map(m => [esc(m.label), m.users, m.pct_positive == null ? '–' : m.pct_positive + ' %', lista(m.pros), lista(m.cons)]));
        }
    };
})();
