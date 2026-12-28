"""/gastos-coche: cuánto cuesta mantener un coche, con calculadora."""
import json
from .comun import *

FECHA = '2026-12-26'


# Descuento a eléctricos con etiqueta CERO, resumido de `bonificacion_cero` (ordenanzas de 2026): (%, duración)
CERO = {
    'A Coruña': (60, 'año de matriculación y el siguiente'), 'Albacete': (75, 'sin límite'), 'Alicante': (75, 'primer año; 50 % y 30 % los dos siguientes, según calificación energética'),
    'Almería': (75, '4 años'), 'Ávila': (75, '5 años'), 'Badajoz': (75, '3 años; después, 10 %'), 'Barcelona': (75, '5 años'), 'Bilbao': (95, 'sin límite'),
    'Burgos': (75, 'sin límite'), 'Cáceres': (75, '2 años'), 'Cádiz': (50, 'sin límite'), 'Castelló de la Plana': (75, '8 años en un coche de 5 plazas'),
    'Ciudad Real': (75, 'sin límite'), 'Córdoba': (75, '5 años'), 'Cuenca': (50, 'sin límite'), 'Girona': (50, '3 años'), 'Granada': (75, '5 años'),
    'Guadalajara': (75, 'sin límite'), 'Huelva': (75, 'sin límite'), 'Huesca': (75, 'sin límite'), 'Jaén': (75, 'sin límite'),
    'Las Palmas de Gran Canaria': (75, 'sin límite'), 'León': (50, 'sin límite'), 'Lleida': (75, '3 años'), 'Logroño': (55, '4 años'), 'Lugo': (75, '3 años'),
    'Madrid': (75, 'sin límite'), 'Málaga': (75, '5 años'), 'Murcia': (75, '3 años'), 'Ourense': (60, '4 años'), 'Oviedo': (50, 'sin límite'),
    'Palencia': (75, 'sin límite'), 'Palma': (75, 'sin límite'), 'Pamplona / Iruña': (50, 'duración no indicada'), 'Salamanca': (75, 'sin límite'),
    'Donostia / San Sebastián': (95, '3 años'), 'Santa Cruz de Tenerife': (75, '6 años'), 'Santander': (75, 'sin límite'), 'Segovia': (75, '7 años'),
    'Sevilla': (75, '5 años'), 'Soria': (75, '4 años'), 'Tarragona': (50, 'sin límite indicado'), 'Teruel': (75, 'sin límite indicado'), 'Toledo': (75, 'sin límite'),
    'València': (75, 'sin límite, un coche por persona'), 'Valladolid': (75, 'sin límite'), 'Vitoria-Gasteiz': (90, '6 años'), 'Zamora': (75, 'sin límite'), 'Zaragoza': (75, 'sin límite'),
}

# Excepciones del ITP que las fuentes no recogen igual
EXC = {
    'Baleares': '8&nbsp;% con más de 15 CVF; 0&nbsp;% etiqueta CERO; 2&nbsp;% ECO. Las fuentes no coinciden: confírmalo',
    'Cantabria': 'Más de 10 años y menos de 2.000 cc: 45, 60 o 90 € según cilindrada. Las fuentes no coinciden: confírmalo',
    'Navarra': 'Con más de 10 años y base inferior a 40.000 € puede estar exento. Las fuentes no coinciden: confírmalo',
}


