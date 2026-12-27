# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Comprador en decisión en España: alguien que va a comprar un coche de una marca exclusiva, nuevo o de segunda mano, y compara modelos, generaciones, precios, fiabilidad, coste real y concesionarios antes de firmar. Desde diciembre de 2026, también cualquier comprador de coche en España que aún decide motor, presupuesto, ayudas o seguro.

## Product Purpose
MotorAtlas es una guía independiente en español para comprar y mantener coches de marcas con modelos exclusivos. Como marca, hoy cubre solo Porsche (motoratlas.es/porsche/). En la raíz hay además herramientas generalistas de captación, válidas para cualquier coche. Tiene éxito si el lector toma una decisión de compra mejor informada: qué modelo y generación, a qué precio y dónde.

## Positioning
Independiente, no oficial y sin patrocinio de marcas. Cada precio, fallo y coste se apoya en datos con fuente (anuncios reales, foros de propietarios, webs oficiales), no en opinión de revista.

## Operating Context
- Sitio estático en GitHub Pages (Jekyll por defecto, sin _config.yml) detrás de Cloudflare.
- Contenido por marca bajo /<marca>/; la home del portal vive en la raíz.
- Cabecera, subnavegación y pie viven en _includes/. Las páginas estáticas llevan una copia: tras cambiarlos, ejecutar scripts/marco.py, scripts/genera_guias.py y scripts/genera_home.py.
- Datos que se actualizan con GitHub Actions y skills: precios de anuncios (mensual), noticias y tendencias (RSS + Gemini), análisis de opiniones de Reddit, valoraciones de concesionarios.

## Capabilities and Constraints
- Porsche: fichas de 6 modelos, comparativas, 22 concesionarios oficiales, precios, fallos, coste real, segunda mano, tendencias semanales, blog, comparador y asistente.
- Criterio de nuevas marcas: solo las que tienen modelos exclusivos. Qué marcas entran está sin decidir; no nombrar marcas futuras.
- Herramientas generales: /que-coche-me-compro, /que-coche-electrico-comprar, /ayudas-coche, /gastos-coche y /seguros-coche. Se generan con scripts/genera_guias.py desde datos/guias/*.json; los .html no se editan a mano. Nombran marcas de todo tipo, pero no abren sección propia de ninguna.
- Idioma: español (España).

## Brand Commitments
- Nombre: MotorAtlas, dominio motoratlas.es. Viene de la guía Porsche de Mejor Imposible y hereda su tono: datos antes que pasión, sin grandilocuencia.
- Autoría visible: Emilio Rodríguez García (Emirodgar).
- Aviso legal: guía no oficial; marcas y logotipos son de sus dueños. No usar logotipos ni escudos de las marcas.

## Evidence on Hand
Datos reales en datos/porsche/*.json|csv, porsche/precios-anuncios.json, porsche/analisis-reddit.json, porsche/tendencias-*.json. No hay testimonios, cifras de audiencia ni prensa: no inventarlos.

## Product Principles
1. Datos con fuente antes que adjetivos.
2. Ayudar a decidir: cada página termina en qué hacer.
3. Independencia: ninguna marca paga ni revisa el contenido.
4. Crecer por marcas solo cuando haya profundidad de datos, no por cubrir más nombres.
