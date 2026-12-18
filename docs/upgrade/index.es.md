---
description: "Notas de actualización de cada versión menor de MageObsidian 4.x, con cada paso manual y cada deprecación."
---
# Notas de actualización

Una sección por cada versión menor de 4.x, con cualquier paso manual y cada deprecación.

## Sin publicar { #unreleased }

Framework (*sin publicar*), storefront (*sin publicar*) y `theme-default` (*sin publicar*). Consulta el [registro de cambios](../project/changelog.md#unreleased) para la lista completa. Pasos manuales y ajustes requeridos:

- **Fijado de HMR en `env.php` en modo `default`.** Fuera del modo `developer`, `mage_obsidian/hmr/enabled` solo surte efecto cuando `system/default/mage_obsidian/hmr/enabled` está fijado en `app/etc/env.php` o `app/etc/config.php` (en `production` HMR nunca se ejecuta). En instalaciones de desarrollo en modo `default`, ejecuta `bin/magento mage-obsidian:frontend:hmr --enable` una vez (o `mage-obsidian:frontend:dev --up`) para escribir la clave en `app/etc/env.php`. Consulta [HMR](../guides/features/hmr.md).
- **Ejecuta `setup:di:compile` por cambios en constructores.** `MageObsidian\ModernFrontend\Model\Config\ConfigProvider`, `MageObsidian\ModernFrontend\Service\Dev\DevWorkflow`, `MageObsidian\ModernFrontendCli\Console\Command\FrontendHmrCommand` y `MageObsidian\Wishlist\Plugin\CustomerData\WishlistSection` cambiaron las firmas de sus constructores. Ejecuta `bin/magento setup:di:compile` (o borra `generated/code` en modo `developer`) tras actualizar.
- **Validación estricta de objetivos en interceptores JS.** Cualquier interceptor cuyo `target` no sea un identificador `Vendor_Module::path` de módulo `.js` o `.ts` (incluidos alias `@/…`, rutas relativas, especificadores npm y archivos `.vue`) hace fallar ahora el build de Vite en lugar de omitirse con un aviso. Revisa tus `module.config.ts` frente a [Interceptores JS](../guides/modules/interceptors.md).
- **`ADDRESS_FIELD_LABELS` reemplazado por `addressFieldDefaults()`.** `MageObsidian_Storefront::js/address` sustituye la constante exportada `ADDRESS_FIELD_LABELS` por `addressFieldDefaults()` para traducir las etiquetas por defecto mediante `i18n.$t()` en el momento de usarlas. Actualiza cualquier importación propia para llamar a `addressFieldDefaults()`.
- **La marca de `theme-default` sale de la configuración de la tienda.** `theme-default` trae ahora vacías las variables `branding/*` en `etc/view.xml` en lugar de textos de demostración. Define `general/store_information/name` (**Stores → Configuration → General → General → Store Information → Store Name**) y `design/footer/copyright` (**Content → Design → Configuration → Footer → Copyright**), o sobrescribe `branding/*` en el `etc/view.xml` de tu tema hijo.
- **Ventana de gracia de Twig compilado y compuerta de i18n.** Los directorios retirados de plantillas Twig compiladas se conservan durante `3600` s (1 hora) antes de la poda por cron, y la compuerta de i18n en CI rechaza frases ausentes en `en_US.csv`/`es_ES.csv` y textos de respaldo literales en inglés dentro de componentes.
- **Módulo opcional de Cloudflare Turnstile.** Instala `mage-obsidian/module-cloudflare-turnstile` para usar Cloudflare Turnstile como tipo de captcha en el framework ReCaptcha de Magento; consulta [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).

## 4.6

Framework, storefront y `theme-default` 4.6.0. El procedimiento completo está en [De 4.5 a 4.6](4-5-to-4-6.md). Los pasos manuales, en resumen:

- **Modo de cabecera.** `mage_obsidian/storefront/header_mode` vale `native` por defecto. Una tienda con datos anteriores de MageObsidian se mantiene en `islands` (la cabecera de 4.5) con `setup:upgrade`; compruébalo con `config:show` y `mage-obsidian:frontend:doctor`. Una tienda sin filas anteriores empieza en `native`. Para volver atrás: `config:set mage_obsidian/storefront/header_mode islands`. Consulta [La cabecera](4-5-to-4-6.md#header).
- **Overrides de tema.** Un override de tema de un componente Vue de la cabecera no tiene efecto en `native`; la guía los enumera con sus equivalentes en Twig.
- **Navegadores.** La cabecera nativa necesita la API Popover, desde Safari 17, Chrome y Edge 114 y Firefox 125. Consulta [Navegadores](../getting-started/requirements.md#browsers).
- **Actualiza todo junto.** Actualiza el framework, el storefront y `theme-default` en el mismo `composer update 'mage-obsidian/*'`.
- **Especulación.** `listing_eager_cards` vale `2` por defecto; fíjalo en `0` para conservar el comportamiento de 4.5. Consulta [Especulación por superficie](../guides/features/performance.md#speculation-surface).
- **Tipos.** `renderVueComponent()` y `render_vue` aceptan `bool|string`; amplía la firma de cualquier plugin sobre ellos. Un consumidor que recorre con un `switch` todos los eventos de analítica necesita un caso para `analytics:web_vitals`.

## 4.5

Framework, storefront y `theme-default` 4.5.0. El procedimiento completo está en [De 4.4 a 4.5](4-4-to-4-5.md). Los pasos manuales y las deprecaciones, en resumen:

- **Recompila.** Ejecuta `setup:upgrade`, `setup:di:compile` y una compilación de los temas, y vacía la caché para que el HTML cacheado empiece a emitir `SiteConfig` v2.
- **Actualiza todo junto.** Actualiza el framework y el storefront en el mismo `composer update 'mage-obsidian/*'`: el storefront 4.5.0 necesita el motor 4.5 para compilar.
- **Métodos de pago.** `withdraw_incompletable_methods` vale `1` en toda tienda, también en una actualizada desde 4.4, así que un método que el storefront no puede completar desaparece del checkout. Para conservar el comportamiento anterior, define `0` antes de `setup:upgrade`. Consulta [Métodos de pago](../guides/modules/payments.md#withdraw-incompletable).
- **Pasarelas que redirigen.** Una pasarela con página de pago alojada debe tener su host en el argumento `allowedHosts` de `RedirectPolicy`, que está vacío por defecto; si no, el cliente llega a la página de éxito con un pedido sin cobrar. Consulta [Handover y redirecciones](../guides/modules/payments.md#handover).
- **Login as Customer.** El opt-in guarda desde ahora los valores que Magento persiste. No hay backfill automático; los clientes ven un aviso de reconfirmación.
- **Deprecación, se elimina en 5.0.0.** El código integrado de GA4 y Google Ads de `module-storefront`; instala `mage-obsidian/module-google-analytics` para reemplazarlo. El paquete aún no está en Packagist, así que añade primero su repositorio. Consulta [Analítica](../guides/features/analytics.md#google-analytics).
- **Módulos opcionales de Magento.** Los layouts ya no nombran clases de `Magento_Msrp`, `Magento_GoogleAdwords`, `Magento_LoginAsCustomer*`, `Magento_OrderCancellationUi` ni `Magento_ReCaptcha*`; exige explícitamente lo que tu tienda usaba. Consulta [Módulos opcionales de Magento](../guides/modules/optional-modules.md).

## 4.4

Framework 4.4.2, storefront 4.4.0 y `theme-default` 4.3.0.

### Orden de publicación e instalación (`getFsDenyList`)

El arnés de Vite importa `getFsDenyList` desde `mage-obsidian/vite/sharedPlugins.ts`, que se incluye en el motor `mage-obsidian` 4.4.0. Instala el framework 4.4.2: desde 4.4.1 el arnés requiere el motor correspondiente, y 4.4.2 además compila varios temas en paralelo sin chocar con el bloqueo de builds de Vite 8.4; el arnés de 4.4.0 todavía fija el motor 4.3.0 en su lockfile y las compilaciones de temas con él no resuelven `getFsDenyList`.

Al actualizar una tienda, actualiza los paquetes de Composer y luego refresca las dependencias del arnés de Vite antes de compilar los temas:

```bash
composer update 'mage-obsidian/*' twig/twig
pnpm --prefix vite install
```

El arnés de 4.4.2 instala el motor 4.4.2, publicado el 2026-12-12 a las 16:43 UTC. Si instalas antes del 2026-12-13 a las 16:43 UTC, exime esa versión de forma explícita en pnpm:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.4.2"]' pnpm --prefix vite install
```

### Ejecuta `setup:di:compile` por constructores nuevos

`MageObsidian\ModernFrontend\ViewModel\ViteResolver` recibe ahora un `Psr\Log\LoggerInterface` en su constructor. Ejecuta `bin/magento setup:di:compile` (o borra `generated/code` en modo developer) tras actualizar para que las factories y los interceptores generados coincidan con la nueva firma.

### Permite `twig/twig ^3.31.1`

`mage-obsidian/module-modern-frontend-twig` 4.4.0 requiere `twig/twig: ^3.31.1` por correcciones de seguridad en autoescape y sandbox. Incluye `twig/twig` en el comando `composer update` para que Composer pueda actualizarlo junto con `mage-obsidian/*`.

### Nuevo recurso ACL para HMR (`MageObsidian_ModernFrontend::hmr`)

El ajuste **Enable HMR** (`mage_obsidian/hmr/enabled`) pasó a su propia sección de configuración (`mage_obsidian_hmr`) protegida por el recurso ACL `MageObsidian_ModernFrontend::hmr`. Los roles que no son administradores y antes activaban o desactivaban HMR mediante `MageObsidian_ModernFrontend::config` deben recibir explícitamente `MageObsidian_ModernFrontend::hmr` en **System → User Roles**.

HMR sigue desactivado de forma forzosa en modo `production`, independientemente del valor guardado; sigue funcionando en modos `developer` y `default`.

### Las secciones privadas caducan con la cookie de sesión

Las secciones privadas guardadas en `localStorage` caducan ahora cuando transcurre `web/cookie/cookie_lifetime` desde la última carga de secciones, cuando `mage-cache-sessid` desaparece o lleva el token de otra sesión (inicio de sesión, cierre de sesión o cierre del navegador) o cuando desaparece `private_content_version`.

Las copias guardadas antes de 4.4 no tienen marcador de sesión, así que el navegador de cada visitante borra sus secciones privadas guardadas una vez en la primera carga tras actualizar y las vuelve a pedir al servidor de forma automática. No hace falta ningún paso manual.

Los módulos que necesiten mantener ciertas secciones solo en la pestaña actual (`sessionStorage` en lugar de `localStorage`) pueden declararlas en `MageObsidian\ModernFrontend\ViewModel\SectionDataConfig` mediante el argumento de DI `sessionSections`.

### Proveedores de pago store-scoped con `cacheable_shell`

Cuando `mage_obsidian/checkout/cacheable_shell` está activo, `MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders` cachea ahora solo los proveedores declarados explícitamente en su argumento de DI `storeScoped` (por defecto `ccform`, `cc_card_config_provider`, `offline_payment_instructions_config_provider` y `offline_payment_checkmo_config_provider`).

Si tu tienda usa un módulo de pago de terceros cuya configuración de checkout es de alcance de tienda (sin datos del cliente ni de la cotización), declara el nombre de su proveedor en `etc/frontend/di.xml` para que entre en el shell cacheado:

```xml
<type name="MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders">
    <arguments>
        <argument name="storeScoped" xsi:type="array">
            <item name="vendor_payment_config_provider" xsi:type="string">vendor_payment_config_provider</item>
        </argument>
    </arguments>
</type>
```

### Cancelar pedido usa `mageobsidian-sales/order/cancel`

La cancelación de pedidos por parte del cliente envía ahora una petición protegida por form key a `mageobsidian-sales/order/cancel` (comprobando que el pedido pertenece al cliente con sesión iniciada). Los temas propios que montan la isla `CancelOrder` deben pasar `cancelUrl` (`block.getUrl('mageobsidian-sales/order/cancel')`) en vez de `graphqlUrl`.

**Deprecación:** pasar `graphqlUrl` a `CancelOrder` queda deprecado. En 4.4 sigue funcionando al redirigir las peticiones a `mageobsidian-sales/order/cancel` bajo la ruta base recibida, y se eliminará en 5.0.

Además, bajo un tema MageObsidian, `/graphql` rechaza las peticiones `POST` cuyo `Content-Type` no sea `application/json` ni `application/graphql` como protección CSRF; las integraciones que llamen a `/graphql` desde otro origen deben enviar `application/json`.

### El branding del tema sale de `etc/view.xml`

En `theme-default` 4.3.0, el nombre de la demo, los subtítulos, los textos del pie y el copyright se leen desde variables `branding/*` de `Magento_Theme` en `etc/view.xml` (`branding/name`, `branding/header_tagline`, `branding/footer_tagline`, `branding/footer_note`, `branding/copyright`) en lugar de estar fijos en las plantillas de cabecera, pie, logo, checkout y menú móvil.

Los temas hijos pueden cambiar la marca sobrescribiendo esas variables en su propio `etc/view.xml` sin tener que sobrescribir las plantillas:

```xml
<vars module="Magento_Theme">
    <var name="branding">
        <var name="name">TU MARCA</var>
        <var name="header_tagline">Subtítulo de tu tienda</var>
        <var name="footer_tagline">Descripción breve de tu tienda.</var>
        <var name="footer_note">Nota del pie</var>
        <var name="copyright">© Tu Marca</var>
    </var>
</vars>
```

### El servidor de desarrollo de Vite ya no sirve la raíz de Magento

`server.fs.allow` excluye ahora cualquier ruta que exponga la raíz de Magento y `server.fs.deny` bloquea rutas sensibles (`app/etc/**`, `var/**`, `pub/media/**`, `auth.json`, `.env*`, `*.sql`, `*.gz`, `**/.git/**`, archivos de claves o certificados, `.npmrc` y `.yarnrc.yml`). Si una configuración propia de Vite o un módulo importaba archivos directamente desde la raíz de Magento en desarrollo, mueve esos archivos a un directorio de módulo o tema registrado.

### Requisitos de paquetes (`theme-default` 4.3.0 y `module-sales`)

- **`theme-default` 4.3.0 requiere storefront 4.4:** `mage-obsidian/theme-default` 4.3.0 requiere storefront `^4.4` (y storefront 4.4 requiere framework `^4.4`). Actualiza el framework, el storefront y `theme-default` juntos.
- **`module-sales` requiere `magento/module-order-cancellation`:** `mage-obsidian/module-sales` 4.4.0 requiere ahora `magento/module-order-cancellation` para la acción de cancelación de pedidos. Asegúrate de que el módulo esté disponible en tu instalación de Magento o Mage-OS antes de actualizar.

### Herramientas de build: Node `>=22.18.0` y nueva ruta de `tsconfig.typecheck.json`

- **Node `>=22.18.0`:** tanto el motor de build (`mage-obsidian` en npm) como el arnés de Vite (`mage-obsidian/component-modern-frontend`) exigen ahora Node.js `>=22.18.0`. Actualiza Node en tus entornos locales y de CI antes de ejecutar `pnpm install` o compilar temas.
- **`tsconfig.typecheck.json` pasa a `.precompiled/<tema>/`:** el archivo generado `tsconfig.typecheck.json` pasa de la carpeta del tema a `vite/.precompiled/<tema>/tsconfig.typecheck.json`. Actualiza cualquier configuración de IDE, script o comando de CI que apuntara a la ruta anterior dentro de la carpeta del tema.

### `v-html-safe` recorta el HTML de acuerdos, toasts y precios

Los acuerdos del checkout, los toasts y los precios formateados pasan a renderizarse mediante [`v-html-safe`](../guides/vue/safe-html.md), que elimina `img`, `style`, `id` y cualquier clase CSS fuera de las clases de precio permitidas. Una tienda con acuerdos de checkout en HTML rico (imágenes, estilos en línea, `id` o clases propias) los verá recortados; ajusta el contenido de los acuerdos a la lista permitida de HTML seguro.

### Cambios en `theme-base`: plantillas y layouts eliminados, tokens `rgb()` y `vue.runtimeOnly`

- **Bloques, layouts y plantillas eliminados:** `theme-base` pierde los bloques `catalog.topnav` y `search.panel`, los layouts de `Magento_Directory` y `Magento_Store` (además de `Magento_Catalog/layout/default.xml`), y las plantillas `topmenu.phtml`, `currency.phtml`, `form.mini.phtml` y `search_panel.phtml`. Los temas hijos que hereden directamente de `theme-base` y dependan de esos bloques, layouts o plantillas deben definir los suyos propios.
- **Los tokens `--color-*` pasan a `rgb(…)`:** las propiedades CSS `--color-*` de `theme-base` pasan de canales RGB sueltos a valores `rgb(…)` completos. Cualquier CSS propio que use `rgb(var(--color-x))` deja de funcionar; referencia `var(--color-x)` directamente (o usa `color-mix()` / utilidades de opacidad de Tailwind para transparencias).
- **`vue.runtimeOnly` activado:** `theme-base` activa ahora `vue.runtimeOnly: true` en `web/theme.config.js` (igual que `theme-default`, para mantener compatibilidad con CSP estricta sin `'unsafe-eval'`). Las plantillas en cadena (`template: '...'`) o en el DOM dejan de renderizar en los temas hijos; compílalas como componentes `.vue` o funciones `render`.

### Los interceptores JS empiezan a ejecutarse y fallan el build si tienen errores

Los interceptores JS pasan a ejecutarse de verdad durante el build (corrigiendo un fallo que los omitía en silencio) y cualquier error en ellos —como apuntar a un archivo `.vue`, a una exportación inexistente o a exportaciones no analizables estáticamente— hace fallar el build de Vite en lugar de ignorarse. Revisa los interceptores existentes frente a la guía de [Interceptores JS](../guides/modules/interceptors.md).

### Restricciones del loader de Twig y caché en producción

El loader de Twig rechaza ahora rutas absolutas fuera de los directorios de módulos y temas registrados y nombres de plantilla con segmentos `..`. Además, `auto_reload` de Twig está desactivado en modo `production`, de modo que una plantilla editada no se recompila hasta limpiar la caché `twig_templates` (`bin/magento cache:clean twig_templates`).

### Validación más estricta en `hero_icon`

`hero_icon` (y `ViteResolver::getHeroIcon`) devuelve ahora una cadena vacía y registra un aviso en el log ante nombres de icono con mayúsculas o guion bajo (solo se acepta kebab-case en minúsculas con `.svg` opcional) y ante combinaciones inexistentes de set y tamaño (`solid`/`outline` frente a los tamaños `16`/`20`/`24` presentes en disco).

### Cambios en endpoints del storefront y `Showcase`

- **`Recent/Cards`:** el endpoint de tarjetas de productos vistos recientemente (`Recent/Cards`) responde ahora HTTP `400` a peticiones mal formadas (IDs no válidos o más de 20 IDs) y HTTP `404` en store views que no usan un tema MageObsidian.
- **`Showcase`:** `mage-obsidian/module-showcase` ya no ofrece `cacheable_checkout` como ajuste modificable por visitantes (los ajustes de caché y privacidad quedan excluidos de las sobrescrituras de visitante).

## 4.0

Ningún paso manual más allá de [actualizar desde 3.x](3-to-4.md). Sin deprecaciones.

Consulta la [política de deprecación](../project/versioning.md#deprecation-policy).
