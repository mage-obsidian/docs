---
description: "El contrato de pagos 4.5 del checkout: el descriptor v2, retirar métodos sin renderizador, tokens de Vault, handover bajo una CSP estricta y el Test/Kit para quienes escriben pasarelas."
---
# Métodos de pago

!!! info "Novedad en 4.5"
    El descriptor v2, el valor por defecto más seguro de `withdraw_incompletable_methods`, el Vault multi-tipo, la página `handover/post`, el `Test/Kit` y los decodificadores públicos de `js/payload` están disponibles desde 4.5. Un descriptor v1 sigue funcionando sin cambios.

`module-checkout` renderiza cada método de pago con un **renderizador**: un componente Vue que el adaptador de una pasarela declara con un descriptor. Un método sin renderizador solo se puede completar si Magento puede colocar el pedido de forma genérica, algo que no ocurre con la mayoría de las pasarelas. Esta página explica qué espera el checkout de un adaptador de pasarela y qué hace cuando el adaptador se queda corto.

---

## Métodos sin renderizador { #withdraw-incompletable }

Un método de pago sin renderizador de Obsidian y que no se puede completar de forma genérica solía quedarse en la lista. El cliente podía elegirlo, colocar el pedido y no pagar nunca. Desde 4.5 el checkout **retira** ese método del paso de pago.

`MageObsidian\Checkout\Model\Payment\Withdrawn` retira un método activo cuando el layout `checkout_index_index` de la propia plataforma declara una interfaz para él (`NeedsOwnUi`), ningún módulo aporta un renderizador y su código no figura en el argumento de DI `completableGenerically` de `MageObsidian\Checkout\Model\Payment\NeedsOwnUi` (`checkmo`, `banktransfer`, `cashondelivery` y `free` por defecto). Cada retiro queda en el log como una notice.

| Ruta | Valor por defecto | Ámbito |
|---|---|---|
| `checkout/mage_obsidian/withdraw_incompletable_methods` | `1` | Vista de tienda (se lee por vista de tienda; no tiene campo en el admin, se define con `config:set`) |

- **Toda tienda parte de `1`, también una actualizada desde 4.4.** Tras `setup:upgrade`, un método de pago que el storefront no puede completar desaparece del checkout, y puede ser un método que tus clientes usan hoy.
- **Para conservar el comportamiento de 4.4, define `0` antes de ejecutar `setup:upgrade`.** No cuentes con que `Setup/Patch/Data/PreserveLegacyWithdrawSetting` lo escriba por ti: solo guarda el `0` cuando Magento tiene registrada una versión de datos de `MageObsidian_Checkout`, y eso no ocurre en todas las tiendas.
- **`bin/magento mage-obsidian:frontend:doctor`** advierte mientras el valor siga en `0`, porque se sigue ofreciendo un método que no se puede completar.

Para mantener un método seleccionable mientras terminas su renderizador, define el valor en `0`:

```bash
bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 0
```

Vuelve a definirlo en `1` cuando cada pasarela que ofreces tenga un renderizador o se pueda completar de forma genérica:

```bash
bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 1
bin/magento cache:flush
```

---

## El descriptor v2 { #descriptor-v2 }

El adaptador de una pasarela describe su renderizador mediante `RendererDescriptors`. Todos los campos v1 conservan su significado. Los campos v2 son aditivos y opcionales:

| Campo | Para qué sirve |
|---|---|
| `scripts` | Scripts externos que necesita el renderizador, como el SDK de una pasarela. |
| `storeScopedProviders` | Clases `ConfigProviderInterface` cuya salida pertenece a la mitad cacheable de la configuración, acotada por tienda. |
| `placeOrderHeaders` | Cabeceras HTTP extra que la llamada de `placeOrder` puede enviar. |

### `scripts`

Cada entrada declara:

| Clave | Significado |
|---|---|
| `src` | La URL del script. Su origen debe ser un origen `https:` incluido en el argumento `allowedOrigins` de `ScriptPolicy`, que está vacío por defecto. |
| `integrity` | El hash de Subresource Integrity del archivo. |
| `reason` | Por qué no hay `integrity`: el proveedor sirve su SDK de forma dinámica y no existe un hash fijo. Es obligatorio cuando falta `integrity`. |
| `required` | `true` cuando el método no puede funcionar sin el script. |

```php
'scripts' => [
    [
        'src' => 'https://js.acme-pay.example/v3/sdk.js',
        'integrity' => 'sha384-…',
        'required' => true,
    ],
    [
        'src' => 'https://js.acme-pay.example/risk.js',
        'reason' => 'The provider versions this file server-side and publishes no stable hash.',
        'required' => false,
    ],
],
```

