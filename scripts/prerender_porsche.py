"""Prerenderiza en el HTML estático las tablas y gráficos de la guía Porsche.

Problema que resuelve: las páginas de /porsche/ guardan sus datos en JavaScript
y pintan las filas de las tablas (y los gráficos de Chart.js) en el navegador.
Un rastreador que no ejecuta JS solo ve las cabeceras. Este script abre cada
página en Edge headless, deja que el JS pinte, y copia el resultado al HTML
fuente:

  1. Filas de cada <tbody id="..."> (el JS las vuelve a pintar al cargar, igual).
  2. Bajo cada gráfico, un <details> con su tabla de datos
     (marcadores <!-- datos-grafico:ID --> ... <!-- /datos-grafico:ID -->).
  3. Exporta cada tabla a datos/porsche/<pagina>-<tbody>.csv y .json y añade
     los enlaces de descarga bajo la tabla
     (marcadores <!-- descarga:ID --> ... <!-- /descarga:ID -->).

  4. Contenedores marcados con data-prerender (listas, fichas, resultados de las
     calculadoras): se copia tal cual lo que pinta el JS. El JS tiene que
     reemplazar ese contenido al cargar, no añadirlo detrás.
  5. Bloques <!-- estatico:ID --> ... <!-- /estatico:ID -->: datos que solo se ven
     al interactuar. Los calcula la función ID de scripts/prerender_bloques.js.
  6. _data/noticias_modelo.json: últimas noticias de cada ficha de modelo (Jekyll).

Los pasos 4 y 5 valen también para las guías de la raíz (genera_guias.py los lanza).

Uso (desde motoratlas-es/):
    python -X utf8 scripts/prerender_porsche.py            # todas las páginas
    python -X utf8 scripts/prerender_porsche.py fallos precios

Volver a ejecutarlo cada vez que cambien los datos de una página. Es idempotente.
En Windows hay que lanzarlo desde PowerShell o cmd: desde Git Bash, Edge headless
no escribe el DOM en la salida y el script avisa "Edge no devolvió el DOM" y
termina con error, sin tocar esa página.
Los workflows de precios, noticias, tendencias y guías lo ejecutan en GitHub Actions (Chrome).
Un gráfico se omite si su <canvas> lleva el atributo data-sin-tabla (p. ej. si
repite la tabla principal). data-eje="Mes" pone nombre a la primera columna.
"""
import csv
import functools
import html
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORSCHE = ROOT / "porsche"
DATOS = ROOT / "datos" / "porsche"
BLOQUES = Path(__file__).resolve().parent / "prerender_bloques.js"
EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

# Cuenta los fetch en curso, para no copiar la página antes de que lleguen los datos.
VIGIA = """<script>(function () {
  var real = window.fetch; window.__fetch = { pendientes: 0, fallos: [] };
  window.fetch = function (u) {
    __fetch.pendientes++;
    return real.apply(this, arguments).then(function (r) { if (!r.ok) __fetch.fallos.push('fetch ' + u + ': ' + r.status); return r; },
      function (e) { __fetch.fallos.push('fetch ' + u + ': ' + e.message); throw e; })
      .finally(function () { __fetch.pendientes--; });
  };
})();</script>"""

