---
description: "Los puntos de extensión del storefront en 4.5: disponibilidad de funcionalidades, condiciones de enlaces de cuenta, contenedores con nombres de Luma y el footer del minicarrito."
---
{% raw %}
# Puntos de extensión

!!! info "Novedad en 4.5"
    Estas capas están disponibles desde 4.5. Cada una es aditiva: una tienda que las ignore se comporta como antes.

El storefront ofrece a un módulo cuatro maneras de engancharse a una página sin editar una plantilla que pertenece a otro.

---

## Disponibilidad de funcionalidades { #feature-availability }

Que la tienda ofrezca lista de deseos, comparación, reseñas, etc. depende de que el módulo esté activado **y** de su configuración. Las plantillas repetían esa comprobación, o la omitían. `MageObsidian\Storefront\Api\FeatureAvailabilityInterface` es la respuesta única:

```php
interface FeatureAvailabilityInterface
{
    public function isAvailable(string $feature): bool;
}
```

La implementación, `MageObsidian\Storefront\Model\FeatureAvailability`, recibe un mapa de DI llamado `checks` con proveedores `MageObsidian\Storefront\Api\FeatureCheckInterface` (`isAvailable(): bool`). Una comprobación que lanza una excepción cuenta como no disponible. La mayoría de las claves incluidas son virtual types de `MageObsidian\Storefront\Model\Feature\ConfigCheck`, que exige que cada módulo de su argumento `modules` esté activado y que cada ruta de su argumento `flags` esté definida para la store view actual. Incluye estas claves:

| Funcionalidad | Disponible cuando |
|---|---|
| `wishlist` | `Magento_Wishlist` está activado y `wishlist/general/active` está definido |
| `compare` | `Magento_Catalog` está activado |
| `registration` | `Magento_Customer` está activado y `Magento\Customer\Model\Registration::isAllowed()` es `true` |
| `reviews` | `Magento_Review` está activado y `catalog/review/active` está definido |
| `newsletter` | `Magento_Newsletter` está activado y `newsletter/general/active` está definido |
| `contact` | `Magento_Contact` está activado y `contact/contact/enabled` está definido |
| `login_as_customer` | `Magento_LoginAsCustomerApi` está activado y `login_as_customer/general/enabled` está definido |
| `order_cancellation` | `Magento_OrderCancellation` está activado y `sales/cancellation/enabled` está definido |

Un nombre de funcionalidad desconocido devuelve `false`. La capa es **fail-closed**: un error tipográfico oculta la funcionalidad en lugar de mostrar una rota.

