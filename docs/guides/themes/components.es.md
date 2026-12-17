# Crear Scripts y Componentes

En **{{ config.extra.components_name }}**, los temas llevan su propio JavaScript y sus componentes Vue, bajo el directorio del tema:

```
app/design/frontend/Vendor/Theme/web/js          # scripts sueltos (.ts / .js)
app/design/frontend/Vendor/Theme/web/components  # componentes Vue de un solo archivo
```

Los archivos de un módulo van en `view/frontend/web/`. Todo lo de abajo funciona igual en ambos casos — lo único que cambia es el espacio de nombres con el que los referencias: `Theme::` para los archivos propios del tema, `Vendor_Module::` para los de un módulo.

---

## Flujo de trabajo

### 1. Scripts en `web/js`

Un script es un módulo, no una entrada de bundle. Se carga una vez, hace su trabajo y exporta lo que el resto necesite.

```ts
// app/design/frontend/Vendor/Theme/web/js/greeting.ts
export function greetUser(name: string): void {
    console.log(`¡Hola, ${name}!`);
}
```

Cárgalo desde una plantilla con el helper `script()`, que emite un `<script type="module">` apuntando al archivo construido:

{% raw %}
```twig
{{ script('Theme::js/greeting') }}
```
{% endraw %}

Impórtalo desde otro JS con el especificador del framework — **nunca con una ruta relativa**:

```ts
import { greetUser } from "Theme::js/greeting";
```

El especificador es lo que hace funcionar la herencia de temas: un tema hijo que traiga `web/js/greeting.ts` reemplaza de forma transparente el del padre para todo el que lo importe. Una ruta relativa resuelve a un archivo concreto del disco y se salta esa herencia por completo. Un typo rompe el build con sugerencias en vez de llegar a producción.

### 2. Componentes Vue en `web/components`

Los componentes son archivos únicos con **`<script setup>`**. TypeScript es el default (`lang="ts"`).

{% raw %}
```vue
<!-- app/design/frontend/Vendor/Theme/web/components/CartSummary.vue -->
<script setup lang="ts">
import { computed } from "vue";

interface Item {
    price: number;
}

const props = defineProps<{ items: Item[] }>();

const total = computed(() => props.items.reduce((sum, item) => sum + item.price, 0));
</script>

<template>
    <div>
        <h2>Total: {{ total }}</h2>
    </div>
</template>
```
{% endraw %}

Móntalo desde una plantilla como **isla** — un marcador que el runtime hidrata, no una app que abarque toda la página:

{% raw %}
```twig
{{ render_vue('Theme::components/CartSummary', { items: items }) }}
```
{% endraw %}

`render_vue(name, props, eager, serverHtml, hydrate)`:

| Argumento | Significado |
|---|---|
| `name` | `Theme::components/X` o `Vendor_Module::components/X` |
| `props` | Se pasan al componente como sus props |
| `eager` | `true` monta de inmediato; por defecto espera a que la isla entre en pantalla |
| `serverHtml` | Markup del estado inicial del componente, para que la isla muestre algo antes de que llegue Vue |
| `hydrate` | Junto con `serverHtml`, adopta ese markup en vez de reemplazarlo — sin salto de layout |

Genera el `serverHtml` con el bin `mage-obsidian:island-ssr` (ver [Islas Vue](../vue/islands.md)). Una isla eager que reemplaza su contenedor mueve la página al montarse; `bin/magento mage-obsidian:frontend:doctor` reporta todas las que lo hacen.

---

## Plantillas: Twig o phtml

Con el módulo opcional de Twig instalado, las plantillas son `.twig` y los helpers de arriba son funciones Twig. Están declaradas `is_safe => html`, así que **nunca necesitan `|raw`**.

Sin él, las mismas capacidades son llamadas al ViewModel desde `.phtml`:

```php
<?= $block->renderVueComponent('Theme::components/CartSummary', ['items' => $items]) ?>
<script type="module" src="<?= $escaper->escapeUrl($block->getViteFileUrl('Theme::js/greeting')) ?>"></script>
```

