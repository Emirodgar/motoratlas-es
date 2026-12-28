"""/contrato-compraventa-coche: contrato entre particulares, rellenable en el navegador e imprimible."""
from .comun import *

FECHA = '2026-12-27'
CC = 'https://www.boe.es/buscar/act.php?id=BOE-A-1889-4763'      # Código Civil
RGV = 'https://www.boe.es/buscar/act.php?id=BOE-A-1999-1826'     # Reglamento General de Vehículos
RITP = 'https://www.boe.es/buscar/act.php?id=BOE-A-1995-15071'   # Reglamento del ITP
OCU = 'https://www.ocu.org/coches/coches/modelos/contrato-de-compraventa-de-un-vehiculo-usado-entre-particulares465394'


def campo(id_, texto, tipo='text', extra='', ancho=False):
    return (f'<div{" class=ancho" if ancho else ""}><label class="lab" for="{id_}">{texto}</label>'
            f'<input type="{tipo}" id="{id_}" autocomplete="off" {extra}></div>')


def persona(p, titulo):
    return (f'<fieldset class="campos"><legend>{titulo}</legend>'
            + campo(p + '-nom', 'Nombre y apellidos', ancho=True)
            + campo(p + '-dni', 'DNI o NIE', extra=f'maxlength="12" aria-describedby="{p}-av"')
            + campo(p + '-tel', 'Teléfono', 'tel')
            + campo(p + '-dom', 'Domicilio completo', ancho=True)
            + f'<p class="aviso ancho" id="{p}-av" role="status"></p></fieldset>')


