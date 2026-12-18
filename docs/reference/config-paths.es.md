---
description: "Las rutas de core_config_data que lee el frontend de MageObsidian, con etiquetas del admin, valores por defecto y alcance."
---
# Rutas de configuración

Estas son las rutas de `core_config_data` que lee el frontend de MageObsidian. Se editan en **Stores → Configuration → MageObsidian → Frontend**, o con `bin/magento config:set <ruta> <valor>`. El valor por defecto sale del `etc/config.xml` del módulo; `—` significa que la ruta no trae un valor por defecto. Las etiquetas del admin se muestran tal como aparecen en la interfaz.

## Hot Module Replacement

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/hmr/enabled` | Enable HMR | `0` | Vista de tienda |

## Vite Dev Server

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/dev_server/host` | Server Host | `localhost` | Global |
| `mage_obsidian/dev_server/port` | Server Port | `5173` | Global |
| `mage_obsidian/dev_server/secure` | Secure HMR (wss) | `0` | Global |
| `mage_obsidian/dev_server/hmr_path` | HMR Path | `/__vite_ping` | Global |
| `mage_obsidian/dev_server/public_host` | Public Host | `localhost` | Global |
| `mage_obsidian/dev_server/allowed_hosts` | Allowed Hosts | `localhost` | Global |

## SEO

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/seo/structured_data_enabled` | Emit Structured Data (JSON-LD) | `1` | Vista de tienda |
| `mage_obsidian/seo/webpage_enabled` | Emit WebPage Node | `1` | Vista de tienda |
| `mage_obsidian/seo/organization_logo` | Organization Logo | — | Vista de tienda |
| `mage_obsidian/seo/organization_description` | Organization Description | — | Vista de tienda |
| `mage_obsidian/seo/organization_same_as` | Organization sameAs URIs | — | Vista de tienda |
| `mage_obsidian/seo/organization_contact_type` | Contact Point Type | `customer support` | Vista de tienda |
| `mage_obsidian/seo/organization_address_enabled` | Emit Postal Address | `1` | Vista de tienda |
| `mage_obsidian/seo/product_brand_attribute` | Brand Attribute Code | `manufacturer` | Vista de tienda |
| `mage_obsidian/seo/product_gtin_attribute` | GTIN Attribute Code | — | Vista de tienda |
| `mage_obsidian/seo/product_mpn_attribute` | MPN Attribute Code | — | Vista de tienda |
| `mage_obsidian/seo/product_condition` | Item Condition | `NewCondition` | Vista de tienda |
| `mage_obsidian/seo/product_image_limit` | Product Images In Schema | `3` | Vista de tienda |
| `mage_obsidian/seo/price_valid_until_days` | priceValidUntil Horizon (days) | `0` | Vista de tienda |
| `mage_obsidian/seo/canonical_enabled` | Emit a Canonical URL | `1` | Vista de tienda |
| `mage_obsidian/seo/canonical_query_params` | Query Parameters Kept in the Canonical | `p,q` | Vista de tienda |
| `mage_obsidian/seo/social_meta_enabled` | Emit Open Graph and Twitter Card Metadata | `1` | Vista de tienda |
| `mage_obsidian/seo/social_image` | Fallback Share Image | — | Vista de tienda |
| `mage_obsidian/seo/twitter_site` | Twitter Account | — | Vista de tienda |
| `mage_obsidian/seo/meta_description_fallback` | Derive the Meta Description from the Page | `1` | Vista de tienda |
| `mage_obsidian/seo/robots_directives` | Extra Robots Directives | `max-image-preview:large,max-snippet:-1,max-video-preview:-1` | Vista de tienda |
| `mage_obsidian/seo/manifest_enabled` | Serve a Web App Manifest | `1` | Vista de tienda |
| `mage_obsidian/seo/manifest_display` | Manifest Display Mode | `standalone` | Vista de tienda |
| `mage_obsidian/seo/manifest_theme_color` | Manifest Theme Colour | `#ffffff` | Vista de tienda |
| `mage_obsidian/seo/manifest_background_color` | Manifest Background Colour | `#ffffff` | Vista de tienda |

