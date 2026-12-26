"""/porsche/modificaciones: qué se puede cambiar, precio, talleres y homologación en España."""
from .comun import *

FECHA = '2026-12-26'
MANUAL = 'https://industria.gob.es/Calidad-Industrial/vehiculos/Documents/Manual%20de%20Reformas%20de%20Veh%C3%ADculos%20Revisi%C3%B3n%207.2.pdf'
# índice en datos/guias/porsche-modificaciones.json -> (nombre visible, precio resumido, trámite: no|si|depende, nota de trámite)
CATS = [
    ('pantalla', 'Pantalla y CarPlay', 'Hay tres caminos: la unidad oficial de Porsche Classic, un módulo que añade CarPlay a la pantalla original o una pantalla de otra marca. El módulo es el que menos toca el coche. Antes de comprar, comprueba qué versión de PCM llevas y si el equipo es Bose: el amplificador y la fibra óptica encarecen el montaje.', [
        (1, 'PCCM Plus oficial, 996 y 986', '1.606,51 € sin montaje (2021)', 'no', 'En el hueco de origen'),
        (2, 'PCCM Plus oficial, 997, 987 y Cayenne E1', '1.635 € (2023)', 'no', 'En el hueco de origen'),
        (0, 'PCCM 1-DIN oficial, clásicos hasta el 993', '1.439,89 € sin montaje (2021)', 'no', 'En el hueco de origen'),
        (3, 'PCCM Plus 2026, para 991.1, 981, 997.2 y 987.2', 'Sin precio publicado en España', 'no', 'En el hueco de origen'),
        (4, 'Módulo CarPlay para PCM 3.0 y 3.1', '439-890 €; 700 € con montaje en un taller de Málaga', 'no', 'Conserva la pantalla original'),
        (5, 'Pantalla Android o 2-DIN en 996, 997, 986, 987 y Cayenne', '505-934 €; Alpine en Cayenne, 799 € instalada', 'depende', 'No, si ocupa el hueco de la radio; sí, si añades una pantalla en otro punto'),
        (6, 'Cuadro digital en Cayenne, Macan, Panamera o Taycan', 'Cuadro, 1.990 €; pantallas, 1.390-2.290 €', 'depende', 'Consulta antes a la ITV'),
    ]),
    ('vinilo', 'Vinilo, PPF y pegatinas', 'Es el cambio más reversible y el que menos papeleo tiene: variar el color no se considera reforma. El vinilo cambia el aspecto; el PPF es una lámina transparente que protege la pintura. Los precios son tarifas generales de cada taller, no específicas de Porsche.', [
        (7, 'Vinilo integral', 'Desde 1.200 € + IVA; SUV grande, hasta unos 4.500 €', 'no', 'La ITV puede anotar el color nuevo en la inspección'),
        (8, 'PPF transparente', 'Frontal, desde 1.200 €; coche completo, desde 2.690 €', 'no', 'No figura como reforma'),
        (9, 'Franjas laterales tipo Carrera y pegatinas', '30-75 € el juego; colocadas, desde 60 €', 'no', ''),
        (10, 'Cromados en negro', 'Desde 60 € por detalle', 'no', 'No tapes luces ni matrícula'),
        (11, 'Lunas tintadas', 'Desde 85 €', 'depende', 'Prohibidas en parabrisas y ventanillas delanteras; detrás, con lámina homologada y certificado'),
    ]),
    ('llantas', 'Llantas, neumáticos y pinzas', 'Lo que manda es el ancho de vía. Si la llanta o el separador lo cambian, hay que legalizarlo aunque el neumático sea el mismo. Los neumáticos con marca N son los aprobados por Porsche: no los exige la ITV.', [
        (12, 'Llantas de otra medida', 'Réplicas estilo Fuchs de 15", 285-445 € por unidad', 'depende', 'Sí, si cambia el ancho de vía'),
        (15, 'Separadores Eibach', '124-155 € el par', 'si', 'Informe y certificado de taller; proyecto solo por encima de 60 mm'),
        (13, 'Pintar, reparar o diamantar llantas', '60-200 € por llanta', 'no', 'Mismas medidas'),
        (16, 'Pinzas de freno pintadas', '120-590 € el juego', 'no', 'No figura como reforma'),
        (14, 'Neumáticos distintos', 'Según medida', 'depende', 'No, si son equivalentes: carga y velocidad iguales o superiores y diámetro con un 3 % de tolerancia'),
    ]),
    ('mecanica', 'Escape, suspensión y potencia', 'Aquí es donde más se complica la ITV. La suspensión siempre exige proyecto de un ingeniero, incluso con muelles que lleven certificado alemán TÜV. En el escape, busca que la pieza tenga homologación ECE: hay versiones «Race» del mismo modelo que no la tienen.', [
        (17, 'Escape Akrapovič para 991.2 Carrera, homologado ECE', '5.848-6.155 €', 'depende', 'No, si es un silencioso de recambio homologado; las versiones sin ECE no sirven para la calle'),
        (18, 'Muelles Eibach Pro-Kit, 997 y 991', '334-377 €', 'si', 'Con proyecto'),
        (19, 'Suspensión roscada KW, 996 y 991', '3.325-4.688 €', 'si', 'Con proyecto'),
        (20, 'Frenos de otra especificación', 'Sin precio verificado', 'si', 'Con proyecto; el recambio equivalente no'),
        (21, 'Reprogramación de la centralita', 'Desde 200 € en coches generalistas; sin tarifa Porsche', 'si', 'Si puede variar la potencia'),
        (22, 'Kit Manthey para GT3 (992.2)', 'Desde 41.911 € + IVA y montaje', 'depende', 'Pide al Centro Porsche la documentación para España'),
    ]),
    ('exterior', 'Alerones, faros y carrocería', 'Las piezas pegadas y no metálicas no cuentan como reforma; un alerón, un paragolpes o unos pasos de rueda ensanchados, sí. Con los faros, la clave es si cambias la tecnología o solo repones la pieza.', [
        (23, 'Alerón, ducktail o kit de carrocería', 'Extensión para 997.2, 144-165 €; ducktail para 991.1, 1.080 € sin pintar', 'si', 'Con proyecto'),
        (24, 'Faros LED en lugar de xenón o halógeno', 'Sin precio verificado', 'si', 'Si cambia el tipo de faro'),
        (26, 'Pilotos traseros LED', 'Según modelo', 'no', 'Si están homologados y van en su sitio'),
        (25, 'Bombillas LED en faro halógeno', 'Según modelo', 'depende', 'Solo lámparas homologadas, con su certificado'),
        (27, 'Accesorios Porsche Tequipment', 'Según pieza, en Centro Porsche', 'depende', 'Que sea original no evita el trámite si la pieza lo requiere'),
    ]),
    ('interior', 'Volante, asientos e interior', 'Retapizar no cambia nada a efectos de la ITV. Cambiar el asiento o el volante, sí puede: con airbag de serie no se puede montar un volante sin airbag.', [
        (28, 'Tapizar el volante en piel o Alcantara', '214-369 €', 'no', ''),
        (29, 'Volante distinto', 'Personalizado, desde 1.490 €', 'depende', 'Nunca sin airbag si el original lo lleva'),
        (30, 'Asientos: retapizado o baquets', 'Sin tarifa verificada', 'depende', 'Retapizar, no; sustituir el asiento, sí'),
        (32, 'Sport Chrono y codificaciones', '990 € en Panamera 970', 'depende', 'No, salvo que cambie la potencia o el alumbrado'),
        (31, 'Iluminación ambiental', '1.390 € en Panamera 970', 'no', 'No está tipificada'),
        (33, 'Altavoces, amplificador y subwoofer', 'Según equipo', 'depende', 'Solo si el equipo del maletero supera la altura de los respaldos'),
        (34, 'Molduras de carbono', 'Sin precio verificado', 'no', 'No tapes las zonas de airbag'),
    ]),
    ('clasicos', 'Clásicos: restaurar o restomod', 'Si quieres matricular el coche como histórico, decide antes de tocar nada. Una vez clasificado, solo se admite devolverlo a una versión original.', [
        (35, 'Restauración a especificación de origen', 'Presupuesto cerrado por taller', 'no', 'Es la única reforma admitida en un histórico'),
        (36, 'Restomod o backdating de un 911 clásico', 'Sin precio verificado', 'si', 'Un trámite por cada cambio; puede impedir la clasificación como histórico'),
    ]),
]
ETI = {'no': 'No', 'si': 'Sí', 'depende': 'Depende'}
# especialidad por la que se filtran los talleres
GRUPO = {
    'Valentín Motors': 'Clásicos', 'Typ901': 'Clásicos', 'Sauri Classics': 'Clásicos', 'CM Stores': 'Clásicos',
    'Grupo Motorsport (Galileo Motorsport)': 'Mecánica', 'Taller Barcelona': 'Mecánica', 'ICC Tuning': 'Mecánica', 'BBSport': 'Mecánica',
    'DSLC Automotive': 'Mecánica', 'JBCustoms': 'Mecánica', 'Vagspeed Motorsport': 'Mecánica', 'allDesign': 'Mecánica',
    'PPF Madrid': 'Vinilo', 'La Vera Garage': 'Vinilo', 'WrappingMania': 'Vinilo', 'Vinilcenter': 'Vinilo', 'Detail Park': 'Vinilo',
    'ePerformance': 'Pantalla', 'Tecnocar Electronics': 'Pantalla', 'Málaga Sport Tuning': 'Pantalla', 'Maxisonido Autohifi': 'Pantalla',
    'Madrid Audio': 'Pantalla', 'AudioMotor': 'Pantalla', 'Tradetec': 'Pantalla', 'Sound Depot': 'Pantalla',
    'Ortecon': 'Interior', 'Tapizados EMG': 'Interior',
    'Centro Porsche Barcelona': 'Red oficial', 'Centro Porsche Madrid Norte': 'Red oficial', 'Centro Porsche Marbella': 'Red oficial',
}
FICHA = {'Centro Porsche Barcelona': 'centro-porsche-barcelona', 'Centro Porsche Madrid Norte': 'centro-porsche-madrid-norte', 'Centro Porsche Marbella': 'centro-porsche-marbella'}


