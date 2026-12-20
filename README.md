# Darakjian — Auto SKU

## Qué problema resuelve

En Odoo 16, Darakjian generaba el "Internal Reference" (SKU / referencia interna) de
cada producto nuevo de forma automática, usando una app de terceros comprada hace
años: **`product_auto_sku`** (Globalteckz). El cliente no sabía que era un módulo
custom — lo daba por hecho como parte de Odoo. Al migrar a Odoo 19 ese módulo no vino,
y hoy el SKU se carga a mano.

## La mecánica real (confirmada contra la configuración viva de V16, no adivinada)

El registro de configuración real de `product_auto_sku` en V16 tiene:

```
sku_by_supplier   = apagado
sku_by_product    = "short_code" (usa un campo "Short Code" cargado a mano en cada categoría)
sku_by_attribute  = apagado
sequence          = 8 dígitos
hyphens (separador) = activado ('.')
```

Con eso, la fórmula que usaban hasta ahora es:

```
{Short Code de la categoría}.{siguiente número de UNA secuencia global de 8 dígitos}
```

Ejemplo real: categoría "Diamond Rings" tiene Short Code `DRNG` → `DRNG.00085941`.

La secuencia (`ir.sequence`, nombre "Product Sequence") es **una sola para todo el
catálogo**, nunca se reinicia por categoría/marca. Los códigos viejos de 3 partes que
todavía se ven en el catálogo (ej. `BE.WATC.0053094`) son de una época en que
`sku_by_supplier` SÍ estaba activo (usaba las 2 primeras letras del proveedor); se
apagó en algún momento y los productos ya creados quedaron como estaban — no se
regeneran solos.

## Cambio de arquitectura #1 (decisión de Armen/Gabriel, 18/12/2026): marca en vez de categoría

El cliente pidió cambiar el driver del SKU de categoría a **marca**: la marca va a ser
el dato que domine la organización del catálogo de acá en adelante, no la categoría.
La fórmula pasa a ser:

```
{Short Code de la marca}.{siguiente número de la misma secuencia global de 8 dígitos}
```

Ejemplo: marca "Shy Creation" con Short Code `SHCR` → `SHCR.00085941`.

**No hay fallback a categoría.** Un producto sin marca asignada simplemente no recibe
SKU automático — decisión explícita del cliente, igual que antes una categoría sin
Short Code quedaba sin generar nada.

## Cambio de arquitectura #2 (decisión de Ricardo, 19-20/12/2026): marca = el atributo que ya existe, no un modelo nuevo

La primera versión de este cambio creó un modelo propio `product.brand` y un campo
nuevo `brand_id` en el producto. Se descartó al probarlo en test: **todos** los
productos de Darakjian se cargan a través del wizard de carga guiada
(`yag.product.wizard`, en `yaguven_darakjian_etiquetas`), y ese wizard arma el producto
usando los **atributos configurados por categoría** (`attribute_line_ids`) — nunca iba
a mandar un campo nuevo que no conoce. Resultado: la asignación automática no se
disparaba nunca en el uso real, solo en pruebas directas por API.

La solución real: **"Brand" ya es uno de esos atributos** (`product.attribute`, ya
tiene ~82 valores reales — Shy Creation, Casio, etc. — y ya está configurado en 109 de
las 161 categorías del wizard, igual que Material o Purity). Este módulo no agrega un
campo nuevo al producto — agrega un **Short Code** (y un vínculo opcional a Contacto)
directamente a cada **valor** de ese atributo. El SKU se arma leyendo, al crear el
producto, qué valor de "Brand" quedó elegido en la línea de atributos que el wizard ya
manda — sin tabla aparte, sin buscar por nombre.

Por qué por ID y no por nombre: medido en vivo, de 85 valores de marca, 53 coinciden
por nombre con un Contacto existente, pero el resto no (Casio, Hublot, etc. no son
consignador directo). Si el Short Code viviera en una tabla aparte vinculada por
nombre, cualquier variación de nombre lo rompe en silencio — exactamente el problema
que acabábamos de encontrar y arreglar el 19/12 (dos valores "ALOR" distintos, dos
"Rebecca" distintos, mismo nombre, registros separados). Poniendo el Short Code en el
propio registro del valor, ese riesgo desaparece.