## Checkout

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/checkout/layout_mode` | Checkout Layout | `stepped` | Vista de tienda |
| `mage_obsidian/checkout/cacheable_shell` | Cacheable Checkout Shell | `0` | Vista de tienda |

## HTML Head Includes

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/head/includes_defer_scripts` | Defer Scripts In Head Includes | `0` | Vista de tienda |
| `mage_obsidian/head/includes_defer_styles` | Defer Stylesheets In Head Includes | `0` | Vista de tienda |

## Storefront

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/storefront/optimistic_ui` | Optimistic UI | `1` | Vista de tienda |
| `mage_obsidian/storefront/island_preload` | Preload Eager Island Chunks | `0` | Vista de tienda |
| `mage_obsidian/storefront/header_mode` | Header Mode | `native` en una instalación nueva; `islands` en una tienda actualizada desde 4.5 | Vista de tienda |
| `mage_obsidian/vitals/enabled` | Enable Real Visitor Metrics | `0` | Vista de tienda |
| `mage_obsidian/vitals/sample_rate` | Sample Rate (%) | `100` | Vista de tienda |

`header_mode` admite `native` (paneles emergentes, un diálogo modal para el menú móvil y un script pequeño para los contadores) o `islands` (la cabecera de 4.5, que se conserva durante toda la línea 4.x). Una tienda que ya tenía datos de MageObsidian antes de actualizarse a 4.6 recibe `islands`, escrito una sola vez en el alcance por defecto por `setup:upgrade`; una tienda sin filas anteriores en `core_config_data` empieza en `native`. Limpia la caché de página tras cambiarlo. Consulta [De 4.5 a 4.6](../upgrade/4-5-to-4-6.md#header).

`vitals/enabled` y `vitals/sample_rate` controlan las [métricas de visitantes reales](../guides/features/analytics.md#web-vitals): la tasa de muestreo es un entero de `0` a `100`, sorteado en el navegador en cada visita.

## Product Listing

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/listing/fragments_enabled` | Serve Filters and Pagination as Fragments | `1` | Vista de tienda |

## Appearance

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/appearance/enabled` | Enable the Appearance Selector | `0` | Vista de tienda |

## CMS (CLI / `config:set`)

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/cms/tailwind_bin` | — (definida con `config:set` o `env.php`) | `bin/tailwindcss` | Global |

> `TailwindCli` resuelve `mage_obsidian/cms/tailwind_bin` mediante `realpath` y exige que el binario resida **estrictamente dentro del directorio raíz de Magento** (rechazando enlaces simbólicos o rutas con `..` que salgan de la raíz).

## Speculative Loading

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `mage_obsidian/speculation/enabled` | Enable Speculative Loading | `1` | Vista de tienda |
| `mage_obsidian/speculation/mode` | Mode | `prefetch` | Vista de tienda |
| `mage_obsidian/speculation/eagerness` | Eagerness | `moderate` | Vista de tienda |
| `mage_obsidian/speculation/listing_eager_cards` | Listing Cards Loaded Early | `2` (`0` a `4`) | Vista de tienda |
| `mage_obsidian/speculation/product_prerender` | Prerender Products From Listings | `0` | Vista de tienda |
| `mage_obsidian/speculation/exclude_paths` | Exclude URL Patterns | `customer`<br>`checkout`<br>`wishlist`<br>`logout`<br>`auth`<br>`search`<br>`download`<br>`redirect`<br>`rewrite`<br>`stores`<br>`productalert`<br>*Un token por línea.* | Vista de tienda |
| `mage_obsidian/speculation/exclude_extensions` | Exclude File Extensions | `pdf,zip` | Vista de tienda |
| `mage_obsidian/speculation/exclude_selectors` | Exclude Selectors | `.no-prefetch`<br>*Un token por línea.* | Vista de tienda |
| `mage_obsidian/navigation/retain` | Hold the Previous Page Until the Next Is Ready | `1` | Vista de tienda |

