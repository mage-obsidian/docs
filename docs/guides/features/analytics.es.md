---
description: "El bus de eventos de analítica tipado, la compuerta de consentimiento, el marcado declarativo data-analytics y el paquete consumidor de Google Analytics."
---
# Analítica

!!! info "Novedad en 4.5"
    El storefront emite eventos `analytics:*` neutros respecto al proveedor en su bus de eventos. Los proveedores los consumen desde un paquete aparte; el código de Google Analytics y Google Ads de `module-storefront` queda obsoleto y desaparece en 5.0.

El storefront no sabe qué proveedor de analítica usa la tienda. Anuncia lo que hizo el comprador con un único payload estable, y cualquier número de consumidores lo traduce a su propio esquema.

---

## El bus de eventos

Los eventos se declaran en `MageObsidian_Storefront::js/analytics-events`, que amplía `StorefrontEventMap` de `mage-obsidian/runtime/eventManager.ts`. Emisores y consumidores obtienen comprobación en tiempo de compilación. Todos los payloads llevan `schema: 1`.

| Evento | Payload |
|---|---|
| `analytics:view_item_list` | `currency`, `listId?`, `listName?`, `items` |
| `analytics:select_item` | `currency`, `listId?`, `listName?`, `item` |
| `analytics:add_to_cart` | `currency`, `value`, `items` |
| `analytics:remove_from_cart` | `currency`, `value`, `items` |
| `analytics:begin_checkout` | `currency`, `value`, `coupon?`, `items` |
| `analytics:add_shipping_info` | `currency`, `value`, `shippingTier`, `coupon?`, `items` |
| `analytics:add_payment_info` | `currency`, `value`, `paymentType`, `coupon?`, `items` |
| `analytics:purchase` | `transactionId`, `currency`, `value`, `tax`, `shipping`, `coupon?`, `items` |
| `analytics:view_promotion` | `promotionId?`, `promotionName?`, `creativeName?`, `creativeSlot?`, `items?` |
| `analytics:select_promotion` | `promotionId?`, `promotionName?`, `creativeName?`, `creativeSlot?`, `items?` |
| `analytics:web_vitals` | `metric`, `value`, `rating`, `pageType`, `navigation`, `target?`, `detail?` (consulta [Métricas de visitantes reales](#web-vitals)) |

Los ítems son neutros respecto al proveedor y no llevan datos personales:

```ts
export interface AnalyticsItem {
    id: string;
    sku: string;
    name: string;
    price: number;
    quantity: number;
    category?: string;
    variant?: string;
    index?: number;
    discount?: number;
}
```

Todos los importes (`price`, `value`, `tax`, `shipping`, `discount`) están en la **moneda de visualización** de la tienda, leída de `store().currency`. La moneda base y la de visualización nunca se mezclan en un mismo payload.

### Emitir y escuchar

```ts
import { emitAnalytics, onAnalytics } from 'MageObsidian_Storefront::js/analytics-events';

emitAnalytics('analytics:add_to_cart', {
    schema: 1,
    currency: 'EUR',
    value: 34,
    items: [{ id: '12', sku: '24-MB01', name: 'Joust Duffle Bag', price: 34, quantity: 1 }],
});

const stop = onAnalytics((event) => {
    console.log(event);
}, { replay: true });
```

`onAnalytics(handler, { replay })` se suscribe a todos los eventos `analytics:*` y devuelve una función que cancela la suscripción. El manejador recibe un sobre, `{ event, payload }`. Para escuchar un solo evento, `onAnalyticsEvent(name, handler, { replay })` entrega al manejador el payload ya tipado.

### Replay

Un bundle de proveedor que se carga en la primera interacción o cuando el navegador está inactivo no puede saber qué ocurrió antes de que llegara. El bus guarda un registro acotado del documento actual, con 50 entradas como máximo. Con `replay: true`, un suscriptor nuevo recibe primero ese registro, en el orden original, y después los eventos en vivo, así que `view_item_list`, `begin_checkout` y `purchase` nunca se pierden.

El registro y las suscripciones viven en el ámbito del módulo. El bus no escribe ninguna global en `window.*`.

Esto es distinto de los [eventos de mutación](../vue/events.md#analytics-bus) (`cart_add_after` y el resto): esos anuncian una mutación y se pueden modificar; los eventos `analytics:*` son un registro terminado y neutro, pensado solo para leerse.

---

## Compuerta de consentimiento

Ni Google Analytics ni Google Ads pueden cargar un script ni enviar un payload antes de que el comprador consienta. `consentGate(category)` en `MageObsidian_Storefront::js/consent` es el único lugar que lo decide:

```ts
import { consentGate } from 'MageObsidian_Storefront::js/consent';

const gate = consentGate('analytics');

gate.whenAllowed(() => {
    loadVendor();
});
```

| Miembro | Propósito |
|---|---|
| `isAllowed()` | `true` cuando la categoría está permitida en este momento |
| `whenAllowed(callback)` | ejecuta `callback` de inmediato si está permitida o, si no, cuando el comprador acepta el banner de cookies; devuelve una función que cancela la espera |

La categoría es `"analytics"` o `"ads"`. Por defecto la compuerta sigue el modo de restricción de cookies de Magento. Una tienda que use un gestor de consentimiento externo (OneTrust, Cookiebot, Consent Mode v2) lo conecta con `registerConsentProvider(provider)`, que devuelve una función para desregistrarlo.

---

## Marcado declarativo

Las plantillas describen lo que hay en pantalla con atributos; el runtime emite los eventos. Una plantilla no necesita ningún script.

```twig
<section data-analytics-list='{"listId":"category-4","listName":"Gear"}'>
    <article data-analytics-item='{"id":"12","sku":"24-MB01","name":"Joust Duffle Bag","price":34,"index":0}'>
        …
    </article>
</section>
```

- Un contenedor con `data-analytics-list` emite `view_item_list` una sola vez, cuando se hace visible. Un contenedor de promociones funciona igual y emite `view_promotion`.
- Un clic en un elemento con `data-analytics-item` emite `select_item` (o `select_promotion`) de forma síncrona, antes de que empiece la navegación.
- Los atributos se decodifican con los [decodificadores de `payload`](../vue/passing-data.md#payload-api). El JSON mal formado se descarta sin error.
- Un `IntersectionObserver` y un `WeakSet` hacen que cada contenedor se dispare una sola vez, incluso cuando una actualización de fragmento reemplaza el marcado a su alrededor.

### Carrito y checkout

`module-checkout` emite `add_to_cart`, `remove_from_cart`, `begin_checkout`, `add_shipping_info` y `add_payment_info` una vez confirmada la mutación o la transición de paso, nunca antes.

### Compra

La página de éxito del pedido renderiza un bloque no cacheable construido por el ViewModel `PurchasePayload`, con totales e ítems en moneda de visualización y sin datos personales:

```html
<script type="application/json" data-analytics-purchase>{ … }</script>
```

Como es `application/json` y no ejecutable, no necesita hash ni nonce de CSP. Cuando el DOM está listo, el runtime lo decodifica y emite `analytics:purchase`; el replay lo entrega a los consumidores que lleguen después.

---

## Métricas de visitantes reales { #web-vitals }

!!! info "Novedad en 4.6"
    El storefront puede medir Largest Contentful Paint (LCP), Interaction to Next Paint (INP) y Cumulative Layout Shift (CLS) en visitas reales y publicarlas como eventos `analytics:web_vitals`. Viene desactivado por defecto.

Una medición de laboratorio dice lo que una página puede hacer en una máquina; estos eventos dicen lo que obtuvieron los visitantes, por tipo de página y de navegación. La medición vive en el motor (`mage-obsidian/runtime/vitals.ts`) y el storefront la conecta al bus de analítica, de modo que cualquier consumidor la lee igual que lee `purchase`.

### Activarlas

En **Stores → Configuration → MageObsidian → Frontend → Real Visitor Metrics**:

| Ajuste | Ruta | Por defecto |
|---|---|---|
| Enable Real Visitor Metrics | `mage_obsidian/vitals/enabled` | `0` |
| Sample Rate (%) | `mage_obsidian/vitals/sample_rate` | `100` |

Con el indicador apagado, o con la tasa de muestreo en `0`, la página no incluye ningún script de medición ni bloque de configuración. Con él encendido, se carga un pequeño script `type="module"` con `fetchpriority="low"`, junto a un bloque `application/json` que lleva la tasa de muestreo, el tipo de página y los ajustes de restricción de cookies que necesita la compuerta de consentimiento. Ambos pasan por el renderizador compatible con CSP, así que una política estricta no necesita excepciones.

El sorteo del muestreo ocurre **en el navegador, en cada visita**, no en el servidor; así la página sigue siendo cacheable y el mismo HTML en caché sirve a visitas medidas y no medidas. Una tasa de `10` mide aproximadamente una visita de cada diez.

### El evento

```ts
interface AnalyticsWebVitalsEvent {
    schema: 1;
    metric: 'LCP' | 'INP' | 'CLS';
    value: number;
    rating: 'good' | 'needs-improvement' | 'poor';
    pageType: 'home' | 'category' | 'product' | 'cart' | 'checkout' | 'search' | 'cms' | 'account' | 'other';
    navigation: 'navigate' | 'reload' | 'back-forward-cache' | 'prerender';
    target?: string;
    detail?: {
        eventType: string;
        inputDelay: number;
        processingTime: number;
        presentationDelay: number;
    };
}
```

| Campo | Significado |
|---|---|
| `metric`, `value` | LCP e INP en milisegundos enteros; CLS como puntuación sin unidad redondeada a cuatro decimales. |
| `rating` | Los umbrales de Chrome: LCP 2500 / 4000 ms, INP 200 / 500 ms, CLS 0,1 / 0,25. |
| `pageType` | Se resuelve en el servidor a partir del nombre de la acción, para que un consumidor segmente sin analizar URL. |
| `navigation` | Cómo se llegó a la página. Una restauración desde la caché de ida y vuelta y un prerender activado se informan como tales, porque sus cifras no son comparables con una carga en frío. |
| `target` | Un nombre tipo selector del elemento detrás del valor (por ejemplo `img.hero__image`): el elemento de LCP, el elemento que más se desplazó o el destino de la interacción. Nunca incluye texto ni valores de atributos. |
| `detail` | Solo INP: el tipo de evento y las tres fases de la interacción más lenta, en milisegundos. |

Un valor se envía cuando la página pasa a segundo plano, y de nuevo solo si cambió, de modo que una visita normal produce un evento por métrica. Una métrica que el navegador no admite, o que no llegó a ocurrir (sin interacción no hay INP), no se envía.

### Privacidad y límites

- **Consentimiento.** No se mide nada hasta que `consentGate("analytics")` lo permite; consulta la [compuerta de consentimiento](#compuerta-de-consentimiento). Una visita muestreada pero sin consentimiento no envía nada.
- **Sin datos personales.** El evento no lleva URL, cadena de consulta, texto ni identificador. `target` se valida contra un patrón estricto y una longitud de 100 caracteres, y todo lo demás se descarta.
- **No se guarda nada en el dispositivo.** No hay cookie ni entrada en `localStorage`; el sorteo del muestreo no se recuerda, así que un visitante puede medirse en una página y no en la siguiente.
- **Prerender y bfcache.** Una página prerenderizada no se mide hasta que se activa, y una página restaurada desde la caché de ida y vuelta inicia una medición nueva.
- **Navegadores.** Las métricas usan las APIs Largest Contentful Paint, Layout Shift y Event Timing. En un navegador que carezca de alguna, esa métrica simplemente no aparece.

### Leer el evento

Cualquier código de la página puede suscribirse, con la misma API del resto del bus. `onAnalyticsEvent` acota el manejador a un solo evento:

```ts
import { onAnalyticsEvent } from 'MageObsidian_Storefront::js/analytics-events';

onAnalyticsEvent('analytics:web_vitals', (payload) => {
    sendToDashboard(payload);
}, { replay: true });
```

Aquí `replay: true` importa: una métrica suele emitirse cuando la página pasa a segundo plano, pero un consumidor que carga tarde igualmente recibe las anteriores. `module-google-analytics` ya traduce el evento; consulta más abajo.

---

## Google Analytics y Google Ads { #google-analytics }

El paquete `mage-obsidian/module-google-analytics` (módulo Magento `MageObsidian_GoogleAnalytics`) es un consumidor puro del bus. Instálalo para enviar eventos a Google:

```bash
composer config repositories.mage-obsidian-google-analytics vcs https://github.com/mage-obsidian/module-google-analytics
composer require mage-obsidian/module-google-analytics:^4.5
bin/magento setup:upgrade
```

El paquete tiene tags en su repositorio (`{{ releases.storefront }}` es el último), pero todavía no está registrado en Packagist, así que un `composer require` simple no lo encuentra; el primer comando añade su repositorio y deja de hacer falta cuando se confirme el registro.

- Conserva las rutas de configuración de admin existentes: `google/gtag/analytics4/*`, `google/gtag/adwords/*` y la heredada `google/adwords/*`.
- Lee el ID de medición, el ID y la etiqueta de conversión, `deferUntil` y los ajustes de consentimiento de payloads `application/json` o `data-*` renderizados en el servidor.
- GA4 espera a `consentGate("analytics")`; Google Ads espera a `consentGate("ads")`.
- Se suscribe con `onAnalytics(handler, { replay: true })` y asigna cada evento a la llamada oficial `gtag("event", …)` de GA4, o a `gtag("event", "conversion", …)` en Google Ads.
- Valida cada `src` externo contra una lista explícita de hosts HTTPS de Google.
- En la página de éxito del pedido mantiene `defer_until="now"`, de modo que una compra nunca espera a una interacción.
- Desde 4.6 también envía `analytics:web_vitals` como un evento de GA4 con el nombre de la métrica (`LCP`, `INP` o `CLS`), con `value` (CLS multiplicado por 1000 y redondeado), `metric_value`, `metric_rating`, `page_type` y `navigation_type`, además de `debug_target` y las fases de INP (`event_type`, `input_delay`, `processing_time`, `presentation_delay`) cuando existen.

### Shim heredado { #legacy-shim }

`analytics.ts`, el cargador `[data-google-ads]` y el ViewModel `LegacyGoogleAdsConversion` de `module-storefront` están **obsoletos desde 4.5.0** y se eliminarán en 5.0.0. En 4.5 siguen funcionando. Cuando `MageObsidian_GoogleAnalytics` está activado, desactiva esos bloques heredados y una marca de reclamo evita una segunda inicialización, de modo que una tienda que actualiza nunca envía un evento dos veces.

### La corrección de `dataLayer`

`gtag.js` reconoce los comandos enviados como un objeto `Arguments` e ignora un array simple, así que todos los comandos encolados antes de que el script se ejecutara se perdían en silencio. El shim enviaba `args`. Tanto el shim como el nuevo paquete encolan ahora como lo hace el snippet de Google:

```ts
const gtag: Gtag =
    holder.gtag ??
    function () {
        holder.dataLayer?.push(arguments);
    };
```

`arguments` exige una `function` normal; una función flecha no lo tiene. Para comprobar una tienda, ejecuta esto en la consola del navegador y espera `[object Arguments]`:

```js
Object.prototype.toString.call(window.dataLayer[0]);
```

---

## Siguientes pasos

- [Eventos del storefront](../vue/events.md) — los eventos de mutación y el bus de analítica, lado a lado.
- [Política de seguridad de contenido](content-security-policy.md) — por qué el bloque de compra no necesita hash.
- [De 4.4 a 4.5](../../upgrade/4-4-to-4-5.md#analytics-event-bus) — qué cambiar al actualizar.
