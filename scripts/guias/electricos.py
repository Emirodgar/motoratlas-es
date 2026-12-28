"""/que-coche-electrico-comprar: selector y tabla de eléctricos a la venta en España."""
import json
import math
from .comun import *
from .gastos import modelo

FECHA = '2026-12-26'
AUTOVIA = .7   # autonomía a 120 km/h respecto a la WLTP: supuesto propio, explicado en la página
SEG = {'urbano': 'Urbano', 'compacto': 'Compacto', 'suv-compacto': 'SUV compacto', 'suv-familiar': 'SUV familiar',
       'berlina': 'Berlina', 'familiar-7': '7 plazas', 'deportivo-premium': 'Premium'}
BERLINAS = {'Taycan', 'A6 e-tron'}   # el resto de la categoría premium son SUV


def tipo(r):
    s = r['segmento']
    if s == 'deportivo-premium':
        return 'berlina' if r['modelo'] in BERLINAS else 'suv-familiar'
    return s


def nombre(r):
    m = r['modelo'].replace(' eléctrico', '')
    return m if m.startswith(r['marca']) else f"{r['marca']} {m}"


def version(r):
    """Versión sin repetir el modelo, con aviso si la tarifa no es del año en curso."""
    v = r['version']
    for p in (r['modelo'], r['modelo'].replace('MG', '', 1)):
        if v.lower().startswith(p.lower()) and len(v) > len(p) + 1:
            v = v[len(p):].strip()
            break
    return v


