---
description: "The core_config_data paths the MageObsidian frontend reads, with admin labels, defaults and scope."
---
# Configuration paths

These are the `core_config_data` paths the MageObsidian frontend reads. Edit them under **Stores → Configuration → MageObsidian → Frontend**, or with `bin/magento config:set <path> <value>`. The default comes from the module's `etc/config.xml`; `—` means the path ships without a default. Admin labels are shown as they appear in the interface.

## Hot Module Replacement

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/hmr/enabled` | Enable HMR | `0` | Store View |

## Vite Dev Server

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/dev_server/host` | Server Host | `localhost` | Global |
| `mage_obsidian/dev_server/port` | Server Port | `5173` | Global |
| `mage_obsidian/dev_server/secure` | Secure HMR (wss) | `0` | Global |
| `mage_obsidian/dev_server/hmr_path` | HMR Path | `/__vite_ping` | Global |
| `mage_obsidian/dev_server/public_host` | Public Host | `localhost` | Global |
| `mage_obsidian/dev_server/allowed_hosts` | Allowed Hosts | `localhost` | Global |

## SEO

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/seo/structured_data_enabled` | Emit Structured Data (JSON-LD) | `1` | Store View |
| `mage_obsidian/seo/webpage_enabled` | Emit WebPage Node | `1` | Store View |
| `mage_obsidian/seo/organization_logo` | Organization Logo | — | Store View |
| `mage_obsidian/seo/organization_description` | Organization Description | — | Store View |
| `mage_obsidian/seo/organization_same_as` | Organization sameAs URIs | — | Store View |
| `mage_obsidian/seo/organization_contact_type` | Contact Point Type | `customer support` | Store View |
| `mage_obsidian/seo/organization_address_enabled` | Emit Postal Address | `1` | Store View |
| `mage_obsidian/seo/product_brand_attribute` | Brand Attribute Code | `manufacturer` | Store View |
| `mage_obsidian/seo/product_gtin_attribute` | GTIN Attribute Code | — | Store View |
| `mage_obsidian/seo/product_mpn_attribute` | MPN Attribute Code | — | Store View |
| `mage_obsidian/seo/product_condition` | Item Condition | `NewCondition` | Store View |
| `mage_obsidian/seo/product_image_limit` | Product Images In Schema | `3` | Store View |
| `mage_obsidian/seo/price_valid_until_days` | priceValidUntil Horizon (days) | `0` | Store View |
| `mage_obsidian/seo/canonical_enabled` | Emit a Canonical URL | `1` | Store View |
| `mage_obsidian/seo/canonical_query_params` | Query Parameters Kept in the Canonical | `p,q` | Store View |
| `mage_obsidian/seo/social_meta_enabled` | Emit Open Graph and Twitter Card Metadata | `1` | Store View |
| `mage_obsidian/seo/social_image` | Fallback Share Image | — | Store View |
| `mage_obsidian/seo/twitter_site` | Twitter Account | — | Store View |
| `mage_obsidian/seo/meta_description_fallback` | Derive the Meta Description from the Page | `1` | Store View |
| `mage_obsidian/seo/robots_directives` | Extra Robots Directives | `max-image-preview:large,max-snippet:-1,max-video-preview:-1` | Store View |
| `mage_obsidian/seo/manifest_enabled` | Serve a Web App Manifest | `1` | Store View |
| `mage_obsidian/seo/manifest_display` | Manifest Display Mode | `standalone` | Store View |
| `mage_obsidian/seo/manifest_theme_color` | Manifest Theme Colour | `#ffffff` | Store View |
| `mage_obsidian/seo/manifest_background_color` | Manifest Background Colour | `#ffffff` | Store View |

## Checkout

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/checkout/layout_mode` | Checkout Layout | `stepped` | Store View |
| `mage_obsidian/checkout/cacheable_shell` | Cacheable Checkout Shell | `0` | Store View |

## HTML Head Includes

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/head/includes_defer_scripts` | Defer Scripts In Head Includes | `0` | Store View |
| `mage_obsidian/head/includes_defer_styles` | Defer Stylesheets In Head Includes | `0` | Store View |

## Storefront

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/storefront/optimistic_ui` | Optimistic UI | `1` | Store View |
| `mage_obsidian/storefront/island_preload` | Preload Eager Island Chunks | `0` | Store View |
| `mage_obsidian/storefront/header_mode` | Header Mode | `native` for a new install; `islands` for a store upgraded from 4.5 | Store View |
| `mage_obsidian/vitals/enabled` | Enable Real Visitor Metrics | `0` | Store View |
| `mage_obsidian/vitals/sample_rate` | Sample Rate (%) | `100` | Store View |

`header_mode` takes `native` (popover panels, a modal dialog for the mobile menu and a small script for counters) or `islands` (the 4.5 header, kept for the whole 4.x line). A store that already had MageObsidian data before it was upgraded to 4.6 gets `islands` written once at the default scope by `setup:upgrade`; a store with no earlier rows in `core_config_data` starts on `native`. Clean the page cache after changing it. See [From 4.5 to 4.6](../upgrade/4-5-to-4-6.md#header).

`vitals/enabled` and `vitals/sample_rate` control the [real visitor metrics](../guides/features/analytics.md#web-vitals): the sample rate is a whole number from `0` to `100`, drawn in the browser on every visit.

## Product Listing

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/listing/fragments_enabled` | Serve Filters and Pagination as Fragments | `1` | Store View |

