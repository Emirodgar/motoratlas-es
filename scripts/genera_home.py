"""Genera /index.html (portada) y los datos que usan las fichas de modelo (_data/*.json)
a partir de los precios de anuncios, las opiniones de propietarios y el coste real.
Ejecutar tras actualizar los precios (y después de prerender_porsche.py)."""
import json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
MIN_ANUNCIOS = 10          # por debajo, la mediana es solo orientativa
PRESUPUESTO = 70000        # valor inicial del buscador
ESCALA = (10000, 280000)   # extremos de la escala logarítmica de precios

# id de serie -> nombre, modelo (color y filtro), guía de segunda mano
SERIES = {
    '911-g': ('911 clásico (G)', '911', '911'), '911-964': ('911 (964)', '911', '911'),
    '993': ('911 (993)', '911', '911'), '911-996': ('911 (996)', '911', '911'),
    '911-997-1': ('911 (997.1)', '911', '911'), '911-997-2': ('911 (997.2)', '911', '911'),
    '911-991': ('911 (991.1)', '911', '911'), '911-991-2': ('911 (991.2)', '911', '911'),
    '911-992': ('911 (992)', '911', '911'),
    'boxster-986': ('Boxster (986)', '718', 'boxster'), 'boxster-987-1': ('Boxster (987.1)', '718', 'boxster'),
    'boxster-987-2': ('Boxster (987.2)', '718', 'boxster'), 'boxster-981': ('Boxster (981)', '718', 'boxster'),
    'boxster-718': ('718 Boxster', '718', 'boxster'),
    'cayman-987-1': ('Cayman (987.1)', '718', 'cayman'), 'cayman-987-2': ('Cayman (987.2)', '718', 'cayman'),
    'cayman-981': ('Cayman (981)', '718', 'cayman'), 'cayman-718': ('718 Cayman', '718', 'cayman'),
    'cayenne-955': ('Cayenne (955/957)', 'cayenne', 'cayenne'), 'cayenne-958': ('Cayenne (958)', 'cayenne', 'cayenne'),
    'cayenne-e3': ('Cayenne (E3)', 'cayenne', 'cayenne'), 'cayenne-e3-2': ('Cayenne (E3 restyling)', 'cayenne', 'cayenne'),
    'macan-95b': ('Macan (95B)', 'macan', 'macan'), 'macan-restyling': ('Macan (95B restyling)', 'macan', 'macan'),
    'macan-ev': ('Macan eléctrico', 'macan', 'macan'),
    'panamera-970': ('Panamera (970)', 'panamera', 'panamera'), 'panamera-971': ('Panamera (971)', 'panamera', 'panamera'),
    'taycan-j1': ('Taycan (J1)', 'taycan', 'taycan'),
}
# modelo, foto, nombre, qué se ve en la foto
MODELOS = [('911', '9112', '911', '911 (992)'), ('718', '718', '718', '718 Cayman'),
           ('macan', 'macan', 'Macan', 'Macan (95B restyling)'), ('cayenne', 'cayenne', 'Cayenne', 'Cayenne (E3)'),
           ('panamera', 'panamera2', 'Panamera', 'Panamera (971)'), ('taycan', 'taycan', 'Taycan', 'Taycan (J1)')]
FLECHA = ('<svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5"/></svg>')


def lee(ruta): return json.loads((ROOT / ruta).read_text(encoding='utf-8'))
def eur(v): return f'{v:,.0f}'.replace(',', '.') + '&nbsp;€'
def pos(v): return f'{100 * math.log(v / ESCALA[0]) / math.log(ESCALA[1] / ESCALA[0]):.2f}%'


d = lee('porsche/precios-anuncios.json')
if set(d['series']) != set(SERIES):
    raise SystemExit(f"Series sin nombre en genera_home.py o sin datos: {sorted(set(d['series']) ^ set(SERIES))}")
hoy = {k: s[-1] for k, s in d['series'].items()}
ultimo = hoy['911-992']['mes']
y, m = map(int, ultimo.split('-'))
orden = sorted(SERIES, key=lambda k: hoy[k]['precio'])


def variacion(k):
    s = d['series'][k]
    if len(s) < 2 or min(s[-1]['n'], s[-2]['n']) < MIN_ANUNCIOS:
        return '<span title="Muy pocos anuncios para comparar">pocos</span>'
    v = (s[-1]['precio'] / s[-2]['precio'] - 1) * 100
    signo = '+' if v > 0.05 else ('−' if v < -0.05 else '')
    return f'{signo}{abs(v):.1f}&nbsp;%'.replace('.', ',')


def fila(k):
    nombre, modelo, guia = SERIES[k]
    s = hoy[k]
    a, b, med = (math.log(s[q]) for q in ('p25', 'p75', 'precio'))
    marca = 100 * (med - a) / (b - a) if b > a else 50
    return (f'<tr data-serie="{k}" data-modelo="{modelo}" data-precio="{s["precio"]}" data-n="{s["n"]}">'
            f'<th scope="row"><a href="/porsche/{guia}-segunda-mano">{nombre}</a></th>'
            f'<td class="rango"><span class="barra" title="La mitad central de los anuncios: de {eur(s["p25"])} a {eur(s["p75"])}">'
            f'<i style="--a:{pos(s["p25"])};--b:{pos(s["p75"])};--m:{marca:.1f}%"></i></span></td>'
            f'<td class="med">{eur(s["precio"])}</td><td class="n">{s["n"]}</td><td class="var">{variacion(k)}</td></tr>')


