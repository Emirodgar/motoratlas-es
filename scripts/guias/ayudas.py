"""/ayudas-coche: ayudas públicas y ventajas fiscales, con calculadora."""
import json
from .comun import *

FECHA = '2026-12-26'
# Lo que se puede pedir o deducir en cada comunidad, resumido de datos/guias/ayudas.json
RESUMEN = {
    'Andalucía': ('Cerrada', 'Plan Renove: 4.000 € por achatarrar un coche de 10 años o más. Terminó el 15-11-2026 y no admitía eléctricos.', ''),
    'Aragón': ('Sin ayuda localizada', '', ''),
    'Asturias': ('Cerrada', 'Plan Renove: 2.400 € con achatarramiento, para turismos de hasta 20.000 € sin impuestos. No admitía etiqueta CERO. El plazo de solicitud terminó el 30-11-2026.', '15 % de deducción en eléctricos, con base de hasta 50.000 € (ejercicio 2025).'),
    'Baleares': ('Sin ayuda localizada', '', ''),
    'Canarias': ('Ventaja fiscal', 'Sin ayuda directa a particulares, pero el IGIC es del 0 % en eléctricos y en híbridos de hasta 110 g/km de CO2.', ''),
    'Cantabria': ('Cerrada', 'Plan Renove V: de 1.300 a 2.000 €, más 1.000 € del concesionario. Terminó el 31-10-2026.', ''),
    'Castilla-La Mancha': ('Sin ayuda localizada', '', ''),
    'Castilla y León': ('Solo deducción', '', '15 %, hasta 4.000 € por vehículo menos la deducción estatal, en coches de hasta 40.000 € con impuestos (ejercicio 2025).'),
    'Cataluña': ('Sin ayuda localizada', 'Descuento del 75 % para eléctricos en las autopistas de la Generalitat con EcoviaT.', ''),
    'Comunitat Valenciana': ('Sin ayuda localizada', '', ''),
    'Extremadura': ('Sin ayuda localizada', '', ''),
    'Galicia': ('Cerrada', 'Renova o teu vehículo: 2.000 o 3.000 €, más 1.000 € del concesionario. Crédito agotado.', ''),
    'La Rioja': ('Cerrada', 'ADER CAR: 2.500 €, más 1.500 € del concesionario. Agotada en mayo de 2026.', 'Solo furgonetas, ciclomotores y bicis eléctricas; los turismos no entran (ejercicio 2025).'),
    'Madrid': ('Abierta', 'Plan Mueve Madrid: 2.000 € por achatarrar un vehículo sin etiqueta y comprar un turismo ECO o CERO. Hasta el 31-12-2028.', ''),
    'Murcia': ('Solo deducción', '', 'Del 15 al 30 % según renta, hasta 7.000 €. El punto de recarga, 100 % hasta 4.000 € (ejercicio 2025).'),
    'Navarra': ('Presentada', 'Tximista Auto 2027: hasta 5.000 € por un eléctrico montado en la UE y hasta 2.500 € si viene de fuera, para compras desde el 1-11-2026. Se podrá pedir desde que salga en el Boletín Oficial de Navarra hasta el 31-10-2027; a 26-12-2026 no nos consta publicada.', 'Foral: 30 % en eléctricos y 5 % en enchufables. Desde 2027, 15 % si el eléctrico no es de la UE.'),
    'País Vasco': ('Solo deducción', 'Sin convocatoria en 2026.', 'Forales: Gipuzkoa, 5 %; Álava, 5 % o 10 % con achatarramiento. Ambas con base máxima de 40.000 €. Bizkaia, sin comprobar.'),
    'Ceuta': ('Sin ayuda localizada', '', ''),
    'Melilla': ('Sin ayuda localizada', '', ''),
}


