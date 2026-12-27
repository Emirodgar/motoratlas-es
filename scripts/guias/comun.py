"""Piezas comunes de las guías estáticas: cabecera, pie, SEO, tablas y FAQ."""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATOS = ROOT / 'datos/guias'
SITE = 'https://motoratlas.es'
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
NAV = [('/que-coche-me-compro', 'Qué coche comprar'), ('/que-coche-electrico-comprar', 'Eléctricos'),
       ('/ayudas-coche', 'Ayudas'), ('/gastos-coche', 'Gastos'), ('/seguros-coche', 'Seguros'),
       ('/porsche/', 'Guía Porsche')]
SIGUE = {
    '/que-coche-me-compro': ('¿Qué coche me compro?', 'Gasolina, híbrido, enchufable o eléctrico: cuál sale más barato con tus kilómetros.'),
    '/que-coche-electrico-comprar': ('¿Qué coche eléctrico me compro?', 'Filtra por presupuesto, plazas y viajes, con precio en España y autonomía WLTP.'),
    '/ayudas-coche': ('Ayudas para comprar coche', 'Programas abiertos, deducciones y descuentos locales, con su estado y su fuente.'),
    '/gastos-coche': ('Cuánto cuesta mantener un coche', 'Calculadora de gasto anual: energía, seguro, impuesto, ITV y pérdida de valor.'),
    '/seguros-coche': ('Precio de los seguros de coche', 'Cómo ha cambiado el precio desde 2002 y qué publica cada aseguradora.'),
    '/contrato-compraventa-coche': ('Contrato de compraventa', 'Rellénalo, imprímelo y firmadlo: con cargas, defectos y plazos de Tráfico.'),
    '/porsche/modificaciones': ('Modificar un Porsche', 'Pantalla, vinilo, llantas o escape: precio, talleres y qué hay que homologar.'),
    '/porsche/coste-real': ('Coste real de un Porsche', 'Depreciación, mantenimiento, energía y seguro a cinco años, modelo a modelo.'),
    '/porsche/analisis-compra': ('Opciones de fábrica que compensan', 'Qué extras de Porsche conservan su valor en la reventa y cuáles no.'),
}

e = html.escape


def carga(nombre):
    return json.loads((DATOS / nombre).read_text(encoding='utf-8'))


def eur(v, dec=0):
    s = f'{v:,.{dec}f}'.replace(',', '_').replace('.', ',').replace('_', '.')
    return s + '&nbsp;€'


def num(v, dec=0):
    return f'{v:,.{dec}f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def fecha(iso):
    p = iso.split('-')
    return (f'{int(p[2])} de ' if len(p) > 2 else '') + f'{MESES[int(p[1]) - 1]} de {p[0]}'