Las plantillas la llaman con la función Twig `feature()` (consulta los [helpers Twig](../../reference/twig.md#feature-availability)):

```twig
{% if feature('wishlist') %}
    {{ child_html('wishlist.link') }}
{% endif %}
```

Para registrar una funcionalidad propia, implementa `FeatureCheckInterface` (o reutiliza `ConfigCheck` mediante un virtual type) y añádela al mapa `checks` en `etc/di.xml`:

```xml
<type name="MageObsidian\Storefront\Model\FeatureAvailability">
    <arguments>
        <argument name="checks" xsi:type="array">
            <item name="loyalty" xsi:type="object">Vendor\Loyalty\Model\LoyaltyFeatureCheck</item>
        </argument>
    </arguments>
</type>
```

Si tu comprobación necesita una clase de un módulo opcional, protégela como se describe en [Módulos opcionales de Magento](optional-modules.md).

---

## Condiciones de la navegación de cuenta { #account-nav }

`AccountNav` construye el menú de la cuenta del cliente a partir de enlaces declarados en DI. `AccountNav::isEnabled(array $link)` evalúa ahora **todos los criterios que el enlace declare** y lo muestra solo cuando todos se cumplen (AND lógico, fail-closed):

| Clave | Acepta | Se cumple cuando |
|---|---|---|
| `config` | una ruta de configuración | la ruta está definida (forma heredada) |
| `ifconfig` | una ruta o una lista de rutas | todas las rutas están definidas |
| `feature` | una clave de funcionalidad o una lista | todas las funcionalidades están disponibles mediante `FeatureAvailabilityInterface` |
| `condition` | un `AccountLinkConditionInterface` o una lista | cada `isVisible()` devuelve `true` |

Un valor de `condition` que no implemente `AccountLinkConditionInterface` falla en cerrado: el enlace se oculta. Las etiquetas de los enlaces también pasan por `__()` para la store view activa, de modo que una etiqueta declarada en DI se traduce.

```php
final class HasOpenReturns implements AccountLinkConditionInterface
{
    public function isVisible(): bool
    {
        return $this->returns->countOpen() > 0;
    }
}
```

---

## Contenedores con nombres de Luma { #containers }

Las extensiones escritas para Luma enganchan sus bloques a contenedores conocidos. El storefront declara los mismos nombres en sus layouts y los renderiza en las plantillas de Obsidian, de modo que esas extensiones conservan su layout XML:

| Paquete | Contenedores |
|---|---|
| `module-catalog` | `product.info.extra` (varios bloques), `product.info.addto`, `product.info.social`, `category.products.list.before`, `category.products.list.after` |
| `module-checkout` | `checkout.cart.form.before`, `checkout.cart.empty.widget`, `checkout.cart.methods`, `cart.discount` |
| `module-sales` | `sales.order.info.links`, `sales.order.info.buttons` |
| `module-customer` | `customer.form.register.fields.before`, `form.additional.info` |
| `module-wishlist` | `wishlist.account.header`, `wishlist.account.item.actions` |
| `module-storefront` (`default.xml`) | `content.bottom` |
| `module-multishipping` | `checkout.multishipping.shipping.address.after` |

```xml
<referenceContainer name="product.info.extra">
    <block class="MageObsidian\ModernFrontend\Block\Template"
           name="vendor.product.badge"
           template="Vendor_Module::product/badge.twig"/>
</referenceContainer>
```

Un tema que sobrescriba una de estas plantillas debe conservar la llamada a `child_html()` que renderiza el contenedor, o los bloques enganchados a él desaparecen. La CI protege el lado del core de ese contrato; consulta [Alias `child_html()` muertos](../../reference/twig.md#dead-child-html).

---

## Footer del minicarrito { #mini-cart-footer }

El cajón del minicarrito tiene una lista de extensión debajo de los botones predeterminados **Checkout** y **View bag**. `MageObsidian\Checkout\ViewModel\MiniCartSettings` recibe un mapa `footer` inyectado por DI. Cada entrada implementa `MiniCartFooterContributionInterface` (`getFooterItems(): array`, que devuelve una lista de definiciones de enlace) o es ella misma una definición de enlace. El cajón renderiza cada una como un enlace:

| Campo | Significado |
|---|---|
| `id` | clave única del enlace; por defecto es la clave del mapa de DI, y gana el primer enlace con ese id |
| `label` | texto del enlace, obligatorio; una definición sin él se descarta |
| `url` | una ruta local que empiece por `/` o una URL `http(s)://`; cualquier otro valor se renderiza como enlace sin `href` |
| `sortOrder` | posición entre los enlaces, de menor a mayor (por defecto `0`) |

```xml
<type name="MageObsidian\Checkout\ViewModel\MiniCartSettings">
    <arguments>
        <argument name="footer" xsi:type="array">
            <item name="loyalty" xsi:type="object">Vendor\Loyalty\ViewModel\MiniCartFooter</item>
        </argument>
    </arguments>
</type>
```

`MiniCartSettings::getFooterItems()` ordena los enlaces por `sortOrder` y entrega `id`, `label` y `url` al componente que dibuja el cajón, que escapa el texto y renderiza un `data-minicart-footer-item` por enlace. En la cabecera `native` (consulta más abajo) la misma lista también se escribe en el pie renderizado en el servidor del diálogo, de modo que los enlaces están ahí antes de que cargue Vue. Una contribución que lanza una excepción se omite.

---

## La cabecera nativa y sus puntos de enganche { #native-header }

!!! info "Novedad en 4.6"
    Con `mage_obsidian/storefront/header_mode` en `native` (el valor por defecto de una instalación nueva), la cabecera y el minicarrito son Twig y HTML, y varios componentes Vue dejan de montarse.

**Personaliza el Twig, no el componente Vue.** Un override de un componente de la cabecera que la cabecera nativa ya no monta no tiene ningún efecto. `mage-obsidian:frontend:doctor` los enumera; consulta [La cabecera nativa](../themes/components.md#native-header) para el marcado y la lista completa en [De 4.5 a 4.6](../../upgrade/4-5-to-4-6.md#header). El Twig que debes sobrescribir está en `Magento_Theme/templates/html/header/native/` (navegación principal, contadores, el disparador del menú móvil en `mobile-menu.twig` y el diálogo del menú móvil en `mobile-menu-dialog.twig`), `Magento_Customer/templates/html/native/account-menu.twig`, `Magento_Search/templates/search-form/native.twig` y `Magento_Checkout/templates/cart/mini-cart/native.twig`. El disparador y el diálogo son piezas separadas: `mobile-menu-dialog.twig` (el `<dialog id="mobile-menu">`) lo renderiza el bloque `obsidian.mobile_menu_dialog` en `before.body.end`, fuera de `<header>`, así que sobrescríbelo ahí y no en `header.twig`. Un tema hijo que sobrescribe una plantilla de la cabecera conserva su propio marcado en ambos modos.

**Puntos de enganche que ofrece el minicarrito.**

| Punto | Qué hace |
|---|---|
| `[data-minicart-trigger]` | Cualquier enlace con este atributo abre el diálogo del minicarrito con un clic normal; un clic con modificador (Ctrl, Cmd, Shift) sigue el enlace hacia el carrito. Sin JavaScript el enlace lleva a la página del carrito. |
| `data-minicart-state` en el diálogo | `idle`, `loading`, `ready` o `failed`, para dar estilo. |
| `[data-minicart-panel]` | La región que rellena la isla `MiniCartPanel`. Proporciónale markup del servidor (un esqueleto de la altura final) para que abrir el diálogo no mueva nada. |
| `minicart:added` | Un `CustomEvent` despachado en el documento después de que una adición al carrito tuvo éxito y el panel está listo; `detail.before` asigna a cada id de artículo su cantidad anterior, para que un listener pueda resaltar lo que cambió. |

Una extensión que añade al carrito observa los eventos habituales `cart_add_before` y `cart_add_after`; el contenedor abre el diálogo por su cuenta, anuncia la adición en una región en vivo educada (polite) y, cuando la adición ya se anunció (`event.result.announced`), evita que la página muestre un segundo toast. En la propia página del carrito no hace nada.

**Estrategias para tus propias piezas.** Renderiza todo lo que no haga falta para el primer pintado con una [estrategia de isla](../vue/islands.md#strategies) diferida, y proporciónale un markup del servidor que funcione por sí solo. Un script que deba montar una isla tras su propia lógica usa `mountIslandNow()`, de `MageObsidian_ModernFrontend::js/island-runtime`.

---

## Slots de extensión del checkout { #checkout-slots }

!!! info "Novedad en 4.5"
    Una pasarela o una extensión puede participar en el checkout mediante slots tipados y unas pocas llamadas públicas, sin editar los componentes del checkout.

### `useCheckoutExtension(slot)`

Un componente montado en un slot del checkout importa `useCheckoutExtension` desde `MageObsidian_Checkout::js/useCheckoutExtension`, lo llama con el nombre de su slot y recibe `slot`, el `state` de solo lectura, `privateConfig`, `runQuoteMutation()`, `savePaymentInformation()` y `placeOrder()`:

| Qué | Notas |
|---|---|
| `state` | Una vista reactiva de **solo lectura** (`step`, `email`, `isLoggedIn`, `items`, `grandTotal`, `totals`, `totalSegments`, `shippingAddress`, `selectedShippingMethod`, `paymentMethods`, `selectedPayment`, `takesOver`, `placingOrder`, `orderError`). Un slot no puede escribir en ella. |
| `runQuoteMutation(task)` | La cola serializada para cambiar la quote; consulta [UI optimista](../vue/optimistic-ui.md#quote-mutations). |
| `privateConfig` | La entrada `extensions[slot]` de la sección `obsidian-checkout` de `customer-data`, que nunca se serializa en HTML cacheable. |

Cada slot va envuelto en un **error boundary** de Vue (`onErrorCaptured`). Un slot que lanza una excepción al renderizar o al actualizarse queda aislado: el resto del checkout sigue funcionando.

### Guardar el pago antes del pedido

`savePaymentInformation()`, expuesta por `useCheckoutApi.ts` y `useCheckout.ts`, llama a `POST set-payment-information`. Úsala en un flujo que guarda el método antes de una confirmación o un desafío 3DS, sin colocar todavía el pedido.

### Tomar el control de la revisión

```ts
await placeOrder({ redirect: false, allowTakeover: true });
```

Con `allowTakeover: true`, un renderizador que informa `takesOver === true` toma el control del paso de revisión: el paso de revisión renderiza la región `checkout.slot.review`, donde se monta cada componente registrado con `registerCheckoutSlot('checkout.slot.review', Component)` desde `MageObsidian_Checkout::js/checkout-slots`. Con `redirect: false`, el checkout no navega a otra página después de colocar el pedido. Consulta [Métodos de pago](payments.md#handover).

### Detalles en la página de éxito

`checkout_onepage_success.xml` declara el bloque `checkout.result.details` con `cacheable="false"`; sus hijos se renderizan dentro de `<section data-checkout-result-details>` y la sección se omite cuando están vacíos. Añade hijos con `<referenceBlock name="checkout.result.details">` para el contenido dinámico posterior al pago: referencias bancarias, un código QR, instrucciones de transferencia o la tienda de recogida. Como no es cacheable, puede ser distinto para cada pedido.

### Atributos personalizados de dirección

Los `custom_attributes` de una dirección se conservan en `address.ts`, se envían en los payloads de `shipping-information` y `payment-information` (facturación y envío) y se incluyen en la clave serializada de `estimateShipping`. Cambiar un atributo personalizado que afecte las tarifas, como un barrio o un tipo de documento, vuelve a estimar el envío.

---

## Siguientes pasos

- [Módulos opcionales de Magento](optional-modules.md) — protege lo que referencias.
- [Scripts y componentes](../themes/components.md) — contenedores y `child_html()` desde el lado del tema.
{% endraw %}
