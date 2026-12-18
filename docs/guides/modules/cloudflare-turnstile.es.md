---
description: "Protege los formularios del storefront con Cloudflare Turnstile mediante el framework ReCaptcha de Magento y el paquete opcional module-cloudflare-turnstile."
---
# Cloudflare Turnstile

`mage-obsidian/module-cloudflare-turnstile` (`MageObsidian_CloudflareTurnstile`) añade Cloudflare Turnstile como un tipo más de captcha (`turnstile`) dentro del framework nativo ReCaptcha de Magento, renderizado por el storefront de MageObsidian. No es un sistema paralelo: se elige en los selectores por formulario que Magento ya incluye, y los slots del storefront, la isla del checkout y el inicio de sesión por ajax siguen funcionando sin cambios.

El paquete es opcional y `theme-base` no lo requiere, de modo que las tiendas que no usan Turnstile no necesitan instalarlo.

## Requisitos

- MageObsidian 4.6 o posterior (`module-storefront`, `module-modern-frontend` y `module-modern-frontend-twig`).
- Los módulos `Magento_ReCaptchaUi`, `Magento_ReCaptchaFrontendUi`, `Magento_ReCaptchaAdminUi`, `Magento_ReCaptchaValidationApi` y `Magento_ReCaptchaValidation` habilitados, junto con los módulos `Magento_ReCaptcha*` de cada formulario que quieras proteger (`Magento_ReCaptchaCustomer`, `Magento_ReCaptchaContact`, `Magento_ReCaptchaCheckout`, entre otros).
- Un widget de Turnstile en el panel de Cloudflare cuya lista de hosts permitidos incluya el host del storefront (en modo Managed, Non-Interactive o Invisible).

## Instalación

1. En el panel de Cloudflare, crea un widget de Turnstile para el host del storefront y copia la clave de sitio (site key) y la clave secreta (secret key).
2. Instala el paquete y habilita el módulo:

   ```bash
   composer require mage-obsidian/module-cloudflare-turnstile
   bin/magento module:enable MageObsidian_CloudflareTurnstile
   bin/magento setup:upgrade
   ```

3. Abre **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile** y configura las claves en el alcance de sitio web (la clave secreta se guarda cifrada), o hazlo desde la CLI:

   ```bash
   bin/magento config:set --scope=websites --scope-code=base recaptcha_frontend/type_turnstile/public_key 0x4AAAA...
   bin/magento config:sensitive:set --scope=websites --scope-code=base recaptcha_frontend/type_turnstile/private_key 0x4AAAA...
   ```

4. En el grupo **Storefront** de esa misma sección, elige **Cloudflare Turnstile** en el selector **Enable for …** de cada formulario que quieras proteger.
5. Regenera el contrato del frontend, recompila tu tema y limpia las cachés:

   ```bash
   bin/magento mage-obsidian:frontend:config --generate
   bin/magento cache:clean config full_page block_html
   ```