def modelo():
    """Supuestos del cálculo anual, compartidos por /gastos-coche y /que-coche-me-compro."""
    G, S = carga('gastos.json'), carga('seguros.json')
    en, co = G['3_energia'], G['4_consumos_reales']
    luz = next(m for m in en['pvpc']['meses'] if m['periodo'].startswith('2026 ('))
    hev = co['hibrido_no_enchufable']['pruebas_l_100km'].values()
    res = G['7_depreciacion']['valor_residual_3_anos']['conserva_pct']
    seg = next(x for x in S['evolucion_por_modalidad']['check24_anual'] if x['periodo'] == '2025')['eur']
    rev = G['5_mantenimiento']['revision_electrico_vs_combustion']
    neu = G['5_mantenimiento']
    return {
        'gasolina': en['carburante_semanal']['gasolina_95'], 'diesel': en['carburante_semanal']['diesel_a'],
        'casa': round(luz['valle_con_impuestos_calc'], 2), 'publica': en['carga_publica']['rapida_menos_150kw_mediana'],
        'consumo': {'gas': co['gasolina']['real_l_100km'], 'die': co['diesel']['real_l_100km'],
                    # sin media oficial: media de seis pruebas + 20 %, supuesto propio
                    'hev': round(sum(hev) / len(hev) * 1.2, 1), 'phev': co['hibrido_enchufable']['real_l_100km_gasolina'],
                    'bev': co['electrico']['real_kwh_100km']},
        'residual': {'gas': res['gasolina'], 'die': res['diesel'], 'hev': res['hibrido_no_enchufable'],
                     'phev': res['hibrido_enchufable'], 'bev': res['electrico']},
        'seguro': seg, 'seguro_bev': 1.127,
        'revision': {'comb': rev['combustion'], 'bev': rev['electrico']},
        'neumatico_km': neu['neumaticos_juego_4']['media'] / neu['neumaticos_duracion_km']['valor'],
    }


def fuentes_de(d):
    out = []
    def rec(x):
        if isinstance(x, dict):
            if isinstance(x.get('fuente'), str):
                out.append((x.get('fuente_nombre') or x['fuente'], x['fuente']))
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(d)
    return out