def genera():
    tasa = next(v['tasas_dgt_2026'] for v in carga('gastos.json').values() if isinstance(v, dict) and 'tasas_dgt_2026' in v)
    docs = ['Permiso de circulación', 'Tarjeta de inspección técnica (ITV)', 'Justificante del último impuesto de circulación',
            'Libro de mantenimiento o facturas', 'Dos juegos de llaves']
    tool = f'''<section class="tool contrato-tool" id="contrato" aria-labelledby="t-con"><div class="wrap">
<form id="f">
<p class="priv">Lo que escribas se queda en tu navegador: no se envía ni se guarda. Si recargas la página, se borra.</p>
{persona('v', 'Quién vende')}
{persona('c', 'Quién compra')}
<fieldset class="campos"><legend>El coche</legend>
{campo('mod', 'Marca, modelo y versión', ancho=True)}
{campo('mat', 'Matrícula', extra='maxlength="12"')}
{campo('km', 'Kilómetros', 'number', 'min="0" step="1" inputmode="numeric"')}
{campo('vin', 'Número de bastidor', extra='maxlength="20" aria-describedby="vin-av"', ancho=True)}
<p class="aviso ancho" id="vin-av" role="status"></p>
{campo('pm', 'Primera matriculación', 'date')}
{campo('itv', 'ITV en vigor hasta', 'date')}
</fieldset>
<fieldset class="campos"><legend>Precio y entrega</legend>
{campo('pre', 'Precio (€)', 'number', 'min="0" step="any" inputmode="decimal"')}
{campo('sen', 'Señal ya pagada (€)', 'number', 'min="0" step="any" inputmode="decimal" aria-describedby="sen-av"')}
<p class="aviso ancho" id="sen-av" role="status"></p>
<div class="ancho"><label class="lab" for="pago">Forma de pago</label><select id="pago"><option value="transferencia bancaria">Transferencia bancaria</option><option value="cheque bancario">Cheque bancario</option><option value="efectivo">Efectivo</option></select></div>
{campo('lug', 'Lugar de la firma', ancho=True)}
{campo('dia', 'Fecha de entrega', 'date')}
{campo('hor', 'Hora de entrega', 'time')}
</fieldset>
<fieldset><legend>Cargas: embargos, multas o financiación</legend><div class="opts">
<label><input type="radio" name="car" value="no" checked><span>Está libre</span></label>
<label><input type="radio" name="car" value="si"><span>Tiene alguna</span></label></div>
<div id="car-caja" hidden style="margin-top:16px"><label class="lab" for="car-txt">Cuál, y quién la cancela</label><textarea id="car-txt" rows="3"></textarea></div></fieldset>
<div><label class="lab" for="def">Defectos y averías que conoce quien vende</label><textarea id="def" rows="4" placeholder="Golpe en la aleta derecha, aire acondicionado sin carga…"></textarea></div>
<fieldset><legend>Defectos ocultos</legend><div class="opts">
<label><input type="radio" name="ocu" value="ley" checked><span>Seis meses, como dice la ley</span></label>
<label><input type="radio" name="ocu" value="pacto"><span>Excluir los que el vendedor desconoce</span></label></div></fieldset>
<fieldset><legend>Qué se entrega con el coche</legend><div class="opts">{''.join(f'<label><input type="checkbox" name="doc" value="{d}"{" checked" if i < 3 else ""}><span>{d}</span></label>' for i, d in enumerate(docs))}</div></fieldset>
</form>
<div class="con-lado"><h2 class="res-titulo" id="t-con">Tu contrato</h2>
<p class="res-sub" id="faltan" data-prerender role="status"></p>
<div class="con-bot"><button type="button" id="imp">Imprimir o guardar en PDF</button><button type="button" id="bla" class="sec">Imprimir en blanco</button></div>
<div class="contrato" id="doc" data-prerender tabindex="0" role="region" aria-label="Vista previa del contrato"></div></div>
</div></section>'''

    js = r'''<script src="/assets/guia.js?v=1"></script><script>
(function(){
var $=function(i){return document.getElementById(i)},f=$('f'),blanco=false,faltan=0;
var M='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' ');
function v(i){return blanco?'':$(i).value.trim()}
// Hueco para rellenar a mano cuando falta un dato
function h(t,n){if(!t)faltan++;return t||'_'.repeat(n||24)}
function dia(i){var p=v(i).split('-');return p.length===3?+p[2]+' de '+M[p[1]-1]+' de '+p[0]:''}
function imp(n){return n.toLocaleString('es-ES',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2,useGrouping:'always'})}
function cifra(i){var n=parseFloat(v(i));return n>0?n:0}
function radio(n){return f.elements[n].value}
function persona(p,rol){return h(v(p+'-nom'),40)+', con DNI o NIE '+h(v(p+'-dni').toUpperCase(),14)+', domicilio en '+h(v(p+'-dom'),44)+(v(p+'-tel')?' y teléfono '+v(p+'-tel'):blanco?' y teléfono '+'_'.repeat(14):'')+', en adelante «'+rol+'».'}
function partes(){
  faltan=0;
  var pre=cifra('pre'),sen=cifra('sen'),hay=sen>0&&sen<pre,o=[],pago=blanco?'_'.repeat(24):$('pago').value;
  o.push(['h','Contrato de compraventa de vehículo usado entre particulares']);
  o.push(['p','En '+h(v('lug'),24)+', a '+h(dia('dia'),30)+', a las '+h(v('hor'),8)+' horas.']);
  o.push(['s','Partes']);
  o.push(['p','Vende: '+persona('v','el vendedor')]);
  o.push(['p','Compra: '+persona('c','el comprador')]);
  o.push(['s','Vehículo']);
  o.push(['p','Marca, modelo y versión: '+h(v('mod'),40)+'. Matrícula: '+h(v('mat').toUpperCase(),12)+'. Número de bastidor: '+h(v('vin').toUpperCase(),24)+'. Primera matriculación: '+h(dia('pm'),24)+'. Kilómetros en el momento de la entrega: '+h(v('km')?imp(+v('km')):'',12)+'. ITV en vigor hasta: '+h(dia('itv'),24)+'.']);
  o.push(['s','Cláusulas']);
  var c=[];
  c.push(['Objeto y precio','El vendedor vende al comprador el vehículo descrito por '+h(pre?imp(pre):'',14)+' euros. Los impuestos y las tasas de la transmisión no están incluidos.']);
  c.push(['Pago',(hay?'El comprador ya ha entregado '+imp(sen)+' euros como parte del precio. Los '+imp(Math.round((pre-sen)*100)/100)+' euros restantes se pagan':'El precio se paga')+' por '+pago+' en el momento de la entrega del vehículo.']);
  c.push(['Entrega','El vehículo se entrega en la fecha y la hora que encabezan este contrato. Desde ese momento, el comprador responde de su uso, del seguro y de las sanciones que se generen. Las anteriores corresponden al vendedor.']);
  var cargas=blanco?'El vendedor declara que es propietario del vehículo y que sobre él pesan las siguientes cargas (si no hay ninguna, escríbase «ninguna»): '+'_'.repeat(90)+'.'
    :radio('car')==='no'?'El vendedor declara que es propietario del vehículo y que este se encuentra libre de embargos, reserva de dominio, financiación pendiente y cualquier otra carga. Si apareciera alguna anterior a la entrega, la cancelará a su costa.'
    :'El vendedor declara que es propietario del vehículo y que sobre él pesa lo siguiente: '+h(v('car-txt').replace(/\.$/,''),90)+'. No existe ninguna otra carga conocida.';
  c.push(['Propiedad y cargas',cargas]);
  var def=v('def').replace(/\s*\n+\s*/g,'; ').replace(/\.$/,'');
  c.push(['Estado del vehículo','El comprador ha podido examinar el vehículo y lo acepta en el estado en que se encuentra. El vendedor le informa de estos defectos o averías: '+(blanco?'_'.repeat(120):def||'no conoce ninguno')+'.']);
  var ley='El vendedor responde de los defectos ocultos en los términos de los artículos 1484 a 1490 del Código Civil, durante seis meses desde la entrega.',
      pac='Las partes acuerdan que el vendedor no responde de los defectos ocultos que desconozca, como permite el artículo 1485 del Código Civil. El vendedor declara que no conoce más defectos que los indicados en este contrato.';
  c.push(['Defectos ocultos',blanco?'(Márquese una opción.) [\u00a0\u00a0]\u00a0'+ley+' [\u00a0\u00a0]\u00a0'+pac:radio('ocu')==='ley'?ley:pac]);
  c.push(['Trámites','El vendedor notificará la venta a la Jefatura de Tráfico en los diez días siguientes. El comprador solicitará el cambio de titularidad en los treinta días siguientes y pagará la tasa de ese trámite y el impuesto de transmisiones patrimoniales.']);
  var ds=[].filter.call(f.querySelectorAll('[name=doc]'),function(x){return blanco||x.checked}).map(function(x){return (blanco?'[\u00a0\u00a0]\u00a0':'')+x.value.charAt(0).toLowerCase()+x.value.slice(1).replace('(iTV)','(ITV)')});
  if(ds.length)c.push(['Documentos y llaves','Junto con el vehículo se entrega: '+ds.join('; ')+'.']);
  c.forEach(function(x,i){o.push(['c',(i+1)+'. '+x[0]+'. ',x[1]])});
  o.push(['f','Leído el contrato, ambas partes lo firman por duplicado en todas sus páginas y cada una conserva un ejemplar.']);
  return o;
}
function pinta(){
  var d=$('doc');d.textContent='';
  var fin=document.createElement('div');fin.className='cierre';
  partes().forEach(function(x){var n=document.createElement(x[0]==='h'?'h3':x[0]==='s'?'h4':'p');
    if(x[0]==='c'){var b=document.createElement('b');b.textContent=x[1];n.appendChild(b);n.appendChild(document.createTextNode(x[2]))}else n.textContent=x[1];(x[0]==='f'?fin:d).appendChild(n)});
  var g=document.createElement('div');g.className='firmas';['El vendedor','El comprador'].forEach(function(t){var s=document.createElement('p');s.textContent=t;g.appendChild(s)});fin.appendChild(g);d.appendChild(fin);
}
function aviso(i,t){if($(i).textContent!==t)$(i).textContent=t}
function dniMal(x){x=x.toUpperCase().replace(/[\s.-]/g,'');if(!x)return '';
  var m=/^([XYZ]?)(\d{7,8})([A-Z])$/.exec(x);if(!m||(m[1]?m[2].length!==7:m[2].length!==8))return x.length<9?'':'No parece un DNI o NIE. Si es un pasaporte, ignora este aviso.';
  return 'TRWAGMYFPDXBNJZSQVHLCKE'[+((m[1]?'XYZ'.indexOf(m[1]):'')+m[2])%23]===m[3]?'':'La letra no corresponde a ese número: revísalo.'}
function calc(){
  $('car-caja').hidden=radio('car')==='no';
  pinta();
  aviso('faltan',faltan?(faltan===1?'Queda un dato sin rellenar: saldrá como hueco para escribirlo a mano.':'Quedan '+faltan+' datos sin rellenar: saldrán como huecos para escribirlos a mano.'):'Está completo. Imprime dos copias y firmad todas las páginas.');
}
// Los avisos salen al terminar de escribir, no a media palabra
function revisa(){
  aviso('v-av',dniMal($('v-dni').value));aviso('c-av',dniMal($('c-dni').value));
  var b=$('vin').value.toUpperCase().replace(/\s/g,'');aviso('vin-av',b&&!/^[A-HJ-NPR-Z0-9]{17}$/.test(b)?'El bastidor suele tener 17 caracteres, sin las letras I, O ni Q. Cópialo de la ficha técnica.':'');
  aviso('sen-av',cifra('sen')&&cifra('sen')>=cifra('pre')?'La señal debe ser menor que el precio: no la incluimos en el contrato.':'');
}
function saca(b){blanco=b;pinta();window.print();blanco=false;calc()}
$('imp').addEventListener('click',function(){saca(false)});$('bla').addEventListener('click',function(){saca(true)});
f.addEventListener('input',calc);f.addEventListener('change',function(){revisa();calc()});f.addEventListener('submit',function(e){e.preventDefault()});calc();
})();
</script>'''

    t_tr = tabla('Qué hay que hacer después de firmar', ['Trámite', 'Quién', 'Plazo', 'Fuente'], [
        ['Notificar la venta a Tráfico', 'Vende', '10 días desde la venta', fte(RGV, 'Reglamento de Vehículos, art. 32')],
        ['Pagar el impuesto de transmisiones', 'Compra', '30 días hábiles como norma general; confírmalo en tu comunidad', fte(RITP, 'Reglamento del impuesto, art. 102')],
        ['Pedir el cambio de titularidad', 'Compra', '30 días desde la compra', fte(RGV, 'Reglamento de Vehículos, art. 32')],
        ['Contratar el seguro', 'Compra', 'Antes de mover el coche', '—'],
        ['Avisar a la aseguradora', 'Vende', 'Al entregar el coche', '—'],
    ], ancha=True)

    pregs = [
        ('¿Es obligatorio el contrato para vender un coche entre particulares?', 'En la práctica, sí: Tráfico pide un documento que acredite la venta para notificarla y para cambiar el titular, salvo que comprador y vendedor presenten la solicitud juntos. No hace falta notario.'),
        ('¿Cuántas copias del contrato hay que firmar?', 'Al menos dos, una para cada parte, firmadas en todas las páginas. La OCU recomienda una tercera para Tráfico.'),
        ('¿Qué pasa si vendo el coche y el comprador no lo cambia de nombre?', 'Si no notificas la venta en diez días, sigues siendo el titular a efectos de tráfico hasta que alguien lo inscriba a su nombre. Notifícala tú y guarda el contrato con la fecha y la hora de entrega.'),
        ('¿Cuánto tiempo responde un particular de los defectos ocultos?', 'Seis meses desde la entrega. El comprador puede elegir entre devolver el coche o pedir una rebaja del precio. Si el vendedor conocía el defecto y se lo calló, y el comprador devuelve el coche, también debe indemnizarle.'),
        ('¿Vale poner «se vende sin garantía» en el contrato?', 'Solo en parte. Se puede pactar que el vendedor no responda de los defectos que desconoce. Si los conocía y no los dijo, el pacto no le protege.'),
        ('¿Se puede vender un coche con un embargo o una reserva de dominio?', 'Con un embargo, Tráfico hace el cambio de titular, pero la carga sigue sobre el coche. Con una reserva de dominio inscrita, no lo cambia hasta que se cancele o el acreedor dé su consentimiento.'),
        ('¿Quién paga la transferencia?', f'La tasa de Tráfico, de {eur(tasa["transferencia_1_5"], 2)} en 2026, y el impuesto de transmisiones suelen correr por cuenta de quien compra. El tipo del impuesto por comunidad está en <a href="/gastos-coche#transferencia">gastos de un coche</a>.'),
        ('¿Sirve este contrato si vende un concesionario?', 'No. Con un profesional se aplica la garantía legal de consumo y el contrato es distinto. Este modelo es solo para ventas entre dos particulares.'),
    ]

    cuerpo = tool
    cuerpo += seccion('Antes de firmar', f'''<div class="g-txt">
<h3>Si compras</h3><ul>
<li><strong>Pide el informe del vehículo a Tráfico.</strong> Con la matrícula puedes comprobar si tiene embargos, reserva de dominio u otras anotaciones. Hazlo antes de dar una señal.</li>
<li><strong>Comprueba quién vende.</strong> El nombre del DNI debe ser el del permiso de circulación. Si hay más de un titular, que firmen todos.</li>
<li><strong>Compara el bastidor.</strong> El grabado en el coche tiene que coincidir con el de la ficha técnica.</li>
<li><strong>Mira la ITV.</strong> Si está caducada, Tráfico anota el cambio de titular, pero no te da el nuevo permiso de circulación hasta que la pase.</li></ul>
<h3>Si vendes</h3><ul>
<li><strong>Escribe todos los defectos que conozcas.</strong> Lo que consta en el contrato no es un defecto oculto.</li>
<li><strong>Entrega el coche cuando el dinero esté en tu cuenta.</strong> Un justificante de transferencia no garantiza que haya llegado.</li>
<li><strong>Ten a mano el último recibo del impuesto de circulación.</strong> Lo necesitas para notificar la venta.</li></ul></div>''', 'antes')
    cuerpo += seccion('Después de firmar', t_tr + f'<p class="nota">El Reglamento General de Vehículos permite que comprador y vendedor presenten la solicitud juntos. Pasados los 30 días sin pedir el cambio, Tráfico puede inmovilizar el coche. La tasa es de {eur(tasa["transferencia_1_5"], 2)} en 2026 ({fte(tasa["fuente"], "RACE")}); confirma el importe en la sede de Tráfico antes de pagar.</p>', 'despues')
    cuerpo += seccion('Defectos ocultos: qué opción elegir', f'''<div class="g-txt">
<p>Un defecto oculto es el que no se ve y que, de haberlo sabido, habría hecho que el comprador no comprara o pagara menos. El vendedor responde aunque no lo conociera, durante seis meses desde la entrega ({fte(CC, 'Código Civil, arts. 1484 a 1490')}).</p>
<ul><li><strong>Seis meses, como dice la ley.</strong> Es lo que se aplica si el contrato no dice nada. Da más seguridad a quien compra.</li>
<li><strong>Excluir los que el vendedor desconoce.</strong> Es legal y protege a quien vende de buena fe. No cubre lo que sabía y calló. Tiene sentido en coches viejos o muy baratos, si el precio lo refleja.</li></ul>
<p>El desgaste normal no suele considerarse un defecto oculto, y tampoco lo que estaba a la vista. Si hay desacuerdo, hará falta un informe pericial.</p></div>''', 'defectos-ocultos')
    cuerpo += seccion('Hasta dónde llega este modelo', '''<div class="g-txt"><p>Es un modelo orientativo para una venta sencilla entre dos particulares, con pago al entregar el coche. No es el modelo de Tráfico ni sustituye a un abogado. Si el pago es aplazado, el coche viene de una herencia o una de las partes es una empresa, busca asesoramiento.</p></div>''', 'limites')
    cuerpo += faq(pregs) + sigue(['/gastos-coche', '/que-coche-me-compro', '/seguros-coche'])
    cuerpo += fuentes([('BOE: Código Civil', CC), ('BOE: Reglamento General de Vehículos, art. 32 y anexo XIV', RGV), ('BOE: Reglamento del Impuesto sobre Transmisiones Patrimoniales', RITP),
                       ('OCU: contrato de compraventa de un vehículo usado', OCU), ('RACE: tasas de la DGT', tasa['fuente'])])
    pagina('/contrato-compraventa-coche', 'Contrato de compraventa de coche entre particulares | MotorAtlas',
           'Rellena el contrato de compraventa de un coche entre particulares e imprímelo o guárdalo en PDF. Gratis y sin registro, con los trámites y plazos de después.',
           'Contrato de compraventa de coche entre particulares',
           'Rellena los datos, imprime dos copias y firmadlas. Después, quien vende tiene diez días para notificar la venta a Tráfico, y quien compra, treinta para cambiar el coche de nombre.',
           cuerpo, pregs, FECHA, app='Contrato de compraventa de coche', script=js, publicado=FECHA)