`renderer-source.ts` carga los scripts antes de montar el renderizador. Si un script `required` es rechazado por la lista de orígenes, falla su comprobación de integridad o no carga, el método se **retira limpiamente** del paso de pago: el cliente nunca ve una opción de pago que no puede funcionar. Un script opcional que falla se omite.

El adaptador declara el origen desde el que carga en su `etc/frontend/di.xml`:

```xml
<type name="MageObsidian\Checkout\Model\Payment\ScriptPolicy">
    <arguments>
        <argument name="allowedOrigins" xsi:type="array">
            <item name="acme_pay" xsi:type="string">https://js.acme-pay.example</item>
        </argument>
    </arguments>
</type>
```

Un origen que carga un script también tiene que estar autorizado por la Política de seguridad de contenido; consulta [Política de seguridad de contenido](../features/content-security-policy.md).

### `storeScopedProviders`

`StoreScopedConfigProviders` construye por tienda la mitad cacheable de la configuración de pago. Una pasarela lista sus clases `ConfigProviderInterface` en `storeScopedProviders` para que se incluyan en esa mitad de forma explícita, en lugar de depender de una coincidencia de nombre. Así un valor común a toda la tienda (una clave pública, un id de comercio) queda fuera de la mitad privada por cliente, y la mitad por cliente queda fuera del HTML cacheado. Las reglas de caché están en [Rendimiento](../features/performance.md).

### Alias de salida

La configuración de Magento suele usar claves en camelCase (`paypalExpress`), mientras que el código del método está en snake case (`paypal_express`). `MageObsidian\Checkout\Model\Payment\MethodConfig` recibe por DI un mapa `keyAliases` de la clave de configuración al código del método. Una clave listada ahí se publica bajo el **código canónico del método**, de modo que el renderizador siempre lee `config.paypal_express`.

### `placeOrderHeaders`

Una pasarela que necesita una cabecera en la llamada del pedido, como un token de huella del dispositivo, la declara en `placeOrderHeaders`. `MageObsidian\Checkout\Model\Payment\HeaderAllowlist` descarta todo nombre que no esté en su argumento de DI `allowed` y descarta siempre `Authorization`, `Cookie`, `Host`, `Content-Type` y los demás nombres reservados, así que un descriptor no puede fijar una cabecera peligrosa o no autorizada. De fábrica `allowed` solo contiene `X-Idempotency-Key`; el adaptador añade su propia cabecera desde su `etc/frontend/di.xml`:

```xml
<type name="MageObsidian\Checkout\Model\Payment\HeaderAllowlist">
    <arguments>
        <argument name="allowed" xsi:type="array">
            <item name="acme_device_token" xsi:type="string">X-Acme-Device-Token</item>
        </argument>
    </arguments>
</type>
```

---

## Vault { #vault }

`module-vault` lista en el checkout los métodos guardados de un cliente mediante `CheckoutVaultTokenProvider`.

- **Varios tipos de token.** El proveedor ya no acepta solo `TOKEN_TYPE_CREDIT_CARD`. Los tipos aceptados son el argumento de DI `tokenTypes` de `CheckoutVaultTokenProvider` (tarjeta de crédito por defecto), así que una pasarela que guarda otro tipo de token añade su tipo en lugar de parchear el proveedor.
- **Claves de Payflow Pro.** Los detalles del token (`getTokenDetails()`) de un token de Payflow Pro se normalizan junto a los estándar de Vault:

| Clave de Payflow Pro | Clave normalizada |
|---|---|
| `cc_type` | `type` |
| `cc_last_4` | `maskedCC` |
| `cc_exp_month`, `cc_exp_year` | `expirationDate` |

---

## Botones de acceso directo { #shortcut-buttons }

El bloque `Magento\Catalog\Block\ShortcutButtons` de Magento hace que las pasarelas inyecten sus botones de pago exprés, con marcado de Luma y RequireJS, en `cart.extra_actions`. Bajo un tema Obsidian, un plugin sobre ese bloque lo impide, de modo que el marcado heredado nunca llega al carrito. Una vista de tienda con Luma no se ve afectada.

---

## Handover y redirecciones { #handover }

Algunas pasarelas llevan al cliente a una página alojada después de colocar el pedido. Se admiten dos formas y ambas se validan:

