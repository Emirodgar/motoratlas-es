"""Genera las guías estáticas del portal a partir de datos/guias/*.json.

Uso:  python scripts/genera_guias.py            # todas
      python scripts/genera_guias.py ayudas     # solo una
Módulos en scripts/guias/. Los .html resultantes no se editan a mano.
"""
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
PAGINAS = ['compra', 'electricos', 'ayudas', 'gastos', 'seguros', 'contrato', 'modificaciones']

if __name__ == '__main__':
    for m in sys.argv[1:] or PAGINAS:
        importlib.import_module('guias.' + m).genera()