# Se inyecta solo en el servidor temporal, nunca en los archivos.
COLLECTOR = r"""
<script>
window.addEventListener('load', function () { setTimeout(async function () {
  var espera = function (ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); };
  do { await espera(500); } while (__fetch.pendientes);
  await espera(500); // el JS de la página pinta tras leer el JSON
  // Primero el estado inicial: los bloques mueven los selectores de la página
  var html = {}, bloques = {}, errores = __fetch.fallos;
  if (document.querySelector('canvas') && !window.Chart) errores.push('Chart.js no ha cargado');
  document.querySelectorAll('[data-prerender][id]').forEach(function (e) { html[e.id] = e.innerHTML; });
  var out = [];
  var insts = (window.Chart && Chart.instances) ? Object.values(Chart.instances) : [];
  insts.forEach(function (c) {
    var cv = c.canvas; if (!cv || !cv.id || cv.hasAttribute('data-sin-tabla')) return;
    var sec = cv.closest('section, .card, article') || document.body;
    var h = sec.querySelector('h2, h3');
    var sc = (c.options && c.options.scales) || {};
    function axisTitle(k) { return sc[k] && sc[k].title && sc[k].title.display !== false ? (sc[k].title.text || '') : ''; }
    var ix = c.options && c.options.indexAxis === 'y';
    out.push({
      id: cv.id, type: c.config.type,
      title: cv.getAttribute('aria-label') || (h ? h.textContent.trim() : cv.id),
      labels: (c.data.labels || []).map(String),
      catAxis: cv.getAttribute('data-eje') || axisTitle(ix ? 'y' : 'x'), valAxis: axisTitle(ix ? 'x' : 'y'),
      datasets: c.data.datasets.map(function (d) { return { label: d.label || '', data: d.data }; })
    });
  });
  for (var id of __IDS__) {
    try { bloques[id] = await window.__bloques[id](); } catch (e) { errores.push(id + ': ' + e.message); }
  }
  var s = document.createElement('script'); s.type = 'application/json'; s.id = '__prerender';
  s.textContent = JSON.stringify({ charts: out, html: html, bloques: bloques, errores: errores }).replace(/[<>&]/g, function (c) { return '\\u00' + c.charCodeAt(0).toString(16); });
  document.body.appendChild(s);
}, 2500); });
</script>
"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.isdir(path) and not path.endswith(".html") and os.path.exists(path + ".html"):
            path += ".html"
        if path.endswith(".html") and os.path.exists(path):
            src = Path(path).read_text(encoding="utf-8")
            ids = json.dumps(re.findall(r"<!-- estatico:([\w-]+) -->", src))
            extra = "<script>" + BLOQUES.read_text(encoding="utf-8") + "</script>" + COLLECTOR.replace("__IDS__", ids)
            # el último </body>: el contrato lleva otro dentro de su JS
            src = src.replace("<head>", "<head>" + VIGIA, 1)
            body = (extra + "</body>").join(src.rsplit("</body>", 1)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            import io
            return io.BytesIO(body)
        return super().send_head()


def find_edge():
    for c in EDGE_CANDIDATES:
        if os.path.exists(c):
            return c
    import shutil
    for c in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        if shutil.which(c):
            return shutil.which(c)
    sys.exit("No encuentro Edge ni Chrome para el render headless.")


def dump_dom(edge, url):
    with tempfile.TemporaryDirectory() as profile:  # un perfil por página: van en paralelo
        return _dump_dom(edge, url, profile)


def _dump_dom(edge, url, profile):
    r = subprocess.run(
        [edge, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
         "--virtual-time-budget=30000", "--dump-dom", url] + ([] if os.name == "nt" else ["--no-sandbox"]),
        capture_output=True, timeout=120, env={**os.environ, "TZ": "Europe/Madrid"},
    )
    return r.stdout.decode("utf-8", errors="replace")


def strip_tags(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


def fmt_num(v):
    if isinstance(v, bool) or v is None:
        return "" if v is None else str(v)
    if isinstance(v, (int, float)):
        if float(v).is_integer():
            return f"{int(v):,}".replace(",", ".")
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".").rstrip("0").rstrip(",")
    return html.escape(str(v))


def pretty_rows(inner, indent):
    inner = re.sub(r">\s+<", "><", inner.strip())
    inner = re.sub(r"\s{2,}", " ", inner)
    rows = re.findall(r"<tr\b.*?</tr>", inner, flags=re.S)
    if not rows:
        return ""
    pad = " " * indent
    return "\n" + "\n".join(pad + "    " + r for r in rows) + "\n" + pad


def chart_table(ch):
    ds = ch["datasets"]
    if ch["type"] in ("bubble",):
        return None
    head_cat = html.escape(ch["catAxis"] or "")
    if ch["labels"] and all(not isinstance(v, dict) for d in ds for v in d["data"]):
        rows = []
        for i, lab in enumerate(ch["labels"]):
            vals = [fmt_num(d["data"][i] if i < len(d["data"]) else None) for d in ds]
            rows.append([html.escape(lab)] + vals)
        rows = rows
    else:  # puntos {x, y}: una fila por x; con una sola serie se listan todos los puntos
        xs, grid = [], {}
        for j, d in enumerate(ds):
            for p in d["data"]:
                if not isinstance(p, dict):
                    continue
                x = p.get("x")
                key = (x, len(xs)) if len(ds) == 1 else x
                if key not in grid:
                    xs.append(key)
                    grid[key] = {}
                grid[key].setdefault(j, p.get("y"))
        if not xs:
            return None
        rows = [[html.escape(str(k[0] if len(ds) == 1 else k))]
                + [fmt_num(grid[k].get(j)) for j in range(len(ds))] for k in xs]
    if not rows:
        return None
    heads = [head_cat] + [html.escape(d["label"] or ch["valAxis"] or "Valor") for d in ds]
    if len(ds) > 6 and len(ds) > len(rows):  # muchas series: series en filas, x en columnas
        heads, rows = [""] + [r[0] for r in rows], [[heads[j + 1]] + [r[j + 1] for r in rows] for j in range(len(ds))]
    th = "".join(f"<th>{h}</th>" for h in heads)
    trs = "\n".join("                <tr>" + "".join(
        (f"<th scope=\"row\">{c}</th>" if k == 0 else f"<td>{c}</td>") for k, c in enumerate(r)) + "</tr>" for r in rows)
    return (f'<details class="chart-data">\n'
            f'            <summary>Ver los datos del gráfico en tabla</summary>\n'
            f'            <div class="chart-data-scroll"><table>\n'
            f'                <caption>{html.escape(ch["title"])}</caption>\n'
            f'                <thead><tr>{th}</tr></thead>\n'
            f'                <tbody>\n{trs}\n                </tbody>\n'
            f'            </table></div>\n'
            f'        </details>')


def replace_block(src, key, content, anchor_re):
    """Sustituye el bloque entre marcadores o lo inserta tras anchor_re."""
    start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
    block = f"{start}\n        {content}\n        {end}"
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pat.search(src):
        return pat.sub(lambda m: block, src, count=1), True
    m = re.search(anchor_re, src, flags=re.S)
    if not m:
        return src, False
    return src[: m.end()] + "\n        " + block + src[m.end():], True


def export_table(page, tbody_id, thead_html, rows_html):
    heads = [strip_tags(h) for h in re.findall(r"<th\b[^>]*>(.*?)</th>", thead_html, flags=re.S)]
    rows = []
    for tr in re.findall(r"<tr\b.*?</tr>", rows_html, flags=re.S):
        cells = [strip_tags(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
        if len(cells) == len(heads):
            rows.append(cells)
    if not rows or not heads:
        return None
    DATOS.mkdir(parents=True, exist_ok=True)
    base = f"{page}-{tbody_id.replace('-body', '').replace('-table', '')}"
    with open(DATOS / f"{base}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(heads)
        w.writerows(rows)
    with open(DATOS / f"{base}.json", "w", encoding="utf-8") as f:
        json.dump({"fuente": f"https://motoratlas.es/porsche/{page}",
                   "licencia": "CC BY 4.0 (citar motoratlas.es)",
                   "filas": [dict(zip(heads, r)) for r in rows]}, f, ensure_ascii=False, indent=1)
    return base, len(rows)


def rellena(src, id_, contenido):
    """Cambia el interior del elemento con ese id, contando etiquetas anidadas del mismo nombre."""
    m = re.search(rf'<(\w+)\b[^>]*\bid="{re.escape(id_)}"[^>]*>', src)
    nivel = 1
    for t in re.finditer(rf"<(/?){m.group(1)}\b[^>]*>", src[m.end():]):
        nivel += -1 if t.group(1) else 1
        if not nivel:
            return src[: m.end()] + contenido + src[m.end() + t.start():]
    raise ValueError(f"#{id_} no se cierra")


def process(path, port, edge):
    """Devuelve False si no se ha podido prerenderizar la página entera."""
    page = path.stem
    src = path.read_text(encoding="utf-8")
    for _ in range(3):
        dom = dump_dom(edge, f"http://127.0.0.1:{port}/{path.relative_to(ROOT).as_posix()}")
        cm = re.search(r'<script type="application/json" id="__prerender">(.*?)</script>', dom, flags=re.S)
        if cm and not json.loads(cm.group(1))["errores"]:
            break
    if not cm:
        print(f"  ! {page}: Edge no devolvió el DOM")
        return False
    datos = json.loads(cm.group(1))
    if datos["errores"]:  # mejor la versión anterior que una a medias
        print(f"  ! {page}: " + "; ".join(datos["errores"]))
        return False
    report = []

    # 1. Filas de tablas (las guías de la raíz ya las llevan escritas)
    for m in re.finditer(r'(<table\b[^>]*>(.*?)</table>)', src if path.parent == PORSCHE else "", flags=re.S):
        tb = re.search(r'<tbody id="([^"]+)"[^>]*>', m.group(2))
        if not tb:
            continue
        tid = tb.group(1)
        dm = re.search(rf'<tbody id="{re.escape(tid)}"[^>]*>(.*?)</tbody>', dom, flags=re.S)
        if not dm:
            continue
        line_start = src.rfind("\n", 0, src.find(f'<tbody id="{tid}"')) + 1
        indent = len(src[line_start:]) - len(src[line_start:].lstrip(" "))
        rows = pretty_rows(dm.group(1), indent)
        if not rows:
            report.append(f"{tid}: 0 filas (¿depende de datos externos?)")
            continue
        src = re.sub(rf'(<tbody id="{re.escape(tid)}"[^>]*>).*?(</tbody>)',
                     lambda mm: mm.group(1) + rows + mm.group(2), src, count=1, flags=re.S)
        thead = re.search(r"<thead>(.*?)</thead>", m.group(2), flags=re.S)
        exp = export_table(page, tid, thead.group(1) if thead else "", rows)
        if exp:
            base, n = exp
            link = (f'<p class="dataset-links">Descarga estos datos: '
                    f'<a href="/datos/porsche/{base}.csv" download>CSV</a> · '
                    f'<a href="/datos/porsche/{base}.json">JSON</a> '
                    f'<span>({n} filas, licencia CC BY 4.0)</span></p>')
            anchor = rf'<tbody id="{re.escape(tid)}".*?</table>(\s*</div>)?'
            src, ok = replace_block(src, f"descarga:{tid}", link, anchor)
            report.append(f"{tid}: {n} filas{'' if ok else ' (sin enlace de descarga)'}")

    # 2. Tablas de datos bajo los gráficos
    charts = datos["charts"]
    for ch in charts:
        table = chart_table(ch)
        if not table:
            report.append(f"gráfico {ch['id']}: omitido ({ch['type']})")
            continue
        cid = re.escape(ch["id"])
        anchor = rf'<div[^>]*>\s*<canvas id="{cid}"[^>]*>\s*</canvas>\s*</div>'
        if not re.search(anchor, src):
            anchor = rf'<canvas id="{cid}"[^>]*>\s*</canvas>'
        src, ok = replace_block(src, f"datos-grafico:{ch['id']}", table, anchor)
        report.append(f"gráfico {ch['id']}: {'tabla' if ok else 'NO ENCONTRADO en el fuente'}")

    # Quita bloques de gráficos que ya no existen o llevan data-sin-tabla
    hechos = {c["id"] for c in charts if chart_table(c)}
    src = re.sub(r"\s*<!-- datos-grafico:([^ ]+) -->.*?<!-- /datos-grafico:\1 -->",
                 lambda m: m.group(0) if m.group(1) in hechos else "", src, flags=re.S)

    # 3. Contenedores marcados y bloques estáticos
    for id_, contenido in datos["html"].items():
        if contenido.strip():
            src = rellena(src, id_, re.sub(r"[ \t]*\n\s*", "\n", contenido.strip()).replace("</li><li", "</li>\n<li"))
        else:
            report.append(f"#{id_}: vacío")
    for id_, contenido in datos["bloques"].items():
        src, _ = replace_block(src, f"estatico:{id_}", contenido, "$^")
    if datos["html"] or datos["bloques"]:
        report.append(f"{len(datos['html'])} contenedores, {len(datos['bloques'])} bloques")

    src = re.sub(r"\s*<!-- estilos-prerender -->.*?<!-- /estilos-prerender -->", "", src, flags=re.S)
    if 'class="chart-data' in src or 'class="dataset-links"' in src or 'class="chart-note"' in src:
        src = src.replace("</head>", "    <!-- estilos-prerender -->\n" + CSS + "    <!-- /estilos-prerender -->\n</head>", 1)
    path.write_text(src, encoding="utf-8")
    print(f"  {page}: " + "; ".join(report) if report else f"  {page}: nada que prerenderizar")
    return True


def noticias_modelo():
    """Las tres últimas noticias de cada modelo, para que las fichas (Jekyll) las lleven en el HTML."""
    items = json.loads((PORSCHE / "tendencias-editorial.json").read_text(encoding="utf-8"))
    items.sort(key=lambda i: i["published"], reverse=True)
    out = {}
    for ficha in sorted((PORSCHE / "modelos").glob("*.html")):
        m = re.search(r"^news_model: *\"?([\w-]+)", ficha.read_text(encoding="utf-8"), flags=re.M).group(1)
        out[m] = [{k: i.get(k) or "" for k in ("published", "source", "url", "headline", "excerpt", "impact")}
                  for i in items if m in (i.get("models") or [])][:3]
    (ROOT / "_data" / "noticias_modelo.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


CSS = """    <style>
        .chart-data { margin-top: 12px; font-size: 14px; }
        .chart-data summary { cursor: pointer; color: var(--muted, #565d66); }
        .chart-data-scroll { overflow-x: auto; font-size: 14px; }
        .chart-data-scroll table { width: 100%; border-collapse: collapse; margin-top: 8px; }
        .chart-data-scroll caption { text-align: left; font-weight: 500; padding-bottom: 6px; }
        .chart-data-scroll th, .chart-data-scroll td { padding: 4px 8px; vertical-align: top; border-bottom: 1px solid rgba(21, 24, 28,.1); text-align: left; }
        .chart-note { font-size: 13px; margin-top: 8px; color: var(--muted, #565d66); }
        .dataset-links { font-size: 13px; margin-top: 8px; color: var(--muted, #565d66); }
    </style>
"""


def prerender(wanted=()):
    """Prerenderiza las páginas pedidas (todas si no se indica ninguna). Devuelve las que han fallado."""
    pages = []
    for p in sorted(PORSCHE.glob("*.html")) + sorted(ROOT.glob("*.html")):
        t = p.read_text(encoding="utf-8")
        if (p.parent == PORSCHE and (re.search(r'<tbody id="', t) or "<canvas" in t)) or "data-prerender" in t or "<!-- estatico:" in t:
            if not wanted or p.stem in wanted:
                pages.append(p)
    if not wanted or {"noticias", "tendencias"} & set(wanted):
        noticias_modelo()
    edge = find_edge()
    handler = functools.partial(Handler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd:
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        with ThreadPoolExecutor(4) as pool:
            hechas = list(pool.map(lambda p: process(p, httpd.server_address[1], edge), pages))
        httpd.shutdown()
    return [p.stem for p, ok in zip(pages, hechas) if not ok]


if __name__ == "__main__":
    fallos = prerender(sys.argv[1:])
    if fallos:
        sys.exit("Sin prerenderizar: " + ", ".join(fallos))