def plano(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


def fte(url, nombre='fuente'):
    return f'<a href="{e(url)}" rel="noopener">{e(nombre)}</a>'


def tabla(caption, cab, filas, ancha=False, attrs=None):
    """cab: lista de textos; los que empiezan por '#' son columnas numéricas. filas: listas de HTML."""
    cl = [' class="num"' if c.startswith('#') else '' for c in cab]
    th = ''.join(f'<th scope="col"{k}>{c.lstrip("#")}</th>' for c, k in zip(cab, cl))
    out = []
    for i, f in enumerate(filas):
        tds = ''.join(f'<td{k}>{c}</td>' for c, k in zip(f[1:], cl[1:]))
        out.append(f'<tr{" " + attrs[i] if attrs else ""}><th scope="row">{f[0]}</th>{tds}</tr>')
    return (f'<div class="g-scroll" tabindex="0" role="region" aria-label="{e(plano(caption))}">'
            f'<table class="g-tabla{" ancha" if ancha else ""}"><caption>{caption}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>\n' + '\n'.join(out) + '\n</tbody></table></div>')


def seccion(titulo, cuerpo, id_=None, cl=''):
    i = f' id="{id_}"' if id_ else ''
    return f'<section class="wrap g-sec {cl}"{i}>\n<h2>{titulo}</h2>\n{cuerpo}\n</section>\n'


def faq(pares):
    ds = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>\n' for q, a in pares)
    return f'<section class="wrap g-sec faq" id="preguntas">\n<h2>Preguntas frecuentes</h2>\n{ds}</section>\n'


def fuentes(pares, nota=''):
    vistos, li = set(), []
    for n, u in pares:
        if u and u not in vistos:
            vistos.add(u)
            li.append(f'<li>{fte(u, n)}</li>')
    n = f'<p class="nota" style="margin-bottom:24px">{nota}</p>' if nota else ''
    return seccion('Fuentes', n + '<ul class="fuentes">' + ''.join(li) + '</ul>', 'fuentes')


def sigue(urls):
    li = ''.join(f'<li><a href="{u}"><b>{SIGUE[u][0]}</b><span>{SIGUE[u][1]}</span></a></li>' for u in urls)
    return seccion('Sigue por aquí', f'<ul class="sigue">{li}</ul>')


def pagina(ruta, title, desc, h1, resp, cuerpo, preguntas, actualizado, app=None, script='', porsche=False, dataset=None, publicado='2026-12-26'):
    """Escribe <ruta>.html. resp: respuesta corta visible bajo el H1. app: nombre de la herramienta para WebApplication."""
    url = SITE + ruta
    migas = [('Inicio', '/')] + ([('Guía Porsche', '/porsche/')] if porsche else [])
    graph = [
        {'@type': 'Article', '@id': url + '#article', 'headline': plano(h1), 'description': desc, 'inLanguage': 'es', 'url': url,
         'mainEntityOfPage': url, 'datePublished': publicado, 'dateModified': actualizado,
         'image': SITE + '/img/og-default.jpg', 'author': {'@id': 'https://emirodgar.com/#person'},
         'publisher': {'@id': SITE + '/#organization'}},
        {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'MotorAtlas', 'url': SITE + '/',
         'logo': {'@type': 'ImageObject', 'url': SITE + '/img/marca-512.png', 'width': 512, 'height': 512}},
        {'@type': 'Person', '@id': 'https://emirodgar.com/#person', 'name': 'Emilio Rodríguez García',
         'alternateName': 'Emirodgar', 'url': 'https://emirodgar.com/emilio-rodriguez'},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u}
            for i, (n, u) in enumerate(migas + [(plano(h1), ruta)])]},
        {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': plano(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plano(a)}} for q, a in preguntas]},
    ]
    if app:
        graph.append({'@type': 'WebApplication', 'name': app, 'url': url, 'applicationCategory': 'UtilitiesApplication',
                      'operatingSystem': 'Web', 'inLanguage': 'es', 'isAccessibleForFree': True,
                      'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}})
    if dataset:
        graph.append({'@type': 'Dataset', 'name': dataset[0], 'description': dataset[1], 'url': url,
                      'license': 'https://creativecommons.org/licenses/by/4.0/', 'creator': {'@id': SITE + '/#organization'},
                      'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': SITE + dataset[2]}]})
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1).replace('</', '<\\/')
    if porsche:
        nav = [('/porsche/', 'Guía Porsche'), ('/porsche/modelos', 'Modelos'), ('/porsche/comparativas', 'Comparativas'), ('/porsche/blog', 'Blog')]
        actual = '/porsche/'
        sub = ('<nav class="wrap porsche-sub" aria-label="Guía Porsche"><a class="lbl" href="/porsche/">Guía Porsche</a>'
               '<a href="/porsche/#tools">Herramientas</a><a href="/porsche/modelos">Modelos</a><a href="/porsche/precios">Precios</a>'
               '<a href="/porsche/tendencias">Tendencias</a><a href="/porsche/analisis">Opiniones</a>'
               '<a href="/porsche/concesionarios">Concesionarios</a><a href="/porsche/blog">Blog</a></nav>')
    else:
        nav, actual, sub = NAV, ruta, ''
    navh = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == actual else '', n) for u, n in nav)
    marca = ('<a class="brand" href="/" aria-label="MotorAtlas, inicio"><img class="brand-mark" src="/assets/marca.svg" alt="" width="34" height="34">'
             '<span class="brand-motor">Motor</span><span class="brand-atlas">atlas</span></a>')
    crumbs = ''.join(f'<li><a href="{u}">{n}</a></li>' for n, u in migas) + f'<li aria-current="page">{SIGUE[ruta][0]}</li>'
    pie = ''.join(f'<a href="{u}">{n}</a>' for u, n in NAV)
    doc = f'''<!DOCTYPE html>
<html lang="es">
<!-- Generado por scripts/genera_guias.py. No editar a mano. -->
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="MotorAtlas">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og-default.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/portal.css?v=2">
{'<link rel="stylesheet" href="/assets/porsche.css">' if porsche else ''}
<link rel="stylesheet" href="/assets/guia.css?v=2">
<script type="application/ld+json">
{ld}
</script>
</head>
<body class="guia">
<header class="wrap site-header">{marca}<nav class="main-nav" aria-label="Principal">{navh}</nav></header>
{sub}
<main>
<section class="wrap g-hero">
<nav class="crumbs" aria-label="Migas"><ol>{crumbs}</ol></nav>
<h1>{h1}</h1>
<p class="resp">{resp}</p>
<p class="g-fecha">Actualizado el <time datetime="{actualizado}">{fecha(actualizado)}</time> · Por <a href="https://emirodgar.com/emilio-rodriguez">Emilio Rodríguez García</a> · Sin patrocinio</p>
</section>
{cuerpo}
</main>
<footer class="site-footer">
<div class="wrap">{marca}<nav class="footer-links" aria-label="Pie">{pie}</nav></div>
<div class="wrap" style="padding-top:0;padding-bottom:32px;font-size:13px">
<p>&copy; {actualizado[:4]} motoratlas.es · Guía no oficial. Todos los nombres de productos, logotipos y marcas son propiedad de sus respectivos dueños.</p>
<p class="footer-author">MotorAtlas es un proyecto independiente creado por <a href="https://emirodgar.com/emilio-rodriguez">Emilio Rodríguez García (Emirodgar)</a>, consultor SEO y especialista en IA y datos, profesor en la Universidad de Salamanca, Deusto y UNIR.</p>
</div>
</footer>
{script}
<script src="/assets/viaje.js" defer></script>
</body>
</html>
'''
    doc = re.sub(r'(?<=[ >(]\d{2})%(?=[ ;,.<])', '&nbsp;%', doc)   # «75%» de los datos -> «75 %»
    with open(ROOT / (ruta.lstrip('/') + '.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(doc)
    print('escrita', ruta, len(doc) // 1024, 'KB')