Se espera que los temas nuevos se escriban en Twig; `.phtml` sigue soportado por compatibilidad y para el bloque puntual cuyo PHP el tema necesita conservar.

---

## Recomendaciones

1. **Ubicación.** Scripts en `web/js`, componentes en `web/components`. En un módulo, esos mismos dos directorios dentro de `view/frontend/web/`.
2. **Nombres.** kebab-case para `web/js`, PascalCase para los componentes.
3. **Imports.** Siempre `Theme::` / `Vendor_Module::`. Una ruta relativa que cruce el límite de un módulo o un tema rompe la herencia.
4. **Solo Composition API.** `<script setup>`; la Options API no se usa en ninguna parte del storefront que se distribuye.
5. **Los imports dinámicos** funcionan con los mismos especificadores, y son la forma de mantener el código de una isla fuera de la ruta crítica:
   ```ts
   const { greetUser } = await import("Theme::js/greeting");
   ```
6. **Vite procesa ambos directorios** — empaquetado, tree-shaking y huella digital en `web/generated`.

---

## Comportamiento de accesibilidad que debes conservar { #accessibility }

Los componentes incluidos cumplen WCAG 2.2 AA. Un tema que sobrescriba alguno conserva su comportamiento:

- **Toasts** (`Toast.vue`). Errores y avisos persistentes, una duración de al menos `5000 + 60 × caracteres` ms para el resto, pausa al pasar el ratón, con foco y con la pestaña oculta, y `Escape` para descartar. Las reglas viven en `resolveToastPolicy()`; consulta la [política de notificaciones](../vue/events.md#notification-policy). Llama a la política en lugar de copiar números.
- **Región de avisos en diálogos** (`data-dialog-notices`). Un `<dialog>` modal que puede generar errores, como un panel de filtros, una confirmación o un formulario en un panel lateral, contiene un `<div data-dialog-notices role="alert"></div>`. Los avisos persistentes que se generan mientras está abierto llegan allí en lugar de quedar detrás del fondo, y los demás esperan a que se cierre. El encaminador es `routeNotification()`; consulta [Avisos con un diálogo abierto](../vue/events.md#dialog-notices). El contenedor de toasts sigue siendo un elemento `popover="manual"` en la capa superior; conserva ese atributo si sobrescribes `Toast.vue`.
- **Checkout** (`OnePageCheckout.vue`, `Checkout.vue`, `PaymentStep.vue`, `ShippingStep.vue`):
    - El botón Place Order no está `disabled` de forma nativa mientras un método de pago lo bloquea. Recibe `aria-disabled="true"` y un `aria-describedby` que apunta al contenedor `[data-method-blocker]`, y su manejador de clic vuelve pronto y mueve el foco al bloqueador. Un botón deshabilitado de forma nativa no puede recibir el foco, así que un usuario de teclado nunca sabría por qué.
    - Al cambiar de paso, el foco pasa al `<h2 tabindex="-1">` del nuevo paso y una región `role="status"` educada lo anuncia, por ejemplo "Paso 2 de 3: Pago".
    - Los errores de validación se reúnen en un resumen `role="alert"` (`data-checkout-error-summary`) cuyas entradas son enlaces que enfocan el campo.
- **Autocompletado de búsqueda** (`SearchAutocomplete.vue`). Una línea `role="status"` `aria-live="polite"` oculta visualmente anuncia "N sugerencias disponibles" o "Sin sugerencias" tras cada respuesta. Cada petición lleva la señal de un `AbortController`; una nueva pulsación, cerrar el panel y desmontar abortan la anterior, y un `AbortError` se ignora.
- **Header** (`header.twig`, `AccountMenu.vue`). El hueco del disparador de la cuenta tiene un `min-width` y un `min-height` fijos en el `module.extend.css` de `module-customer`, definidos tanto para `:root[data-mo-auth="0"]` como para `:root[data-mo-auth="1"]`. Los esqueletos de invitado y de sesión iniciada que se pintan antes de que Vue monte ocupan la misma caja que el disparador montado, así que cambiar de estado no provoca desplazamiento de layout. Si cambias el estilo del disparador, cambia ambos estados a la vez.

---

## La cabecera nativa { #native-header }

!!! info "Novedad en 4.6"
    `theme-default` renderiza su cabecera con HTML nativo: paneles emergentes (popover), un `<dialog>` modal para el menú móvil y dos scripts pequeños. Para que la cabecera abra, cierre o cuente no hace falta ninguna isla Vue.

El modo es un ajuste de la tienda, `mage_obsidian/storefront/header_mode`, con dos valores: `native` (la cabecera 4.6, el valor por defecto en una instalación nueva) e `islands` (la cabecera 4.5, que se conserva durante toda la línea 4.x). Una plantilla lo lee mediante el ViewModel `HeaderMode` y bifurca una sola vez; la rama `islands` de cada plantilla es el marcado de 4.5, sin tocar. Consulta las [rutas de configuración](../../reference/config-paths.md#storefront) y, para una tienda que se actualiza, [De 4.5 a 4.6](../../upgrade/4-5-to-4-6.md#header).

### Contrato del marcado

Los dos scripts encuentran lo que controlan mediante atributos, así que un tema hijo que escribe su propia cabecera conserva el comportamiento si conserva los atributos:

| Atributo | En | Significado |
|---|---|---|
| `popover="auto"` y `data-layer-panel` | un panel (`<ul>` o `<div>`) | Una capa que se abre desde un disparador y se cierra al hacer clic fuera y con `Escape`. |
| `data-layer-trigger` y `popovertarget="<id del panel>"` | un `<button>` | Abre el panel. Funciona sin JavaScript donde el navegador admite Popover. |
| `data-layer-hover` | el elemento que envuelve disparador y panel | Con ratón y pantalla que admite hover, el panel también se abre tras 120 ms de hover y se cierra 180 ms después de que el puntero sale. El tacto y el teclado usan el disparador. |
| `data-layer-align="end"` | un panel | Alinea el panel con el borde final de su disparador. |
| `<dialog data-layer-dialog>` | el menú móvil, el minicarrito | Un diálogo modal. El script bloquea el desplazamiento de la página mientras está abierto y lo cierra al hacer clic en su fondo. |
| `data-dialog-open`, `data-dialog-close` con `command` y `commandfor` | un `<button>` | Abre (`show-modal`) o cierra (`close`) el diálogo con ese id. |
| `data-accordion-toggle` con `aria-controls` | un `<button>` | Expande o contrae la región `hidden` que controla y mantiene `aria-expanded` al día. |
| `data-dialog-notices` | un elemento dentro de un diálogo | La [región de avisos](../vue/events.md#dialog-notices). |

El menú móvil se compone de dos plantillas. El botón disparador está en `native/mobile-menu.twig`, dentro de la cabecera. El `<dialog id="mobile-menu">` está en `native/mobile-menu-dialog.twig`, fuera de `<header>`: el bloque `obsidian.mobile_menu_dialog` lo renderiza en `before.body.end`, y el checkout lo elimina. Un tema hijo que escribe su propia cabecera debe conservar ese bloque en `before.body.end`, o el disparador no tendrá diálogo que abrir.

`header-layers` también cierra todos los paneles abiertos en `pagehide`, de modo que una página restaurada desde la caché de ida y vuelta nunca vuelve con un menú abierto.

Donde el navegador carece de una pieza, el script la aporta. Sin Invoker Commands (`command` / `commandfor`) abre y cierra los diálogos con `showModal()` y `close()`. Sin posicionamiento por anclas de CSS (`position-area`) mide el disparador y coloca el panel por su cuenta. Sin Popover en absoluto, los paneles quedan ocultos y los enlaces de la navegación principal se muestran en línea y se reparten en varias filas. Consulta los [requisitos](../../getting-started/requirements.md#browsers).

### Contadores, nombres y precios

Los contadores y los textos se enlazan a las secciones de cliente mediante atributos, y `section-bindings` los mantiene al día:

| Atributo | Efecto |
|---|---|
| `data-section-count="cart:summary_count"` | Escribe el número en el elemento y lo oculta cuando es cero. |
| `data-section-label="cart:summary_count"` con `data-section-template="{count} en tu bolsa"` | Fija una etiqueta accesible reemplazando `{count}`. |
| `data-section-text="customer:firstname"` | Reemplaza el texto del elemento por el valor, cuando lo hay. |
| `data-section-price="cart:subtotal"` | Muestra el importe con formato de un campo de precio. |
| `data-section-busy="cart"` | Añade `is-syncing` mientras el rastreador de actividad informa de que el ámbito está ocupado. |

El valor es `sección:ruta`, donde la ruta recorre claves separadas por puntos. Marca el elemento como `hidden` en el marcado: mientras la sección no tiene valor, el enlace no cambia nada, así que un contador nunca muestra un cero erróneo. Los contadores de `theme-default` son la excepción desde 4.6: consulta [Primer pintado](#header-first-paint).

{% raw %}
```twig
<span class="cart-count" data-section-busy="cart">
    <span class="mo-badge" aria-hidden="true" data-section-count="cart:summary_count" hidden></span>
    <span class="sr-only" data-section-label="cart:summary_count"
          data-section-template="{count} {{ __('in your bag')|escape_html_attr }}"></span>
</span>
{{ script('MageObsidian_Storefront::js/section-bindings') }}
```
{% endraw %}

### Primer pintado { #header-first-paint }

`theme-default` mantiene la cabecera quieta mientras la página se pinta:

- **Estilos antes del primer pintado.** `header.twig` llama a `adopt_fragment_styles()` justo después de `child_html('primary_nav')`. Las reglas de desbordamiento de la navegación son consultas de contenedor dentro de un bloque ESI, y esta llamada las adopta de forma síncrona, así que se aplican en el primer frame.
- **Un ancla de fin de cabecera.** El bloque `obsidian.header_expect` del head emite `<link rel="expect" href="#obsidian-header-end" blocking="render">` solo cuando `header_mode` es `native` y el layout contiene `header.container`; en cualquier otro caso no se emite ningún enlace, así que nada espera un ancla que no existe. `header.twig` y `header-checkout.twig` terminan ambos con `<span id="obsidian-header-end" hidden></span>`. Donde el navegador implementa `expect`, retiene el primer render hasta que se analiza el ancla, así que la cabecera se pinta completa. Los demás navegadores ignoran el enlace. Conserva el ancla después del marcado de la cabecera en cualquier copia de cualquiera de las dos plantillas.
- **El diálogo móvil no está en la cabecera.** `<dialog id="mobile-menu">` lo renderiza `obsidian.mobile_menu_dialog` en `before.body.end`, así que el HTML anterior a `<main>` y a `#obsidian-header-end` es más pequeño. Los temas hijos conservan ese bloque; consulta [Contrato del marcado](#contrato-del-marcado).
- **Contadores desde el prepintado.** El script de prepintado escribe cada contador en caché en `<html>` como `--mo-count-<name>`, y pone `data-mo-count-<name>` en `"1"` cuando el contador es mayor que cero. Los elementos `cart-count__badge`, `wishlist-count__badge` y `compare-count__badge` se quedan vacíos y sin `hidden` en el marcado, y un contador CSS pinta el número desde el primer frame. `section-bindings` escribe después el valor en vivo, o limpia un cero, lo que oculta el elemento.
- **Iconos en línea.** Los iconos de la cabecera pasan `inline` a `hero_icon()` e incrustan sus rutas, así que se pintan sin una petición al sprite.
- **Puntos de corte en `em`.** Los puntos de corte de desbordamiento de la navegación se dimensionan en `em` (0.6em por glifo más el tracking), no en `ch`, así que no se mueven cuando la fuente web reemplaza a la de respaldo.

### Variantes con sesión iniciada y de invitado

El menú de cuenta se renderiza dos veces, de invitado y con sesión iniciada, y el CSS elige una a partir del atributo `data-mo-auth` de `<html>`, que un pequeño script del `<head>` fija antes del primer pintado a partir de la sección `customer` en caché (`1` si tiene nombre, `0` en caso contrario). El servidor nunca tiene que saber quién mira, así que la página sigue siendo cacheable.

### Estilos de los paneles

Los estilos de los paneles viven en el CSS del tema. Animan la entrada con `@starting-style` solo bajo `prefers-reduced-motion: no-preference`, se anclan con `position-area` dentro de un bloque `@supports` y, si falta el anclaje, recurren a la colocación del script.

### Minicarrito y búsqueda

En modo `native` el minicarrito es un `<dialog id="minicart">` renderizado en el servidor, con un esqueleto de altura reservada, los totales y los enlaces ya en el HTML, y una región de avisos. Las líneas del carrito son una isla Vue, `MiniCartPanel`, montada [con la interacción](../vue/islands.md#strategies): el primer hover, toque, foco o clic sobre la bolsa descarga por adelantado Vue y el panel, y `minicart-shell` abre el diálogo de inmediato, muestra el esqueleto y lo rellena cuando el panel está listo. Si la descarga falla, el diálogo muestra un mensaje y conserva los enlaces a la bolsa y al pago. La búsqueda de la cabecera es un popover con la misma forma: su formulario es HTML simple que funciona como formulario `GET`, y el autocompletado se monta con la interacción.

---

## Contenedores y `child_html()` { #containers }

El layout XML engancha bloques a contenedores con nombre, y la plantilla que posee un contenedor lo renderiza con `child_html()`. El storefront declara y renderiza los contenedores con nombres de Luma listados en [Puntos de extensión](../modules/extension-points.md#containers). En tu tema:

- Conserva cada llamada `child_html('…')` de la plantilla que sobrescribas. Un contenedor que elimines quita en silencio los bloques que otros módulos engancharon a él.
- No llames a `child_html()` con un alias que ningún layout declare. No renderiza nada y oculta un error tipográfico. La CI falla ante esas llamadas en el storefront y en `MageObsidian/default`; consulta [Alias `child_html()` muertos](../../reference/twig.md#dead-child-html).
- `Magento_CatalogSearch/templates/result.twig` renderiza `block.getAdditionalHtml()` en su rama sin resultados, antes del enlace "Continue shopping". Ahí se enganchan los bloques `search_suggestions` ("Did you mean") y `search_recommendations` de Magento, así que conserva la llamada si sobrescribes la plantilla.

---

## El formulario de compra canónico { #buy-form }

!!! info "Novedad en 4.5"
    Wishlist, Instant Purchase y comparar adivinaban el formulario del producto a partir del DOM. Ahora leen un único formulario canónico.

El formulario principal de compra de una página de producto está marcado como `form[data-buy-form][data-product-id="<id>"]`. Su `action` apunta a `checkout/cart/add`, lleva el `form_key` y sus controles son los nativos con nombre: `super_attribute[...]`, `options[...]`, `bundle_option[...]`, `links[]` y `qty`. Eso lo convierte en un formulario que funciona sin JavaScript.

- **`buyFormData(productId)`.** Un módulo compartido de `module-catalog` encuentra el formulario de un ID de producto y serializa su `FormData` y las opciones actuales. `useWishlist.ts`, `useInstantPurchase.ts` y la lógica de comparar lo llaman, así que ninguno mantiene sus propios selectores. Úsalo en tu código en lugar de consultar los inputs.
- **El interceptor del carrito es estrecho.** El listener de envío solo intercepta un formulario cuyo `action` resuelto sea `checkout/cart/add` (el pathname se normaliza antes de compararlo). Un formulario que envía a la wishlist, a una alerta de stock o a un endpoint propio se envía con normalidad. Marca con `data-buy-form` solo el formulario de compra real.
- **`ProductFormRegistry`.** `MageObsidian\Catalog\Model\Product\ProductFormRegistry` asocia un tipo de producto con la plantilla que renderiza su formulario, mediante un mapa DI `templates` con un respaldo seguro. El `Magento_Catalog/templates/product/view.twig` de `theme-default` consulta el registro en lugar de encadenar `if/elseif` sobre `product.type_id`. Incluye `simple`, `configurable`, `grouped`, `bundle`, `virtual` y `downloadable`; añade tu propio tipo en `etc/di.xml`:

```xml
<type name="MageObsidian\Catalog\Model\Product\ProductFormRegistry">
    <arguments>
        <argument name="templates" xsi:type="array">
            <item name="rental" xsi:type="string">Vendor_Rental::product/form/rental.twig</item>
        </argument>
    </arguments>
</type>
```

- **Fixed Product Tax por variante (Magento 2.4.9).** Cada variante configurable lleva sus atributos y montos de FPT (Weee), respetando los ajustes de visualización de 2.4.9, y `ProductForm.vue` actualiza el precio y el bloque de FPT cuando el cliente cambia un swatch.

---

## Videos de variantes { #variant-videos }

Un producto configurable puede tener un video en un producto hijo. Antes de 4.5, al cambiar de variante se perdía. Ahora:

- **El video sobrevive al cambio.** `ProductForm.vue` conserva `video` (`embed`, `title`, `provider`) cuando asocia `config.images[id]` con los tiles de la galería. En `gallery.ts`, `buildThumb(tile, index)` rellena `data-video-embed` y `data-video-title` y conserva la insignia `[data-gallery-video-badge]`, y `onGalleryChange(detail)` llama a `offerVideo(mainTile.video?.embed, mainTile.video?.title)` después de reconstruir la tira.
- **La CSP sigue a los hijos.** `ProductGallery::allowVideoFrames()` también lee los medios de los hijos del configurable, a partir de datos ya cargados. Si algún hijo tiene un video de YouTube o Vimeo, la página emite la política `frame-src` correspondiente, aunque el padre no tenga ninguno. Consulta [Política de seguridad de contenido](../features/content-security-policy.md).
- **Videos privados de Vimeo.** `VideoEmbed` toma el hash de la ruta (`/<id>/<hash>`) o de `?h=<hash>` y añade `&h=<hash>` al embed de `player.vimeo.com`.
- **Ajustes del core.** `catalog/product_video/show_related` fija `rel=1` o `rel=0`, y `catalog/product_video/video_auto_restart` fija `loop=1` (con `playlist=<id>` en YouTube).
- **`play_if_base` se ignora a propósito.** Reproducir automáticamente el video base cargaría un tercero en el primer pintado y perjudicaría el LCP. La página de producto mantiene su garantía de cero peticiones a terceros al cargar; el video se carga cuando el cliente lo pide.

---

## Beacons de reportes { #report-beacons }

`ReportBeacons` envía el reporte de "producto visto". Acepta cualquier `ProductInterface` y comprueba que exista la acción `reports/report_product/view` antes de devolver el payload. Magento 2.4.7 y 2.4.8 no la tienen, así que allí `productView()` devuelve `null` y la página no hace ningún `POST` que terminaría en un 404. El envío sigue diferido con `requestIdleCallback` y `navigator.sendBeacon`, con el `form_key`.

---

## Añadir algo a una página existente

Un componente que tiene que aparecer dentro de un bloque ajeno no obliga a editar ese bloque. Declara un bloque hijo en el layout XML y se renderiza donde la plantilla padre llama a `child_html`:

```xml
<referenceBlock name="product.info.main">
    <block class="MageObsidian\ModernFrontend\Block\Template"
           name="vendor.cart.summary" as="cart_summary"
           template="Vendor_Module::cart/summary.twig"/>
</referenceBlock>
```

Si la plantilla padre no tiene un hook para eso, un **interceptor** puede envolver el JS en su lugar, sin editar el módulo que lo posee.
