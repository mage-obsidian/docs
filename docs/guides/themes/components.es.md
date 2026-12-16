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
- **Checkout** (`OnePageCheckout.vue`, `Checkout.vue`, `PaymentStep.vue`, `ShippingStep.vue`):
    - El botón Place Order no está `disabled` de forma nativa mientras un método de pago lo bloquea. Recibe `aria-disabled="true"` y un `aria-describedby` que apunta al contenedor `[data-method-blocker]`, y su manejador de clic vuelve pronto y mueve el foco al bloqueador. Un botón deshabilitado de forma nativa no puede recibir el foco, así que un usuario de teclado nunca sabría por qué.
    - Al cambiar de paso, el foco pasa al `<h2 tabindex="-1">` del nuevo paso y una región `role="status"` educada lo anuncia, por ejemplo "Paso 2 de 3: Pago".
    - Los errores de validación se reúnen en un resumen `role="alert"` (`data-checkout-error-summary`) cuyas entradas son enlaces que enfocan el campo.
- **Autocompletado de búsqueda** (`SearchAutocomplete.vue`). Una línea `role="status"` `aria-live="polite"` oculta visualmente anuncia "N sugerencias disponibles" o "Sin sugerencias" tras cada respuesta. Cada petición lleva la señal de un `AbortController`; una nueva pulsación, cerrar el panel y desmontar abortan la anterior, y un `AbortError` se ignora.
- **Header** (`header.twig`, `AccountMenu.vue`). El hueco del disparador de la cuenta tiene un `min-width` y un `min-height` fijos en el `module.extend.css` de `module-customer`, definidos tanto para `:root[data-mo-auth="0"]` como para `:root[data-mo-auth="1"]`. Los esqueletos de invitado y de sesión iniciada que se pintan antes de que Vue monte ocupan la misma caja que el disparador montado, así que cambiar de estado no provoca desplazamiento de layout. Si cambias el estilo del disparador, cambia ambos estados a la vez.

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
