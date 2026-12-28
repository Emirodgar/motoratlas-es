#!/usr/bin/env python3
"""Genera llms.txt, llms-full.txt y feed.xml (Atom) de motoratlas.es.

  llms.txt       índice con una línea por página (front matter de blog/*.md y fichas de modelo).
  llms-full.txt  el texto completo de las fichas de modelo y de los artículos, en un solo archivo.
  feed.xml       los artículos del blog con fecha real.

Uso:  python scripts/llms_y_feed.py
"""
import datetime
import glob
import html
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = 'https://motoratlas.es'
DESC = ('Guía independiente en español para comprar y mantener un Porsche en España: modelos, fiabilidad, costes, '
        'precios de segunda mano, concesionarios oficiales y comparativas. También herramientas para comprar cualquier coche: '
        'selector de motor y de eléctricos, ayudas, gastos, seguros y contrato de compraventa. Idioma: español.')
GUIAS = ['que-coche-me-compro', 'que-coche-electrico-comprar', 'ayudas-coche', 'gastos-coche', 'seguros-coche', 'contrato-compraventa-coche', 'porsche/modificaciones']

APPS = ['asistente', 'comparador', 'comparativa-visual', 'precio-segunda-mano', 'precios', 'coste-real', 'fallos', 'checklist-inspecciones-segunda-mano',
        'analisis', 'analisis-compra', 'financiacion', 'comprar-renting-leasing', 'importacion-alemania', 'garantia-porsche-approved',
        'como-vender-tu-porsche', 'menciones', 'noticias']


def front(path):
    """Devuelve el front matter de un archivo como dict de cadenas (solo claves de primer nivel)."""
    txt = open(path, encoding='utf-8').read()
    m = re.match(r'---\r?\n(.*?)\r?\n---', txt, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k = re.match(r'^([A-Za-z_]+):\s*(.*)$', line)
        if k:
            out[k.group(1)] = k.group(2).strip().strip('"\'')
    return out


def posts():
    rows = []
    for f in glob.glob(os.path.join(ROOT, 'blog', '*.md')):
        fm = front(f)
        if fm.get('feed') != '1' or not fm.get('permalink'):
            continue
        rows.append({'title': fm['title'], 'desc': fm.get('description', ''), 'date': fm.get('date', ''),
                     'url': f"{SITE}/{fm['permalink'].strip('/')}", 'tema': fm.get('folder', '')})
    return sorted(rows, key=lambda r: r['date'], reverse=True)


def models():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'porsche', 'modelos', '*.html'))):
        fm = front(f)
        rows.append({'title': fm.get('model_name', os.path.basename(f)[:-5]), 'desc': fm.get('description', ''),
                     'url': f"{SITE}/porsche/modelos/{os.path.basename(f)[:-5]}"})
    return rows


def guias(rutas=GUIAS):
    """Título y descripción de páginas HTML sin front matter."""
    rows = []
    for r in rutas:
        s = open(os.path.join(ROOT, *r.split('/')) + '.html', encoding='utf-8').read()
        t = re.search(r'<title>(.*?)(?: \| MotorAtlas)?</title>', s).group(1)
        d = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
        rows.append({'title': html.unescape(t), 'desc': html.unescape(d), 'url': f'{SITE}/{r}'})
    return rows


def dealers():
    return len(glob.glob(os.path.join(ROOT, 'porsche', 'concesionarios', '*.html')))


def llms():
    ps, ms = posts(), models()
    out = ['# MotorAtlas', '', '> ' + DESC, '', '## Herramientas para comprar coche']
    out += [f"- [{g['title']}]({g['url']}): {g['desc']}" for g in guias()]
    out += ['', '## Herramientas y datos sobre Porsche']
    out += [f"- [{g['title']}]({g['url']}): {g['desc']}" for g in guias('porsche/' + a for a in APPS)]
    out += ['', '## Modelos Porsche']
    out += [f"- [{m['title']}]({m['url']}): {m['desc']}" for m in ms]
    out += ['', '## Guías y artículos']
    out += [f"- [{p['title']}]({p['url']}): {p['desc']}" for p in ps]
    out += ['', '## Guía Porsche (' + SITE + '/porsche/)',
            f'- [Concesionarios oficiales Porsche]({SITE}/porsche/concesionarios): {dealers()} centros con dirección, teléfono y valoración media en Google',
            f'- [Comparativas]({SITE}/porsche/comparativas): Porsche frente a sus rivales directos',
            f'- [Tendencias semanales]({SITE}/porsche/tendencias): resumen semanal de noticias sobre la marca']
    out += ['', '## Contexto', '- Sitemap: ' + SITE + '/sitemap.xml',
            '- Contenido completo en un solo archivo de texto: ' + SITE + '/llms-full.txt',
            '- Novedades (artículos con fecha): ' + SITE + '/feed.xml', '']
    return '\n'.join(out)


