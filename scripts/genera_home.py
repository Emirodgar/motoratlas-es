"""Genera /index.html (home del portal) con la tabla de precios medianos de
porsche/precios-anuncios.json. Ejecutar tras actualizar los precios."""
import json, pathlib
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((ROOT / 'porsche/precios-anuncios.json').read_text(encoding='utf-8'))
FILAS = [('911-992', '911 (992)'), ('911-991-2', '911 (991.2)'), ('911-996', '911 (996)'),
         ('cayman-718', '718 Cayman'), ('macan-restyling', 'Macan (95B restyling)'),
         ('macan-ev', 'Macan eléctrico'), ('cayenne-e3', 'Cayenne (E3)'),
         ('panamera-971', 'Panamera (971)'), ('taycan-j1', 'Taycan (J1)')]
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()

def eur(v): return f'{v:,.0f}'.replace(',', '.') + '&nbsp;€'

ultimo = d['series']['911-992'][-1]['mes']
y, m = map(int, ultimo.split('-'))
prev = MESES[(m - 2) % 12][:3] + '.'
filas = []
for k, nombre in FILAS:
    s = d['series'][k]; a, b = s[-2], s[-1]
    v = (b['precio'] - a['precio']) / a['precio'] * 100
    cls = 'sube' if v > 0.05 else ('baja' if v < -0.05 else 'igual')
    signo = '+' if v > 0.05 else ('−' if v < -0.05 else '±')
    filas.append(f'''            <tr data-serie="{k}">
                <th scope="row">{nombre}</th>
                <td class="num">{eur(b['precio'])}</td>
                <td class="num n">{b['n']}</td>
                <td class="num var {cls}">{signo}{abs(v):.1f}&nbsp;%</td>
            </tr>''')
total = sum(s[-1]['n'] for s in d['series'].values())
gens = len(d['series'])

tpl = (ROOT / 'scripts/home.plantilla.html').read_text(encoding='utf-8')
out = (tpl.replace('@@FILAS@@', '\n'.join(filas))
          .replace('@@MES@@', f'{MESES[m-1]} de {y}')
          .replace('@@PREV@@', prev)
          .replace('@@FUENTE@@', d['fuente'])
          .replace('@@ANUNCIOS@@', f'{total:,}'.replace(',', '.'))
          .replace('@@GENS@@', str(gens))
          .replace('@@HOY@@', date.today().isoformat()))
(ROOT / 'index.html').write_text(out, encoding='utf-8')
print('index.html generado:', ultimo, total, 'anuncios')