def genera():
    F = carga('electricos.json')['filas']
    M = modelo()
    for r in F:
        assert r['precio_es'] and r['autonomia_wltp_km'] and r['segmento'] in SEG, r
    F.sort(key=lambda r: r['precio_es'])
    modelos = len({(r['marca'], r['modelo']) for r in F})
    dat = [[nombre(r), version(r), tipo(r), r['plazas'], r['precio_es'], r['autonomia_wltp_km'], r['carga_10_80_min'], r['maletero_l'], r['longitud_mm'], r['consumo_wltp_kwh100'], r['fuente_ficha']] for r in F]

    tool = f'''<section class="tool" id="selector" aria-labelledby="t-res"><div class="wrap"><form id="f">
<div><label class="lab" for="p">Presupuesto, sin ayudas <output id="o-p" data-prerender></output></label><input type="range" id="p" min="18000" max="110000" step="1000" value="38000"></div>
<fieldset><legend>Tipo de coche</legend><div class="opts"><label><input type="radio" name="t" value="" checked><span>Me da igual</span></label><label><input type="radio" name="t" value="urbano"><span>Urbano</span></label><label><input type="radio" name="t" value="compacto"><span>Compacto</span></label><label><input type="radio" name="t" value="suv"><span>SUV</span></label><label><input type="radio" name="t" value="berlina"><span>Berlina</span></label><label><input type="radio" name="t" value="familiar-7"><span>7 plazas</span></label></div></fieldset>
<div><label class="lab" for="k">Autovía sin parar a cargar <output id="o-k" data-prerender></output></label><input type="range" id="k" min="100" max="500" step="25" value="250"></div>
<div><label class="lab" for="l">Largo máximo <output id="o-l" data-prerender></output></label><input type="range" id="l" min="3.7" max="5.1" step="0.05" value="5.1"></div>
<div><label class="lab" for="m">Maletero mínimo <output id="o-m" data-prerender></output></label><input type="range" id="m" min="200" max="800" step="25" value="300"></div>
<fieldset><legend>Lo que más te importa</legend><div class="opts"><label><input type="radio" name="o" value="equilibrio" checked><span>Equilibrio</span></label><label><input type="radio" name="o" value="precio"><span>Pagar menos</span></label><label><input type="radio" name="o" value="viaje"><span>Viajar</span></label><label><input type="radio" name="o" value="maletero"><span>Maletero</span></label></div></fieldset>
</form><div aria-live="polite"><h2 class="res-titulo" id="t-res" data-prerender></h2><p class="res-sub" id="su" data-prerender></p><ol class="res-lista" id="li" data-prerender></ol><p class="nota" id="no" data-prerender></p></div></div></section>'''
    js = '''<script src="/assets/guia.js?v=1"></script><script>
(function(){var D=@@D@@,A=@@A@@,$=function(i){return document.getElementById(i)},f=$('f');
function num(v){return v.toLocaleString('es-ES',{useGrouping:'always'})}
// Viaje de 500 km por autovía: sale al 100 %, para al 10 % y carga hasta el 80 % (la última parada, lo justo)
function viaje(d){var r=d[5]*A,q=500-r*.9,n=0,t=0;while(q>10){n++;var c=Math.min(q,r*.7);t+=d[6]?d[6]*c/(r*.7):0;q-=c}return [n,d[6]||!n?Math.round(t):null]}
function calc(){var p=+$('p').value,k=+$('k').value,l=+$('l').value,m=+$('m').value,t=f.t.value,o=f.o.value;
$('o-p').textContent=eur(p);$('o-k').textContent=k+' km';$('o-l').textContent=l>=5.1?'Sin límite':l.toLocaleString('es-ES',{minimumFractionDigits:2})+' m';$('o-m').textContent=m+' l';
var falla=[0,0,0,0],R=D.filter(function(d){if(t&&(t==='suv'?d[2].indexOf('suv')!==0:d[2]!==t))return false;
 var b=[d[4]>p,d[5]*A<k,l<5.1&&d[8]>l*1000,d[7]<m],n=b.filter(Boolean).length;if(n===1)falla[b.indexOf(true)]++;return n===0});
var mx=function(i){return Math.max.apply(0,R.map(function(d){return d[i]||0}))},mp=Math.min.apply(0,R.map(function(d){return d[4]}));
var W={equilibrio:[1,1,.6,.4],precio:[3,.5,.2,.1],viaje:[.5,1.6,1.4,.2],maletero:[.8,.5,.3,2]}[o];
R.forEach(function(d){var v=viaje(d);d.v=v;d.s=W[0]*mp/d[4]+W[1]*d[5]/mx(5)+W[2]*(v[1]===null?.3:30/(30+v[1]))+W[3]*d[7]/mx(7)});
R.sort(function(a,b){return b.s-a.s});
var vis={},top=R.filter(function(d){if(vis[d[0]])return false;return vis[d[0]]=true}),T=top.slice(0,6);
$('t-res').textContent=top.length?(top.length===1?'Encaja un modelo':'Encajan '+top.length+' modelos'):'Ninguno cumple todo';
$('su').textContent=T.length?(top.length>6?'Los seis que mejor puntúan con lo que has marcado. ':'')+'Precio de tarifa, sin ayudas ni descuentos.':'';
$('li').innerHTML=T.map(function(d){var v=d.v;return '<li><span class="nm">'+d[0]+'</span><span class="pr">'+eur(d[4])+'</span><span class="de">'+d[1]+'</span><span class="de d">'+d[5]+' km WLTP</span><p class="pq">Unos '+Math.round(d[5]*A/10)*10+' km por autovía. Maletero de '+d[7]+' l y '+(d[8]/1000).toLocaleString('es-ES',{minimumFractionDigits:2,maximumFractionDigits:2})+' m de largo. En un viaje de 500 km, '+(v[0]?v[0]+(v[0]>1?' paradas':' parada')+(v[1]?' y unos '+v[1]+' minutos cargando':''):'ninguna parada')+'. <a href="'+d[10]+'" rel="noopener">Ficha</a></p></li>'}).join('');
var N=['subir el presupuesto','aceptar menos autonomía','admitir un coche más largo','pedir menos maletero'],b=falla.indexOf(Math.max.apply(0,falla));
if(!T.length)$('li').innerHTML='<li class="res-vacio">'+(falla[b]?'Lo que más opciones abre es '+N[b]+': aparecen '+falla[b]+' versiones.':'Afloja dos o más condiciones: ningún coche se queda a una sola de cumplir.')+'</li>';
$('no').innerHTML=T.length&&falla[b]&&top.length<4?'Si quieres ver más, lo que más opciones abre es '+N[b]+'.':'';}
f.addEventListener('input',calc);f.addEventListener('submit',function(e){e.preventDefault()});calc();})();</script>'''.replace('@@D@@', json.dumps(dat, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('@@A@@', str(AUTOVIA))

    # Selecciones por presupuesto: criterio objetivo, sin gustos
    def mejor(lista, clave):
        return max(lista, key=clave)
    tramos, prev = [], 0
    for tope in (20500, 25000, 30000, 35000, 40000, 45000, 55000):
        c = [r for r in F if r['precio_es'] <= tope]
        a = mejor(c, lambda r: (r['autonomia_wltp_km'], -r['precio_es']))
        g = mejor(c, lambda r: (r['maletero_l'] or 0, -r['precio_es']))
        fila = lambda r, x: f"{nombre(r)}<small>{e(version(r))}, {eur(r['precio_es'])}. {x}</small>"
        tramos.append([f'Hasta {eur(tope)}', str(len({nombre(r) for r in c})), fila(a, f"{r_km(a)}"), fila(g, f"{g['maletero_l']} litros")])
    t_tr = tabla('Más autonomía y más maletero en cada presupuesto', ['Presupuesto', '#Modelos', 'Más autonomía', 'Más maletero'], tramos, ancha=True)

    v7 = [r for r in F if r['plazas'] >= 7]
    t_7 = tabla('Eléctricos de siete plazas', ['Modelo', '#Precio', '#Autonomía WLTP', '#Maletero'],
                [[nombre(r) + f"<small>{e(version(r))}</small>", eur(r['precio_es']), r_km(r), f"{r['maletero_l']} l"] for r in v7])
    t_all = tabla(f'{len(F)} versiones a la venta en España, de la más barata a la más cara', ['Modelo', 'Tipo', '#Precio', '#WLTP', '#Batería útil', '#10-80 %', '#Maletero', '#Largo', 'Ficha'],
                  [[nombre(r) + f"<small>{e(version(r))}</small>", SEG[r['segmento']], eur(r['precio_es']) + (f"<small>tarifa de {r['fecha_precio'][:4]}</small>" if r['fecha_precio'] < '2026' else '') + ('<small>por confirmar</small>' if r['confianza'] != 'alta' else ''), r_km(r),
                    (num(r['bateria_util_kwh'], 1 if r['bateria_util_kwh'] % 1 else 0) + '&nbsp;kWh') if r['bateria_util_kwh'] else (num(r['bateria_bruta_kwh'], 1 if r['bateria_bruta_kwh'] % 1 else 0) + '&nbsp;kWh<small>bruta</small>' if r.get('bateria_bruta_kwh') else '—'),
                    f"{r['carga_10_80_min']}&nbsp;min" if r['carga_10_80_min'] else '—', f"{r['maletero_l']}&nbsp;l", num(r['longitud_mm'] / 1000, 2) + '&nbsp;m',
                    fte(r['fuente_ficha'], 'Ver')] for r in F], ancha=True, attrs=[f'data-g="{r["segmento"]}"' for r in F])
    filtro = '<fieldset class="filtro opts" data-filtra="todos" style="border:0;padding:0;margin:0 0 24px"><legend class="lab" style="padding:0;margin-bottom:12px;font-size:15px;font-weight:500">Filtra la tabla</legend>' + ''.join(
        f'<label><input type="radio" name="seg" value="{k}"{" checked" if not k else ""}><span>{n}</span></label>' for k, n in [('', 'Todos')] + list(SEG.items())) + '</fieldset>'

    bar, lar = F[0], max(F, key=lambda r: r['autonomia_wltp_km'])
    b30 = mejor([r for r in F if r['precio_es'] <= 30000], lambda r: r['autonomia_wltp_km'])
    ek = min(F, key=lambda r: r['precio_es'] / r['autonomia_wltp_km'])
    n25, n30 = (len({nombre(r) for r in F if r['precio_es'] <= x}) for x in (25000, 30000))
    pregs = [
        ('¿Cuál es el coche eléctrico más barato en España?', f'De los que recogemos, el {nombre(bar)}: {eur(bar["precio_es"])} de tarifa, sin ayudas, con {bar["autonomia_wltp_km"]} km de autonomía WLTP. {"Es la nueva generación: ya se puede pedir y llega a los concesionarios en febrero de 2027." if bar["modelo"] == "Spring" else ""} Hay {n25} modelos por menos de 25.000 €.'),
        ('¿Qué eléctrico tiene más autonomía?', f'El {nombre(lar)} ({e(version(lar))}), con {lar["autonomia_wltp_km"]} km WLTP por {eur(lar["precio_es"])}. Por menos de 30.000 €, el {nombre(b30)}, con {b30["autonomia_wltp_km"]} km.'),
        ('¿Cuál da más autonomía por euro?', f'El {nombre(ek)} ({e(version(ek))}): {eur(ek["precio_es"])} para {ek["autonomia_wltp_km"]} km, unos {num(ek["precio_es"] / ek["autonomia_wltp_km"])} € por kilómetro de autonomía.'),
        ('¿Cuánta autonomía real tiene un coche eléctrico en autopista?', 'Calcula alrededor de un 70 % de la cifra WLTP a 120 km/h: uno homologado en 450 km hará unos 315. Con frío intenso, menos. En ciudad se acerca a la cifra oficial o la supera.'),
        ('¿Cuánto cuesta cargar un coche eléctrico?', f'Con un consumo real de {M["consumo"]["bev"]} kWh a los 100 km, unos {eur(M["consumo"]["bev"] * M["casa"], 2)} en casa de madrugada y {eur(M["consumo"]["bev"] * M["publica"], 2)} en un cargador rápido público.'),
        ('¿Qué ayudas hay para comprar un eléctrico?', 'El Plan Auto+ ya no tiene fondos para particulares y la deducción del 15 % en el IRPF solo cubre coches matriculados antes del 31 de diciembre de 2026 o con el 25 % pagado ese año, sin prórroga aprobada a 26 de diciembre. El detalle, por comunidad, está en <a href="/ayudas-coche">ayudas para comprar coche</a>.'),
    ]
    cuerpo = tool
    cuerpo += seccion('Qué puedes comprar con tu presupuesto', t_tr + '<p class="nota">Ordenado solo por el dato, sin opinión. El maletero no se mide igual en todas las marcas: Tesla, por ejemplo, suele contar espacio que otras dejan fuera.</p>', 'presupuesto')
    cuerpo += seccion('En qué fijarse antes que en la marca', f'''<div class="g-txt"><ul>
<li><strong>Dónde vas a cargar.</strong> Con enchufe en casa, 100 km cuestan unos {eur(M["consumo"]["bev"] * M["casa"], 2)}. Sin él, casi el triple, y un gasolina o un híbrido pueden salirte mejor: haz la cuenta en <a href="/que-coche-me-compro">qué coche me compro</a>.</li>
<li><strong>Autonomía para tu día a día, no para tu mejor verano.</strong> Si haces 60 km diarios y dos viajes al año, 300 km WLTP bastan. Pagarás menos y arrastrarás menos batería.</li>
<li><strong>Si viajas, mira los minutos del 10 al 80 %.</strong> Entre dos coches con la misma autonomía, el que tarda 18 minutos gana al que tarda 35.</li>
<li><strong>Cuánto pierde de valor.</strong> Un eléctrico conserva de media el {num(M["residual"]["bev"])} % a los tres años, frente al {num(M["residual"]["gas"])} % de un gasolina. Uno de segunda mano con dos o tres años es muchas veces la mejor compra; si se lo compras a un particular, firmad un <a href="/contrato-compraventa-coche">contrato de compraventa</a>.</li>
<li><strong>El seguro.</strong> Pide precio antes de firmar: a todo riesgo sale más caro que en un gasolina. Más en <a href="/seguros-coche">seguros de coche</a>.</li></ul></div>''', 'claves')
    cuerpo += seccion('Eléctricos de siete plazas', t_7 + '<p class="nota">El maletero es el que da la fuente, casi siempre con la tercera fila plegada. Con siete personas a bordo queda mucho menos.</p>', 'siete-plazas')
    cuerpo += seccion('Todos los eléctricos, con precio y autonomía', filtro + f'<div id="todos">{t_all}</div>' + f'''<p class="nota">Precio de tarifa con IVA, sin ayudas ni descuentos de marca; muchas aplican rebajas, así que pide oferta. Las tarifas son de entre mayo de 2025 y diciembre de 2026, según el modelo. «Por confirmar» señala los precios que solo da una fuente o en los que las fuentes difieren más de un 2,5 %. Los datos técnicos son de las fichas de km77 enlazadas en cada fila; los precios, de km77, las marcas y otros medios del motor. No están todos los que se venden: faltan, entre otros, Kia EV6, Volvo EX40, Polestar 2 y 4, smart, Ford Explorer y Mini Aceman. Un guion significa que no hemos podido confirmar el dato o que esa versión no admite carga rápida. El Dacia Spring nuevo ya se puede pedir, pero llega a los concesionarios en febrero de 2027.</p>''', 'todos-los-modelos')
    cuerpo += seccion('Cómo elige el selector', f'''<div class="g-txt"><p>Primero descarta lo que no cumple tus límites. Después puntúa precio, autonomía, tiempo de carga en un viaje de 500 km y maletero, con más peso en lo que hayas marcado como importante. De cada modelo muestra la versión que mejor puntúa.</p>
<p>La autonomía por autovía es la WLTP multiplicada por 0,7. Es una estimación nuestra para todos los coches, no una medición de cada uno. El tiempo de carga supone que sales al 100 %, paras al 10 % y encuentras un cargador con potencia suficiente. Ninguna marca paga por aparecer.</p></div>''', 'metodo')
    cuerpo += faq(pregs) + sigue(['/ayudas-coche', '/que-coche-me-compro', '/gastos-coche', '/contrato-compraventa-coche', '/porsche/coste-real'])
    pagina('/que-coche-electrico-comprar', '¿Qué coche eléctrico comprar en España? Selector y precios | MotorAtlas',
           f'Selector de coches eléctricos en España: filtra {modelos} modelos por presupuesto, tipo, autonomía por autovía y maletero. Con precios, WLTP y tiempo de carga.',
           '¿Qué coche eléctrico me compro?',
           f'Hay {n30} modelos eléctricos por menos de 30.000 €, y con esa cifra ya se llega a {b30["autonomia_wltp_km"]} km de autonomía WLTP. Di cuánto quieres gastar y qué necesitas: comparamos {len(F)} versiones de {modelos} modelos a la venta en España.',
           cuerpo, pregs, FECHA, app='Selector de coches eléctricos', script=js)


def r_km(r):
    return f"{r['autonomia_wltp_km']}&nbsp;km"