def genera():
    D = carga('porsche-modificaciones.json')
    M = D['modificaciones']
    fu, cuerpo = [('Manual de Reformas de Vehículos, revisión 7.2 (Ministerio de Industria)', MANUAL)], ''

    # Qué hay que homologar, lo primero que decide
    tram = tabla('Qué papeles pide cada cambio', ['Cambio', '¿Es reforma?', 'Documentación', 'Código'], [
        ['Vinilo, pintura o franjas', 'No', 'Ninguna previa. La ITV puede anotar el color', '—'],
        ['Pantalla en el hueco de la radio', 'No', 'Ninguna', '8.20'],
        ['Separadores o llantas que cambian el ancho de vía', 'Sí', 'Informe de conformidad y certificado de taller. Proyecto si pasa de 60 mm', '4.4'],
        ['Neumáticos no equivalentes', 'Sí', 'Informe de conformidad y certificado de taller', '4.5'],
        ['Escape que cambia disposición o volumen', 'Sí', 'Informe de conformidad y certificado de taller', '2.6'],
        ['Reprogramación con más potencia', 'Sí', 'Informe de conformidad y certificado de taller', '2.9'],
        ['Muelles o suspensión', 'Sí', 'Proyecto técnico, certificación final de obra, informe y certificado de taller', '5.1'],
        ['Frenos de otras características', 'Sí', 'Proyecto técnico, certificación final de obra, informe y certificado de taller', '7.1'],
        ['Alerón, paragolpes o pasos de rueda', 'Sí', 'Proyecto técnico, certificación final de obra, informe y certificado de taller', '8.52'],
        ['Faros de otra tecnología', 'Sí', 'Informe de conformidad y certificado de taller', '9.2'],
        ['Sustituir asientos', 'Sí', 'Informe de conformidad y certificado de taller', '8.10'],
    ], ancha=True)
    costes = [h for h in D['homologacion'] if h['tema'].startswith('Coste')]
    for h in costes:
        fu.append((h['tema'].replace('Coste de tramitación: ', 'Tarifa de homologación: ').lower().capitalize(), h['fuente']))
    lunas = next(h for h in D['homologacion'] if h['tema'] == 'Láminas en lunas')
    rd = next(h for h in D['homologacion'] if h['tema'] == 'Trámite y plazo')
    hist = next(h for h in D['homologacion'] if h['tema'] == 'Vehículos históricos')
    color = next(h for h in D['homologacion'] if h['tema'] == 'Cambio de color y DGT')
    cuerpo += seccion('Qué hay que homologar y qué no', tram + f'''<div class="g-txt" style="margin-top:28px"><p>Después de una reforma tienes 15 días para presentar el coche a inspección con la documentación ({fte(rd['fuente'], 'Real Decreto 866/2010')}). Como referencia, los ingenieros de homologación publican tarifas desde 100-200 € por cambio, con la tasa de la ITV aparte.</p>
<p>Avisa también a tu aseguradora: si el coche asegurado no coincide con el real, te expones a problemas en un siniestro.</p></div>
<p class="nota">Tabla elaborada a partir del {fte(MANUAL, 'Manual de Reformas, revisión 7.2')}, vigente desde febrero de 2026. Es un resumen: confirma tu caso con la ITV o con un ingeniero antes de comprar la pieza.</p>''', 'homologar')

    usados = set()
    for id_, tit, intro, items in CATS:
        filas = []
        for i, nom, precio, tr, nota in items:
            m = M[i]
            usados.add(i)
            ps = [p['fuente'] for p in (m['precios'] or []) if p.get('fuente')] or (m.get('fuentes') or [])
            ps = [p for p in dict.fromkeys(ps) if p != MANUAL]
            for p in ps:
                fu.append((f'{plano(nom)}: ' + p.split('/')[2].replace('www.', ''), p))
            enl = ' · '.join(fte(p, str(k + 1)) for k, p in enumerate(ps[:4])) or fte(MANUAL, 'Manual')
            filas.append([nom, precio, m['reversible'].split(' (')[0].capitalize(), f'{ETI[tr]}<small>{nota}</small>' if nota else ETI[tr], enl])
        cuerpo += seccion(tit, f'<div class="g-txt" style="margin-bottom:28px"><p>{intro}</p></div>' + tabla(
            f'{tit}: precio y trámite', ['Modificación', 'Precio orientativo', 'Reversible', '¿Hay que homologar?', 'Fuentes'], filas, ancha=True), id_)
    assert usados == set(range(len(M))), set(range(len(M))) - usados

    orden = ['Pantalla', 'Vinilo', 'Mecánica', 'Interior', 'Clásicos', 'Red oficial']
    emp = sorted(D['empresas'], key=lambda x: (orden.index(GRUPO[x['nombre']]), x['nombre']))
    filas, att = [], []
    for x in emp:
        n = x['nombre'].replace(' (Galileo Motorsport)', '')
        nom = fte(x['web'], n) if x['web'] else f'<a href="/porsche/concesionarios/{FICHA[x["nombre"]]}">{n}</a>'
        evi = x['evidencia_porsche'] + (f'<small>{x["nota"]}</small>' if x.get('nota') else '')
        filas.append([nom, x['ciudad'] or '—', x['especialidad'], evi + ' ' + fte(x['fuente'], 'ver')])
        att.append(f'data-g="{GRUPO[x["nombre"]]}"')
    chips = '<label><input type="radio" name="g" value="" checked><span>Todos</span></label>' + ''.join(
        f'<label><input type="radio" name="g" value="{o}"><span>{o}</span></label>' for o in orden)
    cuerpo += seccion('Talleres y empresas en España que trabajan con Porsche', f'''<div class="g-txt" style="margin-bottom:28px"><p>Son {len(emp)} empresas con web activa o centro oficial y alguna prueba publicada de trabajos en Porsche. No es un ranking ni una recomendación: no hemos probado su servicio y ninguna paga por aparecer.</p></div>
<div class="opts filtro" data-filtra="talleres" role="group" aria-label="Filtrar por especialidad">{chips}</div><div id="talleres">''' + tabla(
        'Empresas por especialidad', ['Empresa', 'Dónde', 'Qué hace', 'Qué publica sobre Porsche'], filas, ancha=True, attrs=att) + '</div>', 'empresas')

    marcas = [[fte(m['web'], m['marca']), m['productos'], m['distribucion_espana'] or 'Sin distribuidor español verificado'] for m in D['marcas']]
    cuerpo += seccion('Marcas de piezas y dónde se venden', tabla('Fabricantes con catálogo para Porsche', ['Marca', 'Qué fabrica', 'Venta en España'], marcas, ancha=True), 'marcas')

    rv = D['valor_reventa']
    for r in rv:
        fu.append(('Valor de reventa: ' + r['fuente'].split('/')[2], r['fuente']))
    cuerpo += seccion('Antes de tocar nada', f'''<div class="g-txt"><ul>
<li><strong>Guarda las piezas originales.</strong> Radio, muelles, silencioso y llantas: poder devolver el coche a su estado de fábrica es lo que más ayuda al venderlo. La propia Porsche relaciona las especificaciones originales y la documentación con la conservación del valor ({fte(rv[0]['fuente'], 'Porsche Everyday')}).</li>
<li><strong>Pregunta por la garantía por escrito.</strong> No hemos podido verificar en el texto oficial español qué modificaciones afectan a <a href="/porsche/garantia-porsche-approved">Porsche Approved</a>. Pide la respuesta a tu Centro Porsche antes de montar nada en un coche con garantía.</li>
<li><strong>Empieza por lo reversible.</strong> Vinilo, franjas, módulo de CarPlay o tapizado del volante cambian mucho el coche sin proyecto ni ITV.</li>
<li><strong>Si vas a comprar uno ya modificado,</strong> pide la ficha técnica y comprueba que cada reforma está anotada. Si no lo está, el problema pasa a ser tuyo. Lo repasamos en la <a href="/porsche/checklist-inspecciones-segunda-mano">guía de inspección</a>.</li></ul></div>''', 'consejos')

    pregs = [
        ('¿Se puede poner CarPlay en un Porsche antiguo?', 'Sí. Porsche Classic vende las unidades PCCM y PCCM Plus para clásicos, 996, 997, 986, 987 y Cayenne E1, con precios publicados de 1.440 a 1.635 €. Si tu coche lleva PCM 3.0 o 3.1, un módulo añade CarPlay a la pantalla original desde 439 € sin montaje.'),
        ('¿Hay que homologar una pantalla nueva?', 'No, si ocupa el hueco de origen de la radio o el navegador. Añadir una pantalla en otro punto del salpicadero sí es una reforma (código 8.20 del Manual de Reformas).'),
        ('¿Hay que cambiar los papeles si vinilo el coche de otro color?', f'El cambio de color no es una reforma. Si el color figura en tu ficha técnica, la ITV lo anota en la inspección periódica. El RACE recomienda además actualizar el dato en Tráfico y avisar al seguro ({fte(color["fuente"], "RACE")}); no hemos podido confirmar en la DGT que sea obligatorio.'),
        ('¿Cuánto cuesta vinilar un Porsche?', 'Un vinilo integral parte de unos 1.200 € más IVA en tarifas generales de talleres españoles, y un SUV grande puede llegar a unos 4.500 €. Para un presupuesto real pide precio por tu modelo: los huecos de puerta y los paragolpes cambian mucho la cifra.'),
        ('¿Es legal poner separadores en un Porsche?', 'Sí, si los legalizas. Cambian el ancho de vía, así que necesitas informe de conformidad y certificado de taller. En turismos solo hace falta proyecto si el aumento supera los 60 mm.'),
        ('¿Puedo tintar las lunas delanteras?', f'No. Está prohibido poner láminas en el parabrisas y en las ventanillas laterales delanteras, con una excepción médica para personas con lupus ({fte(lunas["fuente"], "BOE")}).'),
        ('¿Modificar un Porsche le quita valor?', 'Depende de si es reversible y está documentado. No hay datos que cuantifiquen el efecto en España, pero en coches de colección la originalidad pesa a favor. Guarda siempre las piezas de serie.'),
    ]
    fu += [('Real Decreto 866/2010 (BOE)', rd['fuente']), ('Láminas en lunas (BOE)', lunas['fuente']), ('Vehículos históricos (BOE)', hist['fuente'])]
    cuerpo += faq(pregs) + sigue(['/porsche/analisis-compra', '/porsche/coste-real', '/seguros-coche']) + fuentes(fu, 'Precios consultados el 26 de diciembre de 2026; entre paréntesis, el año cuando la publicación es anterior.')
    pagina('/porsche/modificaciones', 'Modificar un Porsche: pantalla, vinilo, llantas y talleres | MotorAtlas',
           'Qué puedes cambiar en un Porsche por tu cuenta: CarPlay, vinilo, llantas, escape o interior. Precio orientativo, empresas en España y qué hay que homologar en la ITV.',
           'Modificar un Porsche por tu cuenta: qué cambiar, quién lo hace y qué se homologa',
           'Puedes poner CarPlay, vinilar el coche o tapizar el volante sin pasar por la ITV. Separadores, muelles, alerones o más potencia exigen legalizar el cambio. Aquí tienes 37 modificaciones con su precio publicado, 30 empresas que trabajan con Porsche en España y el papeleo de cada una.',
           cuerpo, pregs, FECHA, porsche=True, script='<script src="/assets/guia.js?v=1"></script>',
           dataset=('Modificaciones para Porsche en España', 'Modificaciones, precios publicados, empresas y requisitos de homologación.', '/datos/guias/porsche-modificaciones.json'))
