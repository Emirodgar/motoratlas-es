"""/seguros-coche: evolución del precio del seguro de coche en España, por fuente y por compañía."""
import json
from .comun import *
from .gastos import fuentes_de

FECHA = '2026-12-26'
MC = 'ene feb mar abr may jun jul ago sep oct nov dic'.split()


def corto(iso):
    p = iso.split('-')
    return f'{MC[int(p[1]) - 1]} {p[0]}'


def grafico(titulo, meses, series, unidad='', destacada=0, nota=''):
    """Líneas con una sola escala: la serie destacada en acento, el resto en gris de contexto."""
    W, H, L, T, B, R = 1080, 420, 44, 16, 34, 150
    vals = [v for _, s in series for v in s]
    lo, hi = min(vals), max(vals)
    paso = next(p for p in (1, 2, 5, 10, 20, 25, 50, 100, 200) if (hi - lo) / p <= 6)
    lo, hi = lo // paso * paso, -(-hi // paso) * paso
    X = lambda i: round(L + i * (W - L - R) / (len(meses) - 1), 1)
    Y = lambda v: round(T + (hi - v) * (H - T - B) / (hi - lo), 1)
    out, v = [], lo
    while v <= hi:
        out.append(f'<line class="rej" x1="{L}" x2="{W - R}" y1="{Y(v)}" y2="{Y(v)}"/><text x="{L - 10}" y="{Y(v) + 4}" text-anchor="end">{num(v)}</text>')
        v += paso
    ene = [i for i, m in enumerate(meses) if m.endswith('-01')]
    for i in ene[::max(1, -(-len(ene) // 7))]:
        out.append(f'<text x="{X(i)}" y="{H - 8}" text-anchor="middle">{meses[i][:4]}</text>')
    for n, (nom, s) in sorted(enumerate(series), key=lambda x: x[0] == destacada):
        col, g = ('var(--accent)', 2.5) if n == destacada else ('#A89D8B', 2)
        out.append(f'<polyline fill="none" stroke="{col}" stroke-width="{g}" stroke-linejoin="round" points="' + ' '.join(f'{X(i)},{Y(v)}' for i, v in enumerate(s)) + '"/>')
        out.append(f'<circle cx="{X(len(s) - 1)}" cy="{Y(s[-1])}" r="4" fill="{col}" stroke="var(--bg)" stroke-width="2"/>'
                   f'<text class="eti" x="{X(len(s) - 1) + 12}" y="{Y(s[-1]) + 4}">{nom}: {num(s[-1])}{unidad}</text>')
    d = json.dumps({'x': [X(i) for i in range(len(meses))], 'l': [corto(m) for m in meses], 's': [[n, [round(v, 1) for v in s]] for n, s in series], 'u': unidad}, ensure_ascii=False)
    alt = '; '.join(f'{n} pasa de {num(s[0])} a {num(s[-1])}' for n, s in series)
    return (f"<figure class=\"graf\" data-puntos='{d}'><figcaption>{titulo}</figcaption>"
            f'<div class="graf-caja"><svg viewBox="0 0 {W} {H}" role="img" tabindex="0" aria-label="{e(titulo)}. {e(alt)}. Usa las flechas para leer cada mes.">'
            + ''.join(out) + f'<line class="cursor" y1="{T}" y2="{H - B}" stroke="var(--ink)" stroke-width="1" style="opacity:0"/></svg><div class="graf-tip" hidden></div></div></figure>'
            + (f'<p class="nota">{nota}</p>' if nota else ''))


def genera():
    S, IPC = carga('seguros.json'), carga('ipc-motor.json')
    seg, gen, tal = (IPC['series'][k]['datos'] for k in ('seguro', 'general', 'taller'))
    ult = IPC['ultimo_mes']
    meses = sorted(m for m in seg if m in gen)
    var = lambda s, a, b: (s[b] / s[a] - 1) * 100
    hace1 = f'{int(ult[:4]) - 1}{ult[4:]}'
    d23, g23, an = var(seg, '2023-05', ult), var(gen, '2023-05', ult), var(seg, hace1, ult)
    ini = meses[0]
    graf = grafico(f'Precio del seguro de coche y precios en general ({corto(ini)} = 100)', meses,
                   [('Seguro', [seg[m] / seg[ini] * 100 for m in meses]), ('IPC general', [gen[m] / gen[ini] * 100 for m in meses])],
                   nota=f'Índice de precios de consumo del INE, subclase «seguro de vehículo personal» ({fte("https://www.ine.es/jaxiT3/Tabla.htm?t=76128", "tabla 76128")}). Mide cuánto cambia el precio, no cuántos euros cuesta. Desde 2015 casi toda la subida del año aparece en junio, cuando el INE actualiza las tarifas.')
    anos = [str(a) for a in range(2015, int(ult[:4]) + 1)]
    junio = [a for a in anos if a + '-06' in seg]
    t_an = tabla('Cuánto subió cada año el seguro', ['Año', '#Seguro de coche', '#Taller', '#IPC general'],
                 [[a] + [('+' if var(s, f'{int(a) - 1}-06', a + '-06') > 0 else '') + num(var(s, f'{int(a) - 1}-06', a + '-06'), 1) + '&nbsp;%' for s in (seg, tal, gen)] for a in reversed(junio)])

    # Herramienta: tu recibo frente al índice del seguro, con el mes de junio de cada año como referencia
    ref = {a: seg[a + '-06'] for a in junio}
    ops = ''.join(f'<option{" selected" if a == "2022" else ""}>{a}</option>' for a in reversed(junio[:-1]))
    tool = f'''<section class="tool" id="tu-recibo" aria-labelledby="t-rec"><div class="wrap"><form id="f">
<div><label class="lab" for="y">Un recibo antiguo, ¿de qué año?</label><select id="y">{ops}</select></div>
<div><label class="lab" for="a">Lo que pagaste entonces (€)</label><input type="number" id="a" min="50" max="10000" step="1" value="350" inputmode="decimal"></div>
<div><label class="lab" for="b">Lo que te piden ahora (€)</label><input type="number" id="b" min="50" max="10000" step="1" value="480" inputmode="decimal"></div></form>
<div aria-live="polite"><h2 class="res-titulo" id="t-rec">¿Tu seguro ha subido más que el mercado?</h2><p class="total"><strong id="tot" data-prerender></strong><span id="su" data-prerender></span></p>
<div class="barras" id="ba" data-prerender></div><p class="nota" id="no" data-prerender></p></div></div></section>'''
    js = '''<script src="/assets/guia.js?v=1"></script><script>
(function(){var R=@@R@@,F=@@F@@,$=function(i){return document.getElementById(i)};
function p(v){return (v>0?'+':'')+v.toLocaleString('es-ES',{maximumFractionDigits:0})+' %'}
function calc(){var a=+$('a').value,b=+$('b').value,y=$('y').value;if(!(a>0&&b>0)){$('tot').textContent='—';$('su').textContent='Escribe los dos importes.';$('ba').innerHTML='';$('no').textContent='';return}
var k=F/R[y],m=a*k,d=b-m,s=(b/a-1)*100,M=Math.max(a,b,m);
$('tot').textContent=p(s);$('su').textContent='El seguro de coche en general: '+p((k-1)*100)+' desde '+y;
$('ba').innerHTML=[['Pagabas en '+y,a],['Con la subida media',m],['Te piden ahora',b]].map(function(x,i){return '<div'+(i===2?' class="gana"':'')+'><span>'+x[0]+'</span><span class="pista"><i style="width:'+x[1]/M*100+'%"></i></span><span class="v">'+eur(x[1])+'</span></div>'}).join('');
$('no').textContent=d>m*.05?'Pagas '+eur(d)+' más de lo que explicaría la subida media. Pide precio en otras compañías al menos un mes antes de renovar: es el plazo legal para darte de baja.':(d<-m*.05?'Pagas '+eur(-d)+' menos de lo que daría la subida media. Aun así, compara: tu coche también vale menos que en '+y+'.':'Tu recibo ha subido más o menos lo mismo que el mercado. Comparar sigue mereciendo la pena si han cambiado tu coche, tus kilómetros o tus partes.');}
$('f').addEventListener('input',calc);$('f').addEventListener('submit',function(ev){ev.preventDefault()});calc();})();</script>'''.replace('@@R@@', json.dumps(ref)).replace('@@F@@', json.dumps(seg[ult]))

    # Quién mide qué
    ev = S['evolucion_por_modalidad']
    ch = {x['periodo']: x for x in ev['check24_anual']}
    ase = {x['periodo']: x for x in ev['asegurometro']}
    ke = {x['periodo']: x for x in ev['kelisto_anual_2021_2025']}
    av = {x['mes']: x for x in ev['codeoscopic_avant2']}
    sep26 = next(x for x in ev['check24_mensual'] if x['mes'] == '2026-09')
    q = lambda x, k: eur(x[k]) if x and x.get(k) else '—'
    t_med = tabla('Precio medio del seguro de coche según cada fuente', ['Año', '#CHECK24, pólizas contratadas', '#Corredurías, pólizas en vigor', '#Kelisto, precios ofrecidos'], [
        ['2022', '—', q(ase['4T 2022'], 'total') + '<small>4.º trimestre</small>', q(ke['2022'], 'media')],
        ['2023', q(ch['2023'], 'eur'), q(ase['2T 2023'], 'total') + '<small>2.º trimestre</small>', q(ke['2023'], 'media')],
        ['2024', q(ch['2024'], 'eur'), q(ase['año 2024'], 'total'), q(ke['2024'], 'media')],
        ['2025', q(ch['2025'], 'eur'), q(ase['año 2025'], 'total'), q(ke['2025'], 'media')],
        ['2026', q(sep26, 'eur') + '<small>septiembre</small>', '470&nbsp;€<small>2.º trimestre, solo cartera</small>', 'Cambio de método']], ancha=True)
    assert ase['2T 2026'].get('cartera') == 470 or ase['2T 2026'].get('total') == 470
    pot = ev['asegurometro_por_potencia']

    # Compañías: mismo perfil declarado en siete fechas
    C = S['evolucion_por_compania']
    fechas = ['2023-10-03', '2024-01-03', '2024-04-01', '2024-07-01', '2025-01-02', '2025-10-03', '2026-07-01']
    rk = {}
    for x in C['ranking_kelisto']:
        if x['modalidad'] == 'terceros':
            rk.setdefault(x['compania'], {})[x['fecha']] = x['precio_eur']
    orden = sorted((c for c in rk if sum(f in rk[c] for f in fechas) >= 2), key=lambda c: (-sum(f in rk[c] for f in fechas), c))
    t_rk = tabla('Precio a terceros para el mismo perfil, fecha a fecha', ['Compañía'] + ['#' + corto(f) for f in fechas],
                 [[c] + [eur(rk[c][f]) if f in rk[c] else '—' for f in fechas] for c in orden], ancha=True)
    cu = {}
    for x in C['primas_y_cuota']:
        cu.setdefault(x['compania'].replace(' España', ''), {})[x['periodo']] = x
    sg = lambda x: '—' if not x or x.get('variacion_pct') is None else ('+' if x['variacion_pct'] > 0 else '') + num(x['variacion_pct'], 1) + '&nbsp;%'
    pr = lambda x: '—' if not x else num(x['primas_millones_eur']) + '&nbsp;M€'
    t_cu = tabla('Primas de autos por compañía', ['Compañía', '#2025', '#Cambio en 2025', '#1.er semestre 2026', '#Cambio en el semestre', '#Cuota del mercado'],
                 [[c, pr(v.get('2025')), sg(v.get('2025')), pr(v.get('1S 2026')), sg(v.get('1S 2026')), num((v.get('1S 2026') or v['2025'])['cuota_calculada_pct'], 1) + '&nbsp;%' + ('' if v.get('1S 2026') else '<small>2025</small>')]
                  for c, v in sorted(cu.items(), key=lambda i: -(i[1].get('1S 2026') or i[1]['2025'])['cuota_calculada_pct'])], ancha=True)
    dic = [x for x in C['ranking_kelisto'] if x['fecha'] == '2026-12-01' and x['modalidad'] == 'terceros']
    mar = {(x['compania'], x['modalidad'][:3]): x for x in C['otros_estudios_puntuales'] if x['fecha'] == '2026-03-20'}
    t_dic = tabla('Últimos precios publicados, por compañía', ['Compañía', '#Terceros', '#Todo riesgo sin franquicia', 'Fecha y perfil'],
                  [[x['compania'], eur(x['precio_eur']), '—', f'Diciembre de 2026. Conductor de unos 40 años, SEAT Ibiza de 2015 ({fte(x["fuente"], "Kelisto")})'] for x in dic]
                  + [[c, eur(mar[c, 'ter']['precio_eur']), eur(mar[c, 'tod']['precio_eur']) if (c, 'tod') in mar else '—', f'Marzo de 2026. 44 años, Madrid, SEAT Ibiza de 2015, sin partes ({fte(mar[c, "ter"]["fuente"], "Kelisto")})'] for c in ('Mutua Madrileña', 'Línea Directa', 'Mapfre')], ancha=True)
    ld = [x for x in C['prima_media_calculada'] if x['compania'] == 'Línea Directa']

    F = S['factores_de_precio']
    g = lambda k, n: next(x for x in F[k] if x['grupo'].startswith(n))
    prov = {x['territorio']: x['eur'] for x in F['provincias'] if x['ambito'] != 'ccaa'}
    roams = next(x for x in F['provincias'] if x['territorio'] == 'España')
    ocu = F['combustible'][0]
    t_fa = tabla('Lo que más cambia el precio', ['Factor', '#Precio medio', '#Frente a', 'Fuente'], [
        ['Menos de 26 años', eur(g('edad', 'menos')['eur']), 'media de ' + eur(390), fte(g('edad', 'menos')['fuente'], 'CHECK24, ene 2025')],
        ['Soltero', eur(g('estado_civil', 'solt')['eur']), 'casado: ' + eur(g('estado_civil', 'cas')['eur']), fte(g('estado_civil', 'solt')['fuente'], 'CHECK24, 1T 2025')],
        ['12.000 km al año', eur(g('kilometraje', '12')['eur']), '6.000 km: ' + eur(g('kilometraje', 'unos')['eur']), fte(g('kilometraje', '12')['fuente'], 'CHECK24, 1S 2025')],
        ['Coche de 2021 a 2025', eur(g('antiguedad_coche', 'matriculado 2021')['eur']), 'de 2001 a 2010: ' + eur(g('antiguedad_coche', 'matriculado 2001')['eur']), fte(g('antiguedad_coche', 'matriculado 2021')['fuente'], 'CHECK24, may 2025')],
        ['Más de 115 CV', eur(pot[2]['eur']), 'hasta 90 CV: ' + eur(pot[0]['eur']), fte(pot[2]['fuente'], 'Asegurómetro, 4T 2025')],
        ['Vivir en Ceuta', eur(prov['Ceuta']), 'Cáceres: ' + eur(prov['Cáceres']), fte(roams['fuente'], 'Roams, 2025')],
    ], ancha=True)
    LCS, RC = 'https://www.boe.es/buscar/act.php?id=BOE-A-1980-22501', 'https://www.boe.es/buscar/act.php?id=BOE-A-2004-18911'
    ofi = {x['modalidad']: x for x in ev['ocu_rangos_2025']}
    ran = lambda k: f'{num(ofi[k]["min_eur"])} a {eur(ofi[k]["max_eur"])}'
    pregs = [
        ('¿Cuánto cuesta de media un seguro de coche?', f'Entre 390 y 470 € al año, según quién lo mida. CHECK24 da {eur(sep26["eur"])} de media en las pólizas contratadas en septiembre de 2026; las corredurías, 470 € en su cartera del segundo trimestre. No hay un precio medio oficial publicado en abierto.'),
        ('¿Cuánto ha subido el seguro de coche?', f'Un {num(d23)} % desde mayo de 2023 y un {num(an, 1)} % en el último año, según el índice de precios del INE de {fecha(ult)}. Los precios en general subieron un {num(g23)} % desde mayo de 2023.'),
        ('¿Qué compañía de seguros de coche es la más barata?', f'Depende del conductor y del coche. Para un conductor de unos 40 años con un SEAT Ibiza de 2015, Kelisto encontró en diciembre de 2026 los precios más bajos a terceros en {dic[0]["compania"]} ({eur(dic[0]["precio_eur"])}), {dic[1]["compania"]} ({eur(dic[1]["precio_eur"])}) y {dic[2]["compania"]} ({eur(dic[2]["precio_eur"])}). Con otro perfil el orden cambia.'),
        ('¿Con cuánta antelación debo avisar para cambiar de seguro?', 'Un mes antes de que venza la póliza, y por escrito. La aseguradora, si quiere cambiar las condiciones, tiene que avisarte con dos meses.'),
        ('¿Es más caro el seguro de un coche eléctrico?', f'Sí. La OCU calculó en 2026 que el todo riesgo de un eléctrico cuesta un {ocu["electrico_vs_gasolina_pct"]} % más que el de un gasolina equivalente, y un {ocu["hibrido_vs_gasolina_pct"]} % más en un híbrido. A terceros la diferencia baja: un 12,7 % según CHECK24 en 2025.'),
        ('¿Qué multa hay por circular sin seguro?', 'De 601 a 3.005 €, además del depósito del vehículo. El seguro es obligatorio aunque el coche esté parado, salvo que lo des de baja temporal en Tráfico.'),
    ]
    cuerpo = tool
    assert 2.5 < d23 / g23 < 3.5, 'revisar titular «el triple»'
    cuerpo += seccion('Desde 2023, el seguro sube el triple que los demás precios', graf + f'''<div class="g-txt" style="margin:40px 0 48px"><p>Entre 2015 y 2022 el seguro nunca subió más de un 3,5 % en un año. En junio de 2023 cambió la tendencia y lleva acumulado un {num(d23)} % desde entonces, frente al {num(g23)} % del conjunto de precios. La subida de 2026 fue la menor de las cuatro.</p><p>Con más perspectiva, la distancia desaparece: desde 2002 el seguro ha subido un {num(var(seg, ini, ult))} % y los precios en general, un {num(var(gen, ini, ult))} %. Pasó veinte años por detrás y se ha puesto al día en tres.</p></div>''' + t_an + f'<p class="nota">Variación de junio a junio, calculada por nosotros con los índices del INE. Último dato disponible: {fecha(ult)}. Esta parte se actualiza sola cada mes.</p>', 'evolucion')
    cuerpo += seccion('Cuánto cuesta un seguro, y por qué no hay una sola cifra', f'''<div class="g-txt" style="margin-bottom:36px"><p>Ningún organismo publica en abierto la prima media oficial. Lo que hay son tres medidas distintas, y mezclarlas lleva a titulares contradictorios. CHECK24 cuenta lo que la gente contrató. Las corredurías, lo que pagan sus clientes. Kelisto, lo que ofrecen las compañías, incluidos los todo riesgo más caros que casi nadie firma.</p></div>''' + t_med + f'''<p class="nota">Compara cada columna consigo misma, nunca entre sí. Fuentes: {fte(ch['2025']['fuente'], 'CHECK24')}, {fte(ase['4T 2025']['fuente'], 'Asegurómetro de ebroker')} y {fte(ke['2025']['fuente'], 'Kelisto')}. Kelisto cambió su método en 2026 y sus cifras nuevas no enlazan con las anteriores.</p>
<div class="g-txt" style="margin-top:40px"><p>Por coberturas, la OCU daba en junio de 2025 estos márgenes ({fte(ofi['terceros ampliado']['fuente'], 'nota de prensa')}): terceros ampliado, de {ran('terceros ampliado')}; todo riesgo con franquicia, de {ran('todo riesgo con franquicia')}; y sin franquicia, de {ran('todo riesgo sin franquicia')}.</p></div>''', 'precio-medio')
    cuerpo += seccion('Precio por compañía a lo largo del tiempo', t_rk + f'''<p class="nota">Precios del comparador Kelisto para un hombre de 42 años, sin partes, con un SEAT Ibiza de 85 CV y 13 años, en Madrid. Un guion significa que la compañía no salió entre las más baratas ese día, no que no ofrezca seguro. El coche siempre tiene 13 años, así que cada año es un modelo más moderno.</p>
<div class="g-txt" style="margin:40px 0"><p>Con este perfil, Direct Seguros pasó de {eur(rk['Direct Seguros']['2023-10-03'])} en octubre de 2023 a {eur(rk['Direct Seguros']['2026-07-01'])} en julio de 2026, y Qualitas de {eur(rk['Qualitas']['2023-10-03'])} a {eur(rk['Qualitas']['2026-07-01'])}. Son ofertas para cliente nuevo de las compañías más agresivas en precio. Mientras, el índice del INE seguía subiendo. Es una pista de dónde está el ahorro: en pedir precio fuera antes de renovar.</p></div>''' + t_dic + '<p class="nota">Son dos estudios con perfiles distintos: sirven para situar cada compañía, no para ordenarlas todas.</p>', 'companias')
    cuerpo += seccion('Qué compañías crecen', t_cu + f'''<p class="nota">Primas en millones de euros, de datos de ICEA publicados por {fte(C['primas_y_cuota'][0]['fuente'], 'Roams')}. La cuota es un cálculo nuestro sobre el total del sector. Que suban las primas no equivale a que suba el precio: también crecen por ganar clientes.</p>
<div class="g-txt" style="margin-top:40px"><p>Solo hemos podido calcular el ingreso medio por asegurado de Línea Directa, porque publica las dos cifras: {', '.join(eur(x['prima_media_calculada_eur']) + ' en ' + x['periodo'] for x in ld)}. Incluye motos.</p>
<p>El negocio ha vuelto a dar dinero. El ramo de autos ganó 718 millones de euros en 2025 y 536 solo en la primera mitad de 2026, un 53 % más que un año antes ({fte(S['evolucion_sector']['icea_unespa']['beneficio_autos'][2]['fuente'], 'Roams, con datos de ICEA')}). Eso da margen para negociar.</p></div>''', 'cuota')
    cuerpo += seccion('Qué te sube el precio', t_fa + f'<p class="nota">Cada fila compara dentro de un mismo estudio. Un eléctrico a todo riesgo costaba un {ocu["electrico_vs_gasolina_pct"]} % más que un gasolina en 2026 ({fte(ocu["fuente"], "OCU")}).</p>', 'factores')
    cuerpo += seccion('Antes de comprar el coche', '''<div class="g-txt"><ul>
<li><strong>Pide el seguro antes de firmar.</strong> Con el modelo y la versión basta para tener precio. Pídelo para cada motor que estés dudando: con más potencia, el precio sube.</li>
<li><strong>Si es de segunda mano, contrátalo antes de recogerlo.</strong> Apunta la hora de entrega en el <a href="/contrato-compraventa-coche">contrato de compraventa</a>: marca desde cuándo respondes tú del coche.</li>
<li><strong>Ajusta la cobertura al valor del coche.</strong> En un coche nuevo o financiado, todo riesgo con franquicia. Cuando valga menos de lo que pagarías en pocos años de diferencia, terceros ampliado.</li>
<li><strong>Declara los kilómetros reales.</strong> Pocos kilómetros bajan el precio, pero si mientes la compañía puede reducir la indemnización.</li>
<li><strong>Súmalo al resto.</strong> El seguro es una parte del gasto: mira el total en la <a href="/gastos-coche">calculadora de gastos</a>.</li></ul></div>''', 'antes-de-comprar')
    cuerpo += seccion('Tus derechos al renovar', f'''<div class="g-txt"><ul>
<li><strong>Un mes para irte.</strong> Avisa por escrito al menos un mes antes del vencimiento ({fte(LCS, 'Ley de Contrato de Seguro, art. 22')}).</li>
<li><strong>Dos meses para avisarte.</strong> La compañía debe comunicarte con esa antelación cualquier cambio del contrato.</li>
<li><strong>Tu historial es tuyo.</strong> Puedes pedir el certificado de siniestros de los últimos cinco años y tienen 15 días hábiles para dártelo ({fte(RC, 'RDL 8/2004, art. 2')}).</li>
<li><strong>Si no pagas.</strong> La cobertura se suspende un mes después del vencimiento.</li></ul></div>''', 'derechos')
    cuerpo += faq(pregs) + sigue(['/gastos-coche', '/que-coche-me-compro', '/contrato-compraventa-coche', '/porsche/coste-real'])
    cuerpo += fuentes([('INE, IPC por subclases, tabla 76128', 'https://www.ine.es/jaxiT3/Tabla.htm?t=76128')] + fuentes_de({k: v for k, v in S.items() if k not in ('subidas_y_ratio_combinado', 'derechos_del_asegurado')}) + [('BOE, Ley de Contrato de Seguro', LCS), ('BOE, RDL 8/2004', RC)])
    pagina('/seguros-coche', 'Precio del seguro de coche: evolución y compañías | MotorAtlas',
           f'El seguro de coche ha subido un {num(d23)} % desde mayo de 2023. Evolución desde 2002, precio por compañía y calculadora para saber si tu recibo ha subido de más.',
           'Cuánto cuesta el seguro de coche y cuánto ha subido',
           f'Un {num(d23)} % más que en mayo de 2023, según el INE. La media está entre 390 y 470 € al año, según quién la mida. Aquí tienes la evolución desde 2002, lo que publica cada compañía y una forma de saber si tu recibo ha subido más de la cuenta.',
           cuerpo, pregs, max(FECHA, S['generado'], IPC['actualizado']), app='Comparador de subida del seguro de coche', script=js,
           dataset=('Precio del seguro de coche en España', 'Índice mensual del INE y precios por fuente y compañía.', '/datos/guias/seguros.json'))