- **Redirección.** `PlaceRedirect` y `Handover` navegan solo a una URL `https:` del host de la propia tienda o de un host incluido en el argumento `allowedHosts` de `RedirectPolicy`. `allowedHosts` está vacío por defecto y admite hosts exactos y comodines `*.example.com`. Cualquier otro destino se rechaza: el cliente llega a `checkout/onepage/success` mientras el pedido queda creado y sin cobrar.
- **Handover por POST.** `handover/post` renderiza un `<form method="post">` y un botón de continuar visible. **No lleva scripts en línea**. El `action` del formulario se comprueba contra la directiva `form-action` de la Content Security Policy efectiva de la tienda; consulta [Política de seguridad de contenido](../features/content-security-policy.md).

Una pasarela con página de pago alojada debe autorizarse antes de salir a producción. Sin esta entrada, la redirección que funcionaba en 4.4 lleva al cliente a la página de éxito:

```xml
<type name="MageObsidian\Checkout\Model\Handover\RedirectPolicy">
    <arguments>
        <argument name="allowedHosts" xsi:type="array">
            <item name="acme_pay" xsi:type="string">pay.acme.example</item>
        </argument>
    </arguments>
</type>
```

`PlaceRedirect::remember()` guarda la URL con `setData(self::SESSION_KEY, …)` en la sesión del checkout, de forma simétrica con el `getData(self::SESSION_KEY, true)` que la lee, así que ya no depende de un setter mágico.

Una pasarela que debe **tomar el control** del paso de revisión, o mantener al cliente en la página después de colocar el pedido, usa `savePaymentInformation()` y `placeOrder({ redirect: false, allowTakeover: true })`. Ambos se describen en [Slots de extensión del checkout](extension-points.md#checkout-slots).

---

## Reglas para los adaptadores de pago

Un adaptador de pasarela es un paquete propio. Dos reglas deciden si un adaptador puede llamarse compatible. Son normativas: un adaptador que incumple una no es compatible, por bien que funcione en una demo.

1. **Corrige los defectos del proveedor solo dentro del paquete del adaptador.** Un workaround para un defecto del proveedor de pagos, de su SDK o de su módulo de Magento (una clave de configuración mal formada, un script que necesita una cabecera, una respuesta con una forma inesperada) pertenece al paquete del propio adaptador: su descriptor, su configuración de DI, sus plugins y su renderizador. No parchees nunca `module-checkout`, `module-modern-frontend` ni ningún otro paquete de MageObsidian por una pasarela. Si el contrato en sí se queda corto, abre un issue contra el framework en lugar de rodearlo en el core.
2. **Verifica un pedido completo en el sandbox del proveedor.** Antes de declarar compatible un adaptador, coloca un pedido desde la tienda hasta el final en el **sandbox** del proveedor: elige el método, paga, vuelve a la página de éxito y confirma, en el panel del proveedor y en el admin de Magento, que el pago y los totales del pedido coinciden. Ejecuta también las comprobaciones del [Test/Kit](#test-kit); demuestran el contrato, y el pedido en sandbox demuestra la pasarela.

La primera regla evita que una actualización del framework rompa todas las demás tiendas. La segunda evita que «compatible» signifique «pasan las pruebas unitarias». Ninguna pasarela comercial se ha verificado todavía de esta forma; consulta la [hoja de ruta](../../project/roadmap.md).

---

## Test/Kit { #test-kit }

`module-checkout` publica `src/Test/Kit/`: traits y dobles de PHPUnit, y fixtures de TypeScript. Quien integra una pasarela los usa para verificar el contrato en lugar de copiar fixtures:

- Descriptores v2, incluidos `scripts` y `placeOrderHeaders`.
- `MethodConfig` y sus alias.
- `Withdrawn`, la regla que retira un método.
- `StoreScopedConfigProviders`.
- El flujo del renderizador del método de pago.

Ejecútalos en la suite de pruebas de tu adaptador para que una actualización del framework que cambie el contrato falle ahí.

---

## `js/payload` { #js-payload }

`MageObsidian_ModernFrontend::js/payload` contiene los decodificadores tipados del JSON que recibe una extensión de pago (la familia de `strictShape()`). En 4.5 es una **API pública**: sus exports siguen el versionado semántico, así que una pasarela o una extensión del checkout puede depender de ellos.

---

## Siguientes pasos

- [Slots de extensión del checkout](extension-points.md#checkout-slots) — `useCheckoutExtension(slot)`, `checkout.slot.review` y `checkout.result.details`.
- [Totales](totals.md) — las filas que muestra el paso de revisión.
- [De 4.4 a 4.5](../../upgrade/4-4-to-4-5.md#checkout-payments-and-pickup) — qué revisar al actualizar.
