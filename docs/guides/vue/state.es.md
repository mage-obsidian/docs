{% raw %}
# Estado compartido (Pinia)

!!! info "Novedad en 4.6"
    Las secciones de cliente detrás de los contadores de carrito, deseos y comparar se pueden leer [sin Vue ni Pinia](#without-vue). Pinia sigue siendo el acceso adecuado dentro de un componente.

Cada isla Vue es su propia app, pero pueden compartir estado reactivo a través de una única instancia de [Pinia](https://pinia.vuejs.org) a nivel de página. Esto es **opt-in por diseño**: Pinia se carga solo cuando un componente importa un store. El bootstrap de islas instala entonces esa instancia compartida en las islas —pero una página donde ningún componente usa un store no envía Pinia en absoluto.

Un módulo de store activa la instancia compartida al importarse (vía `ensureSharedPinia()`), y como todos los stores resuelven contra la misma Pinia activa, cualquier isla que lo importe comparte el estado. ESM nativo, pago por uso.

> **Requisito:** los stores importan `pinia`, así que el tema debe exponerla en `exposeNpmPackages` (ver [Configuración de JS](../modules/javascript.md)). Si se importa un store sin Pinia expuesta, el build falla de forma ruidosa.

---

## Crear un store compartido

Llama a `ensureSharedPinia()` al inicio de tu módulo de store y define stores como siempre:

```js
import { defineStore } from 'pinia';
import { ensureSharedPinia } from 'MageObsidian_ModernFrontend::js/store';

ensureSharedPinia();

export const useUiStore = defineStore('ui', {
    state: () => ({ cartDrawerOpen: false }),
    actions: {
        toggleCartDrawer() {
            this.cartDrawerOpen = !this.cartDrawerOpen;
        },
    },
});
```

Dos islas distintas —por ejemplo un botón de carrito en el header y un cajón de carrito— que ambas hagan `import { useUiStore }` leen y escriben ahora el mismo estado.

## El puente customer-data

`useCustomerData` es un store listo que espeja el contenido privado de Magento (las secciones `customer-data`: `cart`, `customer`, `wishlist`, `compare-products`, …) en estado reactivo:

```vue
<script setup>
import { computed } from 'vue';
import { useCustomerData } from 'MageObsidian_ModernFrontend::js/customer-data';

const customerData = useCustomerData();
const cartCount = computed(() => customerData.section('cart')?.summary_count ?? 0);
</script>

<template>
    <span class="cart-count">{{ cartCount }}</span>
</template>
```

Es **read-mostly**: el runtime de secciones de MageObsidian (`section-store.ts` / `sectionStoreCore.ts`) lee y actualiza la caché canónica del navegador (`localStorage['mage-cache-storage']`) y el endpoint `/customer/section/load/` sin romper jamás el Full Page Cache.

| Miembro | Propósito |
|---|---|
| `sections` | Mapa reactivo de todas las secciones. |
| `section(name)` | Una sección, o `null`. |
| `sync()` | Re-lee el store canónico (se invoca automáticamente ante eventos de storage y ciclo de vida). |
| `reload(names = [], { force })` | Trae secciones de `<store().baseUrl>customer/section/load/` y las fusiona. |
| `patch(name, partial)` | Fusiona una sección parcial en el mapa reactivo, solo en memoria. |
| `snapshot()` | El mapa actual, para poder volver. |
| `restore(snapshot)` | Lo restaura. |
| `registerRequestDecorator(fn)` | Registra `(init, url) => RequestInit \| void` en las peticiones de carga de secciones para añadir cabeceras u opciones sin modificar `window.fetch`. |

## Leer secciones sin Vue { #without-vue }

`useCustomerData()` necesita Vue y Pinia, así que un script que lo usaba obligaba a cargar ambos en cada página donde se ejecutaba. Desde 4.6 el runtime de secciones es un almacén neutro que no depende de ninguno de los dos, y `useCustomerData()` es un adaptador sobre él. Ahora dos accesos leen los mismos datos:

| | Acceso neutro | `useCustomerData()` |
|---|---|---|
| Importación | `MageObsidian_ModernFrontend::js/customer-sections` | `MageObsidian_ModernFrontend::js/customer-data` |
| Necesita Vue y Pinia | no | sí |
| Reactivo en una plantilla | no; te suscribes | sí |
| Úsalo en | scripts simples: contadores de la cabecera, saludos, compuertas, cualquier cosa que se ejecute antes de una isla o sin ella | componentes Vue |

```ts
import customerSections from 'MageObsidian_ModernFrontend::js/customer-sections';

const sections = customerSections();

sections.section('cart')?.summary_count;

const stop = sections.watchSections(['wishlist'], ({ wishlist }) => {
    render(wishlist?.count ?? 0);
});
```

`customerSections()` devuelve la instancia única de la página. Expone `sections()`, `section(name)`, `isStale(name?)`, `sync()`, `reload(names?, { force })`, `patch(name, partial)`, `snapshot(names?)`, `restore(previous)` y dos formas de escuchar:

| Miembro | Propósito |
|---|---|
| `subscribe(listener)` | Se llama con el mapa completo de secciones en cada cambio; devuelve una función para cancelar la suscripción. |
| `watchSections(names, listener)` | Se llama de inmediato, y de nuevo cuando cambia cualquiera de las secciones indicadas, con `{ name: section \| null }`; devuelve una función para cancelar la suscripción. |

La instancia se crea una sola vez y se guarda en `globalThis`, y `useCustomerData()` se construye sobre ese mismo objeto. Una página que lee con ambos accesos envía, por tanto, una única petición a `customer/section/load/`, enlaza un solo listener de `storage` y mantiene una sola caché; el store de Pinia únicamente la refleja en un `ref`.

### `derive()`: un mismo camino para ambos mundos

Los módulos que deben funcionar con y sin Vue, como `useCart`, `useWishlist` y `useCompare`, calculan valores con `derive`, de `MageObsidian_ModernFrontend::js/derived`:

```ts
import { derive } from 'MageObsidian_ModernFrontend::js/derived';

const count = derive(() => customerSections().section('cart')?.summary_count ?? 0);
```

Cuando el bootstrap de islas ha instalado la reactividad de Vue (`section-reactivity.ts`, que se carga antes que cualquier componente), `derive` devuelve un `computed` real que se reevalúa cuando cambia una sección. Sin Vue devuelve un objeto cuyo `.value` ejecuta el getter en cada lectura. La firma y los valores que devuelven `useCart`, `useWishlist` y `useCompare` no cambiaron, ni tampoco sus pruebas, de modo que un componente o un [interceptor](../modules/interceptors.md) que los usa sigue funcionando.

`createDependency()` en el mismo módulo es la pieza de más bajo nivel: un par `track()` / `trigger()` que se convierte en un `ref` de Vue cuando el puente está presente y no hace nada en caso contrario. Úsalo solo cuando un store escrito a mano deba notificar a Vue.

### Cuál usar

- **Dentro de un componente Vue:** `useCustomerData()`, o `useCart()` y similares. Te dan reactividad sin esfuerzo.
- **En un script que una plantilla carga con `script()`:** `customerSections()`. Nunca arrastra Vue a una página que no tiene ninguna isla.
- **En un módulo compartido por ambos:** `derive()` sobre `customerSections()`, como hace el storefront.

Los scripts propios del storefront siguen esta regla: las acciones de deseos y de comparar, los saludos de invitado y de sesión persistente, el aviso de sesión asistida, los mensajes de sesión, los productos vistos recientemente, la página del carrito, la compuerta de compra como invitado y el mejorador del inicio de sesión leen las secciones con el acceso neutro. Una prueba sobre el manifiesto de la compilación falla si un módulo que debe estar libre de Vue vuelve a importarlo.

---

## Proyectar un cambio antes de que el servidor lo confirme

`patch` existe para que una interacción muestre su resultado de inmediato en vez de esperar el viaje de ida y vuelta — subir `summary_count` en el momento en que se envía un add-to-cart, quitar una fila en el momento en que se toca su papelera.

Es deliberadamente **sólo en memoria**: nunca escribe en `mage-cache-storage`. El `customer-data.js` de Magento sigue siendo el dueño de la caché canónica, así que una proyección que resulte equivocada muere con la página en vez de sobrevivirle en local storage. `snapshot()` y `restore()` son el par que deshace una cuando el servidor rechaza:

```js
const rollback = customerData.snapshot();
customerData.patch('cart', { summary_count: count.value + qty });

if (!(await addToCart()).ok) {
    customerData.restore(rollback);
}
```

Un flujo que recarga la sección después no necesita rollback en absoluto — la recarga sobrescribe la proyección con la verdad. En [UI Optimista y Movimiento](optimistic-ui.md) está el patrón completo y el flag de admin que lo gobierna.

## Por qué respeta el FPC y evita condiciones de carrera

Magento sirve páginas HTML cacheadas e hidrata el contenido privado en el cliente mediante `customer/section/load/`. MageObsidian protege ambos extremos del ciclo para que el tráfico anónimo no abra sesiones innecesarias y los compradores activos no sufran carreras de cookies ni desincronización entre pestañas:

- **Guardia contra GET sin cookies (`SessionStartChecker`):** en store views con MageObsidian, un plugin `afterCheck` sobre `Magento\Framework\Session\SessionStartChecker` devuelve `false` para peticiones `GET` y `HEAD` a `customer/section/load` que llegan sin cookie de sesión de PHP y sin `persistent_shopping_cart`. Las peticiones anónimas en frío nunca abren una sesión nueva de PHP ni emiten un `Set-Cookie` que compita con la sesión del carrito.
- **Omisión en frío, `store().baseUrl` y `requiredSections`:** cuando falta la cookie `private_content_version` y `requiredSections` está vacío, tanto el prefetch del `<head>` como `hydrate()` omiten llamar a `customer/section/load`. Cuando sí se ejecuta una petición, su URL se resuelve respecto a `store().baseUrl` (`SiteConfig` v2) para que las store views en subdirectorio (como `/es/`) apunten a `/es/customer/section/load/`. Los módulos que realmente requieren una carga inicial sin cookie previa declaran `requiredSections` en `SectionStoreConfig`, y las integraciones añaden cabeceras con `registerRequestDecorator(fn)` sin parchear `window.fetch`.
- **Rearmado sin carreras de `mage-cache-sessid` y `cookie_domain`:** tanto en `hydrate()` completo como en llamadas directas a `reload(names)` (por ejemplo `customerData.reload(['obsidian-checkout'])`), `section-store.ts` rearma `mage-cache-sessid` **estrictamente antes** de invocar `writeStorage()` y antes de emitir `SectionReloadAfter`, heredando `web/cookie/cookie_domain` desde `SiteConfig` en lugar de fijar `domain: ''`. Cualquier listener de `SectionReloadAfter` observa la cookie de sesión ya armada en vez de disparar un borrado accidental de secciones.
- **Frescura en frío de `obsidian-checkout` y sincronización entre pestañas:** el seguimiento de frescura por sección permite que un `reload(['obsidian-checkout'])` directo en una pestaña recién abierta hidrate `Checkout.vue` de inmediato sin bloquearse detrás del `isStale()` global. Entre pestañas, el listener de `storage` vigila `storageKey`, `versionKey` y `storageKeys.session`, invalidando datos obsoletos de `sessionStorage['obsidian-checkout']` cada vez que otra pestaña modifica el carrito o renueva el marcador de sesión.
- **Payload limpio en la sección `cart`:** el HTML legado `extra_actions` exclusivo de Luma se elimina de la sección `cart` bajo temas MageObsidian.

## Próximos pasos

- [Configuración de JS](../modules/javascript.md) — exponer paquetes npm como `pinia` al bundle.
- [Islas Vue](islands.md) — el modelo de app por isla que abarca esta capa de estado.
- [Eventos del storefront](events.md#sections-without-vue) — observar secciones y actividad desde un script simple.
- [UI Optimista y Movimiento](optimistic-ui.md) — para qué se construyeron `patch`, `snapshot` y `restore`.
{% endraw %}
