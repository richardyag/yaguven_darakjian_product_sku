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

## Cambio de arquitectura (decisión de Armen/Gabriel, 18/12/2026): marca en vez de categoría

Antes de instalar este módulo en ningún lado, el cliente pidió cambiar el driver del
SKU de categoría a **marca**: la marca va a ser el dato que domine la organización del
catálogo de acá en adelante, no la categoría. La fórmula pasa a ser:

```
{Short Code de la marca}.{siguiente número de la misma secuencia global de 8 dígitos}
```

Ejemplo: marca "Shy Creation" con Short Code `SHY` → `SHY.00085941`.

**Marca es un modelo propio (`product.brand`), no se reutiliza/renombra el proveedor**,
porque las dos cosas no son siempre lo mismo: medido en vivo contra el catálogo real,
53 de 85 valores del atributo "Brand" ya existente coinciden por nombre con un
`res.partner`, pero el resto no (algunas marcas, como Casio o Hublot, no son un
consignador directo de Darakjian, solo el nombre estampado en la pieza). Por eso
`product.brand` tiene un campo `partner_id` **opcional** — se vincula al proveedor/
consignador real cuando existe, sin forzarlo cuando no.

**No hay fallback a categoría.** Un producto sin marca asignada simplemente no recibe
SKU automático — decisión explícita del cliente, igual que antes una categoría sin
Short Code quedaba sin generar nada. Hoy esto afecta a una fracción real del catálogo
(la marca todavía no está cargada en gran parte de los productos existentes), pero
aplica solo hacia adelante: no se tocan productos ya creados.

## Qué construye este módulo

- Modelo nuevo **Marca** (`product.brand`): nombre + **Short Code** (ej. "Shy
  Creation" → `SHY`) + vínculo opcional a Contacto (proveedor/consignador), accesible
  en Inventario > Configuración > Marcas.
- Campo **Marca** en la ficha de producto, al lado de Categoría.
- Un interruptor único por compañía (Inventario > Configuración > Auto SKU) para
  prender/apagar la generación automática.
- Al crear un producto nuevo: si el interruptor está activo, el producto no tiene ya
  una referencia cargada, y su marca tiene un Short Code asignado, se le asigna
  automáticamente `{ShortCode}.{siguiente número}`. Si falta cualquiera de esas tres
  condiciones (sin marca, marca sin Short Code, o ya tiene referencia), no hace nada —
  se puede seguir cargando a mano sin problema.
- **Nunca pisa** una referencia ya cargada a mano o por una importación.
- La secuencia arranca en `11.000.000` — por encima del número más alto encontrado en
  TODO el catálogo migrado (10.042.892, incluyendo códigos viejos/no estándar), así
  que no hay forma de que choque con algo ya existente.

## Qué falta para que funcione de punta a punta

- Crear los registros de `product.brand` (nombre + Short Code) para las marcas que
  Darakjian realmente usa — no existen todavía, el atributo "Brand" actual es solo un
  valor de texto en los productos, no este modelo nuevo.
- Vincular cada producto existente a su marca correspondiente (migración de datos
  aparte, no la hace este módulo — este módulo solo genera SKU hacia adelante).
- Decidir, marca por marca, si corresponde vincular el `partner_id` (cuando la marca
  es también el consignador/proveedor real).

## Qué NO hace (a propósito)

- Ya no usa Categoría de Producto para nada — el campo Short Code de categoría y su
  vista fueron removidos de este módulo al pasar a marca (18/12/2026).
- No reproduce el segmento de proveedor ni el de atributos del módulo viejo — hoy
  Darakjian no los usa (los tenía apagados), así que no hay necesidad de construirlos
  todavía.
- No toca ningún producto ya existente ni le asigna una referencia retroactivamente —
  solo actúa en productos NUEVOS, de acá en adelante.
- No se instaló en ningún lado todavía. Este README y el código están listos para
  mostrarle a Gabriel antes de instalar nada, como se acordó.
