"""/que-coche-me-compro: qué motorización sale más barata y encaja según el uso."""
import json
from .comun import *
from .gastos import modelo, fuentes_de

FECHA = '2026-12-26'
NOM = {'gas': 'Gasolina', 'die': 'Diésel', 'hev': 'Híbrido', 'phev': 'Enchufable', 'bev': 'Eléctrico'}


def coste(M, t, km, precio, casa, anos=3):
    """Coste total en `anos` años. Sin averías, garaje, ITV (exenta) ni impuesto de circulación."""
    luz = M['casa'] if casa else M['publica']
    c = M['consumo'][t]
    if t == 'bev':
        en = km / 100 * c * luz
    else:
        # el enchufable sin enchufe no se modela mejor que la media real publicada
        en = km / 100 * c * (M['diesel'] if t == 'die' else M['gasolina'])
    ve = t == 'bev'
    fijo = M['seguro'] * (M['seguro_bev'] if ve else 1) + (M['revision']['bev'] if ve else M['revision']['comb']) + km * M['neumatico_km']
    return precio * (100 - M['residual'][t]) / 100 + anos * (en + fijo)


def genera():
    G, M = carga('gastos.json'), modelo()
    P0, R0 = 28000, 3
    f = lambda t, km, casa: coste(M, t, km, P0, casa)
    kms = (8000, 15000, 25000, 40000)
    filas = []
    for t in NOM:
        for casa in ((True, False) if t == 'bev' else (True,)):
            filas.append([NOM[t] + ((', cargando en casa' if casa else ', cargando en la calle') if t == 'bev' else '')] + [eur(round(f(t, k, casa), -2)) for k in kms])
    t_co = tabla(f'Coste total en tres años de un coche de {num(P0)} €, según los kilómetros al año', ['Motor'] + [f'#{num(k)} km' for k in kms], filas)

    def equilibrio(casa, km, t='gas'):
        """Sobreprecio del eléctrico que iguala el coste de `t` a tres años, sin ayudas."""
        a = coste(M, t, km, P0, casa)
        lo, hi = 0, 80000
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if coste(M, 'bev', km, m, casa) < a else (lo, m)
        return lo
    eq = {k: equilibrio(True, k) for k in (15000, 25000, 40000)}
    # km/año en los que el eléctrico iguala al gasolina a igual precio
    cruce = next((k for k in range(2000, 80000, 500) if f('bev', k, True) < f('gas', k, True)), None)
    cruce_h = next((k for k in range(2000, 80000, 500) if f('bev', k, True) < f('hev', k, True)), None)
    cruce_dg = next((k for k in range(2000, 80000, 500) if f('die', k, True) < f('gas', k, True)), None)
    print('cruces', cruce, cruce_h, cruce_dg, {k: round(v) for k, v in eq.items()})

    tool = f'''<section class="tool" id="selector" aria-labelledby="t-res"><div class="wrap"><form id="f">
<div><label class="lab" for="km">Kilómetros al año <output id="o-km" data-prerender></output></label><input type="range" id="km" min="3000" max="50000" step="1000" value="12000"></div>
<fieldset><legend>¿Puedes cargar en casa o en el trabajo?</legend><div class="opts"><label><input type="radio" name="c" value="1" checked><span>Sí</span></label><label><input type="radio" name="c" value="0"><span>No</span></label></div></fieldset>
<fieldset><legend>¿Por dónde te mueves?</legend><div class="opts"><label><input type="radio" name="u" value="ciudad"><span>Ciudad</span></label><label><input type="radio" name="u" value="mixto" checked><span>De todo</span></label><label><input type="radio" name="u" value="carretera"><span>Carretera</span></label></div></fieldset>
<fieldset><legend>Viajes de más de 300 km</legend><div class="opts"><label><input type="radio" name="v" value="0"><span>Casi nunca</span></label><label><input type="radio" name="v" value="1" checked><span>Algunos al año</span></label><label><input type="radio" name="v" value="2"><span>Cada mes</span></label></div></fieldset>
<fieldset><legend>¿Entras en Madrid o Barcelona?</legend><div class="opts"><label><input type="radio" name="z" value="1"><span>Sí, a menudo</span></label><label><input type="radio" name="z" value="0" checked><span>No</span></label></div></fieldset>
<div><label class="lab" for="p">Presupuesto <output id="o-p" data-prerender></output></label><input type="range" id="p" min="12000" max="90000" step="1000" value="28000"></div>
<div><label class="lab" for="a">Años que lo tendrás <output id="o-a" data-prerender></output></label><input type="range" id="a" min="3" max="10" step="1" value="5"></div>
</form><div aria-live="polite"><h2 class="res-titulo" id="t-res" data-prerender></h2><p class="res-sub" id="su" data-prerender></p><ol class="res-lista" id="li" data-prerender></ol><p class="nota" id="no" data-prerender></p></div></div></section>'''
    js = '''<script src="/assets/guia.js?v=1"></script><script>
(function(){var M=@@M@@,N={gas:'Gasolina',die:'Diésel',hev:'Híbrido',phev:'Híbrido enchufable',bev:'Eléctrico'},$=function(i){return document.getElementById(i)},f=$('f');
// Valor a los n años: dato Ganvam a los tres y, después, el ritmo de la tabla de Hacienda (39 % a los cinco años, 19 % a los nueve...)
var H=[56,47,39,34,28,24,19,17];
function calc(){var km=+$('km').value,p=+$('p').value,n=+$('a').value,casa=f.c.value==='1',u=f.u.value,v=+f.v.value,z=f.z.value==='1';
$('o-km').textContent=km.toLocaleString('es-ES',{useGrouping:'always'})+' km';$('o-p').textContent=eur(p);$('o-a').textContent=n+' años';
var R=Object.keys(N).map(function(t){var e=t==='bev',l=e?(casa?M.casa:M.publica):(t==='die'?M.diesel:M.gasolina);
 var en=km/100*M.consumo[t]*l,fi=M.seguro*(e?M.seguro_bev:1)+(e?M.revision.bev:M.revision.comb)+km*M.neumatico_km,de=p*(1-M.residual[t]/100*H[n-3]/H[0]);
 var q=[],pen=0;
 if(e){if(!casa){pen+=2;q.push('Sin enchufe propio dependerás de cargadores públicos, casi tres veces más caros que cargar en casa.')}else q.push('Cargando en casa, la energía te sale por unos '+eur(en)+' al año.');
  if(v===2){pen+=1;q.push('Con viajes largos cada mes, elige uno que cargue rápido y mira su autonomía real en autopista.')}else if(v===0)q.push('Casi no harás paradas de carga en ruta.')}
 if(t==='phev'){if(!casa){pen+=3;q.push('Sin enchufe no tiene sentido: cargas con el peso de la batería y gastas como un gasolina.')}else q.push('Solo compensa si lo enchufas a diario. El coste usa el consumo medio real, 6 l/100 km; si haces casi todo en eléctrico, bajará. Falta sumar la electricidad, que esa media no recoge.')}
 if(t==='hev'){q.push(u==='carretera'?'En autopista su ventaja se reduce, pero es el que menos valor pierde.':'En ciudad es donde más ahorra, y no necesita enchufe.')}
 if(t==='die'){if(u==='ciudad'){pen+=3;q.push('Mal compañero de trayectos cortos: el filtro de partículas necesita carretera para limpiarse.')}else q.push(km>=20000?'Con tus kilómetros empieza a tener sentido, sobre todo en autopista.':'Con pocos kilómetros no recuperas su mayor pérdida de valor.')}
 if(t==='gas')q.push(km>20000?'Con tantos kilómetros, el combustible pesa: '+eur(en)+' al año.':'Es lo más sencillo si haces pocos kilómetros y no puedes enchufar.');
 if(z){if(t==='bev'||t==='phev')q.push('La etiqueta CERO entra sin límite en las zonas de bajas emisiones.');else if(t==='hev')q.push('Suele llevar etiqueta ECO.');else {pen+=1;q.push('Con etiqueta C puedes entrar hoy, pero tendrás más límites que con ECO o CERO.')}}
 return {t:t,c:de+n*(en+fi),pen:pen,q:q}});
var mn=Math.min.apply(0,R.map(function(r){return r.c}));
// Cada punto de incomodidad equivale a un 6 % del coste más bajo: criterio nuestro, explicado en la página
R.forEach(function(r){r.s=r.c+r.pen*.06*mn});R.sort(function(a,b){return a.s-b.s});
$('t-res').textContent='Para ti: '+N[R[0].t].toLowerCase();
$('su').textContent='Coste de tenerlo '+n+' años con el mismo precio de compra, '+eur(p)+', incluida la pérdida de valor. De mejor a peor para tu uso.';
$('li').innerHTML=R.map(function(r){return '<li><span class="nm">'+N[r.t]+'</span><span class="pr">'+eur(Math.round(r.c/100)*100)+'</span><span class="de">'+eur(r.c/n/12)+' al mes</span><span class="de d">'+(r.c-mn<50?'el más barato':'+'+eur(Math.round((r.c-mn)/100)*100))+'</span><p class="pq">'+r.q.join(' ')+'</p></li>'}).join('');
var b=R.find(function(r){return r.t==='bev'}),h=R.filter(function(r){return r.t!=='bev'&&r.t!=='phev'}).sort(function(x,y){return x.c-y.c})[0],dif=h.c-b.c;
$('no').innerHTML=(dif>0?'Un eléctrico del mismo precio te ahorraría '+eur(Math.round(dif/100)*100)+' frente al '+N[h.t].toLowerCase()+'.':'A igual precio, el eléctrico te costaría '+eur(Math.round(-dif/100)*100)+' más que el '+N[h.t].toLowerCase()+', sobre todo por lo que pierde de valor.')+' No suma ayudas ni averías. <a href="/ayudas-coche">Mira qué ayudas te tocan</a>'+(R[0].t==='bev'?' y <a href="/que-coche-electrico-comprar">qué eléctricos encajan contigo</a>.':'.');}
f.addEventListener('input',calc);f.addEventListener('submit',function(e){e.preventDefault()});calc();})();</script>'''.replace('@@M@@', json.dumps(M))

    z = G['9_zbe_etiquetas_v16']
    t_et = tabla('Qué etiqueta lleva cada motor', ['Motor', 'Etiqueta', 'Qué supone hoy'], [
        ['Eléctrico', 'CERO', 'Sin límites en zonas de bajas emisiones'],
        ['Enchufable con 40 km o más en eléctrico', 'CERO', 'Como un eléctrico'],
        ['Enchufable con menos de 40 km e híbrido', 'ECO', 'Pocas restricciones; descuentos en algunas ciudades'],
        ['Gasolina desde 2006 y diésel desde 2015', 'C', 'Puede entrar en casi todas, con límites para aparcar o acceder al centro'],
        ['Gasolina desde 2001 y diésel desde 2006', 'B', f'En Barcelona deja de poder circular en 2028 ({fte(z["barcelona_etiqueta_b"]["fuente"], "RACE")})'],
        ['Más antiguos', 'Sin etiqueta', f'Prohibido en Madrid si es de fuera, y en Barcelona en horario laborable ({fte(z["barcelona_sin_etiqueta"]["fuente"], "AMB")})']], ancha=True)
    mas = lambda v: ('no hay margen' if v < P0 else eur(round(v, -2)))
    pregs = [
        ('¿Qué coche me compro si hago pocos kilómetros?', f'Un gasolina o un híbrido. Con 8.000 km al año, un gasolina de {num(P0)} € cuesta unos {eur(round(f("gas", 8000, True), -2))} en tres años y un híbrido, {eur(round(f("hev", 8000, True), -2))}. El eléctrico no recupera lo que pierde de valor.'),
        ('¿Gasolina o diésel?', (f'A igual precio, con nuestros supuestos el diésel no sale más barato hasta los {num(cruce_dg)} km al año. ' if cruce_dg else 'A igual precio, con nuestros supuestos el diésel no llega a compensar en tres años ni con muchos kilómetros: gasta menos, pero el litro es más caro y pierde algo más de valor. ') + 'Si haces sobre todo ciudad, descártalo.'),
        ('¿Cuándo compensa un coche eléctrico?', (f'A igual precio y cargando en casa, desde unos {num(cruce)} km al año frente a un gasolina si lo vendes a los tres años. ' if cruce else 'Vendiéndolo a los tres años, no compensa frente a un gasolina del mismo precio. ') + 'Si lo conservas más tiempo o cobras una ayuda, compensa antes. Cargando siempre en la calle, casi nunca.'),
        ('¿Merece la pena un híbrido enchufable?', 'Solo si lo enchufas casi a diario y haces trayectos cortos entre semana. En uso real, los enchufables gastan de media 6 litros a los 100 km, muy por encima de lo que anuncian.'),
        ('¿Mejor nuevo o de segunda mano?', 'En dinero, casi siempre de segunda mano: en los tres primeros años un gasolina pierde un 40 % del precio y un eléctrico, un 52 %. Uno de tres años ya ha sufrido esa caída y conserva buena parte de su vida útil.'),
    ]
    cuerpo = tool
    cuerpo += seccion('Cuánto cambia según tus kilómetros', t_co + '<p class="nota">Suma pérdida de valor, energía, seguro, revisiones y neumáticos. No incluye ayudas, averías, garaje, impuesto de circulación ni la electricidad del enchufable, que las medias de consumo real no recogen. Todos los motores parten del mismo precio, así que mira también el siguiente apartado.</p>', 'kilometros')
    cuerpo += seccion('Cuánto puedes pagar por el eléctrico sin salir perdiendo', f'''<div class="g-txt"><p>Un eléctrico y un gasolina equivalentes rara vez cuestan lo mismo. La pregunta útil es hasta qué precio te sigue saliendo a cuenta. Frente a un gasolina de {num(P0)} €, cargando en casa y vendiéndolo a los tres años, el tope es este:</p>
<ul><li><strong>15.000 km al año:</strong> {eur(round(eq[15000], -2))}.</li><li><strong>25.000 km al año:</strong> {eur(round(eq[25000], -2))}.</li><li><strong>40.000 km al año:</strong> {eur(round(eq[40000], -2))}.</li></ul>
<p>Por encima de ese precio, el ahorro en energía no tapa la mayor pérdida de valor. Si te corresponde alguna <a href="/ayudas-coche">ayuda</a>, súmala al tope; la deducción estatal del IRPF, de hasta 3.000 €, es solo para compras de 2026. Conservarlo más años también, porque el ahorro se acumula y la depreciación se frena.</p></div>''', 'electrico')
    cuerpo += seccion('Cada motor, en una frase', f'''<div class="g-txt"><ul>
<li><strong>Gasolina.</strong> Pocos kilómetros, sin enchufe, y quieres gastar lo mínimo al comprar.</li>
<li><strong>Híbrido.</strong> Mucha ciudad y sin enchufe. Es el que más valor conserva a los tres años: el {num(M['residual']['hev'])} %.</li>
<li><strong>Enchufable.</strong> Trayectos diarios cortos, enchufe en casa y algún viaje largo sin ganas de planificar paradas.</li>
<li><strong>Eléctrico.</strong> Enchufe propio y bastantes kilómetros, o intención de conservarlo muchos años.</li>
<li><strong>Diésel.</strong> Muchos kilómetros de autopista. Para ciudad, no.</li></ul></div>''', 'motores')
    cuerpo += seccion('La etiqueta importa si pisas una gran ciudad', t_et + f'<p class="nota">En enchufables y gasolina cuenta la fecha y la norma Euro del coche, no solo el año. Comprueba la etiqueta por matrícula en la web de la DGT antes de comprar uno usado.</p>', 'etiqueta')
    cuerpo += seccion('Si compras de segunda mano', '''<div class="g-txt"><ul>
<li><strong>Pide el informe de la DGT.</strong> Dice si tiene cargas, embargos, cuántos dueños ha tenido y qué kilometraje consta en cada ITV.</li>
<li><strong>Suma los impuestos.</strong> A un particular le pagas transmisiones, del 3 al 6 % según la comunidad. Tienes la tabla en <a href="/gastos-coche#transferencia">gastos de un coche</a>.</li>
<li><strong>Con un profesional tienes garantía.</strong> Con un particular, solo puedes reclamar vicios ocultos durante seis meses. Deja por escrito los defectos que conoce el vendedor: tienes un <a href="/contrato-compraventa-coche">contrato de compraventa rellenable</a>.</li>
<li><strong>En un eléctrico, pide el estado de la batería.</strong> Un certificado de capacidad vale más que el cuentakilómetros.</li></ul></div>''', 'segunda-mano')
    cuerpo += seccion('Cómo lo calculamos', f'''<div class="g-txt"><p>El precio que conserva cada motor a los tres años es del índice Ganvam-DAT. A partir de ahí aplicamos a todos el ritmo de la tabla fiscal de Hacienda, que es una aproximación: no hay datos públicos por motor a más plazo. El consumo es real, no homologado, salvo el del híbrido, que estimamos a partir de seis pruebas. El seguro parte de {M['seguro']} € para todos y suma un 12,7 % en el eléctrico.</p>
<p>El orden de la lista mezcla coste y encaje. Cada inconveniente claro, como no tener enchufe para un eléctrico, le resta entre una y tres veces el 6 % del coste. Ese peso es criterio nuestro; el precio de cada fila no lleva ese ajuste. Los supuestos están en la <a href="/gastos-coche#metodo">página de gastos</a>.</p></div>''', 'metodo')
    cuerpo += faq(pregs) + sigue(['/que-coche-electrico-comprar', '/gastos-coche', '/seguros-coche', '/ayudas-coche', '/contrato-compraventa-coche'])
    cuerpo += fuentes(fuentes_de({k: G[k] for k in ('3_energia', '4_consumos_reales', '7_depreciacion', '9_zbe_etiquetas_v16')}))
    pagina('/que-coche-me-compro', '¿Qué coche me compro? Gasolina, híbrido o eléctrico | MotorAtlas',
           'Dinos cuántos kilómetros haces, si puedes enchufar y tu presupuesto: comparamos gasolina, diésel, híbrido, enchufable y eléctrico con costes reales en España.',
           '¿Qué coche me compro?',
           'Empieza por el motor, no por la marca. Tus kilómetros, si tienes enchufe y cuántos años lo vas a conservar deciden más que el modelo. Responde a siete preguntas y te decimos qué motor te sale mejor, con cuentas.',
           cuerpo, pregs, FECHA, app='Selector de coche por uso y coste', script=js)