def genera():
    G, S, MO = carga('gastos.json'), carga('seguros.json'), modelo()
    iv, itv, en, imp = G['1_ivtm'], G['2_itv'], G['3_energia'], G['6_impuestos_y_tasas']
    caps = sorted((c for c in iv['capitales_2026'] if c.get('cuota_8_a_11_99_cvf')), key=lambda c: c['ciudad'].replace('Á', 'A').replace('Ó', 'O'))
    completas = [c for c in caps if c.get('cuota_12_a_15_99_cvf')]
    hac = G['7_depreciacion']['tabla_hacienda_2026']

    def pct(c):
        return CERO.get(c['ciudad'], (0, ''))[0]

    def desc(c):
        if c['ciudad'] in CERO:
            p, t = CERO[c['ciudad']]
            return f'{p}&nbsp;%, <a href="{e(c["fuente"])}" rel="noopener">{t}</a>'
        return 'La ordenanza no lo recoge' if c['ciudad'] == 'Pontevedra' else 'Sin dato'

    ciud = {c['ciudad']: [c['cuota_menos_8_cvf'], c['cuota_8_a_11_99_cvf'], c['cuota_12_a_15_99_cvf'], c['cuota_16_a_19_99_cvf'], c['cuota_20_o_mas_cvf'], pct(c)] for c in completas}
    itvs = {t['territorio']: [t['gasolina_total_con_tasa_calculado'], t['diesel_total_con_tasa_calculado']] for t in itv['tarifas_2026']}

    # Ejemplo fijo del texto: mismo cálculo que la calculadora con sus valores iniciales
    def ejemplo(t, km=12000, valor=25000):
        c = MO['consumo'][t]
        e_ = km / 100 * c * {'gas': MO['gasolina'], 'die': MO['diesel'], 'hev': MO['gasolina'], 'phev': MO['gasolina'], 'bev': MO['casa']}[t]
        q = ciud['Madrid'][1]
        return {'Pérdida de valor': valor * (100 - MO['residual'][t]) / 300, 'Energía': e_, 'Seguro': MO['seguro'] * (MO['seguro_bev'] if t == 'bev' else 1),
                'Taller y neumáticos': (MO['revision']['bev'] if t == 'bev' else MO['revision']['comb']) + km * MO['neumatico_km'],
                'Impuesto de circulación': q * (1 - (ciud['Madrid'][5] / 100 if t == 'bev' else 0)), 'ITV': 0}
    eg, eb = ejemplo('gas'), ejemplo('bev')
    tg, tb = sum(eg.values()), sum(eb.values())
    sin = tg - eg['Pérdida de valor']

    ops_c = ''.join(f'<option{" selected" if c == "Madrid" else ""}>{c}</option>' for c in ciud)
    ops_i = ''.join(f'<option{" selected" if t == "Comunidad de Madrid" else ""}>{t}</option>' for t in itvs)
    tool = f'''<section class="tool" id="calculadora" aria-labelledby="t-calc"><div class="wrap">
<form id="f">
<fieldset><legend>Motor</legend><div class="opts">
<label><input type="radio" name="m" value="gas" checked><span>Gasolina</span></label><label><input type="radio" name="m" value="die"><span>Diésel</span></label>
<label><input type="radio" name="m" value="hev"><span>Híbrido</span></label><label><input type="radio" name="m" value="phev"><span>Enchufable</span></label>
<label><input type="radio" name="m" value="bev"><span>Eléctrico</span></label></div></fieldset>
<fieldset><legend>Antigüedad</legend><div class="opts">
<label><input type="radio" name="a" value="0" checked><span>Nuevo</span></label><label><input type="radio" name="a" value="5"><span>5 años</span></label>
<label><input type="radio" name="a" value="10"><span>10 años o más</span></label></div></fieldset>
<div><label class="lab" for="v">Valor del coche hoy <output id="o-v" data-prerender></output></label><input type="range" id="v" min="2000" max="100000" step="1000" value="25000"></div>
<div><label class="lab" for="km">Kilómetros al año <output id="o-km" data-prerender></output></label><input type="range" id="km" min="2000" max="40000" step="1000" value="12000"></div>
<div><label class="lab" for="sg">Tu seguro al año <output id="o-sg" data-prerender></output></label><input type="range" id="sg" min="150" max="2500" step="1" value="{MO['seguro']}"></div>
<div><label class="lab" for="c">Ciudad (impuesto de circulación)</label><select id="c">{ops_c}</select></div>
<div><label class="lab" for="p">Potencia fiscal</label><select id="p"><option value="0">Menos de 8 CVF</option><option value="1" selected>De 8 a 11,99 CVF</option><option value="2">De 12 a 15,99 CVF</option><option value="3">De 16 a 19,99 CVF</option><option value="4">20 CVF o más</option></select></div>
<div><label class="lab" for="i">Comunidad (ITV)</label><select id="i">{ops_i}</select></div>
<div><label class="lab" for="g">Garaje al mes <output id="o-g" data-prerender></output></label><input type="range" id="g" min="0" max="250" step="5" value="0"></div>
<fieldset id="recarga" hidden><legend>¿Dónde cargas?</legend><div class="opts"><label><input type="radio" name="r" value="casa" checked><span>En casa</span></label><label><input type="radio" name="r" value="pub"><span>En la calle</span></label></div></fieldset>
</form>
<div aria-live="polite"><h2 class="res-titulo" id="t-calc">Tu coche cuesta al año</h2>
<p class="total"><strong id="tot" data-prerender></strong><span id="mes" data-prerender></span></p><div class="barras" id="b" data-prerender></div>
<p class="nota" id="n" data-prerender></p></div></div></section>'''

    js = '''<script src="/assets/guia.js?v=1"></script><script>
(function(){
var M=@@M@@,C=@@C@@,I=@@I@@,$=function(i){return document.getElementById(i)},f=$('f');
function calc(){
 var m=f.m.value,a=+f.a.value,v=+$('v').value,km=+$('km').value,sg=+$('sg').value,g=+$('g').value,c=C[$('c').value],it=I[$('i').value],ev=m==='bev';
 $('o-v').textContent=eur(v);$('o-km').textContent=km.toLocaleString('es-ES',{useGrouping:'always'})+' km';$('o-sg').textContent=eur(sg);$('o-g').textContent=g?eur(g):'No pago';$('recarga').hidden=!ev;
 var pr=ev?(f.r.value==='casa'?M.casa:M.publica):(m==='die'?M.diesel:M.gasolina);
 var dep=a===0?v*(100-M.residual[m])/300:v*(a===5?.128:.082);
 var itv=a===0?0:(a===5?.5:1)*it[m==='die'?1:0];
 var q=c[+$('p').value]*(ev?1-c[5]/100:1);
 var L=[['Pérdida de valor',dep],['Energía',km/100*M.consumo[m]*pr],['Seguro',sg],['Taller y neumáticos',(ev?M.revision.bev:M.revision.comb)+km*M.neumatico_km],['Garaje',g*12],['Impuesto de circulación',q],['ITV',itv]];
 var T=L.reduce(function(s,x){return s+x[1]},0),mx=Math.max.apply(0,L.map(function(x){return x[1]}));
 $('tot').textContent=eur(T);$('mes').textContent=eur(T/12)+' al mes · '+(T/km).toLocaleString('es-ES',{maximumFractionDigits:2,minimumFractionDigits:2})+' € por kilómetro';
 $('b').innerHTML=L.filter(function(x){return x[1]>0}).map(function(x){return '<div><span>'+x[0]+'</span><span class="pista"><i style="width:'+(x[1]/mx*100)+'%"></i></span><span class="v">'+eur(x[1])+'</span></div>'}).join('');
 $('n').textContent='Sin contar la pérdida de valor, salen de tu cuenta '+eur(T-dep)+' al año.'+(a===0?' Un turismo particular no pasa ITV hasta los cuatro años.':'')+(ev&&c[5]?' Incluye el descuento del '+c[5]+' % en el impuesto de circulación; en algunas ciudades solo dura unos años o hay que pedirlo.':'');
}
f.addEventListener('input',calc);f.addEventListener('submit',function(e){e.preventDefault()});calc();
})();</script>'''.replace('@@M@@', json.dumps(MO)).replace('@@C@@', json.dumps(ciud, ensure_ascii=False)).replace('@@I@@', json.dumps(itvs, ensure_ascii=False))

    cons = MO['consumo']
    pre = {'gas': MO['gasolina'], 'die': MO['diesel'], 'hev': MO['gasolina'], 'phev': MO['gasolina']}
    NOM = {'gas': 'Gasolina', 'die': 'Diésel', 'hev': 'Híbrido', 'phev': 'Enchufable'}
    filas = [[NOM[k], num(cons[k], 1) + ' l', eur(cons[k] * pre[k], 2), eur(cons[k] * pre[k] * 120)] for k in NOM]
    filas += [['Eléctrico, en casa de madrugada', num(cons['bev']) + ' kWh', eur(cons['bev'] * MO['casa'], 2), eur(cons['bev'] * MO['casa'] * 120)],
              ['Eléctrico, en cargador rápido', num(cons['bev']) + ' kWh', eur(cons['bev'] * MO['publica'], 2), eur(cons['bev'] * MO['publica'] * 120)]]
    t_en = tabla('Coste de la energía con precios de diciembre de 2026', ['Motor', '#Consumo real a los 100 km', '#Coste a los 100 km', '#12.000 km al año'], filas)
    t_iv = tabla('Impuesto de circulación 2026 por capital', ['Ciudad', '#8 a 11,99 CVF', '#12 a 15,99 CVF', 'Descuento a un eléctrico'],
                 [[c['ciudad'], eur(c['cuota_8_a_11_99_cvf'], 2), eur(c['cuota_12_a_15_99_cvf'], 2) if c.get('cuota_12_a_15_99_cvf') else '—', desc(c)] for c in caps], ancha=True)
    t_itv = tabla('Precio de la ITV en 2026, con IVA y tasa de Tráfico', ['Comunidad', '#Gasolina', '#Diésel'],
                  [[t['territorio'], eur(t['gasolina_total_con_tasa_calculado'], 2), eur(t['diesel_total_con_tasa_calculado'], 2)] for t in itv['tarifas_2026']])
    t_itp = tabla('Impuesto de transmisiones al comprar un coche usado a un particular', ['Comunidad', '#Tipo general', 'Excepciones'],
                  [[t['territorio'], num(t['tipo_general_pct'], 1 if t['tipo_general_pct'] % 1 else 0) + '&nbsp;%', EXC.get(t['territorio'], (t.get('excepciones') or '—').replace('%', '&nbsp;%'))] for t in imp['itp_turismo_usado_2026']], ancha=True)
    t_hac = tabla('Porcentaje del precio de nuevo según la antigüedad', ['Antigüedad', '#Valor fiscal'], [[h['anos'].capitalize(), f'{h["porcentaje"]}&nbsp;%'] for h in hac['turismos']])
    r3 = G['7_depreciacion']['valor_residual_3_anos']
    t_res = tabla('Qué parte del precio conserva un coche a los tres años', ['Motor', '#Conserva', '#Pierde sobre 25.000 €'],
                  [[n, num(MO['residual'][k], 1) + '&nbsp;%', eur(25000 * (100 - MO['residual'][k]) / 100)] for k, n in [('hev', 'Híbrido no enchufable'), ('gas', 'Gasolina'), ('phev', 'Enchufable'), ('die', 'Diésel'), ('bev', 'Eléctrico')]])
    mant = G['5_mantenimiento']
    gar = G['8_garaje_y_gasto_total']['garaje_alquiler_medio_mes']
    pregs = [
        ('¿Cuánto cuesta mantener un coche al año en España?', f'Con 12.000 km al año, un gasolina nuevo de 25.000 € cuesta unos {eur(round(tg, -1))} si cuentas lo que pierde de valor, y unos {eur(round(sin, -1))} si solo miras lo que pagas. El RACE estima entre 2.000 y 3.500 € al año para 15.000 km, sin financiación ni depreciación.'),
        ('¿Cuál es el mayor gasto de un coche?', f'En un coche nuevo, la pérdida de valor: un gasolina conserva de media el {num(MO["residual"]["gas"], 1)} % de su precio a los tres años y un eléctrico, el {num(MO["residual"]["bev"])} %. A partir de los cinco o seis años, pasan delante el combustible y el seguro.'),
        ('¿Cuánto se paga de impuesto de circulación?', f'Depende de la ciudad y de la potencia fiscal. En un coche de 8 a 11,99 CVF, las capitales van de {eur(min(c["cuota_8_a_11_99_cvf"] for c in caps), 2)} a {eur(max(c["cuota_8_a_11_99_cvf"] for c in caps), 2)} en 2026.'),
        ('¿Cuánto cuesta la ITV?', f'De media, {eur(itv["media_estatal"]["gasolina"], 2)} en gasolina y {eur(itv["media_estatal"]["diesel"], 2)} en diésel, más {eur(itv["tasa_trafico"]["valor"], 2)} de tasa. No se pasa hasta los cuatro años, luego cada dos y, desde los diez, cada año.'),
        ('¿Cuánto cuesta cambiar de nombre un coche?', f'La tasa de Tráfico es de {eur(imp["tasas_dgt_2026"]["transferencia_1_5"], 2)}. A eso se suma el impuesto de transmisiones, del 3 al 6 % según la comunidad, que se calcula al menos sobre el valor de las tablas de Hacienda.'),
        ('¿Sale más barato mantener un eléctrico?', f'En el día a día sí, si cargas en casa: unos {eur(cons["bev"] * MO["casa"], 2)} a los 100 km frente a {eur(cons["gas"] * MO["gasolina"], 2)} de un gasolina. Pero pierde más valor en los primeros años. Compara tu caso en <a href="/que-coche-me-compro">qué coche me compro</a>.'),
    ]
    cuerpo = tool
    cuerpo += seccion('De dónde sale cada euro', f'''<div class="g-txt"><p>La calculadora arranca con un gasolina nuevo de 25.000 €, 12.000 km al año y Madrid como ciudad. Con esos datos salen {eur(tg)} al año, de los que {eur(eg['Pérdida de valor'])} son pérdida de valor: dinero que no ves salir hasta que lo vendes. El mismo gasto en un eléctrico cargado en casa sería de {eur(tb)}.</p>
<p>El resto son medias publicadas. El consumo es el real medido en coches europeos, no el homologado; el seguro parte de {MO['seguro']} €, la media de las pólizas contratadas en CHECK24 en 2025; y el taller, de los {MO['revision']['comb']} € de revisión anual que calcula la OCU más el desgaste de neumáticos. No incluye averías, multas, peajes ni aparcamiento.</p></div>''', 'metodo')
    cuerpo += seccion('Combustible o electricidad', t_en + f'''<p class="nota">Gasolina a {num(MO['gasolina'], 3)} €/l y diésel a {num(MO['diesel'], 3)} €/l ({fte(en['carburante_semanal']['fuente'], 'Comisión Europea, 24-12-2026')}). Luz en horario valle a {num(MO['casa'], 2)} €/kWh, media de 2026 con impuestos, y cargador rápido a {num(MO['publica'], 2)} €/kWh. El consumo del híbrido es un supuesto nuestro: media de seis pruebas más un 20 %. El del enchufable es la media real de uso, que incluye a quien apenas lo carga, y no suma la electricidad.</p>
<p class="nota">Los precios de los carburantes llevan una rebaja fiscal que en enero de 2027 es de 15 céntimos en gasolina y 20 en diésel. Termina el 31 de enero de 2027 si no se prorroga ({fte(en['rebaja_fiscal']['fuente'], 'BOE')}).</p>''', 'combustible')
    cuerpo += seccion('Lo que pierde de valor', t_res + f'<p class="nota">Datos de cierre de 2025 del índice Ganvam-DAT ({fte(r3["fuente"], "Infobae")}). El gasolina se mide con unos 60.000 km y el diésel con unos 90.000.</p>', 'depreciacion')
    cuerpo += seccion('Impuesto de circulación en las capitales', t_iv + f'<p class="nota">Cuotas de 2026 y descuentos resumidos a partir de cada ordenanza, recopilados por Guía Fiscal; el enlace de cada fila lleva a su ficha. Muchas ciudades exigen pedir el descuento y algunas lo dan también a enchufables. El recibo de 2027 puede cambiar. La ley fija el máximo en el doble de la tarifa básica ({fte(iv["cuota_legal_base"]["fuente"], "BOE")}); el País Vasco y Navarra tienen tarifas propias. Bilbao, San Sebastián, Ceuta y Melilla no están en la calculadora porque nos falta alguno de sus tramos.</p>', 'ivtm')
    cuerpo += seccion('Precio de la ITV por comunidad', t_itv + f'<p class="nota">Tarifas de {fte(itv["tarifas_2026"][0]["fuente"], "FACUA")} con IVA, más {eur(itv["tasa_trafico"]["valor"], 2)} de tasa. Con la ITV caducada, la multa es de 200 €.</p>', 'itv')
    cuerpo += seccion('Seguro, taller y garaje', f'''<div class="g-txt"><ul>
<li><strong>Seguro.</strong> Lo que más cambia de una persona a otra: un conductor de menos de 26 años pagaba un 60 % más que la media en enero de 2025, según CHECK24. Mira cómo han subido los precios en <a href="/seguros-coche">seguros de coche</a>.</li>
<li><strong>Taller.</strong> La hora cuesta de media {eur(mant['hora_taller_sin_iva']['oficial_aplicada'])} en un servicio oficial y {eur(mant['hora_taller_sin_iva']['independiente_sin_red_aplicada'], 2)} en un taller independiente, sin IVA ({fte(mant['hora_taller_sin_iva']['fuente'], 'Ganvam-GiPA')}). La revisión anual, {eur(mant['revision_anual']['taller_oficial_media'])} frente a {eur(mant['revision_anual']['multimarca_media'])} ({fte(mant['revision_anual']['fuente'], 'OCU')}).</li>
<li><strong>Garaje.</strong> Una plaza de alquiler cuesta de media {eur(gar['espana'], 2)} al mes en España ({fte(gar['fuente'], 'Índice Fotocasa')}). En una ciudad grande puede ser más que el combustible.</li></ul></div>''', 'seguro-taller')
    cuerpo += seccion('Si compras de segunda mano: impuesto y papeles', t_itp + f'''<p class="nota">Tipos de 2026 según fuentes secundarias; confirma el tuyo en tu agencia tributaria autonómica, sobre todo en Cantabria, Baleares y Navarra. Comprando a un profesional no pagas este impuesto. Para firmar la venta, tienes un <a href="/contrato-compraventa-coche">contrato de compraventa rellenable</a>. La tasa de Tráfico por la transferencia es de {eur(imp['tasas_dgt_2026']['transferencia_1_5'], 2)} ({fte(imp['tasas_dgt_2026']['fuente'], 'RACE')}).</p>
<div style="margin-top:56px">{t_hac}</div><p class="nota">Tabla oficial de 2026 ({fte(hac['fuente'], 'Orden HAC/1501/2025, BOE')}). Se aplica sobre el precio de nuevo del modelo y fija el valor mínimo para el impuesto. Es un valor fiscal, no un precio de mercado. A 26 de diciembre de 2026 no se había publicado la de 2027.</p>''', 'transferencia')
    z = G['9_zbe_etiquetas_v16']
    cuerpo += seccion('Etiqueta y zonas de bajas emisiones', f'''<div class="g-txt"><ul>
<li><strong>Madrid.</strong> Un turismo sin etiqueta y de fuera no puede circular por el municipio. Los empadronados con el coche de alta en Madrid desde 2022 sí pueden, mientras se cumplan los límites de contaminación ({fte(z['madrid']['fuente'], 'Demócrata')}).</li>
<li><strong>Barcelona.</strong> Prohibido sin etiqueta los laborables de 7:00 a 20:00 ({fte(z['barcelona_sin_etiqueta']['fuente'], 'AMB')}). La etiqueta B queda fuera desde el 1 de enero de 2028 ({fte(z['barcelona_etiqueta_b']['fuente'], 'RACE')}).</li>
<li><strong>Multa.</strong> 200 €, 100 € por pronto pago.</li>
<li><strong>Baliza V16.</strong> Obligatoria desde el 1 de enero de 2026; no llevarla cuesta 80 € ({fte(z['v16']['fuente'], 'Ministerio del Interior')}).</li></ul></div>''', 'zbe')
    cuerpo += faq(pregs) + sigue(['/que-coche-me-compro', '/seguros-coche', '/ayudas-coche', '/porsche/coste-real'])
    g2 = {k: v for k, v in G.items() if k != '1_ivtm'}
    cuerpo += fuentes(fuentes_de({'a': iv['cuota_legal_base'], 'b': iv['resumen_aea_2026'], 'c': iv['mediana_50_capitales_8_11_99']}) + fuentes_de(g2))
    pagina('/gastos-coche', 'Cuánto cuesta mantener un coche en España: calculadora | MotorAtlas',
           'Calcula lo que cuesta tu coche al año: combustible, seguro, impuesto de circulación, ITV, taller y pérdida de valor. Con tarifas por ciudad y comunidad.',
           'Cuánto cuesta mantener un coche en España',
           f'Un gasolina nuevo de 25.000 € que hace 12.000 km al año cuesta unos {eur(round(tg, -1))} anuales. Más de la mitad es pérdida de valor; lo que pagas de tu bolsillo ronda los {eur(round(sin, -1))}. Cambia los datos y mira tu caso.',
           cuerpo, pregs, FECHA, app='Calculadora de gastos de un coche', script=js,
           dataset=('Gastos de mantener un coche en España', 'Impuesto de circulación, ITV, energía, taller, impuestos y depreciación.', '/datos/guias/gastos.json'))
    assert eg['Pérdida de valor'] > tg / 2, 'revisar el texto de la entradilla'
