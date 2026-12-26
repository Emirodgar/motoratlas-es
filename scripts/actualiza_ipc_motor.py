"""Descarga del INE los índices del IPC que afectan al coche y los guarda en
datos/guias/ipc-motor.json (mensual, base 2025 = 100). Solo biblioteca estándar.

Uso:  python scripts/actualiza_ipc_motor.py && python scripts/genera_guias.py
"""
import datetime
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SALIDA = ROOT / 'datos/guias/ipc-motor.json'
SERIES = {
    'seguro': ('IPC292167', 'Seguro de vehículo personal'),
    'taller': ('IPC291543', 'Mantenimiento y reparación'),
    'gasolina': ('IPC291539', 'Gasolina'),
    'gasoleo': ('IPC291535', 'Gasóleo'),
    'nuevo': ('IPC291511', 'Automóviles nuevos'),
    'usado': ('IPC291515', 'Automóviles de segunda mano'),
    'general': ('IPC290751', 'IPC general'),
}


def descarga(cod):
    url = f'https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/{cod}?nult=400'
    with urllib.request.urlopen(url, timeout=60) as r:
        d = json.load(r)
    # FK_Periodo 1-12 = mes; sin valor = dato no publicado
    pts = [(f"{p['Anyo']}-{p['FK_Periodo']:02d}", p['Valor']) for p in d['Data']
           if 1 <= p['FK_Periodo'] <= 12 and p['Valor'] is not None]
    return sorted(pts)


def main():
    series = {}
    for k, (cod, nombre) in SERIES.items():
        pts = descarga(cod)
        if len(pts) < 100:   # respuesta cortada: mejor fallar que publicar una serie incompleta
            raise SystemExit(f'{k} ({cod}): solo {len(pts)} datos; no se guarda nada')
        series[k] = {'codigo': cod, 'nombre': nombre, 'datos': dict(pts)}
    ultimo = max(series['seguro']['datos'])
    # La fecha solo avanza si el INE trae datos distintos: así no hay commits ni «Actualizado el» sin novedades
    previo = json.loads(SALIDA.read_text(encoding='utf-8')) if SALIDA.exists() else {}
    hoy = datetime.date.today().isoformat()
    actualizado = previo.get('actualizado', hoy) if previo.get('series') == series else hoy
    out = {'fuente': 'INE, Índice de Precios de Consumo (subclases ECOICOP ver. 2)',
           'url': 'https://www.ine.es/jaxiT3/Tabla.htm?t=76128', 'base': '2025 = 100',
           'ultimo_mes': ultimo, 'actualizado': actualizado, 'series': series}
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('ipc-motor.json:', ultimo, {k: len(s['datos']) for k, s in series.items()})


if __name__ == '__main__':
    main()