def genera():
    D = carga('ayudas.json')
    P = D['1_programa_estatal_auto_plus']
    LEY = 'https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764'
    BOE_AUTO = 'https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-16010'
    PANEL = 'https://www.mintur.gob.es/PortalAyudas/programa-auto/Estadisticas/Estadisticas/PLAN%20AUTO%20-%20Panel%20L1.pdf'
    AEAT = 'https://sede.agenciatributaria.gob.es/Sede/vehiculos-embarcaciones/deduccion-irpf-adquisicion-vehiculos-electricos/deduccion-adquisicion-vehiculos-electricos-enchufables/porcentaje-deduccion-que-periodo-impositivo-aplica.html'
    AEAT_CUADRO = D['3_deduccion_irpf_estatal']['datos'][2]['fuente']
    NOVED = D['3_deduccion_irpf_estatal']['datos'][1]['fuente']
    CAE = D['7_cae']['datos'][0]['fuente']
    IVTM = D['6_locales_y_otros_impuestos']['ivtm']
    otros = D['6_locales_y_otros_impuestos']

    t_estado = tabla('Ayudas estatales, a ' + fecha(FECHA), ['Ayuda', 'Cuánto', 'Estado', 'Fuente'], [
        ['Deducción en el IRPF por el coche', '15 %, hasta 3.000 €', '<span data-caduca="2026-12-31">Coches matriculados antes del 31-12-2026, o con el 25 % pagado en 2026. Sin prórroga aprobada</span>', fte(AEAT, 'Agencia Tributaria')],
        ['Deducción en el IRPF por el punto de recarga', '15 %, hasta 600 €', '<span data-caduca="2026-12-31">Instalación pagada y terminada en 2026. Sin prórroga aprobada</span>', fte(NOVED, 'Agencia Tributaria')],
        ['Programa Auto+ (particulares)', 'Hasta 4.500 € por turismo', '<span data-caduca="2026-12-31">Sin fondos. Lista de espera hasta el 31-12-2026 a las 14:00. Sin convocatoria para 2027</span>', fte(BOE_AUTO, 'BOE') + ' · ' + fte(PANEL, 'Ministerio')],
        ['Programa Auto+ (autónomos)', 'Hasta 6.000 € por turismo', '<span data-caduca="2026-12-31">Pedidos 27,96 M€ para 8 M€ disponibles. Sin convocatoria para 2027</span>', fte(P['datos'][4]['fuente'], 'Ministerio')],
        ['MOVES III', '—', 'Cerrado desde el 31-12-2025. Solo se pagan expedientes ya presentados', fte(D['2_moves_iii_y_recarga']['datos'][0]['fuente'], 'Comunidad de Madrid')],
        ['Certificados de ahorro (CAE)', 'Unos 200-700 €', 'Vigente. Lo paga un intermediario, no el Estado', fte(CAE, 'BOE')],
    ], ancha=True)

    filas, att = [], []
    por = {c['comunidad']: c for c in D['5_ayudas_autonomicas']['directas']}
    ded = {}
    for x in D['5_ayudas_autonomicas']['deducciones_irpf']:
        ded.setdefault({'Gipuzkoa': 'País Vasco', 'Álava': 'País Vasco'}.get(x['ambito'], x['ambito']), []).append(x['fuente'])
    for c, (estado, ayuda, dedu) in RESUMEN.items():
        fs = []
        for f in [d['fuente'] for d in por[c]['datos']] + ded.get(c, []):
            if f not in fs:
                fs.append(f)
        enl = ' · '.join(fte(f, str(i + 1)) for i, f in enumerate(fs[:4])) if estado != 'Sin ayuda localizada' or ayuda else fte(fs[0], '1')
        filas.append([c, estado, ayuda or '—', dedu or '—', enl])
    t_ccaa = tabla('Ayudas y deducciones por comunidad', ['Comunidad', 'Estado', 'Ayuda directa', 'Deducción en renta', 'Fuentes'], filas, ancha=True)

    apar = {a['ciudad']: a for a in otros['aparcamiento_regulado']}
    ciudades = []
    for c in ['Madrid', 'Barcelona', 'València', 'Sevilla', 'Zaragoza', 'Málaga', 'Bilbao']:
        i = [x for x in IVTM if x.get('ciudad') == c][-1]
        ciudades.append([c, i['dato'].split(': ', 1)[1] if ': ' in i['dato'] else i['dato'], apar[c]['dato'], fte(i['fuente'], 'IVTM') + ' · ' + fte(apar[c]['fuente'], 'Aparcamiento')])
    t_ciu = tabla('Impuesto de circulación y aparcamiento en siete ciudades', ['Ciudad', 'Descuento en el impuesto de circulación', 'Zona azul y verde', 'Fuentes'], ciudades, ancha=True)

    ej = P['calculo']['ejemplos_M1_particular_eur']
    t_auto = tabla('Importe de Auto+ para un turismo de particular', ['Coche', '#Hasta 35.000 € sin IVA', '#De 35.000 a 45.000 €'], [
        ['Eléctrico montado en la UE con batería de la UE', eur(ej['electrico_hasta_35000_montaje_y_bateria_UE']), eur(ej['electrico_mas_35000_montaje_y_bateria_UE'])],
        ['Eléctrico montado en la UE', eur(ej['electrico_hasta_35000_montaje_UE']), eur(ej['electrico_mas_35000_montaje_UE'])],
        ['Eléctrico fabricado fuera de la UE', eur(ej['electrico_hasta_35000_fuera_UE']), eur(ej['electrico_mas_35000_fuera_UE'])],
        ['Enchufable montado en la UE con batería de la UE', eur(ej['enchufable_hasta_35000_montaje_y_bateria_UE']), eur(ej['enchufable_mas_35000_montaje_y_bateria_UE'])],
    ])

    opts = ''.join(f'<option>{c}</option>' for c in RESUMEN)
    herramienta = f'''<section class="tool" id="calculadora" aria-labelledby="t-calc"><div class="wrap">
<form id="f">
<fieldset><legend>¿Qué coche quieres?</legend><div class="opts">
<label><input type="radio" name="tipo" value="bev" checked><span>Eléctrico</span></label>
<label><input type="radio" name="tipo" value="phev"><span>Enchufable</span></label>
<label><input type="radio" name="tipo" value="otro"><span>Híbrido, gasolina o diésel</span></label></div></fieldset>
<div><label class="lab" for="precio">Precio con impuestos <output id="o-precio" data-prerender></output></label>
<input type="range" id="precio" min="12000" max="80000" step="500" value="30000"></div>
<fieldset><legend>¿Dónde se fabrica?</legend><div class="opts">
<label><input type="radio" name="ue" value="0"><span>Fuera de la UE</span></label>
<label><input type="radio" name="ue" value="15" checked><span>En la UE</span></label>
<label><input type="radio" name="ue" value="25"><span>UE, batería incluida</span></label></div></fieldset>
<div><label class="lab" for="ccaa">Comunidad donde vives</label><select id="ccaa">{opts}</select></div>
<div><label class="lab" for="punto">Coste del punto de recarga <output id="o-punto" data-prerender></output></label>
<input type="range" id="punto" min="0" max="4000" step="100" value="0"></div>
<fieldset id="f-pago" hidden><legend>¿Pagaste al menos el 25 % del coche en 2026?</legend><div class="opts">
<label><input type="radio" name="pago" value="0" checked><span>No</span></label>
<label><input type="radio" name="pago" value="1"><span>Sí</span></label></div></fieldset>
</form>
<div aria-live="polite"><h2 class="res-titulo" id="t-calc">Lo que puedes pedir</h2>
<p class="res-sub">Compra nueva de un particular, no vinculada a una actividad económica.</p>
<ul class="res-lista" id="res" data-prerender></ul></div>
</div></section>'''

    js = '''<script src="/assets/guia.js?v=1"></script><script>
(function(){
var R=@@R@@, f=document.getElementById('f'), $=function(i){return document.getElementById(i)};
$('ccaa').value='Madrid';
// Desde el 1-1-2027 la deducción estatal solo queda para quien pagó el 25 % en 2026. Si se aprueba una prórroga, quitar.
var FIN=new Date()>=new Date(2027,0,1);
function li(n,p,d,q){return '<li><span class="nm">'+n+'</span><span class="pr">'+p+'</span><span class="de">'+d+'</span><p class="pq">'+q+'</p></li>'}
function calc(){
  var t=f.tipo.value, p=+$('precio').value, pt=+$('punto').value, ue=+f.ue.value, c=$('ccaa').value, igic=/Canarias|Ceuta|Melilla/.test(c);
  $('o-precio').textContent=eur(p); $('o-punto').textContent=pt?eur(pt):'No lo necesito';
  var neto=igic?p:p/1.21, paga=f.pago.value==='1', foral=c==='Navarra'||c==='País Vasco', h='', r=R[c], cero=t!=='otro';
  $('f-pago').hidden=!FIN||!cero||foral;
  if(cero&&foral) h+=li('Deducción estatal en el IRPF','No aplica','Renta foral','En Navarra y el País Vasco declaras la renta con tu hacienda foral: mira abajo su propia deducción.');
  else if(cero&&FIN&&!paga) h+=li('Deducción en el IRPF','0 €','Sin prórroga aprobada','Solo cubre coches matriculados en 2026 o con al menos el 25 % pagado ese año. Si es tu caso, márcalo arriba. Lo comprobamos el 26-12-2026: mira en la fuente si ha cambiado.');
  else if(cero&&neto<=45000){ h+=li('Deducción en el IRPF',eur(Math.min(p,20000)*.15),FIN?'Pagaste el 25 % en 2026':'Matriculado antes del 31-12-2026',FIN?'Se aplica en la declaración de 2026, y solo si tienes cuota suficiente. Tienes que completar la compra antes de que acabe 2028.':'Se resta en la próxima declaración de la renta, y solo si tienes cuota suficiente. Si no llegas a matricularlo a tiempo, vale con pagar el 25 % antes de esa fecha y completar la compra antes de que acabe 2028.'); }
  else if(cero) h+=li('Deducción en el IRPF','0 €','Supera el tope','El límite es de 45.000 € sin impuestos y este coche sale por '+eur(neto)+'.');
  if(cero&&pt&&!foral) h+=li('Deducción por el punto de recarga',FIN?'0 €':eur(Math.min(pt,4000)*.15),FIN?'Sin prórroga aprobada':'Pagado y terminado en 2026',FIN?'Solo cubre instalaciones pagadas y terminadas en 2026. Si la tuya lo está, inclúyela en la declaración de ese año.':'La instalación tiene que estar en un inmueble de tu propiedad.');
  if(cero&&FIN) h+=li('Programa Auto+','Sin convocatoria','Pendiente del Gobierno','La de 2026 está cerrada. A 26-12-2026 no había otra aprobada: no la descuentes de tus cuentas.');
  else if(cero&&neto<=45000){ var pc=(t==='bev'?50:25)+(neto<=35000?25:15)+ue; h+=li('Programa Auto+','Hasta '+eur(4500*pc/100),'Sin fondos: lista de espera','Es lo que te tocaría si se libera o amplía presupuesto. No lo descuentes de tus cuentas: estar en la lista no da derecho a cobrar.'); }
  if(t==='bev') h+=li('Certificado de ahorro (CAE)','200-700 €','Si dejas un coche de combustión','El coche antiguo debe haber sido tuyo más de dos años y salir de tus manos entre 3 meses antes y 6 después. Pide oferta a varios intermediarios.');
  h+=li('En '+c, r[0], '', [r[1],r[2]].filter(Boolean).join(' ')||'No hemos localizado ninguna ayuda autonómica propia para particulares. Confírmalo con tu comunidad.');
  if(!cero) h=li('Ayudas estatales','No hay','Solo eléctricos y enchufables','Auto+ y la deducción del IRPF exigen etiqueta CERO o vehículo enchufable. Lo que queda son los planes autonómicos de achatarramiento.')+h;
  $('res').innerHTML=h;
}
f.addEventListener('input',calc); f.addEventListener('submit',function(e){e.preventDefault()}); calc();
})();
</script>'''.replace('@@R@@', json.dumps(RESUMEN, ensure_ascii=False))

    pregs = [
        ('¿Queda dinero en el Plan Auto+?', f'Para particulares, no. El 23 de diciembre de 2026 se habían pedido 427,91 millones de euros para un presupuesto de 350. La convocatoria de 2026 se cierra el 31 de diciembre a las 14:00, y las últimas solicitudes entran en una lista de espera que no da derecho a cobrar.'),
        ('¿Habrá Plan Auto+ en 2027?', 'No está convocado a 26 de diciembre de 2026. El decreto que lo regula prevé convocatorias anuales hasta 2030, e Industria propuso 400 millones con efecto retroactivo desde el 19 de noviembre de 2026, pero es una propuesta, no una ayuda aprobada.'),
        ('¿Cuánto se deduce en la renta por comprar un coche eléctrico?', 'El 15 % del precio con una base máxima de 20.000 €, es decir, hasta 3.000 €. Vale para eléctricos y enchufables nuevos de hasta 45.000 € sin impuestos matriculados antes del 31 de diciembre de 2026, o con al menos el 25 % pagado en 2026.'),
        ('¿Hay deducción en la renta por comprar un eléctrico en 2027?', 'A 26 de diciembre de 2026, no hay prórroga aprobada. La ley solo cubre los coches matriculados antes del 31 de diciembre de 2026 y los que tenían al menos el 25 % pagado ese año.'),
        ('Compré el coche en 2026, ¿cuándo aplico la deducción?', 'En la declaración de 2026, que se presenta en 2027, si lo matriculaste ese año o pagaste entonces al menos el 25 %. Guarda la factura y el justificante de pago.'),
        ('¿Y si pagué en 2026 pero el coche llega más tarde?', 'Si pagaste al menos el 25 % del precio en 2026, conservas la deducción y tienes hasta que acabe 2028 para completar la compra y matricularlo. Se aplica en el año en que pagaste ese 25 %.'),
        ('¿Hay ayudas para un eléctrico de segunda mano?', 'Pocas. Auto+ solo admite seminuevos de concesionario de hasta 12 meses y la deducción estatal exige coche nuevo. El certificado de ahorro energético (CAE) sí admite eléctricos usados.'),
        ('¿Las ayudas para comprar coche pagan impuestos?', 'Sí. La Agencia Tributaria trata estas subvenciones como ganancia patrimonial, así que se suman a tus ingresos en la declaración de la renta. La deducción del IRPF no tributa: resta directamente de lo que pagas.'),
        ('¿Hay ayudas para comprar un coche de gasolina o híbrido?', 'Estatales, no. De las autonómicas que hemos localizado, sigue abierta la de Madrid: 2.000 € por comprar un ECO si das de baja un coche sin etiqueta.'),
    ]
    fu = []
    def rec(x):
        if isinstance(x, dict):
            if isinstance(x.get('fuente'), str):
                fu.append((x.get('fuente_nombre') or x['fuente'], x['fuente']))
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(D)

    cuerpo = herramienta
    cuerpo += seccion('Estado de las ayudas estatales', t_estado + '<p class="nota">Las cifras de Auto+ son importes solicitados, no concedidos. Comprueba el estado en la fuente antes de decidir: puede cambiar de un día para otro.</p>', 'estatales')
    cuerpo += seccion('La deducción del IRPF, solo para compras de 2026', f'''<div class="g-txt">
<p>Cubre los coches matriculados antes del 31 de diciembre de 2026 y los que tenían pagado al menos el 25 % ese año, que pueden completarse hasta el final de 2028 ({fte(LEY, 'Ley del IRPF, disposición adicional 58.ª')}). Se resta el 15 % del precio de compra, con una base máxima de 20.000 €: el máximo son 3.000 €. Las subvenciones que cobres se descuentan de esa base ({fte(AEAT_CUADRO, 'cuadro de la Agencia Tributaria')}).</p>
<ul><li>El coche tiene que ser nuevo, estar a tu nombre y no usarse para una actividad económica.</li>
<li>El precio no puede pasar de 45.000 € sin impuestos en turismos ni de 10.000 € en motos.</li>
<li>Las furgonetas de la categoría N1 no entran.</li>
<li>Necesitas cuota en la renta: si te sale poco impuesto a pagar, no aprovecharás los 3.000 €.</li></ul>
<p>A 26 de diciembre de 2026 no hay prórroga para compras de 2027: hemos revisado la ley vigente y los sumarios del BOE desde el 26 de noviembre. El texto pide matricular «antes de 31 de diciembre», así que no lo dejes para el último día. El tope de precio sale del manual de la Renta 2025; el de 2026 aún no está publicado.</p></div>''', 'irpf')
    cuerpo += seccion('Programa Auto+: importes y por qué no contar con él', f'''<div class="g-txt" style="margin-bottom:32px">
<p>Auto+ sustituyó a MOVES III en 2026. La ayuda se paga por transferencia después de comprar, no se descuenta en la factura, y no exige achatarrar un coche ni tiene límite de renta ({fte(BOE_AUTO, 'Real Decreto 609/2026')}).</p>
<p>La cuantía suma porcentajes sobre un máximo de 4.500 €: 50 % por ser eléctrico (25 % si es enchufable), 25 % si cuesta hasta 35.000 € sin IVA (15 % hasta 45.000 €), 15 % si se monta en la UE y 10 % si la batería también es europea.</p></div>''' + t_auto + '<p class="nota">Importes calculados por nosotros con los porcentajes del decreto. El vendedor debe añadir un descuento mínimo de 1.000 € en turismos nuevos.</p>', 'auto-plus')
    cuerpo += seccion('Ayudas por comunidad autónoma', t_ccaa + '<p class="nota">«Sin ayuda localizada» significa que no hemos encontrado ninguna convocatoria propia para particulares, no que la comunidad lo haya confirmado. Las deducciones en renta proceden del manual del ejercicio 2025 salvo que se indique otra cosa.</p>', 'comunidades')
    cuerpo += seccion('Descuentos de tu ayuntamiento', t_ciu + f'<p class="nota">La ley permite a cada ayuntamiento rebajar el impuesto de circulación hasta un 75 % según el motor, pero no obliga ({fte(IVTM[0]["fuente"], "Ley de Haciendas Locales, art. 95")}). Muchos exigen pedirlo. Las cuotas de las 50 capitales están en <a href="/gastos-coche#ivtm">gastos de un coche</a>.</p>', 'ayuntamientos')
    m, d, n = otros['matriculacion'], otros['discapacidad'], otros['familia_numerosa']
    cuerpo += seccion('Impuesto de matriculación, discapacidad y familia numerosa', f'''<div class="g-txt"><ul>
<li><strong>Hasta 120 g/km de CO2 no se paga matriculación.</strong> Por encima, el 4,75 % (menos de 160 g), el 9,75 % (menos de 200 g) o el 14,75 %. Algunas comunidades suben el último tramo ({fte(m[0]['fuente'], 'Ley 38/1992')}).</li>
<li><strong>Discapacidad.</strong> El coche a nombre de la persona está exento de matriculación, una vez cada cuatro años y con reconocimiento previo ({fte(d[0]['fuente'], 'requisitos')}). Con silla de ruedas o movilidad reducida, el IVA baja al 4 % ({fte(d[1]['fuente'], 'requisitos')}).</li>
<li><strong>Familia numerosa.</strong> La base del impuesto se reduce a la mitad en coches de 5 a 9 plazas. Hay que pedirlo antes de matricular, con el modelo 05 ({fte(n[0]['fuente'], 'Agencia Tributaria')}).</li></ul></div>''', 'matriculacion')
    cuerpo += seccion('Qué hacer, según tu caso', '''<div class="g-txt"><ul>
<li><strong>Compraste en 2026 o pagaste entonces al menos el 25 %.</strong> Aplica la deducción del IRPF en la declaración de 2026 y guarda factura y justificante. Si aún estás a tiempo de pagar ese 25 % antes de que acabe el año, es la forma de asegurarla.</li>
<li><strong>Vas a comprar en 2027.</strong> Haz las cuentas sin ayuda estatal: no hay ninguna aprobada. Industria propuso otro Auto+ con efecto retroactivo desde el 19 de noviembre de 2026; por si llega, guarda toda la documentación.</li>
<li><strong>Vives en Navarra.</strong> La convocatoria foral de 2027 admitirá eléctricos comprados desde el 1 de noviembre de 2026. Espera a que salga en el boletín para pedirla.</li>
<li><strong>Tienes un coche viejo sin etiqueta en Madrid.</strong> El plan autonómico paga 2.000 € si compras un ECO o CERO, hasta 2028.</li>
<li><strong>Dejas un coche de combustión por un eléctrico usado.</strong> Pide el certificado de ahorro: es de lo poco que admite segunda mano.</li></ul></div>''', 'que-hacer')
    cuerpo += faq(pregs) + sigue(['/que-coche-electrico-comprar', '/gastos-coche', '/que-coche-me-compro', '/contrato-compraventa-coche']) + fuentes(fu)
    pagina('/ayudas-coche', 'Ayudas para comprar coche: Auto+, IRPF y comunidades | MotorAtlas',
           'Qué ayudas para comprar coche quedan en 2027: fin de la deducción del 15 % en el IRPF, estado del Plan Auto+, planes por comunidad y descuentos locales. Con calculadora.',
           'Ayudas para comprar coche en España',
           'Para 2027 no hay ninguna ayuda estatal directa aprobada, a 26 de diciembre de 2026. El Plan Auto+ se quedó sin fondos para particulares y la deducción del 15 % en el IRPF, de hasta 3.000 €, solo cubre coches comprados en 2026 o con el 25 % pagado ese año. Quedan algunas ayudas autonómicas y descuentos municipales.',
           cuerpo, pregs, FECHA, app='Calculadora de ayudas para comprar coche', script=js,
           dataset=('Ayudas a la compra de vehículos en España', 'Ayudas estatales, autonómicas y locales a la compra de vehículos, con estado y fuente.', '/datos/guias/ayudas.json'))