!!! warning "Las claves de prueba de Cloudflare se rechazan"
    Las claves de prueba públicas de Cloudflare devuelven siempre `example.com` como `hostname` verificado y omiten el campo `action` en `siteverify`, por lo que la [validación de host y acción](#validation) rechaza cualquier token emitido con ellas. Crea un widget real de Turnstile para los entornos de desarrollo y staging y añade esos hosts a la lista del widget en Cloudflare.

## Rutas de configuración { #configuration }

Los cinco ajustes se encuentran en **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile** (también recogidos en [Rutas de configuración](../../reference/config-paths.md#cloudflare-turnstile)):

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance | Significado |
|---|---|---|---|---|
| `recaptcha_frontend/type_turnstile/public_key` | Turnstile Site Key | — | Sitio web | Clave pública de sitio que se renderiza en el slot del storefront. |
| `recaptcha_frontend/type_turnstile/private_key` | Turnstile Secret Key | — | Sitio web | Clave secreta cifrada en reposo mediante el modelo `Encrypted`; nunca se envía al navegador. |
| `recaptcha_frontend/type_turnstile/theme` | Theme | `auto` | Sitio web | Tema visual del widget: `auto`, `light` o `dark`. |
| `recaptcha_frontend/type_turnstile/size` | Widget Size | `normal` | Sitio web | Tamaño del widget: `normal`, `flexible` o `compact`. |
| `recaptcha_frontend/type_turnstile/lang` | Language Code | — | Vista de tienda | Fuerza un código de idioma en el widget (por ejemplo `es` o `pt-br`). Vacío sigue el idioma del navegador del visitante. |

## Formularios compatibles y transporte del token { #forms }

Turnstile protege todos los formularios del storefront cubiertos por los módulos ReCaptcha de Magento:

- Inicio de sesión de cliente (formulario estándar e inicio de sesión por ajax), creación de cuenta, recuperación de contraseña y edición de cuenta.
- Formulario de contacto, suscripción al boletín, reseñas de producto, enviar a un amigo y compartir lista de deseos.
- Confirmación de pedido en el checkout y códigos de cupón en el carrito o en el checkout.

*(Los ajustes de PayPal Payflow Pro y reenvío de confirmación no tienen formulario en el storefront; consulta [Alcance conocido](../../project/known-scope.md).)*

En el navegador, `MageObsidian_CloudflareTurnstile::js/turnstile` registra el proveedor `turnstile` en `MageObsidian_Storefront::js/recaptcha`. El script del módulo solo se añade en las vistas de tienda donde Turnstile está seleccionado en al menos un formulario, y `api.js` de Cloudflare solo se inyecta cuando un slot de Turnstile llega a montarse (`turnstile.render()` con renderizado explícito y `refresh-expired: auto`).

El widget nombra su campo de respuesta `g-recaptcha-response`, de modo que los observadores nativos de Magento lo encuentran sin código adicional, y el runtime del storefront reenvía el token por los mismos canales que reCAPTCHA: la cabecera HTTP `X-ReCaptcha` en las llamadas REST de pedido y cupón, y el campo `g-recaptcha-response` en el inicio de sesión por ajax.

## Política de seguridad de contenido (CSP) { #csp }

No se autoriza ningún host de Cloudflare por adelantado ni existe un campo en el admin para añadir orígenes. Cuando un widget de Turnstile va a renderizarse en un bloque, `TurnstilePolicy` añade `https://challenges.cloudflare.com` a `script-src`, `frame-src` y `connect-src` mediante el `DynamicCollector` de Magento. MageObsidian guarda esas directivas junto con la caché de bloques y de página completa y las reproduce en los aciertos de caché (consulta [Política de seguridad de contenido](../features/content-security-policy.md)).

## Validación de host, acción y fallo cerrado { #validation }

En el servidor, los proveedores de configuración de UI y de validación se registran bajo `turnstile` en el área `frontend` y bajo `frontend_turnstile` en el alcance global (para las operaciones REST, SOAP y GraphQL como confirmar pedido o aplicar cupones). `TurnstileValidator` verifica cada token contra `https://challenges.cloudflare.com/turnstile/v0/siteverify`:

- **Vínculo con el host (`hostname`):** una vez que Cloudflare responde `success: true`, el `hostname` de la respuesta debe coincidir con el host de la URL base segura o no segura de la vista de tienda actual. Un token emitido para otro host falla con `hostname-mismatch`.
- **Vínculo con la acción (`action`):** cuando la validación corresponde a un formulario, el `action` verificado debe coincidir con la clave normalizada de ese formulario (`FormAction::forForm()`, hasta 32 caracteres `[A-Za-z0-9_-]` como `customer_login` o `place_order`), que el navegador pasa a `turnstile.render()` y refleja en `data-action`. Un token resuelto en un formulario no puede reutilizarse en otro (`action-mismatch`).
- **Fallo cerrado ante timeout o errores:** `siteverify` aplica un timeout de conexión de 3 segundos, un timeout total de 5 segundos y una longitud máxima de token de 2048 bytes. La falta de token, la ausencia de clave secreta, un error de red o timeout (`connection-failed`), una respuesta HTTP distinta de `200` (`bad-response`), un JSON inválido (`invalid-json`) o un rechazo de Cloudflare hacen fallar siempre la validación (fail-closed). Los fallos técnicos y las discrepancias de host o acción se registran con nivel `error` en `var/log/system.log` sin exponer la clave secreta ni el token; los tokens caducados, vacíos o reutilizados por el comprador (`missing-input-response`, `invalid-input-response`, `timeout-or-duplicate`) no se registran como error.

## Formularios del panel de administración y límites { #limits }

- **Rechazo en formularios del panel de administración:** Turnstile es exclusivo para el storefront. Elegir **Cloudflare Turnstile** en **Stores → Configuration → Security → Google reCAPTCHA Admin Panel** (`recaptcha_backend`) se rechaza al guardar con una excepción que nombra los formularios seleccionados. Si el valor `turnstile` llega a `core_config_data` por otra vía (por ejemplo `config:set` o una importación SQL), `KeepOutOfAdminPanel` lo resuelve como `null` («sin captcha») en `adminhtml` para que un administrador nunca quede bloqueado fuera del panel.
- **Sin puntuación numérica:** Turnstile no utiliza umbrales de puntuación al estilo de reCAPTCHA v3; un reto fallido es una validación fallida.
- **GraphQL `recaptchaFormConfig`:** la consulta GraphQL `recaptchaFormConfig` de Magento no enumera el tipo `turnstile`.