dentro = [k for k in orden if hoy[k]['precio'] <= PRESUPUESTO]
cerca = [k for k in dentro if hoy[k]['n'] >= MIN_ANUNCIOS][-3:][::-1]
activo = SERIES[cerca[0]][1]
desde = {mod: min(hoy[k]['precio'] for k in SERIES if SERIES[k][1] == mod and hoy[k]['n'] >= MIN_ANUNCIOS)
         for mod, *_ in MODELOS}

valores = {
    'CABECERA': (ROOT / '_includes/cabecera.html').read_text(encoding='utf-8').strip(),
    'PIE_PAGINA': (ROOT / '_includes/pie.html').read_text(encoding='utf-8').strip(),
    'MODELO': activo,
    'PRESU': str(PRESUPUESTO), 'PRESU_T': eur(PRESUPUESTO),
    'ANUNCIOS': eur(sum(s['n'] for s in hoy.values())).split('&')[0],
    'GENS': str(len(SERIES)),
    'MES': f'{MESES[m - 1]} de {y}', 'PREV': MESES[(m - 2) % 12][:3] + '.', 'FUENTE': d['fuente'],
    'MIN': str(ESCALA[0]), 'MAX': str(ESCALA[1]),
    'ESCALA': ''.join(f'<span style="--x:{pos(t * 1000)}">{t}k</span>' for t in (20, 50, 100, 200)),
    'FILAS': '\n'.join(map(fila, orden)),
    'CUANTAS': f'{len(dentro)} de {len(SERIES)} generaciones tienen su precio mediano dentro. Las más cercanas:',
    'ENCAJAN': ''.join(f'<li><a href="/porsche/{SERIES[k][2]}-segunda-mano"><span>{SERIES[k][0]}</span>'
                       f'<b>{eur(hoy[k]["precio"])}</b>{FLECHA}</a></li>' for k in cerca),
    'FOTOS': ''.join(f'<img src="/img/modelo/{f}.jfif" alt="" data-foto="{mod}" data-pie="{pie}" width="1200" height="670"'
                     f'{" class=on" if mod == activo else " loading=lazy"}>' for mod, f, _, pie in MODELOS),
    'PIE': next(pie for mod, _, _, pie in MODELOS if mod == activo),
    'FILTROS': '<button type="button" data-f="" aria-pressed="true">Todos</button>' + ''.join(
        f'<button type="button" data-f="{mod}" data-modelo="{mod}" aria-pressed="false"><i></i>'
        f'{"718, Boxster y Cayman" if mod == "718" else n}</button>' for mod, _, n, _ in MODELOS),
    'MODELOS': '\n'.join(f'<li><a href="/porsche/modelos/{mod}" data-modelo="{mod}"><div><img src="/img/modelo/{f}.jfif" '
                         f'alt="Porsche {n}" width="1200" height="670" loading="lazy"></div>'
                         f'<p><b>{n}</b><span>desde {eur(desde[mod])}</span></p></a></li>' for mod, f, n, _ in MODELOS),
}
tpl = (ROOT / 'scripts/home.plantilla.html').read_text(encoding='utf-8')
out = re.sub(r'@@(\w+)@@', lambda x: valores[x[1]], tpl)
(ROOT / 'index.html').write_text(out, encoding='utf-8')

# --- Datos de las fichas de modelo: Jekyll los lee como site.data.<nombre> ---
opiniones = {x['id']: {'pct': x['pct_positive'], 'usuarios': x['users'], 'nombre': x['label']}
             for x in lee('porsche/analisis-reddit.json')['models']}


def numero(t): return int(re.sub(r'[^\d-]', '', t))


costes = {}
for f in lee('datos/porsche/coste-real-tco.json')['filas']:
    partidas = [('Pérdida de valor', 'Depreciación'), ('Energía', 'Combustible / Electricidad'), ('Seguro', 'Seguro'),
                ('Mantenimiento', 'Mantenimiento'), ('Consumibles', 'Consumibles')]
    vals = sorted(((n, numero(f[c])) for n, c in partidas), key=lambda x: -x[1])
    if vals[-1][1] < 0:
        continue  # los que se revalorizan no se pueden pintar como barras de gasto
    costes[f['Modelo']] = {'total': eur(numero(f['COSTE TOTAL (5 AÑOS)'])),
                           'partidas': [{'nombre': n, 'texto': eur(v), 'ancho': round(100 * v / vals[0][1], 1)} for n, v in vals]}
datos = {
    'anuncios': {'mes': valores['MES'], 'fuente': d['fuente'],
                 'series': {k: {'precio': s['precio'], 'texto': eur(s['precio']), 'n': s['n']} for k, s in hoy.items()}},
    'opiniones': opiniones, 'costes': costes,
}
(ROOT / '_data').mkdir(exist_ok=True)
for nombre, v in datos.items():
    (ROOT / f'_data/{nombre}.json').write_text(json.dumps(v, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('index.html y _data generados:', ultimo, valores['ANUNCIOS'], 'anuncios')
