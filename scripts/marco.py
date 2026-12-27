#!/usr/bin/env python3
"""Cabecera, subnavegación y pie comunes, tomados de _includes/.

Las páginas con front matter los cargan con {% include %}. Las estáticas (sin front matter)
los llevan copiados entre marcas <!-- marco:x -->. Tras cambiar _includes/, ejecuta:

    python scripts/marco.py            # actualiza todas las páginas estáticas
    python scripts/marco.py --check    # solo avisa si alguna está desfasada
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INC = ROOT / '_includes'
FUENTE = '<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800&display=swap" rel="stylesheet">'
MODELOS = ('911', '718', 'macan', 'cayenne', 'panamera', 'taycan')


def _lee(nombre):
    s = (INC / nombre).read_text(encoding='utf-8')
    return re.sub(r'\n\s*\n', '\n', s).strip()


def _marca(nombre, html):
    return f'<!-- marco:{nombre} -->\n{html}\n<!-- /marco:{nombre} -->'


def cabecera():
    return _marca('cabecera', _lee('cabecera.html'))


def subnav(actual=''):
    s = re.sub(r'\{% if include\.actual == "(\w+)" %\}(.*?)\{% endif %\}',
               lambda m: m[2] if m[1] == actual else '', _lee('subnav.html'))
    return _marca('subnav', s)


def pie():
    return _marca('pie', _lee('pie.html') + '\n<script src="/assets/base.js" defer></script>')


def seccion(ruta):
    """Apartado de la subnavegación que corresponde a una página de porsche/."""
    n = ruta.split('/', 1)[1]
    if n == 'index.html':
        return 'porsche'
    for k in ('modelos', 'precios', 'tendencias', 'concesionarios', 'blog'):
        if n.startswith(k):
            return k
    return 'analisis' if n == 'analisis.html' else ''


def modelo(ruta):
    """Color de la página: el del modelo si trata de uno; amarillo en las guías generales; azul en el resto."""
    n = ruta.rsplit('/', 1)[-1]
    n = {'boxster-segunda-mano.html': '718', 'cayman-segunda-mano.html': '718'}.get(n, n)
    for m in MODELOS:
        if n.startswith(m):
            return m
    return '911' if ruta.startswith('porsche/') or ruta == '404.html' else '718'


def aplica(s, ruta):
    for nombre, html in (('cabecera', cabecera()), ('subnav', subnav(seccion(ruta)) if '/' in ruta else ''), ('pie', pie())):
        s = re.sub(rf'<!-- marco:{nombre} -->.*?<!-- /marco:{nombre} -->', lambda m: html, s, flags=re.S)
    return s


if __name__ == '__main__':
    desfasadas = []
    for p in sorted([*ROOT.glob('*.html'), *ROOT.glob('porsche/**/*.html')]):
        ruta = p.relative_to(ROOT).as_posix()
        crudo = p.read_bytes().decode('utf-8')
        if '<!-- marco:' not in crudo:
            continue
        nuevo = aplica(crudo.replace('\r\n', '\n'), ruta)
        if '\r\n' in crudo:
            nuevo = nuevo.replace('\n', '\r\n')
        if nuevo != crudo:
            desfasadas.append(ruta)
            if '--check' not in sys.argv:
                p.write_bytes(nuevo.encode('utf-8'))
    print(len(desfasadas), 'páginas', 'desfasadas' if '--check' in sys.argv else 'actualizadas', *desfasadas[:10])
    sys.exit(bool(desfasadas) and '--check' in sys.argv)