**Orden en el wizard:** como la marca ahora decide el SKU, se movió su línea a la
**primera posición** en las 109 categorías que ya la tenían configurada (antes
aparecía al final, después de 20 atributos). Las 52 categorías que todavía no tienen
"Brand" configurado quedan afuera de este cambio — agregarla ahí es una decisión de
datos aparte, no de código.

## Cambio de arquitectura #3 (hallazgos de Gabriel, 20/12/2026)

Probando en test, Gabriel encontró dos problemas reales:

1. **Las variantes nuevas se quedaban sin SKU.** El gancho vivía en
   `product.template.create()`, así que solo corría al crear el producto por primera
   vez. Si después alguien abría un producto YA creado y le agregaba una dimensión
   nueva (ej. Ring Size con dos talles), Odoo explota la variante única en varias —
   la original (que sí tenía SKU) se borra, y las nuevas nacían sin nada. Se movió el
   gancho a `product.product.create()` (la variante), que es el punto real donde
   nace cada SKU, sea al crear el producto por primera vez o al agregarle una
   dimensión después.
2. **Sin marca, no pasaba nada (ni error ni aviso).** Ricardo confirmó que esto ya no
   es lo que se quiere: reemplaza la decisión de "no hay fallback" de más arriba. Un
   producto sin marca, o con una marca sin Short Code, ahora usa **`DRKJ`** como
   prefijo por defecto, con el mismo correlativo global — todo producto nuevo recibe
   SKU, sin excepción.

## Qué construye este módulo

- Campo **Short Code** (y **Vendor / Consignor**, opcional) en cada valor del atributo
  "Brand" — visible en Inventario > Configuración > Atributos > Brand.
- Un interruptor único por compañía (Inventario > Configuración > Auto SKU) para
  prender/apagar la generación automática.
- Al crear cada **variante** (al crear el producto, o al agregarle una dimensión
  nueva después): si el interruptor está activo y la variante no tiene ya una
  referencia cargada, se le asigna automáticamente `{ShortCode}.{siguiente número}` —
  el código de la marca elegida si tiene Short Code cargado, o `DRKJ` si no eligió
  marca o la marca no tiene Short Code todavía.
- **Nunca pisa** una referencia ya cargada a mano o por una importación.
- La secuencia continúa el conteo real de V16, no arranca en un número redondo
  separado: a pedido de Ricardo (20/12/2026), arranca en `10.042.893` — uno más que el
  número más alto encontrado escaneando en vivo TODO el catálogo real de V16
  (`CA.WATC.10042892`, de 26.258 códigos), no según el contador interno de la vieja
  secuencia "Product Sequence" (que está desactualizado, en 87.047 — la mayoría de los
  códigos históricos se cargaron por importación directa, sin pasar por la secuencia).
  **Este número hay que recalcularlo de nuevo, en vivo, el día que se instale en
  producción** — el catálogo de V16 sigue creciendo.

## Qué falta para que funcione de punta a punta

- Cargar el Short Code en cada uno de los ~82 valores reales de "Brand" (Inventario >
  Configuración > Atributos > Brand) — ya hay una lista de 83 marcas con su código de
  4 letras (`Brand_Codigos_4_Letras_2026-12-19.xlsx`), lista para cargar.
- Decidir, marca por marca, si corresponde vincular el `Vendor / Consignor`.
- Decidir si las 52 categorías que no tienen "Brand" configurado en el wizard deberían
  tenerlo también.

## Qué NO hace (a propósito)

- No reproduce el segmento de proveedor ni el de atributos del módulo viejo — hoy
  Darakjian no los usa (los tenía apagados), así que no hay necesidad de construirlos
  todavía.
- No toca ningún producto ya existente ni le asigna una referencia retroactivamente —
  solo actúa en productos NUEVOS, de acá en adelante.
- No corre en producción todavía — instalado y probado solo en test
  (`darakjian-testing-44154510`), como se acordó.
