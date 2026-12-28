"""Genera las guías estáticas del portal a partir de datos/guias/*.json.

Uso:  python scripts/genera_guias.py            # todas
      python scripts/genera_guias.py ayudas     # solo una
Módulos en scripts/guias/. Los .html resultantes no se editan a mano.
"""
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prerender_porsche import prerender  # noqa: E402

RUTAS = {'compra': 'que-coche-me-compro', 'electricos': 'que-coche-electrico-comprar', 'ayudas': 'ayudas-coche',
         'gastos': 'gastos-coche', 'seguros': 'seguros-coche', 'contrato': 'contrato-compraventa-coche'}
PAGINAS = ['compra', 'electricos', 'ayudas', 'gastos', 'seguros', 'contrato', 'modificaciones']

if __name__ == '__main__':
    for m in sys.argv[1:] or PAGINAS:
        importlib.import_module('guias.' + m).genera()
    # Los resultados de las calculadoras, también en el HTML (hace falta Edge o Chrome)
    rutas = [RUTAS[m] for m in sys.argv[1:] or PAGINAS if m in RUTAS]
    fallos = prerender(rutas) if rutas else []
    if fallos:
        sys.exit('Sin prerenderizar: ' + ', '.join(fallos))