`listing_eager_cards` y `product_prerender` añaden reglas para las tarjetas de producto de las páginas de listado; consulta [Especulación por superficie](../guides/features/performance.md#speculation-surface).

> **Exclusiones fijas no sobrescribibles en Speculation Rules:** con independencia de los cambios en `mage_obsidian/speculation/exclude_paths` o `exclude_selectors`, `SpeculationRules` añade siempre exclusiones fijas para rutas que mutan estado o sesión (`directory/currency/switch`, `stores/store/switch`, `customer/account/logout`, `customer/account/logoutSuccess` y `checkout/*`), además de `[rel=nofollow]` y `[target=_blank|_parent|_top]`.

## Cloudflare Turnstile { #cloudflare-turnstile }

Proporcionadas por el paquete opcional `mage-obsidian/module-cloudflare-turnstile` en **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile**. Consulta [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).

| Ruta | Etiqueta en el admin | Valor por defecto | Alcance |
|---|---|---|---|
| `recaptcha_frontend/type_turnstile/public_key` | Turnstile Site Key | — | Sitio web |
| `recaptcha_frontend/type_turnstile/private_key` | Turnstile Secret Key | — | Sitio web |
| `recaptcha_frontend/type_turnstile/theme` | Theme | `auto` | Sitio web |
| `recaptcha_frontend/type_turnstile/size` | Widget Size | `normal` | Sitio web |
| `recaptcha_frontend/type_turnstile/lang` | Language Code | — | Vista de tienda |

## Rutas sin campo en el admin

| Ruta | Valor por defecto | Alcance |
|---|---|---|
| `checkout/mage_obsidian/withdraw_incompletable_methods` | `1` | Vista de tienda |

`checkout/mage_obsidian/withdraw_incompletable_methods` no tiene campo en **Stores → Configuration**: defínela con `bin/magento config:set` (añade `--scope=stores --scope-code=<código>` para una vista de tienda). Retira del paso de pago los métodos que no tienen renderizador y no se pueden completar de forma genérica. Una tienda actualizada desde 4.4 también parte de `1`; para conservar el comportamiento de 4.4, define `0` antes de `setup:upgrade`. `mage-obsidian:frontend:doctor` advierte mientras valga `0`. Consulta [Métodos de pago](../guides/modules/payments.md#withdraw-incompletable).

## Rutas nativas de Magento leídas o acotadas por MageObsidian

| Ruta nativa | Cómo interactúa MageObsidian con ella |
|---|---|
| `dev/js/minify_exclude` | Se amplía con `web/generated/` para que `dev/js/minify_files` nunca vuelva a minificar los bundles de Vite durante el despliegue de contenido estático. |
| `dev/template/minify_html` | Se desactiva automáticamente para temas MageObsidian mediante `MinifyHtmlThemePlugin` global en el storefront, `crontab`, consumidores de colas y correos. |
| `dev/css/use_css_critical_path` | Se reutiliza por vista de tienda para inyectar critical CSS por handle sin activar el `AsyncCssPlugin` global de Magento. |
| `web/unsecure/base_static_url`, `web/secure/base_static_url`, `web/unsecure/base_media_url`, `web/secure/base_media_url` | Leídas por el collector CSP de `DynamicCollector` para autorizar los orígenes exactos de CDN en `style-src`, `font-src`, `img-src` y `connect-src`/`media-src` (nunca en `script-src`, sin comodines), y por `ViteResolver` / `Icon.vue` para cambiar de sprites SVG `<use href>` a resolución del mismo origen o SVG en línea cuando los estáticos viven en un CDN externo. |
| `catalog/product_video/show_related`, `catalog/product_video/video_auto_restart` | Las lee `VideoEmbed` para fijar `rel` y `loop` en los embeds de YouTube y Vimeo. `catalog/product_video/play_if_base` se ignora a propósito para proteger el LCP. Consulta [Videos de variantes](../guides/themes/components.md#variant-videos). |
| `web/cookie/cookie_domain` | Publicada en `SiteConfig` v2 (`#mage-obsidian-site-config`) y respetada cuando `section-store.ts` rearma `mage-cache-sessid`. |