## Appearance

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/appearance/enabled` | Enable the Appearance Selector | `0` | Store View |

## CMS (CLI / `config:set`)

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/cms/tailwind_bin` | — (set via `config:set` or `env.php`) | `bin/tailwindcss` | Global |

> `TailwindCli` resolves `mage_obsidian/cms/tailwind_bin` via `realpath` and requires the binary to reside **strictly inside the Magento root directory** (rejecting symlinks or `..` paths escaping the root).

## Speculative Loading

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `mage_obsidian/speculation/enabled` | Enable Speculative Loading | `1` | Store View |
| `mage_obsidian/speculation/mode` | Mode | `prefetch` | Store View |
| `mage_obsidian/speculation/eagerness` | Eagerness | `moderate` | Store View |
| `mage_obsidian/speculation/listing_eager_cards` | Listing Cards Loaded Early | `2` (`0` to `4`) | Store View |
| `mage_obsidian/speculation/product_prerender` | Prerender Products From Listings | `0` | Store View |
| `mage_obsidian/speculation/exclude_paths` | Exclude URL Patterns | `customer`<br>`checkout`<br>`wishlist`<br>`logout`<br>`auth`<br>`search`<br>`download`<br>`redirect`<br>`rewrite`<br>`stores`<br>`productalert`<br>*One token per line.* | Store View |
| `mage_obsidian/speculation/exclude_extensions` | Exclude File Extensions | `pdf,zip` | Store View |
| `mage_obsidian/speculation/exclude_selectors` | Exclude Selectors | `.no-prefetch`<br>*One token per line.* | Store View |
| `mage_obsidian/navigation/retain` | Hold the Previous Page Until the Next Is Ready | `1` | Store View |

`listing_eager_cards` and `product_prerender` add rules for the product cards of listing pages; see [Speculation by surface](../guides/features/performance.md#speculation-surface).

> **Non-overridable Speculation Rules exclusions:** regardless of edits to `mage_obsidian/speculation/exclude_paths` or `exclude_selectors`, `SpeculationRules` always appends fixed exclusions for state-mutating and auth routes (`directory/currency/switch`, `stores/store/switch`, `customer/account/logout`, `customer/account/logoutSuccess`, and `checkout/*`) as well as `[rel=nofollow]` and `[target=_blank|_parent|_top]`.

## Cloudflare Turnstile { #cloudflare-turnstile }

Provided by the optional `mage-obsidian/module-cloudflare-turnstile` package under **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile**. See [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).

| Path | Admin label | Default | Scope |
|---|---|---|---|
| `recaptcha_frontend/type_turnstile/public_key` | Turnstile Site Key | — | Website |
| `recaptcha_frontend/type_turnstile/private_key` | Turnstile Secret Key | — | Website |
| `recaptcha_frontend/type_turnstile/theme` | Theme | `auto` | Website |
| `recaptcha_frontend/type_turnstile/size` | Widget Size | `normal` | Website |
| `recaptcha_frontend/type_turnstile/lang` | Language Code | — | Store View |

## Paths without an admin field

| Path | Default | Scope |
|---|---|---|
| `checkout/mage_obsidian/withdraw_incompletable_methods` | `1` | Store View |

`checkout/mage_obsidian/withdraw_incompletable_methods` has no field under **Stores → Configuration**: set it with `bin/magento config:set` (add `--scope=stores --scope-code=<code>` for one store view). It removes payment methods that have no renderer and cannot be completed generically from the payment step. A store upgraded from 4.4 also starts at `1`; to keep the 4.4 behaviour, set `0` before `setup:upgrade`. `mage-obsidian:frontend:doctor` warns while it is `0`. See [Payment methods](../guides/modules/payments.md#withdraw-incompletable).

## Native Magento paths read or scoped by MageObsidian

| Native path | How MageObsidian interacts with it |
|---|---|
| `dev/js/minify_exclude` | Extended with `web/generated/` so `dev/js/minify_files` never double-minifies Vite bundles during static-content deploy. |
| `dev/template/minify_html` | Disabled automatically for MageObsidian themes via global `MinifyHtmlThemePlugin` across storefront, `crontab`, queue consumers, and email renders. |
| `dev/css/use_css_critical_path` | Reused per store view to inline per-handle critical CSS without activating Magento's global `AsyncCssPlugin`. |
| `web/unsecure/base_static_url`, `web/secure/base_static_url`, `web/unsecure/base_media_url`, `web/secure/base_media_url` | Read by the `DynamicCollector` CSP collector to authorize exact CDN origins in `style-src`, `font-src`, `img-src`, and `connect-src`/`media-src` (never `script-src`, no wildcards), and by `ViteResolver` / `Icon.vue` to switch from SVG `<use href>` sprites to same-origin/inline SVG when static assets live on a cross-origin CDN. |
| `catalog/product_video/show_related`, `catalog/product_video/video_auto_restart` | Read by `VideoEmbed` to set `rel` and `loop` on YouTube and Vimeo embeds. `catalog/product_video/play_if_base` is deliberately ignored to protect LCP. See [Variant videos](../guides/themes/components.md#variant-videos). |
| `web/cookie/cookie_domain` | Published in `SiteConfig` v2 (`#mage-obsidian-site-config`) and honored when `section-store.ts` re-arms `mage-cache-sessid`. |


