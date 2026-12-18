---
description: "Qué cambió en cada versión de MageObsidian, seguido a través de los paquetes que lo incluyen."
---
# Registro de cambios

Desde 4.0.0, el framework y el storefront publican cada uno todos sus paquetes bajo una misma versión.
Antes de 4.0, los paquetes estaban versionados de forma independiente; ese historial se conserva más abajo.
Las funcionalidades rara vez viven en un solo paquete: un checkout cacheable es un flag del core, un módulo de
compatibilidad y una plantilla del tema aterrizando juntos. Esta página sigue al **stack**, para que
puedas leer qué cambió sin tener que recomponerlo a partir de una docena de feeds de releases.

Cada entrada nombra los paquetes y versiones que la traen. Para el historial a nivel de commit de un
paquete concreto, consulta sus releases en [GitHub](https://github.com/mage-obsidian).

---

## 4.7.0 — 2026-12-18 { #4-7-0 }

Framework (`mage-obsidian` 4.7.0 y todos los paquetes del framework), storefront 4.7.0 y `theme-default` 4.7.0.

### Antes de actualizar

- **Fija HMR en `app/etc/env.php` en instalaciones de desarrollo en modo `default`.** Fuera del modo
  `developer`, `mage_obsidian/hmr/enabled` solo tiene efecto cuando
  `system/default/mage_obsidian/hmr/enabled` está fijado en `app/etc/env.php` o `app/etc/config.php`.
  Ejecuta `bin/magento mage-obsidian:frontend:hmr --enable` una vez en entornos de desarrollo en modo
  `default`; en `production` HMR nunca se ejecuta. Consulta [HMR](../guides/features/hmr.md).
- **Ejecuta `bin/magento setup:di:compile`.** `ConfigProvider`, `DevWorkflow`, `FrontendHmrCommand` y
  `WishlistSection` actualizaron las dependencias de sus constructores; recompila (o limpia `generated/code`
  en modo `developer`) tras actualizar.
- **Revisa los objetivos de interceptores JS y las importaciones de `ADDRESS_FIELD_LABELS`.** Los objetivos
  de interceptores que no sean identificadores `Vendor_Module::path` de módulos `.js`/`.ts` (como alias
  `@/…` o archivos `.vue`) ahora hacen fallar el build de Vite, y `ADDRESS_FIELD_LABELS` en
  `MageObsidian_Storefront::js/address` se reemplaza por `addressFieldDefaults()`.
- **Configura el nombre de la tienda y el copyright del pie en `theme-default`.** `theme-default` trae ahora
  vacías las variables `branding/*` en `etc/view.xml` y toma la marca desde
  `general/store_information/name` y el aviso del pie desde `design/footer/copyright` (con respaldo a
  `© <marca>`).

Detalles en [Notas de actualización](../upgrade/index.md#4-7).

### Añadido

- **module-cloudflare-turnstile**, **module-storefront** — paquete opcional con Cloudflare Turnstile como
  tipo de captcha (`turnstile`) del framework ReCaptcha de Magento, con autorización CSP dinámica para
  `https://challenges.cloudflare.com`, validación de `hostname` y `action` en `siteverify`, fallo cerrado
  ante timeouts, rechazo de las claves de prueba de Cloudflare y bloqueo en formularios del panel de
  administración. Consulta [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).
- **theme-base**, **storefront** — diccionarios de traducción `en_US` y `es_ES` en `theme-base`, y una
  compuerta de i18n en CI que falla cuando un diccionario va por detrás de las frases de `__()`, `$t()`,
  `translate="true"` o títulos de layout, cuando `es_ES.csv` se desfasa respecto a `en_US.csv`, o cuando
  componentes `.vue`/`.ts`/`.js` contienen textos de respaldo literales en inglés.

### Cambiado

- **module-modern-frontend**, **module-modern-frontend-cli** — fuera del modo `developer`, HMR solo se
  respeta cuando `system/default/mage_obsidian/hmr/enabled` está fijado en `app/etc/env.php` o
  `app/etc/config.php`; `mage-obsidian:frontend:hmr` y `mage-obsidian:frontend:dev` escriben
  `app/etc/env.php` en modo `default`, y en `production` HMR nunca se activa. `ConfigProvider`,
  `DevWorkflow` y `FrontendHmrCommand` actualizan sus constructores en consecuencia.
- **module-storefront** — reemplaza la constante exportada `ADDRESS_FIELD_LABELS` de
  `MageObsidian_Storefront::js/address` por `addressFieldDefaults()` para resolver las etiquetas por defecto
  mediante `i18n.$t()` al consultarlas, y traslada a los diccionarios el resto de respaldos de islas y
  scripts.
- **theme-default** — elimina los textos de marca de demostración de `etc/view.xml` (`branding/*` queda
  vacío por defecto) y recurre a `general/store_information/name` y `design/footer/copyright`.

### Corregido

- **mage-obsidian** — hace fallar el build de Vite cuando el `target` de un interceptor JS no es un
  identificador `Vendor_Module::path` de módulo `.js`/`.ts` (rechazando alias, rutas relativas, paquetes
  npm y archivos `.vue` en lugar de omitirlos con un aviso).
- **module-modern-frontend-twig** — conserva durante `3600` segundos (1 hora, frente a `300` s antes) los
  directorios retirados de plantillas Twig compiladas antes de que
  `mage_obsidian_twig_prune_compiled_templates` los pode, evitando recompilaciones durante despliegues
  graduales de más de cinco minutos.
- **module-wishlist** — `WishlistSection` inyecta `LoggerInterface` y registra en el log los fallos al
  resolver productos guardados en lugar de silenciarlos.

---

## 4.6.2 — 2026-12-16 { #4-6-2 }

Framework (`mage-obsidian` 4.6.2 y todos los paquetes del framework) y `theme-default` 4.6.2.

### Rendimiento

- **module-modern-frontend** — deduplica etiquetas externas `<script type="module" src="...">` vacías y
  repetidas en la respuesta HTML ensamblada, sin afectar la caché de bloques, los fragmentos ESI, los
  scripts inline ni el contenido dentro de `<template>`.
- **theme-default** — mueve el `<dialog id="mobile-menu">` del menú móvil nativo fuera de `<header>` hacia
  `before.body.end` (`obsidian.mobile_menu_dialog`), reduciendo el HTML inicial antes de `<main>` y de
  `#obsidian-header-end`.
- **theme-default** — recorta las fuentes variables `Bodoni Moda` y `JetBrains Mono` al eje `400–700`
  declarado y al conjunto de caracteres latinos EN/ES (`45,41` → `34,65 KiB`, −23,7 %).

---

## 4.6.1 — 2026-12-16 { #4-6-1 }

`theme-default` 4.6.1.

### Corregido

- **theme-default** — emite `<link rel="expect" href="#obsidian-header-end" blocking="render">` solo cuando
  `header_mode` es `native` y el layout incluye `header.container`, y añade `<span id="obsidian-header-end"
  hidden></span>` a `header-checkout.twig` para que el checkout, los overrides en modo `islands` y los
  layouts vacíos o de impresión no bloqueen el pintado esperando un ancla ausente.

---

## 4.6.0 — 2026-12-16 { #4-6-0 }

Framework, storefront y theme-default 4.6.0. Esta versión saca de Vue la cabecera, el minicarrito y los
contadores de datos privados, añade estrategias de isla que cargan Vue solo cuando se usa, muestra los
avisos dentro de los diálogos abiertos, y permite medir a visitantes reales y preparar antes las páginas
de listado.

!!! note "Cifras medidas en la tienda de referencia"
    En `theme-default` con `header_mode = native` en modo producción, la portada móvil transfiere 50,8 KB
    de JavaScript (frente a 139 KB en 4.5.0), realiza cero peticiones de Vue o Pinia antes de interactuar
    en portada, categoría, CMS, producto simple y carrito, y registra 0,0000 de CLS en la cabecera en
    recargas con caché caliente. Las cifras reales dependen del tema, los módulos y el contenido de cada
    tienda.

### Antes de actualizar

- **La cabecera por defecto ahora es HTML nativo.** Las tiendas que ya tenían datos de MageObsidian se
  mantienen en la cabecera de 4.5 mediante un data patch, pero comprueba
  `mage_obsidian/storefront/header_mode` después de `setup:upgrade`. Una tienda sin filas anteriores en
  `core_config_data` empieza en `native`.
- **Los overrides de tema de componentes Vue de la cabecera dejan de tener efecto en `native`.**
  `mage-obsidian:frontend:doctor` los enumera.
- **Actualiza el framework, el storefront y theme-default juntos.**

Detalles en la [guía de actualización de 4.5 a 4.6](../upgrade/4-5-to-4-6.md).

### Añadido

- **theme-default**, **module-storefront** — una cabecera nativa: paneles de navegación y de cuenta con
  `popover`, un menú móvil como `<dialog>` modal y contadores que no necesitan una isla Vue. Se elige con
  `mage_obsidian/storefront/header_mode`; la cabecera de 4.5 sigue disponible como `islands`. Navegador
  mínimo: Safari 17, con respaldos para las funciones más recientes. Consulta
  [Navegadores](../getting-started/requirements.md#browsers).
- **module-modern-frontend-cli** — `mage-obsidian:frontend:doctor` avisa de las tiendas con la cabecera
  `islands`, de los overrides de tema de componentes que la cabecera nativa no monta y de un
  `tsconfig.typecheck.json` versionado en un tema, y de un CSS crítico más antiguo que la hoja del tema.
- **mage-obsidian**, **module-modern-frontend** — estrategias de isla `idle`, `interaction` y
  `section:<name>`, `renderVueComponent()` y `render_vue` que aceptan el nombre de una estrategia, y un
  runtime de Vue que se carga con la primera isla que se monta. Consulta las
  [estrategias de isla](../guides/vue/islands.md#strategies).
- **module-checkout**, **theme-default** — un minicarrito que se abre como un `<dialog>` renderizado en el
  servidor con un esqueleto y rellena sus líneas con una isla en la primera interacción.
- **module-storefront**, **theme-default** — la búsqueda de la cabecera y el contenedor de toasts se cargan con
  la interacción o con el primer aviso, y las islas laterales del listado y el estimador de envío del carrito
  se cargan con una sección o una interacción.
- **module-modern-frontend** — un almacén neutro de secciones de cliente (`customer-sections`,
  `watchSections()`) y `derive()`, para que los scripts lean datos privados sin Vue ni Pinia. Consulta
  [Leer secciones sin Vue](../guides/vue/state.md#without-vue).
- **module-storefront**, **module-google-analytics**, **mage-obsidian** — LCP, INP y CLS de visitantes reales,
  opcionales, como el evento `analytics:web_vitals`, con consentimiento y tasa de muestreo, desactivados por
  defecto. Consulta [Métricas de visitantes reales](../guides/features/analytics.md#web-vitals).
- **module-storefront** — reglas de especulación por superficie: `listing_eager_cards` y
  `product_prerender`, y una cabecera `Clear-Site-Data` cuando cambia el contexto del visitante. Consulta
  [Especulación por superficie](../guides/features/performance.md#speculation-surface).
- **module-storefront**, **module-sales**, **theme-default** — los avisos generados mientras hay un diálogo
  modal abierto aparecen en la región `data-dialog-notices` del diálogo. Consulta
  [Avisos con un diálogo abierto](../guides/vue/events.md#dialog-notices).
- **module-modern-frontend-twig** — `adopt_fragment_styles()` adopta los estilos de los bloques ESI antes del primer pintado, y `hero_icon()` acepta un indicador `inline` que incrusta el icono. Consulta [Helpers de Twig](../reference/twig.md#funciones).
- **module-search**, **module-storefront** — los cambios de filtro, orden y paginación de un listado muestran la barra de progreso superior mientras cargan, y las tarjetas de producto pasan a su nuevo lugar con una animación que no bloquea. Consulta [Rendimiento](../guides/features/performance.md#runtime-network-dom-efficiency).

### Cambiado

- **module-modern-frontend-cli** — `mage-obsidian:frontend:critical-css` se ejecuta en modo `production`.
- **theme-default**, **module-storefront** — los contadores de la cabecera no llevan el atributo `hidden`: CSS oculta los vacíos y pinta el contador en caché desde el primer frame.
- **module-storefront** — el contenedor de toasts es un elemento `popover="manual"` en la capa superior.
- **module-storefront** — `listing_eager_cards` vale `2` por defecto, así que las páginas de listado precargan
  sus dos primeras tarjetas de producto.
- **module-storefront**, **module-catalog** — los marcadores de analítica y el beacon de vista de producto
  esperan a que se active una página prerenderizada.
- **module-storefront**, **module-catalog**, **module-checkout**, **module-customer** — sus scripts leen las secciones de cliente
  mediante el almacén neutro. `useCart()`, `useWishlist()`, `useCompare()` y `useCustomerData()` conservan sus
  firmas.

### Corregido

- **mage-obsidian** — el CSS crítico conserva las reglas de estado `:root[data-*]` (el selector de apariencia, el tema oscuro y las reglas de prepintado de autenticación y de contadores) que Beasties eliminaba del HTML estático.
- **module-storefront**, **theme-default** — la cabecera nativa mantiene quieto su primer pintado: sus estilos de navegación se adoptan antes del primer pintado, retiene el primer render con un ancla de fin donde el navegador lo admite, sus iconos van en línea y sus puntos de corte de desbordamiento se dimensionan en `em`, así que ya no se mueven cuando la fuente web reemplaza a la de respaldo. Consulta [Primer pintado](../guides/themes/components.es.md#header-first-paint).

---

## 4.5.0 — 2026-12-15 { #4-5-0 }

Framework, storefront y theme-default 4.5.0. Esta versión abre el checkout a pasarelas de pago y
extensiones, añade un bus de analítica neutral, da estilo a los correos de pedido y corrige precios,
fechas, retiro en tienda y manejo de sesiones.

### Antes de actualizar

- **Pueden desaparecer métodos de pago del checkout.** `withdraw_incompletable_methods` vale ahora `1`.
- **Las pasarelas que redirigen a una página externa deben autorizarse** en `RedirectPolicy`.
- **Actualiza el framework y el storefront a la vez.**

Detalles en la [guía de actualización de 4.4 a 4.5](../upgrade/4-4-to-4-5.md).

### Añadido

- **module-checkout** — descriptor de pago v2: scripts de pasarela con Subresource Integrity, cabeceras
  permitidas y alias de configuración, además de una página de handover por POST sin script inline. Los
  descriptores v1 siguen funcionando.
- **module-checkout** — API de extensión del checkout: `runQuoteMutation()`, un slot de revisión,
  `useCheckoutExtension()` y una región de detalles en la página de éxito.
- **module-storefront**, **module-google-analytics** — eventos tipados `analytics:*`, control de
  consentimiento y un paquete aparte para Google Analytics 4 y Google Ads.
- **module-storefront** — `feature()` en Twig, decoradores de imagen, contenedores de layout con nombres de
  Luma y líneas en el pie del minicarrito para extensiones.
- **module-customer**, **module-checkout** — atributos personalizados de cliente y dirección en los
  formularios de cuenta y en el checkout.
- **module-catalog**, **module-inventory-catalog** — una interfaz de mensajes de stock que no depende de MSI
  y un adaptador MSI opcional con umbrales por variante.
- **module-vault** — varios tipos de token por pasarela y datos de tarjeta de Payflow Pro.
- **theme-base**, **theme-default** — correos de pedido con estilo, mensajes de regalo, opciones de bundle
  agrupadas y la tienda de retiro.
- **module-inventory-in-store-pickup** — retiro sin dirección personal, un mapa de las tiendas y la tienda
  elegida recordada por carrito.
- **module-modern-frontend** — fallback regional de idioma (por ejemplo `es_MX` a `es_ES`), orígenes CDN en
  la Content Security Policy, handles de layout `mage_obsidian_*` e `isStoreObsidian()` para código REST,
  cron y correo.
- **module-modern-frontend** — `<covers>`, `<adopts>` y `<csp>` en el XML de compatibilidad, y una tabla de
  cobertura de módulos en `mage-obsidian:frontend:doctor`.
- **mage-obsidian** — `store()` lee la URL base, el código, el locale y el formato de moneda de la tienda;
  `swapRegion()` reemplaza un fragmento de página de forma segura.

### Cambiado

- **module-checkout** — los métodos que el storefront no puede completar se retiran por defecto.
- **module-checkout** — las redirecciones posteriores al pedido solo van a la tienda o a un host autorizado.
- **module-modern-frontend** — el CSS de las clases escritas en contenido CMS se compila por cron, cada
  minuto, en lugar de hacerlo al guardar.
- **module-modern-frontend-cli** — `frontend:dev`, `frontend:critical-css` y `frontend:hmr --enable` se
  niegan a ejecutarse en modo `production`.
- **module-modern-frontend** — generar el contrato no necesita base de datos, y un deploy con
  `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` falla si falta un archivo compilado.
- **storefront** — los textos de la interfaz usan las frases originales de Magento ("Place Order",
  "State/Province"), así que los paquetes de idioma estándar los traducen.
- **storefront** — carrito, checkout, pedidos y correos arman sus totales con las mismas filas.
- **storefront** — notificaciones, pasos del checkout y sugerencias de búsqueda accesibles (WCAG 2.2 AA).
- **module-wishlist**, **module-review**, **module-catalog** — un número fijo de consultas por sección.

### Obsoleto

- **module-storefront** — el código integrado de Google Analytics y Google Ads. Se elimina en 5.0.0; usa
  `module-google-analytics`.

### Corregido

- **module-customer** — el opt-in de Login as Customer se guarda. Las elecciones anteriores no se guardaron.
- **module-inventory-in-store-pickup** — la búsqueda de tiendas funciona con MSI.
- **module-storefront** — los precios usan los decimales de cada moneda (ninguno en CLP o JPY) y los precios
  fijos de opciones personalizadas se convierten a la moneda mostrada.
- **module-storefront** — Google recibe los eventos encolados antes de que cargue su librería. Las cifras de
  los informes pueden subir.
- **module-storefront** — un cupón se envía una sola vez con reCAPTCHA invisible, y un reto visible vacío
  muestra un error.
- **module-modern-frontend-twig** — las fechas guardadas se leen como UTC y se muestran en la zona horaria
  de la tienda; las entidades HTML ya no se escapan dos veces.
- **module-modern-frontend** — la cabecera Content Security Policy se mantiene por debajo de 8 KB, el tamaño
  a partir del cual Varnish respondía 503.
- **module-modern-frontend** — un tema hijo nunca sirve el bundle de su padre.
- **module-modern-frontend**, **module-checkout** — los datos privados se mantienen al día entre pestañas,
  con un dominio de cookie propio y tras iniciar sesión por un enlace; los visitantes anónimos ya no abren
  una sesión PHP.
- **module-storefront** — los selectores de tienda y moneda vuelven a la página en la que está el visitante.
- **module-gift-message**, **module-instant-purchase**, **module-sales** — los mensajes de regalo conservan
  sus extension attributes, Instant Purchase refresca el carrito y los pedidos `received` ocultan las
  acciones que Magento rechaza.
- **module-catalog** — el video de una variante se conserva al cambiar de opción.
- **module-modern-frontend** — los datos estructurados omiten ofertas con precio oculto o cero.
- **theme-base** — el diálogo de impresión espera a los estilos.

### Seguridad

- **module-checkout** — los scripts de pago, las redirecciones, los destinos de formulario y las cabeceras
  se comprueban contra listas explícitas.
- **mage-obsidian** — los fragmentos se analizan en un documento inerte, sin scripts ni manejadores de
  eventos; desaparece la dependencia `deepmerge`.
- **module-storefront** — las URL de cierre de sesión, tienda, moneda y checkout nunca se prerenderizan.
- **theme-base** — incluye `NOTICE` y los textos de las licencias OSL-3.0 y AFL-3.0.

---

## Framework 4.4.2 — 2026-12-12

### Corregido

- **js-package-utils**, **component-modern-frontend** — cada tema compila con su propia caché de Vite (`node_modules/.vite/<tema>`). Vite 8.4 rechaza un segundo build de un proyecto mientras otro está en curso, así que con 4.4.0 y 4.4.1 el build en paralelo de `theme-base` y `default` fallaba con "Found another Vite build process" y `setup:static-content:deploy` se detenía. Dos builds del mismo tema se siguen rechazando.

### Notas de actualización

Instala 4.4.2. En 4.4.0 o 4.4.1, define `MAGE_OBSIDIAN_BUILD_CONCURRENCY=1` para `setup:static-content:deploy` hasta que puedas actualizar.

---

## Framework 4.4.1 — 2026-12-12

### Cambiado

- **component-modern-frontend** — el harness de Vite requiere el motor `^4.4.0`, así que los builds reciben `getFsDenyList` y el almacén de secciones ligado a la sesión del 4.4.0 descrito abajo.

### Notas de actualización

Instala 4.4.1, no 4.4.0 sola. El harness de 4.4.0 importa `getFsDenyList` y `module-modern-frontend` 4.4.0 importa funciones de sesión que solo existen desde el motor 4.4.0, mientras su lockfile todavía instala el motor 4.3.0, así que un build del tema con él falla en el import.

El motor 4.4.0 se publicó el 2026-12-12 a las 15:36 UTC. Hasta el 2026-12-13 a las 15:36 UTC, pnpm 11 lo rechaza por `minimumReleaseAge`. Espera, o exime esa versión concreta durante la instalación:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.4.0"]' pnpm --prefix vite install
```

---

## Framework 4.4.0, storefront 4.4.0 y theme-default 4.3.0 — 2026-12-12 { #4-4-0 }

Una versión menor centrada en seguridad para el framework, el storefront y el tema por defecto, junto con TypeScript estricto en el motor de build, diccionarios `en_US`/`es_ES` completos en el storefront y personalización de marca del tema desde `etc/view.xml`.

### Seguridad

- **module-modern-frontend**: Hot Module Replacement pasa a su propia sección de configuración (`mage_obsidian_hmr`) protegida por el recurso ACL `MageObsidian_ModernFrontend::hmr`, separando el acceso a HMR de los ajustes generales del frontend. HMR sigue desactivado de forma forzosa en modo `production`.
- **module-modern-frontend**, **js-package-utils**: las secciones privadas guardadas en `localStorage` ahora caducan con la cookie de sesión (`web/cookie/cookie_lifetime`), cuando el marcador `mage-cache-sessid` desaparece o pertenece a otra sesión (inicio o cierre de sesión, o cierre del navegador) o cuando desaparece `private_content_version`. Tanto el almacén de secciones como el script de pre-pintado aplican las mismas reglas, y `SectionDataConfig` admite una lista de secciones que se guardan solo en `sessionStorage`.
- **module-modern-frontend**, **module-storefront**: se añade la directiva `v-html-safe` en las islas con una lista cerrada de elementos, clases y atributos `data-*` permitidos (evitando lecturas del prototipo), y se sustituyen las aserciones de tipo inseguras por decodificadores en tiempo de ejecución (`strictShape` descarta claves no declaradas del cliente y `num()` rechaza textos decimales que desbordan a `Infinity`).
- **module-modern-frontend**: `getHeroIcon` valida nombres de icono (kebab-case en minúsculas con `.svg` opcional), juegos (`solid`/`outline`, según lo que cada tamaño incluye en disco) y tamaños (`16`/`20`/`24`); ante un valor no válido devuelve una cadena vacía y registra una advertencia en lugar de interpolar valores sin validar o romper la página.
- **js-package-utils**, **component-modern-frontend**: el servidor de desarrollo de Vite deja de servir la raíz de Magento: `server.fs.allow` excluye las rutas que exponen la raíz de Magento y `server.fs.deny` bloquea `app/etc/**`, `var/**`, `pub/media/**`, `auth.json`, `.env*`, `*.sql`, `*.gz`, `**/.git/**`, archivos de claves o certificados, `.npmrc` y `.yarnrc.yml`. Se actualiza Vite a `8.4.2` y se corrigen los avisos de seguridad de `cross-spawn`, `minimatch`, `css-what` (mediante `beasties` `0.5.7`) y `vitest`.
- **module-modern-frontend-twig**: se eleva la restricción de `twig/twig` a `^3.31.1` para cubrir las correcciones de seguridad de autoescape y sandbox; se confina el cargador de plantillas a directorios de módulos y temas registrados (bloqueando lecturas relativas al directorio de trabajo y segmentos `..`); se corrigen `island_if` e `island_list` para escapar como HTML las entradas inseguras conservando intacto el marcado ya marcado como seguro.
- **module-checkout**: con `cacheable_shell` activo, solo los proveedores de configuración de pago declarados explícitamente como `storeScoped` por DI se guardan en el shell cacheado, evitando que datos de pago específicos de un cliente entren en la caché de página.
- **module-sales**, **theme-default**: la isla de cancelación de pedidos envía la solicitud a una acción JSON protegida por form key (`POST mageobsidian-sales/order/cancel`) que comprueba que el pedido pertenece al cliente con sesión iniciada y respeta las reglas de cancelación de Magento.
- **Protección CSRF en GraphQL**: bajo un tema MageObsidian, `/graphql` rechaza las peticiones `POST` cuyo `Content-Type` no sea `application/json` ni `application/graphql` (las integraciones que llamen a `/graphql` desde otro origen deben enviar `application/json`).
- **module-catalog**, **module-storefront**: los listados de categorías respetan ahora los permisos de catálogo; el endpoint anónimo de tarjetas vistas recientemente rechaza con HTTP 400 los IDs mal formados o las peticiones de más de veinte IDs sin construir layout y cachea las respuestas válidas por conjunto de productos; la navegación de listados y las tarjetas recientes solo aceptan peticiones al mismo origen; los scripts diferidos dejan de copiar atributos de evento en línea `on*`; los bloques `<style>` de Page Builder solo se autorizan por hash cuando todas sus reglas son generadas; el JSON de speculation rules codifica en hexadecimal los caracteres de marcado (`<`, `>`, `&`).
- **module-showcase**: una cookie de showcase que no sea cadena se trata como ausente, y los ajustes de caché y privacidad quedan fuera de las sobrescrituras de visitante.
- **theme-default**: las etiquetas de filtros activos de navegación por capas eliminan etiquetas HTML y pasan por el autoescape de Twig; los valores de swatch que no son URL de imagen quedan fuera del bloque `<style>` de la página de producto y tanto los selectores como las URL se escapan con `escape_css`; el JSON embebido en `<script type="application/json">` codifica en hexadecimal los caracteres de marcado; la sonda de almacenamiento local se carga ahora como módulo JS del tema con `script()` en lugar de un script en línea bloqueado por CSP (y se elimina la plantilla `print.twig` sin uso).

### Corregido

- **module-modern-frontend**, **js-package-utils**: el almacén de secciones vuelve a hidratarse cuando solo sobreviven las secciones guardadas en `sessionStorage`, en lugar de dar la página por actualizada sin secciones compartidas.
- **module-sales**, **theme-base**: las páginas de impresión de pedidos, facturas, envíos y notas de crédito vuelven a abrir el diálogo de impresión, con un script de módulo emitido por `SecureHtmlRenderer` en lugar de RequireJS.
- **module-checkout**, **theme-default**: el paso de revisión del checkout usa su propia frase, `Order review`, así que las traducciones ya no reutilizan la de las opiniones de productos.
- **module-modern-frontend-cli**: `mage-obsidian:i18n:collect` conserva enteras las frases de varias líneas y escribe los diccionarios ordenados por los bytes de cada frase.
- **module-modern-frontend**: se reemplaza la preference global sobre `Magento\Csp\Model\BlockCache` por un plugin activo solo bajo temas MageObsidian, evitando conflictos con otros módulos; el gestor de módulos resuelve el tema de forma diferida para responder correctamente cuando se emula otra tienda en el mismo proceso; el contrato del frontend y la hoja de estilos delta de CMS (junto con su estado) se escriben mediante archivos temporales únicos con renombrado atómico y el opcache del contrato solo se refresca cuando el archivo en disco cambió; la hoja delta de CMS responde `304 Not Modified` a validadores ETag débiles (`W/"…"`) y listados en `If-None-Match`; `WhitespaceCondenser` iguala las reglas de modo condensado de Vue, conservando espacios entre elementos en línea y manteniendo intactos `<pre>` y `<textarea>`.
- **js-package-utils**: leer una cookie con un escape `%` mal formado devuelve el valor sin decodificar en lugar de lanzar `URIError`; los interceptores JS leen ahora las exportaciones de forma estática sin ejecutar módulos en Node, rechazan archivos `.vue` y exportaciones inexistentes y hacen fallar el build en vez de omitir silenciosamente todos los interceptores.
- **module-modern-frontend-twig**: `@parent` se reescribe solo cuando es una cadena literal independiente dentro de {% raw %}`{{ }}` o `{% %}`{% endraw %} (nunca en comentarios, bloques `verbatim` ni texto plano), recurre a `view/base/templates` para objetivos de módulo y resuelve enlaces simbólicos antes de comparar rutas; la limpieza de plantillas compiladas conserva el build anterior junto al actual para despliegues escalonados; el parámetro del registrador de componentes en el constructor del cargador se mantiene opcional por compatibilidad.
- **module-search**, **module-wishlist**, **module-catalog**, **module-storefront**: se acotan la compuerta de fragmentos de búsqueda, el plugin de la sección de lista de deseos y el controlador de tarjetas recientes a temas MageObsidian para no alterar store views con otros temas; se regenera el form key cuando su cookie no se puede decodificar; se mantienen compatibles los constructores de `MenuTree` y `StoreScopedConfigProviders`; se corrigen los tokens RGB de `@theme` para Tailwind v4 en `theme-base` y se ajusta la restricción de `magento/framework` de `module-showcase` a `^103.0.7`.

### Cambiado

- **module-modern-frontend-twig**: se desactiva `auto_reload` de Twig en modo `production` para evitar llamadas `stat()` en cada renderizado sobre las plantillas compiladas.
- **module-sales**, **theme-default**: `CancelOrder` recibe ahora la prop `cancelUrl` apuntando a `mageobsidian-sales/order/cancel` (los temas que aún pasen `graphqlUrl` se redirigen a ese endpoint bajo su ruta base).
- **theme-default**: los textos de marca de la demo (nombre, subtítulo de cabecera, textos del pie y copyright) pasan a leerse desde variables `branding/*` de `Magento_Theme` en `etc/view.xml`, de modo que un tema hijo cambia de marca sobrescribiéndolas en su propio `view.xml`.
- **theme-base**: se activa `vue.runtimeOnly` en `theme.config.js` para igualar a `theme-default` y mantener compatibilidad con CSP estricta sin `'unsafe-eval'`; se mueve `mage-obsidian/module-search` a `require` y se añade `mage-obsidian/module-inventory-in-store-pickup` en `suggest`.
- **storefront**, **theme-default**: se incluyen diccionarios de traducción `en_US` y `es_ES` en todos los módulos del storefront, se completan las frases que faltaban en `es_ES` para `theme-default` y se pasan por `__()` las etiquetas de seguimiento de envío y la línea demo del pie del checkout.

### Mantenimiento

- **js-package-utils**, **component-modern-frontend**: se activa el modo `strict` de TypeScript y los errores tipados del contrato en el motor de build, se indexan los escaneos de módulos activos y se deduplican las directivas `@source` de CSS en el resolvedor, y se eliminan del arnés de Vite el plugin de depuración sin efecto, las dependencias sin uso y el permiso de compilación de `esbuild`.
- **framework**, **storefront**, **theme-default**: se añade `declare(strict_types=1)` en las clases PHP del core y de la CLI, se resuelve la salida del deploy mediante un proveedor consciente de la CLI, se declaran con precisión las dependencias directas en Composer y `module.xml` (incluido `module-modern-frontend-twig` en `theme-default` y en los módulos del storefront con plantillas Twig), se eliminan archivos de andamiaje sin uso en `theme-base` y se añade un runner de Vitest para los módulos JS de `theme-default`.
- **CI**: se fijan por SHA de commit las acciones de GitHub y los hooks de pre-commit, se restringen los permisos de los workflows, se protegen las publicaciones tras un entorno de release, se añade Dependabot y se amplía la matriz de CI a PHP 8.5, Node 24, las suites PHPUnit de todos los paquetes, PHPStan, PHPCS, `tsc` y `vue-tsc`.

### Notas de actualización

Consulta las [notas de actualización a 4.4](../upgrade/index.md#44) para el orden de publicación e instalación, `setup:di:compile`, `twig/twig ^3.31.1`, el nuevo recurso ACL de HMR, la caducidad de secciones privadas, los proveedores de pago con `cacheable_shell`, `CancelOrder`, el branding en `etc/view.xml` y los límites de archivos del servidor de desarrollo.

---

## Storefront 4.3.2 — 2026-11-10

Una corrección del checkout. El framework y theme-default no cambian, y no hace falta recompilar los temas.

### Corregido

- **module-checkout**: con los términos y condiciones activados (`checkout/options/enable_agreements`), un acuerdo manual aparecía en el checkout de una página como texto, sin su casilla, y **Place order** seguía habilitado. El servidor sigue exigiendo cada acuerdo manual, así que rechazaba todos los pedidos con "The order wasn't placed. First, agree to the terms and conditions, then try placing your order again." y el cliente no tenía cómo aceptarlos. Magento lee el modo del acuerdo de la base de datos como texto, y el checkout lo comparaba con un número. La casilla vuelve, y **Place order** la espera. El checkout de varias direcciones no estaba afectado.

### Notas de actualización

- Ejecuta `composer update mage-obsidian/*` y `bin/magento cache:flush`: la configuración del checkout forma parte de la página cacheada.

---

## Storefront 4.3.1 — 2026-11-09

Correcciones de seguridad. El framework y theme-default no cambian, y no hace falta recompilar los temas.

### Corregido

- **module-checkout**, **module-wishlist**: la caché de página podía guardar las páginas que editan un ítem del carrito (`checkout/cart/configure`) y uno de la wish list (`wishlist/index/configure`). Muestran las opciones, el texto y la cantidad que eligió un cliente, así que a un segundo visitante que pidiera la misma URL se le podían servir. Las dos páginas dejan de ser cacheables, sea cual sea la configuración de Varnish o Fastly.
- **module-send-friend**: el formulario "Enviar a un amigo" era cacheable, y rellena el remitente con el nombre y el email del cliente con sesión iniciada. Deja de ser cacheable, como en el layout del propio Magento.
- **module-search**, **module-checkout**, **module-customer**, **module-catalog**: cinco parámetros de la petición respondían con un error 500, sin iniciar sesión, cuando llegaban como array, por ejemplo `?obsidian_fragment[]=1`: `obsidian_fragment` y `obsidian_data` en los listados, `obsidian_shell` en el checkout, `referer` en las páginas de inicio de sesión y de creación de cuenta, e `ids` en el endpoint de productos vistos recientemente. Un array se trata ahora como si el parámetro no estuviera.

### Notas de actualización

- Ejecuta `composer update mage-obsidian/*` y `bin/magento cache:flush`.
- Purga de Varnish o Fastly las páginas de edición de ítems del carrito y de la wish list y las de "Enviar a un amigo" que ya tenga guardadas: una copia guardada antes de actualizar se sirve hasta que expira.

---

## Framework 4.3.0 y storefront 4.3.0 — 2026-11-02 { #4-3-0 }

**Bajo un tema MageObsidian, la política de seguridad de contenido del storefront pasa a enforce, con la política recomendada de MageObsidian encima: un script en línea escrito a mano, un atributo `on*=` en el marcado o un `eval` dejan de ejecutarse. Revisa el storefront en staging antes de actualizar. Para conservar el comportamiento anterior, un módulo desactiva la política recomendada por DI: `MageObsidian\ModernFrontend\Service\Csp\RecommendedPolicy`, con el argumento `enabled` en `false`.**

### Añadido

- **module-modern-frontend**: una [política recomendada](../guides/features/content-security-policy.es.md#la-politica-recomendada), activa por defecto: modo enforce, sin `'unsafe-eval'`, sin `'unsafe-inline'` en `script-src`, `style-src` ni `default-src`, y con `base-uri 'self'` y `object-src 'none'`. Se aplica sobre la política final, incluido lo que añaden los módulos durante el render, y sigue en report-only mientras el servidor de desarrollo de Vite está activo. Ningún ajuste del panel la desactiva.
- **module-modern-frontend**: en una respuesta que la caché de página puede guardar, los scripts en línea se autorizan por el sha256 de su contenido en lugar de un nonce. Con Varnish o Fastly, una página cacheada ya no comparte un mismo nonce con todos los visitantes. Los módulos de terceros que emiten sus scripts con `SecureHtmlRenderer` quedan cubiertos sin cambios.
- **module-modern-frontend**: la caché de página integrada de Magento guarda, con cada entrada, las autorizaciones que la página recogió al renderizarse, y las restituye en cada acierto. Una página servida desde ella ya no bloquea sus propios scripts.

### Cambiado

- **module-modern-frontend**: la configuración del runtime (traducciones, datos de secciones, flags de UX, base de iconos, pre-pintado, prefetch de secciones) viaja en bloques de datos `<script type="application/json" data-mage-obsidian-config="…">` en lugar de scripts en línea que fijan `window.__MAGE_OBSIDIAN_*__`. El navegador no los ejecuta, así que la política no tiene nada que autorizar. El esquema del contrato pasa a 1.2.0.
- **module-modern-frontend**: el checkout y el paso de facturación multidirección dejan de permitir estilos en línea. Los estilos que el storefront emite allí se autorizan por hash. Un módulo que necesite la excepción declara la página por DI; ninguna configuración de la tienda permite estilos en línea en una página que el código no declaró.
- **module-storefront**: el botón para mostrar la contraseña lee sus iconos con `readPageConfig()`.

### Corregido

- **module-modern-frontend**: una página servida desde la caché de página integrada de Magento salía con la política por defecto de la plataforma (report-only, con `'unsafe-inline'`) en lugar de la de MageObsidian. En un acierto de la caché Magento no carga ningún tema, así que el detector de tema respondía "no es un tema MageObsidian". Ahora, cuando todavía no se cargó ningún tema en el storefront, el detector usa el tema configurado para la store view. La política estricta de inline de 4.1.3 tenía el mismo hueco.

### Notas de actualización

- Actualiza el framework y el storefront juntos, y recompila todos los temas. Composer lo exige: `module-modern-frontend` 4.3 entra en conflicto con las versiones de `module-storefront` y `component-modern-frontend` anteriores a 4.3. El harness de 4.3 instala el motor 4.2.0, el primero que lee el contrato 1.2.0. Un motor anterior en `vite/` hace fallar la compilación con *Schema version mismatch*, a propósito: un tema compilado con él renderizaría páginas sin traducciones ni datos de secciones.
- Después de desplegar, ejecuta `bin/magento cache:clean full_page block_html` y purga Varnish o Fastly. Las páginas y bloques cacheados antes de actualizar llevan un nonce en su HTML. Con la caché de página integrada, las entradas guardadas antes de actualizar se renderizan de nuevo solas.
- Haz un pedido de prueba con cada medio de pago que usa la tienda. Un medio de pago que inyecta su propio elemento `<style>` queda bloqueado; la sección de [páginas de pago](../guides/features/content-security-policy.es.md#paginas-de-pago) explica las opciones.
- El código que lee `window.__MAGE_OBSIDIAN_*__` sigue encontrándolos una vez que el runtime arrancó. El código que corre antes lee el bloque de datos con `readPageConfig()`.
- Una tienda que había puesto report-only a propósito pasa a enforce con esta versión. Desactivar la política recomendada por DI devuelve el modo que pide su configuración.
- Para volver atrás, vuelve a la versión anterior y ejecuta `bin/magento cache:clean full_page`.

---

## Framework 4.2.0 — 2026-11-02

Solo el motor. Prepara el runtime para los bloques de datos de 4.3.0 y no cambia nada en una tienda que se quede en esta versión.

### Añadido

- **js-package-utils**: `mage-obsidian/runtime/pageConfig.ts`, con `readPageConfig()`, para leer la configuración que el servidor entrega al runtime. Lee el bloque de datos `data-mage-obsidian-config` y, en un servidor de antes de los bloques, vuelve a `window.__MAGE_OBSIDIAN_*__`.
- **js-package-utils**: el motor de compilación acepta el contrato 1.2.0.

### Notas de actualización

No hay nada que hacer. Los paquetes PHP son los de 4.1.4, salvo el número de versión.

---

## Framework 4.1.4 — 2026-10-25

### Corregido

- **module-modern-frontend** — en Magento Open Source 2.4.7 sin parches, todas las páginas del storefront salían con el body vacío: sin cabecera, contenido ni pie. Desde 4.1.0 el framework le pedía a Magento su lista de páginas de pago mediante una clase que `magento/module-csp` solo trae desde un parche posterior de 2.4.7, y la página no se podía construir sin ella. El framework lee ahora esa lista de Magento cuando Magento la tiene, como antes, y si no usa la suya: el checkout, la confirmación del pedido y el paso de facturación con varias direcciones. Los scripts de esas páginas conservan sus hashes de integridad de subrecurso en los dos casos.

### Notas de actualización

No cambia nada en Magento 2.4.8 o posterior, en Mage-OS ni en un 2.4.7 con parches. En una tienda 2.4.7, corre `bin/magento setup:di:compile` después de actualizar, como con cualquier release del framework.

---

## Framework 4.1.3 y storefront 4.2.1 — 2026-10-25

En una tienda cuyas store views usan temas distintos, MageObsidian actúa ahora solo en las store views cuyo tema es un tema MageObsidian. Una store view con cualquier otro tema recibe el comportamiento propio de Magento, como si MageObsidian no estuviera instalado. Las store views con un tema MageObsidian no cambian.

### Cambiado

- **module-modern-frontend** — la Content Security Policy estricta, en la que un script o un estilo inline solo corre con un nonce o un hash, se aplica durante la petición y solo bajo un tema MageObsidian. `config.xml` ya no fija `csp/policies/storefront/scripts/inline` ni `csp/policies/storefront/styles/inline`. El checkout y el paso de facturación con varias direcciones conservan los estilos inline, como antes, salvo que la tienda haya configurado esas páginas por su cuenta.

### Corregido

- **Widgets** (`module-catalog`, `module-sales`) — bajo otro tema, los widgets de lista de productos, productos nuevos, vistos recientemente, comparados recientemente y pedidos y devoluciones conservan las plantillas de Magento. Antes pasaban a plantillas que solo tiene un tema MageObsidian y salían vacíos.
- **Contenido CMS** (`module-storefront`) — bajo otro tema, las páginas y los bloques ya no se envuelven en `div.cms-content`, y el contenido de Page Builder sale del filtro tal como lo escribió Magento: sin estilos entregados para calcular su hash, sin dimensiones de imagen añadidas y sin scripts de comportamiento. Eso incluye los correos que envían esas store views.
- **Metadatos del head** (`module-storefront`) — bajo otro tema, no se deriva la meta descripción, no se amplía `robots` y no se añaden metadatos sociales.
- **Showcase** (`module-showcase`) — un perfil de demo que un visitante trae de otra store view del mismo dominio no cambia nada bajo otro tema: ni sobrescritura de configuración, ni variación de caché, ni telemetría.

### Notas de actualización

Solo una tienda con alguna store view en un tema que no es MageObsidian nota la diferencia. En esas store views, después del siguiente `cache:flush`:

- los widgets, el contenido CMS y el `<head>` se renderizan como los renderiza Magento;
- la Content Security Policy es la que producen Magento y la configuración propia de la tienda. Para que esas store views sigan tan estrictas como antes, fija `csp/policies/storefront/scripts/inline` y `csp/policies/storefront/styles/inline` en `0` para su sitio web. `config:set` rechaza estas rutas, porque `Magento_Csp` no las declara en `system.xml`; escríbelas en la sección `system` de `app/etc/env.php` o de `app/etc/config.php`.

Una store view cuenta como store view MageObsidian cuando su tema figura en el contrato. Un tema que hereda de `MageObsidian/default` tiene que traer su propio [`etc/mage_obsidian_compatibility.xml`](../reference/contract.md#etcmage_obsidian_compatibilityxml); heredar no alcanza. Para comprobarlo:

```bash
bin/magento mage-obsidian:frontend:config --show --themes
bin/magento mage-obsidian:frontend:doctor
```

El primero lista los temas del contrato. En el segundo, un aviso *Contract drift* significa que el contrato es anterior a los temas habilitados; `bin/magento mage-obsidian:frontend:config --generate` lo regenera, y también lo hace cada despliegue de contenido estático.

---

## Framework 4.1.2 — 2026-10-15

### Corregido

- **module-modern-frontend** — un bloque en caché guarda solo los hashes de Content Security Policy de los estilos y scripts inline que renderizó él mismo, incluidos los de sus hijos. La caché de bloques de Magento guardaba todos los hashes recogidos en la petición hasta ese bloque y los restauraba en cada acierto, así que en un listado con navegación por capas la lista de `style-src` crecía con cada combinación de filtros visitada, hasta que la cabecera de la respuesta superaba el buffer del servidor web y la página respondía 502.

### Notas de actualización

La corrección reemplaza `Magento\Csp\Model\BlockCache` mediante una preference. Si otro módulo también declara una preference para esa clase, solo se aplica una de las dos.

Los bloques cacheados antes de actualizar conservan los hashes que acumularon. Limpia la caché de bloques una vez después del deploy:

```bash
bin/magento cache:clean block_html
```

---

## Storefront 4.2.0 y theme-default 4.2.0 — 2026-10-15

`theme-default` 4.2.0 requiere storefront `^4.2`: su página de producto depende de estilos que trae `module-storefront` 4.2.0. Actualízalos juntos.

### Añadido

- **Botones de comparar y de lista de deseos** (`module-storefront`) — muestran el progreso mientras corre la petición: un anillo alrededor de los botones redondos de las tarjetas y un indicador en lugar del icono en los botones anchos. Con movimiento reducido, el indicador queda quieto.
- **Página de producto** (`theme-default`) — lista de deseos y comparar son dos botones lado a lado bajo agregar al carrito, y dicen "Quitar de la lista de deseos" y "Quitar de comparar" cuando el producto ya está en la lista. Los enlaces de alerta de precio, alerta de stock y enviar a un amigo forman una lista aparte.
- **Página de comparar** (`theme-default`) — cada producto muestra su imagen con un botón para quitarlo encima, luego agregar al carrito o elegir opciones, y la lista de deseos como icono.

### Corregido

- **Listados** (`module-storefront`) — en las tarjetas que un filtro, un orden o un cambio de página traen, los botones de comparar y de lista de deseos indican si el producto ya está en la lista. Antes aparecían sin marcar, y al pulsarlos se quitaba el producto.
- **Catálogo** (`module-catalog`) — el botón redondo de comparar de un producto comparado se rellena con el color de acento y mantiene visible su icono.
- **Formularios** (`module-storefront`) — los selects dibujan su propia flecha con espacio respecto del borde, y el texto seleccionado ya no choca con ella.
- **Lista de deseos** (`theme-default`, `module-wishlist`) — quitar y editar van sobre la imagen como iconos, cantidad y agregar al carrito comparten una fila que se ajusta en tarjetas estrechas, y el campo de nota es compacto.
- **Cabecera** (`theme-default`) — la barra fija vuelve a desenfocar la página que se desplaza por debajo. Desde 4.1.0 el contenido se veía nítido a través de ella, porque el nombre que la cabecera lleva para las transiciones entre páginas impedía que el desenfoque alcanzara la página; ahora lo lleva solo mientras corre una transición.
- **Búsqueda** (`theme-default`) — los términos de búsqueda relacionados ya no quedan entre dos líneas.

### Notas de actualización

Regenera el critical CSS después de actualizar. La copia inline conserva la regla de cabecera de 4.1.0, y con ella la cabecera sigue sin desenfoque hasta que se regenera:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle=catalog_category_view
```

Repítelo para cada handle para el que generas critical CSS; consulta [Generar el critical CSS](../guides/features/performance.md#generar-el-critical-css).

---

## Framework 4.1.1 — 2026-10-13

### Cambiado

- **component-modern-frontend** — el harness de Vite requiere el motor `^4.1.0`, así que los builds reciben los cambios del motor 4.1.0 descritos abajo.

### Notas de actualización

Instala 4.1.1, no 4.1.0 sola. Los scripts que trae `module-modern-frontend` 4.1.0 importan módulos del runtime que solo existen desde el motor 4.1.0, y el harness de 4.1.0 todavía instala el motor 4.0.1, así que un build del tema con él falla en el import.

El motor 4.1.0 se publicó el 2026-10-13 a las 13:38 UTC. Hasta el 2026-10-14 a las 13:38 UTC, pnpm 11 lo rechaza por `minimumReleaseAge`. Espera, o exime esa versión concreta durante la instalación:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.1.0"]' pnpm install --frozen-lockfile
```

---

## Framework 4.1.0 — 2026-10-13

### Añadido

- **js-package-utils** (`mage-obsidian` en npm) — el build escribe un hash `sha384` en `integrity` para cada chunk del manifest de Vite.
- **module-modern-frontend** — en el checkout, la confirmación del pedido y el paso de facturación del checkout con varias direcciones, los scripts de módulo, los enlaces `modulepreload` y el import map llevan `integrity` y `crossorigin`. Consulta [Subresource Integrity en las páginas de pago](../getting-started/deploy.md#subresource-integrity-en-las-paginas-de-pago).
- **module-modern-frontend** — `setup:static-content:deploy` compara cada script publicado con su hash del manifest y avisa de los que difieren, porque los navegadores se negarían a ejecutarlos en las páginas de pago; con `MAGE_OBSIDIAN_STRICT_DEPLOY=1` hace fallar el deploy.
- **js-package-utils** — las cookies que escribe el runtime del escaparate usan la ruta, el dominio, la duración y la marca `Secure` que publica la tienda, en lugar de valores fijos.

### Corregido

- **js-package-utils**, **module-modern-frontend** — las secciones privadas en caché quedan ligadas al sitio web, la vista de tienda y la moneda que las produjeron. Una caché de otro ámbito, o guardada antes de que existiera esa separación, se descarta en vez de mostrarse.
- **js-package-utils** — borrar una cookie también borra su variante de solo host, y la cookie que marca la sesión sigue siendo de solo host.
- **module-modern-frontend**, **module-modern-frontend-twig** — cuando el `style-src` de la página permite estilos inline, la etiqueta Twig `style` y el CSS crítico se entregan desde un script con nonce que los adopta como hoja de estilos.
- **module-modern-frontend-twig** — el filtro `number` devuelve sin cambios un valor que no es numérico, en vez de formatearlo.
- **js-package-utils** — un tema sin `web/theme.config.js` se construye como si tuviera uno vacío y hereda los valores de sus padres. Hasta 4.0.2 el build se detenía con `Cannot read properties of null (reading 'ignoredCssFromModules')`.

### Notas de actualización

Reemplazada por 4.1.1; consulta la entrada anterior.

---

## Storefront 4.1.0 y theme-default 4.1.0 — 2026-10-13

Los paquetes de la storefront requieren el framework `^4.1`, y `theme-default` requiere la storefront `^4.1`. Actualízalos juntos.

### Añadido

- **Configuración de la tienda respetada** — los atributos de cliente, los campos de dirección y la política de contraseñas configurados, en los formularios de cuenta y de checkout; la configuración de visualización de impuestos en los precios del carrito, del checkout y del producto; los límites del mini carrito y la redirección al carrito; los contadores de la navegación por capas, la longitud de búsqueda, los destinatarios de «enviar a un amigo» y otros límites del catálogo; se ocultan los enlaces a funciones que la tienda desactivó.
- **Checkout y carrito** — direcciones de facturación guardadas, instrucciones de pago offline y número de orden de compra, mensajes de validación del carrito y de sus líneas, carrito paginado, ventas cruzadas que se añaden a la bolsa, a la lista de deseos y a la comparación, un punto de extensión para renderizar transportistas, e impresión, descargas y la oferta de cuenta en la página de éxito.
- **Retiro en tienda** — paquete nuevo `module-inventory-in-store-pickup`: un selector del método de entrega y un buscador de puntos de retiro sobre los endpoints de retiro de MSI. Consulta [Retiro en tienda](../guides/modules/in-store-pickup.md).
- **CAPTCHA y reCAPTCHA** — el CAPTCHA de inicio de sesión cuando los intentos fallidos lo exigen, y reCAPTCHA en el formulario de cupón del carrito y en el de compartir la lista de deseos.
- **Catálogo** — muestras de configurables en las tarjetas del listado, con la variante completa con precio y añadida desde la tarjeta; la imagen de la categoría; precios por cantidad, incrementos de cantidad y stock en la página de producto; una fachada que carga los videos de proveedores al hacer clic; sugerencias de búsqueda; visitas a productos y términos de búsqueda registrados desde páginas en caché; widgets de productos nuevos, vistos y comparados recientemente.
- **Cuenta y ventas** — opciones, valoraciones, notas y cambios de cantidad guardados en la lista de deseos; comentarios, estado, impresión, volver a pedir y seguimiento en los documentos del pedido; líneas de bundle, descargables e impuestos fijos en los correos del pedido; la barra lateral de pedidos recientes y el widget de pedidos y devoluciones.
- **Estructura del escaparate** — selector de grupo de tiendas, logo configurado, mensaje de bienvenida y copyright; barras laterales de comparación y lista de deseos; accesos a la cuenta en el menú móvil; etiquetas de Google Ads y registro de conversiones; descubrimiento y enlaces de feeds RSS; baja de las alertas de stock desde el enlace del correo; filas de Page Builder a todo el ancho; el saludo del carrito persistente con «¿no eres tú?».
- **Seguridad** — los scripts propios del escaparate llevan Subresource Integrity en las páginas de pago, con el framework 4.1.

### Corregido

- **Checkout** — a un invitado cuyo email ya tiene cuenta se le ofrece iniciar sesión y puede seguir como invitado, como en Luma. Antes se bloqueaba.
- **Lista de deseos** — al compartir se envía la lista que se está viendo, no la predeterminada.
- **Catálogo** — las tarjetas de producto de una misma fila tienen la misma altura, con sus acciones alineadas abajo.
- **Cabecera** — la barra principal queda fija arriba al hacer scroll.
- **Páginas en caché** — la configuración del sitio publica la vista de tienda y la moneda, así que no se muestran secciones en caché de otra vista de tienda o moneda.

---

## Framework 4.0.2 — 2026-10-07

### Cambiado

- **component-modern-frontend** — el harness de Vite requiere el motor `^4.0.1` y Vue `^3.5.42`. Los builds reciben ahora las dos correcciones del motor 4.0.1: un tema hijo hereda los valores del `theme.config.js` de sus padres, y las fuentes CSS de los ancestros se detienen en `includeCssSourceFromParentThemes: false`.

### Seguridad

- **component-modern-frontend** — el lockfile del harness resuelve `@vue/server-renderer` 3.5.43, `source-map-js` 1.2.2 y `brace-expansion` 2.1.7, que cierran los avisos abiertos contra el harness.

### Notas de actualización

Ejecuta `composer update 'mage-obsidian/*'` y después `pnpm install` en `vite/`. `mage-obsidian` 4.0.2 en npm lleva el mismo código de motor que 4.0.1; solo cambiaron sus herramientas de desarrollo.

---

## Framework 4.0.1 — 2026-10-06

### Corregido

- **js-package-utils** (`mage-obsidian` en npm) — un tema hijo hereda los valores del `theme.config.js` de sus padres. Los valores por defecto se aplican después de la combinación, así que un `vue.runtimeOnly: true` o un `ignoredCssFromModules: "all"` del padre ya no se reinicia en el hijo.
- **js-package-utils** — las fuentes CSS de los temas ancestros se detienen en el ancestro más cercano que declara `includeCssSourceFromParentThemes: false`, en lugar de llegar siempre hasta el tema raíz.
- **module-modern-frontend** — un contrato regenerado con `mage-obsidian:frontend:config --generate` tiene efecto sin recargar PHP-FPM, también con `opcache.validate_timestamps=0`.
- **module-modern-frontend-cli** — `mage-obsidian:generate:theme` escribe `includeCssSourceFromParentThemes`, la clave que lee el motor, en lugar de `includeParentThemes`, que nada leía.

### Notas de actualización

`^4.0` ya resuelve los paquetes PHP a 4.0.1. El harness de Vite todavía instala el motor 3.2, así que las dos correcciones del motor llegan a un build cuando el harness pase a requerir el motor 4.0.1.

---

## Storefront 4.0.1 — 2026-10-06

### Corregido

- **theme-base** — nueve plantillas fallaban con un error fatal en PHP 8.3 y 8.4, porque la cabecera de licencia estaba en un bloque PHP cerrado antes de `declare(strict_types=1)`.
- **theme-base** — `root.phtml` leía `$headAssets`, que Magento 2.4.7 nunca asigna, así que todas las páginas devolvían HTTP 500 en 2.4.7.

### Notas de actualización

No hay nada que hacer: `^4.0` ya resuelve a 4.0.1.

---

## 4.0.0 — 2026-10-06 { #4-0-0 }

### Destacados

- **Estable.** 4.0.0 es la primera versión estable de la era monorepo.
- **Dos trenes de versiones.** El framework y el storefront publican cada uno todos sus paquetes bajo una misma versión.
- **Monorepos.** El framework y el storefront viven ahora en un repositorio cada uno.

### Notas de actualización

Consulta la [guía de actualización de 3.x a 4.0](../upgrade/3-to-4.md).

### Obsoleto

Nada.

### Mapa de versiones

Última versión de cada paquete antes de 4.0 y la versión 4.0.0.

| Paquete | Última antes de 4.0 | 4.0.0 |
|---|---|---|
| mage-obsidian/module-modern-frontend | 2.22.0 | 4.0.0 |
| mage-obsidian/module-modern-frontend-cli | 2.9.0 | 4.0.0 |
| mage-obsidian/module-modern-frontend-twig | 2.7.1 | 4.0.0 |
| mage-obsidian/component-modern-frontend | 2.7.0 | 4.0.0 |
| mage-obsidian (npm) | 3.2.0 | 4.0.0 |
| mage-obsidian/module-catalog | 3.12.0 | 4.0.0 |
| mage-obsidian/module-catalog-search | 2.2.0 | 4.0.0 |
| mage-obsidian/module-checkout | 3.12.1 | 4.0.0 |
| mage-obsidian/module-customer | 2.4.1 | 4.0.0 |
| mage-obsidian/module-downloadable | 2.2.0 | 4.0.0 |
| mage-obsidian/module-gift-message | 2.2.0 | 4.0.0 |
| mage-obsidian/module-instant-purchase | 2.2.0 | 4.0.0 |
| mage-obsidian/module-multishipping | 2.1.0 | 4.0.0 |
| mage-obsidian/module-persistent | 2.1.0 | 4.0.0 |
| mage-obsidian/module-product-alert | 2.1.0 | 4.0.0 |
| mage-obsidian/module-review | 2.3.0 | 4.0.0 |
| mage-obsidian/module-sales | 2.4.0 | 4.0.0 |
| mage-obsidian/module-search | 1.3.0 | 4.0.0 |
| mage-obsidian/module-send-friend | 2.2.0 | 4.0.0 |
| mage-obsidian/module-showcase | 1.5.0 | 4.0.0 |
| mage-obsidian/module-storefront | 3.23.0 | 4.0.0 |
| mage-obsidian/module-vault | 2.3.0 | 4.0.0 |
| mage-obsidian/module-wishlist | 2.3.0 | 4.0.0 |
| mage-obsidian/theme-base | 3.13.1 | 4.0.0 |
| mage-obsidian/theme-default | 3.21.3 | 4.0.0 |

---

## Antes de 4.0

!!! note "Dónde empieza esto"
    Todo el stack se etiquetó como `2.0.0` a la vez el **22 de junio de 2026**, y ahí empieza este
    registro. Lo anterior queda fuera de la línea actual.

---

## Septiembre 2026 { #2026-09 }

### Navegación sin frames en blanco

Seguir un enlace dentro de la tienda ya no muestra una pantalla en blanco ni una cabecera sobre un
cuerpo vacío en un teléfono lento. La página anterior se mantiene en pantalla hasta que la siguiente
analizó su contenido principal, y una barra de progreso fina y un anuncio para lectores de pantalla
confirman el clic en el acto. Las primeras visitas, las llegadas desde otros sitios y las recargas
siguen pintando de forma progresiva, así que las métricas de primera carga no cambian. Ver
[Continuidad de navegación](../guides/themes/navigation.md).

- **module-storefront** 3.23.0 — retiene la página anterior hasta que la siguiente tiene su
  contenido principal (`mage_obsidian/navigation/retain`, activado por defecto); indicador de
  progreso al hacer clic; requiere el núcleo ^2.22
- **module-modern-frontend** 2.22.0 — los scripts que se incrustan en el head se imprimen sin la
  cabecera de licencia de su archivo (`RuntimeScriptReader`)
- **module-modern-frontend-twig** 2.7.1 — `inline_view_file` quita la cabecera de licencia del
  archivo que incrusta
- **theme-default** 3.21.3 — traducción del anuncio de progreso

### Builds sin base de datos

Una tienda ahora puede construir MageObsidian en una fase sin base de datos y en otra ruta raíz, y
desplegar el resultado después: el modelo de Adobe Commerce Cloud y de cualquier pipeline que
entrega un artefacto. El deploy estático regenera el contrato del frontend desde el filesystem, con
rutas relativas a la raíz de Magento, y el build de Vite se puede saltar, comprueba que puede
escribir antes de vaciar nada y respeta las exclusiones de temas. Ver
[Adobe Commerce](../getting-started/adobe-commerce.md#build-sin-base-de-datos).

- **mage-obsidian** 3.2.0 — resolver las rutas del contrato contra la raíz de Magento; aceptar el
  schema 1.1.0; `MAGE_OBSIDIAN_BUILD_CONCURRENCY`
- **component-modern-frontend** 2.7.0 — requerir el motor ^3.2.0
- **module-modern-frontend** 2.21.0 — temas leídos del filesystem; contrato regenerado en el deploy
  estático con rutas relativas a la raíz (schema 1.1.0); `MAGE_OBSIDIAN_SKIP_VITE_BUILD`,
  comprobación de escritura y exclusiones de temas en el build de Vite; critical CSS leído de
  `web/critical/`; estado de la baseline CMS por tema
- **module-modern-frontend-cli** 2.9.0 — critical CSS escrito en `<tema>/web/critical/` con URLs
  de fuentes relativas, que el core resuelve para la tienda que lo sirve; fila de baseline CMS en
  el doctor; requiere core ^2.21

**Al actualizar:** regenera el critical CSS de cada tema; el archivo viejo en
`web/generated/critical/` desaparece con el siguiente build de Vite.

### Checkout de invitado que pide iniciar sesión, y mensajes que se repiten

Con un producto descargable en el carrito, Magento rechaza por defecto el checkout de invitado. En el
nativo, los botones de checkout le piden al invitado que inicie sesión; los nuestros navegaban a
`/checkout`, que rebotaba al carrito, y el mensaje "Guest checkout is disabled." solo salía la primera
vez. Ahora los botones llevan al invitado a iniciar sesión con un `referer` de vuelta al checkout, la
página de login lo devuelve ahí, y un mensaje de sesión que el servidor vuelve a enviar siempre se
muestra.

- **module-checkout** 3.12.1 — los botones de checkout del carrito y del minicart llevan al invitado a
  iniciar sesión cuando el carrito no admite invitados
- **module-customer** 2.4.1 — un inicio de sesión que trae `referer` vuelve a él
- **module-storefront** 3.22.1 — mostrar un mensaje de sesión repetido cuando su cookie se borró
- **theme-default** 3.21.2 — pasar la URL de login a los botones de checkout

### Instalaciones que funcionan fuera de nuestro entorno

Arreglos que salieron al instalar el stack en una tienda que no se construyó con él: valores por
defecto que solo servían en nuestro entorno, chequeos que tumbaban un deploy sano y una política que
bloqueaba las páginas de pago.

**Una instalación nueva sirve los assets construidos.** `module-modern-frontend` venía con el HMR
encendido, y Magento solo anula ese flag en modo production, así que una tienda nueva en el modo
por defecto le pedía cada asset a un dev server de Vite que no estaba corriendo: todos devolvían
404 y ninguna isla montaba. Ahora el HMR viene **apagado por defecto** y se activa a propósito.
`mage-obsidian:frontend:hmr --enable` y `mage-obsidian:frontend:dev --up` lo siguen encendiendo.
Si usas el dev server y nunca guardaste el flag, corre `bin/magento mage-obsidian:frontend:hmr
--enable` una vez después de actualizar; el doctor avisa "HMR disabled" hasta que lo hagas.

**El doctor informa la cobertura de Adobe Commerce.** En una instalación de Adobe Commerce,
`mage-obsidian:frontend:doctor` añade una sección con las familias de storefront exclusivas de
Commerce, los módulos de Commerce detrás de cada una y si un módulo de MageObsidian la cubre.

**El build de producción ya no pide ajustes del dev server.** `mage-obsidian` 3.1.0 valida las
variables del dev server solo con `--dev-server`, y solo `VITE_SERVER_HOST` y `VITE_SERVER_PORT` son
obligatorias. Sin terminal nunca pregunta. Antes, un build sin `vite/.env` abría un prompt, salía con
1 y abortaba `setup:static-content:deploy` en cualquier CI.

**Se requiere PHP 8.3.** Todos los módulos Magento de MageObsidian declaran `"php": ">=8.3"`, y
`module-modern-frontend` requiere Magento 2.4.7 o posterior. El código usa typed class constants, así
que con PHP 8.2 Composer instalaba los paquetes y después `setup:di:compile` fallaba con un parse
error. **Se deja de soportar PHP 8.2.**

**Un compile fallido conserva el delta CMS que tenías.** Cuando el binario de Tailwind faltaba,
superaba el timeout o fallaba, `module-modern-frontend` escribía un delta vacío encima del último
bueno, y las clases que el build no cubría perdían sus estilos hasta el siguiente guardado exitoso.
Ahora la hoja anterior se queda. Un compile que falla con el binario instalado se registra en el
log; si falta el binario, lo informa el doctor, como ya hacía.

**El contrato del frontend se regenera solo cuando se escribe la lista de módulos.** Cada escritura de
`config.php` o `env.php` lo regeneraba, así que una falla ahí rompía `deploy:mode:set` y
`setup:config:set`. Ahora corre solo cuando se escribe la sección `modules`, y una falla se registra
con el comando a correr en lugar de hacer fallar la escritura. Un contrato que no pasa su schema
tampoco deja reescrito el `.php`: los dos archivos se escriben solo después de validar.

**Las páginas de pago vuelven a permitir estilos inline, y el prepaint resiste una política
estricta.** Magento aplica la política en `checkout_index_index` y `multishipping_checkout_billing`,
y nuestro `styles/inline=0` de todo el storefront bloqueaba ahí los estilos inline que inyectan las
extensiones de pago. Las dos páginas vuelven al valor por defecto de Magento. El prepaint aplica sus
reglas con una hoja construible, que `style-src` no controla, y solo usa un `<style>` en navegadores
que no las soportan.

**El deploy estático avisa de los temas sin build de Vite.** Un tema cuya salida faltaba o estaba
vacía pasaba el deploy en silencio. Ahora se nombra en un aviso. Con `MAGE_OBSIDIAN_STRICT_DEPLOY=1`,
ese aviso y una falla al publicar el build hacen fallar el deploy.

**Los comandos que escriben código fuente rechazan el modo production.**
`mage-obsidian:generate:module`, `:theme`, `:component` y `mage-obsidian:i18n:collect` salen con un
error en modo production en lugar de fallar a mitad de una escritura. `mage-obsidian:frontend:dev` no
cambia.

**Las clases de Page Builder quedan fuera del delta CMS.** Las clases `pagebuilder-*` nunca resuelven
a una regla de Tailwind y llenaban la lista de no resueltas del delta. Se omiten por defecto; la lista
de prefijos es el argumento `ignoredClassPrefixes` de `ContentExporter` en `di.xml`.

**El harness de Vite se instala fuera de nuestro entorno.** `component-modern-frontend` publicaba
`vite/pnpm-workspace.yaml` con el store de pnpm en `/home/www` y el control de antigüedad de
publicaciones apagado, dos ajustes de nuestro entorno local. En cualquier máquina donde `/home/www`
no se podía escribir, `pnpm install` fallaba. Ya no están; si dependías de esa ruta del store,
define `pnpm_config_store_dir` en tu entorno. El harness declara ahora `engines.node >=22.13`, el
piso de la versión de pnpm que fija. Al actualizar una instalación cuyo `vite/node_modules` se creó con la ruta vieja del store,
borra `vite/node_modules` una vez; si no, pnpm aborta sin terminal con
`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`.

- **module-modern-frontend** 2.20.0 — HMR apagado por defecto; contrato validado antes de escribir y
  regenerado solo al escribir la lista de módulos; delta CMS conservado si el compile falla y clases
  de Page Builder omitidas; estilos inline de vuelta en las páginas de pago y prepaint por CSSOM;
  aviso en el deploy para temas sin build de Vite; inventario del storefront de Adobe Commerce;
  PHP 8.3 y Magento 2.4.7
- **module-modern-frontend-cli** 2.8.0 — sección de Adobe Commerce en el doctor; los comandos que
  escriben código fuente rechazan el modo production; requiere core ^2.20
- **component-modern-frontend** 2.6.0 — quitar del harness los ajustes de pnpm de nuestro
  entorno; requerir el motor ^3.1.0 y Node 22.13
- **mage-obsidian** 3.1.0 — validar los ajustes del dev server solo con `--dev-server`
- **module-catalog** 3.12.0 — ubicar la columna de filtros donde la declara el page layout
- **theme-base** 3.13.1 — dar a las columnas laterales de `2columns-right` y `3columns` las
  clases que necesita la columna de filtros
- **module-storefront** 3.22.0, **module-showcase** 1.5.0 — incluir el diccionario `en_US` recolectado
- Piso de PHP 8.3: **module-catalog-search** 2.2.0, **module-checkout** 3.12.0, **module-customer**
  2.4.0, **module-downloadable** 2.2.0, **module-gift-message** 2.2.0, **module-instant-purchase**
  2.2.0, **module-inventory-stock-visualizer** 1.2.0, **module-modern-frontend-twig** 2.7.0,
  **module-multishipping** 2.1.0, **module-persistent** 2.1.0, **module-product-alert** 2.1.0,
  **module-review** 2.3.0, **module-sales** 2.4.0, **module-search** 1.3.0, **module-send-friend**
  2.2.0, **module-vault** 2.3.0, **module-wishlist** 2.3.0

---

## Agosto 2026 { #2026-08 }

### Checkout servido desde la Full Page Cache

El checkout pasa a ser un shell público cacheable con la mitad privada entregada por customer-data,
en lugar de una página no cacheable. El shell se activa por tienda.

- **module-checkout** 3.3.0 — servir el checkout desde la FPC; sembrar la isla desde la sección de
  customer-data; rellenar el formulario de envío desde la libreta de direcciones; mostrar las opciones
  seleccionadas bajo cada línea del resumen
- **module-modern-frontend** 2.14.0 — flag del shell de checkout cacheable
- **module-modern-frontend** 2.15.0 — el section store informa si su snapshot cacheado está desincronizado
- **theme-default** 3.8.0 — inyectar en línea solo la mitad cacheable de la config del checkout;
  etiquetar el selector de direcciones guardadas

### Fragmentos cacheables de listado

La navegación por capas, el orden y la paginación se sirven como fragmentos cacheables, de modo que un
listado filtrado ya no cuesta el render completo de una página sin caché.

- **module-search** 1.0.0 — módulo nuevo: filtros, orden y paginación como fragmentos cacheables
- **module-storefront** 3.7.0 — anunciar la navegación del listado para que los enhancers se
  re-enganchen tras un swap

### Panel de funcionalidades para tiendas de demo

- **module-showcase** 1.0.0 – 1.2.0 — módulo nuevo: alternar funcionalidades de MageObsidian por
  visitante, ofrecer el checkout cacheable como interruptor y reportar el conjunto activo como
  atributos de New Relic

### Verificación del deploy estático

**La verificación del deploy estático ya no da falsas alarmas.** El chequeo añadido en
`module-modern-frontend` 2.15.0 leía el valor por defecto de `--language`, `all`, como si fuera un
locale, así que buscaba en un `pub/static/<área>/<tema>/all/` que Magento nunca escribe y reportaba
un deploy impecable como enteramente ausente. Ahora resuelve el centinela a través del propio
`LocaleResolver` de Magento, respeta `--theme`, `--exclude-theme` y `--exclude-language`, y
**advierte en vez de abortar** el deploy.

- **module-modern-frontend** 2.15.1 — resolver `--language all` con `LocaleResolver`; advertir en
  vez de abortar

---

## Julio 2026 { #2026-07 }

El mes en que la línea del storefront pasó a `3.x` (21 de julio) y luego creció una capa reactiva
encima.

### UI optimista y un bus de eventos tipado del storefront

Toda mutación de carrito, wishlist, comparación, catálogo y checkout despacha ahora eventos
`before` / `after` / `failed` sobre un bus tipado. La UI proyecta el cambio antes de que el servidor
lo confirme y se asienta cuando lo hace: los contadores destellan, los toasts se disparan y las
operaciones en vuelo se registran de forma centralizada.

- **js-package-utils** 2.5.0 — gestor de eventos estilo observer
- **js-package-utils** 2.6.0 — eventos del storefront tipados con despacho sticky y espejo en el DOM;
  `patchSection` para proyectar un cambio por delante del servidor; seguimiento de operaciones en
  vuelo; config de UI optimista en runtime
- **module-modern-frontend** 2.11.0 — singleton del gestor de eventos del storefront
- **module-modern-frontend** 2.12.0 — eventos de ciclo de vida de islas y parcheo de secciones cableados
  al runtime; flag de UI optimista
- **module-storefront** 3.2.0 – 3.4.0 — eventos alrededor de cada mutación del carrito; eventos de
  carrito, wishlist y comparación; eventos de búsqueda desde el autocompletado; toasts dirigidos por el
  evento de notificación; capa de feedback optimista para botones, avisos y destellos de valor
- **module-checkout** 3.1.0 — página de carrito dirigida por el bus de eventos; eventos de mutación y
  cambio de paso del checkout; ítems del minicarrito eliminados de forma optimista
- **module-catalog** 3.1.0, 3.3.0 — eventos de variantes, bundles, galería y opciones de producto

### Islas que hidratan sobre marcado renderizado en servidor

Las islas ya no aparecen de golpe sobre un contenedor vacío: el servidor renderiza el marcado que la
isla adopta, y las builds de desarrollo reportan la deriva de hidratación cuando ambos discrepan.

- **module-modern-frontend** 2.9.0 — placeholder de servidor dentro de los marcadores de isla
- **module-modern-frontend** 2.11.0 — islas renderizadas con marcado hidratable; deriva de hidratación
  reportada en builds de desarrollo; el doctor señala islas eager que renderizan un contenedor vacío
- **js-package-utils** 2.5.0 — montar islas desde marcado de servidor y comparar para detectar deriva;
  CLI `island-ssr` para renderizar el marcado inicial de una isla
- **js-package-utils** 2.6.1 — marcar un marcador cuando su isla ha terminado de renderizar
- **module-modern-frontend-twig** 2.3.0 — marcado de islas y clases de iconos expuestos a las plantillas
- **theme-default** 3.2.0 — renderizar en servidor el marcado que adoptan las islas al hidratar

### Contenido personalizado dibujado antes del primer pintado

Los contadores de customer-data y el estado de sesión se pintan a partir de una declaración en
`di.xml`, antes del primer frame, de modo que la personalización ya no llega como un parpadeo visible.

- **module-modern-frontend** 2.12.1 — dibujar los contadores de customer-data antes del primer pintado
- **module-storefront** 3.4.3 — declarar los contadores de la cabecera
- **module-customer** 2.0.4 — declarar el flag de cuenta y condicionar el placeholder de inicio de sesión
- **theme-default** 3.4.5 — el runtime de pre-pintado toma el control del placeholder de inicio de sesión

### Tailwind para contenido CMS

Las clases escritas en páginas y bloques CMS eran invisibles para el build. Ahora el contenido se
exporta, se escanea y se compila bajo demanda, y se sirve como hoja de estilos delta tras una URL
estable y un ETag.

- **module-modern-frontend** 2.11.0 — compilar clases de Tailwind que el build nunca vio; exportar
  contenido para escanearlo; hoja delta desde una URL estable con ETag; exclusión por página o bloque;
  componente `Icon` e islas Vue colocables desde el contenido vía widget y directiva
- **module-modern-frontend-cli** 2.4.0 — comandos `cms:export` y `cms:jit`, cableados al doctor
- **js-package-utils** 2.5.0 — escanear el contenido CMS exportado en busca de clases de Tailwind y fijar
  la lista por tema

### View transitions entre documentos

- **module-storefront** 3.3.0, 3.4.0 — transiciones acotadas a los movimientos de catálogo; tarjetas de
  producto reordenadas con los nombres duplicados protegidos
- **module-catalog** 3.2.0, 3.3.0 — la imagen de la galería nombrada como destino del morph de la
  tarjeta; tarjetas clasificadas y el intercambio de galería suavizado
- **theme-default** 3.3.0, 3.4.0 — el chrome se mantiene quieto durante las transiciones; reglas movidas
  a una hoja de estilos, animando tarjetas y líneas del carrito

### Sistema de campos y primitivas de UI

- **module-storefront** 3.4.0 — componente de campo compartido con estados de requerido y error;
  primitivas de checkbox y slot; primitivas de botón, enlace y campo como componentes por capas

### Navegación

- **module-storefront** 2.1.0 — isla de navegación primaria priority+ con menú de desbordamiento
- **module-storefront** 2.2.0 — mega menú anidado con flyouts en escritorio y acordeón en móvil; marca y
  enlace de inicio configurables en el menú móvil
- **module-storefront** 3.1.0 — bloque de navegación con cache tags para fragmentos ESI; árbol de menú
  cacheado en `block_html` con TTL de 1 h; búsquedas de URL rewrite de categoría agrupadas en una consulta
- **module-catalog** 3.5.0 — navegación por capas como drawer en móvil
- **theme-default** 3.1.0, 3.4.0, 3.7.0 — bloques de navegación servidos como fragmentos ESI con TTL; la
  navegación primaria se corta con container queries en lugar de medir en cliente; filtros en drawer y
  barra de herramientas de dos filas en móvil

### Layout de checkout en una página

El checkout se distribuye en dos layouts tras un flag de configuración: el asistente por pasos o un
layout reactivo de una sola página.

- **module-checkout** 2.1.0 — layout reactivo de checkout en una página
- **module-modern-frontend** 2.8.0 — flag de configuración del modo de layout del checkout
- **module-checkout** 2.2.0 — configuración nativa del checkout respetada (agreements, login de invitado,
  tope del resumen, `display_billing_address_on`)

### Visualizador de stock MSI

- **module-inventory-stock-visualizer** 1.0.0 — módulo nuevo: panel de disponibilidad enrutado por tipo
  de producto, rediseñado alrededor de un raíl de fuentes segmentado, renderizado en servidor y omitido
  por completo para productos sin stock

### Motor Twig

- **module-modern-frontend-twig** 2.1.0 – 2.5.0 — marcado de placeholder reenviado a través de
  `render_vue`; alias de namespace y herencia de plantillas con `@parent`; `inline_view_file` para
  incrustar un view file literalmente; `script()` para cargar un enhancer de Vite sin un bloque de render

### Diagnósticos

- **module-modern-frontend** 2.10.0, 2.11.0 — detectar una clave de page cache que ignora
  `X-Magento-Vary`; reportar el binario de Tailwind y las clases CMS sin resolver
- **module-modern-frontend-cli** 2.3.0, 2.4.0 — reporte del manejo de vary en la page cache; plantillas
  escaneadas en busca de islas eager sin hidratación

### Speculation rules

- **module-storefront** 3.6.0 — speculation rules configurables

---

## Junio 2026 — la línea 2.0.0 { #2026-06 }

Todo el stack se etiquetó a la vez el 22 de junio: motor core, CLI, harness de Vite, motor JS, el motor
Twig opcional, `module-storefront`, ambos temas y los módulos de compatibilidad para catálogo, búsqueda,
checkout, cliente, ventas, wishlist, reseñas, vault, gift message, downloadable, multishipping,
persistent, product alert, send-friend e instant purchase.

### Islas Vue

- **module-modern-frontend** 2.0.0 — componentes Vue renderizados como islas de hidratación diferida;
  interfaces `@api`, detección de deriva y endurecimiento
- **js-package-utils** 2.0.0 — runtime de hidratación de islas
- **module-modern-frontend** 2.1.0 — hidratación de las secciones de customer-data diferida al idle,
  fuera de la ruta crítica
- **module-modern-frontend** 2.2.0, 2.2.1 — `modulepreload` del grafo de dependencias de las islas eager,
  emitido en línea por marcador para cubrir también las islas al final del body

### Critical CSS

- **js-package-utils** 2.4.0 — extractor de critical CSS con Beasties
- **module-modern-frontend** 2.4.0 — ruta de critical CSS y exclusión de minificado HTML por tema
- **module-modern-frontend-cli** 2.2.0 — comando de generación de critical CSS
- **theme-base** 2.1.0 — hoja de estilos diferida por página cuando existe critical CSS

### Motor Twig opcional

- **module-modern-frontend-twig** 2.0.0 — motor `.twig` coexistiendo con `.phtml`, con filtros de i18n,
  montaje eager y html-safe, un helper `image` responsive, un helper `json_ld` y extensiones registradas
  por DI

### SEO, imágenes e i18n

- **module-modern-frontend** 2.0.0 — JSON-LD de schema.org (Organization, WebSite, BreadcrumbList,
  Product); helper de render de imágenes orientado a CWV
- **js-package-utils** 2.2.0 — fachada de i18n para enhancers ESM planos
- **module-modern-frontend-cli** 2.0.2 — frases `$t` recolectadas desde fuentes `.ts` y `.js`
- **theme-base** 2.0.1 — diccionario de traducciones precargado fuera de la cadena de arranque de las islas

### Flujo de desarrollo

- **module-modern-frontend** 2.0.0, 2.3.0 — núcleo de diagnósticos de desarrollo y guarda del dev server
  en cliente; ciclo de vida del dev server de Vite gestionado por grupo de procesos; snippet de proxy de
  nginx derivado de la configuración; `DevWorkflow` y `ThemeSelector`
- **module-modern-frontend-cli** 2.0.0, 2.1.0 — el doctor reporta archivos de configuración ignorados;
  scaffolding de `jsconfig` y `.gitignore` para los tipos del editor; `--up`/`--down` de una sola pasada
  y selector de tema para `frontend:dev`
- **js-package-utils** 2.3.0 — selector de tema cuando `--dev-server` omite `--theme`