def llms_full():
    out = ['# MotorAtlas: contenido completo', '', '> ' + DESC, '',
           f'Este archivo reúne el texto de las páginas en un solo documento. El índice con una línea por página está en {SITE}/llms.txt. '
           f'Cada apartado indica la URL de la página original.', '']
    out += _full_porsche()
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).rstrip() + '\n'


def _limpia_md(txt):
    """Cuerpo de un artículo Jekyll en texto plano: sin front matter, sin Liquid, sin HTML (las tablas pasan a filas con '|')."""
    txt = re.sub(r'\A---\r?\n.*?\r?\n---\r?\n', '', txt, flags=re.S)
    txt = re.sub(r'\{%.*?%\}|\{\{.*?\}\}', '', txt, flags=re.S)
    txt = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', txt, flags=re.S)
    txt = re.sub(r'</t[hd]>\s*', ' | ', txt)
    txt = re.sub(r'</(tr|p|li|h\d|div|section|figure|table)>|<br\s*/?>', '\n', txt)
    txt = html.unescape(re.sub(r'<[^>]+>', '', txt))
    txt = re.sub(r'[ \t]+\n', '\n', txt)
    txt = txt.replace('](/', f']({SITE}/')                       # enlaces relativos -> absolutos
    return re.sub(r'\n{3,}', '\n\n', txt).strip()


def _full_porsche():
    out = ['## Guía Porsche: artículos y fichas de modelo', f'URL: {SITE}/porsche/', '']
    for m in models():
        out += [f"### {m['title']}", f"URL: {m['url']}", '', m['desc'], '']
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*.md'))):
        fm = front(f)
        if fm.get('feed') != '1' or not fm.get('permalink'):
            continue
        body = _limpia_md(open(f, encoding='utf-8').read())
        body = re.sub(r'\A# .*\n+', '', body)                          # el H1 repite el título de arriba
        body = re.sub(r'^(#{1,4}) ', lambda m: '###' + m.group(1) + ' ', body, flags=re.M)   # cuelgan del título (###)
        out += [f"### {fm['title']}", f"URL: {SITE}/{fm['permalink'].strip('/')}", f"Publicado: {fm.get('date', '')}", '', body, '']
    return out


def feed():
    rows = [{'title': p['title'], 'desc': p['desc'], 'date': p['date'], 'url': p['url'], 'cat': 'Porsche'} for p in posts()]
    rows = sorted([r for r in rows if r['date']], key=lambda r: r['date'], reverse=True)
    upd = (rows[0]['date'] if rows else datetime.date.today().isoformat()) + 'T00:00:00Z'
    e = html.escape
    ents = ''.join(
        f"\n  <entry>\n    <title>{e(r['title'])}</title>\n    <link href=\"{r['url']}\"/>\n    <id>{r['url']}</id>\n"
        f"    <updated>{r['date']}T00:00:00Z</updated>\n    <category term=\"{e(r['cat'])}\"/>\n    <summary>{e(r['desc'])}</summary>\n"
        f"    <author><name>Emilio Rodríguez García</name><uri>https://emirodgar.com/emilio-rodriguez</uri></author>\n  </entry>" for r in rows)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="es">\n'
            f'  <title>MotorAtlas: novedades</title>\n  <subtitle>Artículos y guías sobre Porsche en España</subtitle>\n'
            f'  <link href="{SITE}/feed.xml" rel="self"/>\n  <link href="{SITE}/"/>\n  <id>{SITE}/</id>\n'
            f'  <updated>{upd}</updated>{ents}\n</feed>\n')


def escribir_todo():
    for name, content in (('llms.txt', llms()), ('llms-full.txt', llms_full()), ('feed.xml', feed())):
        with open(os.path.join(ROOT, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        print('escrito', name, f'({len(content.encode("utf-8")) // 1024} KB)')


if __name__ == '__main__':
    escribir_todo()
