---
description: "What changed in each MageObsidian release, followed across the packages that carry it."
---
# Changelog

From 4.0.0 on, the framework and the storefront each release all their packages under one version.
Before 4.0, packages were independently versioned; that history is kept below. Features rarely live in
just one package: a cacheable checkout is a core flag, a compatibility module and a theme template
landing together. This page follows the **stack**, so you can read what changed without having to
recompose it from a dozen release feeds.

Each entry names the packages and versions that carry it. For the commit-level history of a single
package, see its releases on [GitHub](https://github.com/mage-obsidian).

---

## 4.7.0 — 2026-12-18 { #4-7-0 }

Framework (`mage-obsidian` 4.7.0 and all framework packages), storefront 4.7.0 and `theme-default` 4.7.0.

### Before you upgrade

- **Pin HMR in `app/etc/env.php` on `default`-mode development installs.** Outside `developer` mode,
  `mage_obsidian/hmr/enabled` now counts only when `system/default/mage_obsidian/hmr/enabled` is pinned in
  `app/etc/env.php` or `app/etc/config.php`. Run `bin/magento mage-obsidian:frontend:hmr --enable` once on
  `default`-mode development stores; `production` never runs HMR. See [HMR](../guides/features/hmr.md).
- **Run `bin/magento setup:di:compile`.** `ConfigProvider`, `DevWorkflow`, `FrontendHmrCommand` and
  `WishlistSection` updated their constructor dependencies; recompile (or clear `generated/code` in
  `developer` mode) after updating.
- **Check JS interceptor targets and `ADDRESS_FIELD_LABELS` imports.** Interceptor targets that are not
  `Vendor_Module::path` `.js`/`.ts` identifiers (such as `@/…` aliases or `.vue` files) now fail the Vite
  build, and `ADDRESS_FIELD_LABELS` in `MageObsidian_Storefront::js/address` is replaced by
  `addressFieldDefaults()`.
- **Configure store name and footer copyright on `theme-default`.** `theme-default` now ships empty
  `branding/*` variables in `etc/view.xml` and reads the store brand from
  `general/store_information/name` and the footer notice from `design/footer/copyright` (falling back to
  `© <brand>`).

Details in [Upgrade notes](../upgrade/index.md#4-7).

### Added

- **module-cloudflare-turnstile**, **module-storefront** — optional Cloudflare Turnstile captcha type
  (`turnstile`) for Magento's ReCaptcha framework, with dynamic CSP authorization for
  `https://challenges.cloudflare.com`, `siteverify` hostname and form-action validation, fail-closed timeout
  handling, rejection of Cloudflare test keys and admin-panel form protection against lockout. See
  [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).
- **theme-base**, **storefront** — `en_US` and `es_ES` translation dictionaries in `theme-base`, and an
  i18n CI gate that fails when package dictionaries lag `__()`, `$t()`, `translate="true"` or layout title
  phrases, when `es_ES.csv` lags `en_US.csv`, or when `.vue`/`.ts`/`.js` sources carry literal English
  fallbacks.

### Changed

- **module-modern-frontend**, **module-modern-frontend-cli** — outside `developer` mode, HMR is honoured
  only when `system/default/mage_obsidian/hmr/enabled` is pinned in `app/etc/env.php` or `app/etc/config.php`;
  `mage-obsidian:frontend:hmr` and `mage-obsidian:frontend:dev` write `app/etc/env.php` in `default` mode,
  and `production` mode never enables HMR. `ConfigProvider`, `DevWorkflow` and `FrontendHmrCommand` update
  their constructors accordingly.
- **module-storefront** — replaces the static `ADDRESS_FIELD_LABELS` export in
  `MageObsidian_Storefront::js/address` with `addressFieldDefaults()` so default field labels resolve
  through `i18n.$t()` when read, and moves remaining island and script label fallbacks to the translation
  dictionaries.
- **theme-default** — removes hardcoded demo branding from `etc/view.xml` (`branding/*` defaults are now
  empty) and falls back to `general/store_information/name` and `design/footer/copyright`.

### Fixed

- **mage-obsidian** — fails the Vite build when a JS interceptor `target` is not a `Vendor_Module::path`
  `.js`/`.ts` identifier (rejecting aliased, relative, bare and `.vue` targets instead of dropping them with
  a warning).
- **module-modern-frontend-twig** — keeps retired compiled-template generation directories for `3600`
  seconds (1 hour, up from `300` s) before `mage_obsidian_twig_prune_compiled_templates` prunes them,
  preventing recompilation during rolling deployments longer than five minutes.
- **module-wishlist** — `WishlistSection` injects `LoggerInterface` and logs failures when resolving saved
  products instead of swallowing exceptions.

---

## 4.6.2 — 2026-12-16 { #4-6-2 }

Framework (`mage-obsidian` 4.6.2 and all framework packages) and `theme-default` 4.6.2.

### Performance

- **module-modern-frontend** — deduplicates repeated empty external `<script type="module" src="...">` tags
  in the assembled HTML response while leaving block caches, ESI fragments, inline scripts and `<template>`
  contents untouched.
- **theme-default** — moves the native mobile menu `<dialog id="mobile-menu">` out of `<header>` into
  `before.body.end` (`obsidian.mobile_menu_dialog`), trimming initial HTML ahead of `<main>` and
  `#obsidian-header-end`.
- **theme-default** — subsets the variable `Bodoni Moda` and `JetBrains Mono` fonts to the declared
  `400–700` weight axis and EN/ES Latin characters (`45.41` → `34.65 KiB`, −23.7 %).

---

## 4.6.1 — 2026-12-16 { #4-6-1 }

`theme-default` 4.6.1.

### Fixed

- **theme-default** — emits `<link rel="expect" href="#obsidian-header-end" blocking="render">` only when
  `header_mode` is `native` and the layout contains `header.container`, and adds `<span id="obsidian-header-end"
  hidden></span>` to `header-checkout.twig` so checkout, `islands` overrides and empty/print layouts never
  block waiting for a missing anchor.

---

## 4.6.0 — 2026-12-16 { #4-6-0 }

Framework, storefront and theme-default 4.6.0. This release moves the header, the mini-cart and the
private-data counters off Vue, adds island strategies that load Vue only when it is used, shows notices
inside open dialogs, and can measure real visitors and prepare listing pages sooner.

!!! note "Measured figures on the reference store"
    On `theme-default` with `header_mode = native` in production mode, the mobile home page transfers
    50.8 KB of JavaScript (down from 139 KB on 4.5.0), issues zero Vue or Pinia requests before interaction
    on home, category, CMS, simple product and cart pages, and records 0.0000 header CLS across warm
    reloads. Actual numbers depend on the store's theme, modules and content.

### Before you upgrade

- **The default header is now native HTML.** Stores that already had MageObsidian data are kept on the 4.5
  header by a data patch, but check `mage_obsidian/storefront/header_mode` after `setup:upgrade`. A store
  with no earlier rows in `core_config_data` starts on `native`.
- **Theme overrides of header Vue components stop having effect on `native`.** `mage-obsidian:frontend:doctor`
  lists them.
- **Update the framework, the storefront and theme-default together.**

Details in the [upgrade guide from 4.5 to 4.6](../upgrade/4-5-to-4-6.md).

### Added

- **theme-default**, **module-storefront** — a native header: navigation and account panels with `popover`,
  a mobile menu as a modal `<dialog>`, and counters that need no Vue island. Chosen by
  `mage_obsidian/storefront/header_mode`; the 4.5 header stays available as `islands`. Minimum browser:
  Safari 17, with fallbacks for newer features. See [Browsers](../getting-started/requirements.md#browsers).
- **module-modern-frontend-cli** — `mage-obsidian:frontend:doctor` warns about stores on the `islands` header
  and about theme overrides of components the native header does not mount, and about a
  `tsconfig.typecheck.json` versioned in a theme, and about critical CSS older than the theme stylesheet.
- **mage-obsidian**, **module-modern-frontend** — island strategies `idle`, `interaction` and
  `section:<name>`, `renderVueComponent()` and `render_vue` accepting a strategy name, and a Vue runtime that
  loads with the first island that mounts. See [Island strategies](../guides/vue/islands.md#strategies).
- **module-checkout**, **theme-default** — a mini-cart that opens as a server-rendered `<dialog>` with a
  skeleton and fills its lines with an island on first interaction.
- **module-storefront**, **theme-default** — the header search and the toast host load on interaction or on the
  first notice, and the listing's side islands and the cart's shipping estimator load on a section or an
  interaction.
- **module-modern-frontend** — a neutral customer-section store (`customer-sections`, `watchSections()`) and
  `derive()`, so scripts can read private data without Vue or Pinia. See
  [Reading sections without Vue](../guides/vue/state.md#without-vue).
- **module-storefront**, **module-google-analytics**, **mage-obsidian** — optional real-visitor LCP, INP and
  CLS as the `analytics:web_vitals` event, with consent and a sampling rate, off by default. See
  [Real visitor metrics](../guides/features/analytics.md#web-vitals).
- **module-storefront** — speculation rules by surface: `listing_eager_cards` and `product_prerender`, and a
  `Clear-Site-Data` header when the visitor's context changes. See
  [Speculation by surface](../guides/features/performance.md#speculation-surface).
- **module-storefront**, **module-sales**, **theme-default** — notices raised while a modal dialog is open appear
  in the dialog's `data-dialog-notices` region. See
  [Notices while a dialog is open](../guides/vue/events.md#dialog-notices).
- **module-modern-frontend-twig** — `adopt_fragment_styles()` adopts the styles of ESI blocks before the first paint, and `hero_icon()` takes an `inline` flag that embeds the icon. See [Twig helpers](../reference/twig.md#functions).
- **module-search**, **module-storefront** — listing filter, sort and pagination swaps show the top progress bar while they load, and product cards move to their new place with a non-blocking animation. See [Performance](../guides/features/performance.md#runtime-network-dom-efficiency).

### Changed

- **module-modern-frontend-cli** — `mage-obsidian:frontend:critical-css` runs in `production` mode.
- **theme-default**, **module-storefront** — the header count badges carry no `hidden` attribute: CSS hides the empty ones and paints the cached count from the first frame.
- **module-storefront** — the toast host is a `popover="manual"` element in the top layer.
- **module-storefront** — `listing_eager_cards` defaults to `2`, so listing pages prefetch their first two
  product cards.
- **module-storefront**, **module-catalog** — analytics markers and the product-view beacon wait for a
  prerendered page to be activated.
- **module-storefront**, **module-catalog**, **module-checkout**, **module-customer** — their scripts read customer sections
  through the neutral store. `useCart()`, `useWishlist()`, `useCompare()` and `useCustomerData()` keep their
  signatures.

### Fixed

- **mage-obsidian** — critical CSS keeps the `:root[data-*]` state rules (the appearance switcher, the dark theme, and the auth and count prepaint rules) that Beasties dropped from the static HTML.
- **module-storefront**, **theme-default** — the native header keeps its first paint still: its navigation styles are adopted before the first paint, the header holds the first render through an end anchor where the browser supports it, its icons are inline, and its overflow breakpoints are sized in `em`, so they no longer move when the web font replaces the fallback. See [First paint](../guides/themes/components.md#header-first-paint).

---

## 4.5.0 — 2026-12-15 { #4-5-0 }

Framework, storefront and theme-default 4.5.0. This release opens the checkout to payment gateways and
extensions, adds a vendor-neutral analytics bus, brands the order emails, and fixes prices, dates,
in-store pickup and session handling.

### Before you upgrade

- **Payment methods may disappear from the checkout.** `withdraw_incompletable_methods` is now `1`.
- **Gateways that redirect to a hosted page must be allowed** in `RedirectPolicy`.
- **Update the framework and the storefront together.**

Details in the [upgrade guide from 4.4 to 4.5](../upgrade/4-4-to-4-5.md).

### Added

- **module-checkout** — payment descriptor v2: gateway scripts with Subresource Integrity, allowed request
  headers and config aliases, plus a POST handover page without inline script. v1 descriptors keep working.
- **module-checkout** — checkout extension API: `runQuoteMutation()`, a review slot, `useCheckoutExtension()`
  and a details region on the success page.
- **module-storefront**, **module-google-analytics** — typed `analytics:*` events, a consent gate and a
  separate package for Google Analytics 4 and Google Ads.
- **module-storefront** — `feature()` in Twig, image source decorators, Luma-named layout containers and
  mini-cart footer lines for extensions.
- **module-customer**, **module-checkout** — custom customer and address attributes in the account forms and
  the checkout.
- **module-catalog**, **module-inventory-catalog** — a stock message interface that does not depend on MSI,
  and an optional MSI adapter with per-variant thresholds.
- **module-vault** — several token types per gateway and Payflow Pro card details.
- **theme-base**, **theme-default** — styled order emails with gift messages, grouped bundle options and the
  pickup store.
- **module-inventory-in-store-pickup** — pickup without a personal address, a map of the stores, and the
  chosen store remembered per cart.
- **module-modern-frontend** — regional language fallback (for example `es_MX` to `es_ES`), CDN origins in the
  Content Security Policy, `mage_obsidian_*` layout handles, and `isStoreObsidian()` for REST, cron and email code.
- **module-modern-frontend** — `<covers>`, `<adopts>` and `<csp>` in the compatibility XML, and a module
  coverage table in `mage-obsidian:frontend:doctor`.
- **mage-obsidian** — `store()` reads the store's base URL, code, locale and currency format;
  `swapRegion()` replaces a page fragment safely.

### Changed

- **module-checkout** — methods the storefront cannot complete are withdrawn by default.
- **module-checkout** — redirects after the order go only to the store or to an allowed host.
- **module-modern-frontend** — CSS for classes written in CMS content is compiled by cron, every minute,
  instead of during the save.
- **module-modern-frontend-cli** — `frontend:dev`, `frontend:critical-css` and `frontend:hmr --enable` refuse
  to run in `production` mode.
- **module-modern-frontend** — contract generation needs no database, and a deploy with
  `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` fails when a built file is missing.
- **storefront** — interface texts use Magento's own source phrases ("Place Order", "State/Province"), so
  standard language packs translate them.
- **storefront** — cart, checkout, orders and emails build their totals from the same rows.
- **storefront** — accessible notifications, checkout steps and search suggestions (WCAG 2.2 AA).
- **module-wishlist**, **module-review**, **module-catalog** — a fixed number of queries per section.

### Deprecated

- **module-storefront** — the built-in Google Analytics and Google Ads code. It is removed in 5.0.0; use
  `module-google-analytics`.

### Fixed

- **module-customer** — the Login as Customer opt-in is saved. Earlier choices were not stored.
- **module-inventory-in-store-pickup** — the store search works against MSI.
- **module-storefront** — prices use each currency's own decimals (none in CLP or JPY), and fixed custom
  option prices are converted to the display currency.
- **module-storefront** — Google receives the events queued before its library loads. Reported numbers may rise.
- **module-storefront** — a coupon is sent once with invisible reCAPTCHA, and an empty visible challenge
  shows an error.
- **module-modern-frontend-twig** — stored dates are read as UTC and shown in the store's time zone; HTML
  entities are no longer escaped twice.
- **module-modern-frontend** — the Content Security Policy header stays under 8 KB, the size at which Varnish
  answered 503.
- **module-modern-frontend** — a child theme never serves its parent's bundle.
- **module-modern-frontend**, **module-checkout** — private data stays current across tabs, with a custom
  cookie domain and after a sign-in through a link; anonymous visitors no longer open a PHP session.
- **module-storefront** — the store and currency switchers return to the page the visitor is on.
- **module-gift-message**, **module-instant-purchase**, **module-sales** — gift messages keep their extension
  attributes, Instant Purchase refreshes the cart, and `received` orders hide the actions Magento rejects.
- **module-catalog** — a variant's video survives a change of option.
- **module-modern-frontend** — structured data leaves out offers with a hidden or zero price.
- **theme-base** — the print dialog waits for the styles.

### Security

- **module-checkout** — payment scripts, redirects, form targets and request headers are checked against
  explicit lists.
- **mage-obsidian** — fragments are parsed in an inert document, without scripts or event handlers; the
  `deepmerge` dependency is gone.
- **module-storefront** — sign-out, store, currency and checkout URLs are never prerendered.
- **theme-base** — ships `NOTICE` and the OSL-3.0 and AFL-3.0 license texts.

---

## Framework 4.4.2 — 2026-12-12

### Fixed

- **js-package-utils**, **component-modern-frontend** — every theme builds with its own Vite cache (`node_modules/.vite/<theme>`). Vite 8.4 refuses a second build of a project while another one runs, so with 4.4.0 and 4.4.1 the parallel build of `theme-base` and `default` failed with "Found another Vite build process" and `setup:static-content:deploy` stopped. Two builds of the same theme are still refused.

### Upgrade notes

Install 4.4.2. On 4.4.0 or 4.4.1, set `MAGE_OBSIDIAN_BUILD_CONCURRENCY=1` for `setup:static-content:deploy` until you can update.

---

## Framework 4.4.1 — 2026-12-12

### Changed

- **component-modern-frontend** — the Vite harness requires engine `^4.4.0`, so builds get `getFsDenyList` and the session-bound section store of 4.4.0 below.

### Upgrade notes

Install 4.4.1, not 4.4.0 alone. The 4.4.0 harness imports `getFsDenyList` and `module-modern-frontend` 4.4.0 imports session helpers that only exist from engine 4.4.0 on, while its lockfile still installs engine 4.3.0, so a theme build with it fails on the import.

Engine 4.4.0 was published on 2026-12-12 at 15:36 UTC. Until 2026-12-13 at 15:36 UTC, pnpm 11 refuses it under `minimumReleaseAge`. Either wait, or exempt that one version for the install:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.4.0"]' pnpm --prefix vite install
```

---

## Framework 4.4.0, storefront 4.4.0 and theme-default 4.3.0 — 2026-12-12 { #4-4-0 }

A security-focused minor release across the framework, the storefront and the default theme, together with strict TypeScript in the build engine, complete `en_US`/`es_ES` storefront dictionaries, and theme-level rebranding through `etc/view.xml`.

### Security

- **module-modern-frontend** — Hot Module Replacement moved to its own configuration section (`mage_obsidian_hmr`) guarded by the `MageObsidian_ModernFrontend::hmr` ACL resource, separating HMR access from general frontend settings. HMR remains forced off in `production` mode.
- **module-modern-frontend**, **js-package-utils** — cached private sections in `localStorage` now expire with the session cookie (`web/cookie/cookie_lifetime`), when the `mage-cache-sessid` marker is absent or belongs to another session (sign-in, sign-out or a closed browser), or when `private_content_version` disappears. Both the section store and the pre-paint script enforce the same rules, and `SectionDataConfig` accepts a list of sections to keep in `sessionStorage` only.
- **module-modern-frontend**, **module-storefront** — added the `v-html-safe` directive across islands with a closed allowlist of elements, classes and `data-*` attributes (blocking prototype property lookups), and replaced unsafe type assertions with runtime payload decoders (`strictShape` drops undeclared client keys and `num()` rejects decimal strings that overflow to `Infinity`).
- **module-modern-frontend** — `getHeroIcon` validates icon names (lowercase kebab-case with optional `.svg`), sets (`solid`/`outline`, matched to what each size ships on disk) and sizes (`16`/`20`/`24`), returning an empty string and logging a warning instead of interpolating unchecked input or failing the page.
- **js-package-utils**, **component-modern-frontend** — the Vite dev server no longer serves the Magento root directory: `server.fs.allow` excludes paths that expose the Magento root, and `server.fs.deny` blocks `app/etc/**`, `var/**`, `pub/media/**`, `auth.json`, `.env*`, `*.sql`, `*.gz`, `**/.git/**`, private key/certificate files, `.npmrc` and `.yarnrc.yml`. Updated Vite to `8.4.2` and cleared `cross-spawn`, `minimatch`, `css-what` (via `beasties` `0.5.7`) and `vitest` advisories.
- **module-modern-frontend-twig** — raised the `twig/twig` constraint to `^3.31.1` to pull in autoescape and sandbox security fixes; confined the template loader to registered module and theme directories (blocking relative working-directory reads and `..` segments); fixed `island_if` and `island_list` so unsafe input is HTML-escaped while already-safe markup is kept intact.
- **module-checkout** — under `cacheable_shell`, only payment configuration providers explicitly declared as `storeScoped` in DI are cached in the shell, keeping customer-specific payment data out of the page cache.
- **module-sales**, **theme-default** — the order cancellation island submits to a form-key protected JSON action (`POST mageobsidian-sales/order/cancel`) that verifies the signed-in customer owns the order and enforces Magento's cancellation rules.
- **GraphQL CSRF protection** — under a MageObsidian theme, `/graphql` rejects `POST` requests whose `Content-Type` is neither `application/json` nor `application/graphql` (cross-origin integrations calling `/graphql` must send `application/json`).
- **module-catalog**, **module-storefront** — category lists now honour catalog permissions; the anonymous recent-cards endpoint rejects malformed IDs or requests above twenty IDs with HTTP 400 without building a layout and caches valid answers per product set; listing navigation and recent-cards fetches accept same-origin URLs only; deferred scripts no longer copy `on*` inline event attributes; Page Builder `<style>` blocks are hashed only when every rule in the block is generated; speculation-rules JSON hex-encodes markup characters (`<`, `>`, `&`).
- **module-showcase** — non-string showcase cookies are treated as absent, and cache and privacy settings are excluded from visitor overrides.
- **theme-default** — active layered-navigation filter labels strip tags and go through Twig auto-escaping; non-URL swatch values stay out of the product page `<style>` block and selectors and URLs are CSS-escaped; JSON embedded in `<script type="application/json">` hex-encodes markup characters; the local storage probe now loads as a theme JS module via `script()` instead of a raw inline script blocked by CSP (and the unused `print.twig` template was removed).

### Fixed

- **module-modern-frontend**, **js-package-utils** — the section store hydrates again when only the sections kept in `sessionStorage` survive, instead of treating the page as up to date with no shared sections.
- **module-sales**, **theme-base** — the print pages of orders, invoices, shipments and credit memos open the print dialog again, through a module script emitted by `SecureHtmlRenderer` instead of RequireJS.
- **module-checkout**, **theme-default** — the checkout review step is labelled with its own phrase, `Order review`, so translations no longer reuse the product reviews wording.
- **module-modern-frontend-cli** — `mage-obsidian:i18n:collect` keeps multiline phrases whole and writes dictionaries ordered by the bytes of each phrase.
- **module-modern-frontend** — replaced the global `Magento\Csp\Model\BlockCache` preference with a plugin active only under MageObsidian themes, avoiding conflicts with other modules; resolved the theme lazily in the module manager so store emulation within one process gets the right theme; wrote the frontend contract and CMS delta stylesheet/state through unique temporary files (atomic rename) and refreshed opcache only when the contract on disk changed; answered `304 Not Modified` to weak (`W/"…"`) and listed `If-None-Match` ETag validators on the CMS delta stylesheet; updated `WhitespaceCondenser` to match Vue's condense mode, keeping inline spaces and leaving `<pre>` and `<textarea>` verbatim.
- **js-package-utils** — reading a cookie containing a malformed `%` escape returns the raw value instead of throwing `URIError`; JS interceptors now read exports statically without executing modules in Node, reject `.vue` files and missing target exports, and fail the build instead of silently skipping all interceptors.
- **module-modern-frontend-twig** — `@parent` is rewritten only when it is a standalone string literal inside {% raw %}`{{ }}` or `{% %}`{% endraw %} (never in comments, verbatim blocks or plain text), falls back to `view/base/templates` for module targets and resolves symlinks before comparing paths; compiled template pruning keeps the previous build alongside the current one for staggered deploys; kept the loader's component registrar constructor argument optional for backwards compatibility.
- **module-search**, **module-wishlist**, **module-catalog**, **module-storefront** — scoped the search fragment gate, wishlist section plugin and recent-cards controller to MageObsidian themes so non-Obsidian store views stay untouched; regenerated the form key when its cookie cannot be decoded; kept `MenuTree` and `StoreScopedConfigProviders` constructor signatures backwards-compatible; fixed Tailwind v4 `@theme` RGB color tokens in `theme-base` and tightened `module-showcase`'s `magento/framework` constraint to `^103.0.7`.

### Changed

- **module-modern-frontend-twig** — disabled Twig `auto_reload` in `production` mode to avoid per-render `stat()` overhead on compiled templates.
- **module-sales**, **theme-default** — `CancelOrder` now takes a `cancelUrl` prop pointing to `mageobsidian-sales/order/cancel` (themes still passing `graphqlUrl` fall back to that endpoint under its base path).
- **theme-default** — demo branding (wordmark, header tagline, footer copy, footer note and copyright) now reads from `Magento_Theme` `branding/*` variables in `etc/view.xml`, so child themes can rebrand by overriding them in their own `view.xml`.
- **theme-base** — enabled `vue.runtimeOnly` in `theme.config.js` to match `theme-default` and stay compatible with strict CSP without `'unsafe-eval'`; moved `mage-obsidian/module-search` into `require` and added `mage-obsidian/module-inventory-in-store-pickup` under `suggest`.
- **storefront**, **theme-default** — shipped `en_US` and `es_ES` translation dictionaries for every storefront module, completed the missing `es_ES` phrases in `theme-default`, and routed shipment tracking field labels and the checkout footer demo line through `__()`.

### Maintenance

- **js-package-utils**, **component-modern-frontend** — enabled TypeScript `strict` mode and typed contract errors in the build engine, indexed enabled module scans and deduplicated CSS `@source` directives in the resolver, and removed the no-op debug plugin, unused dependencies and esbuild build allowance from the Vite harness.
- **framework**, **storefront**, **theme-default** — added `declare(strict_types=1)` across core and CLI PHP classes, resolved deploy output through a CLI-aware provider, declared direct Composer and `module.xml` dependencies accurately (including `module-modern-frontend-twig` in `theme-default` and storefront modules that ship Twig templates), removed unused scaffold files in `theme-base`, and added a Vitest runner for `theme-default`'s JS modules.
- **CI** — pinned GitHub Actions and pre-commit hooks by commit SHA, restricted workflow permissions, gated releases behind a release environment, added Dependabot, and expanded CI across PHP 8.5, Node 24, package PHPUnit suites, PHPStan, PHPCS, `tsc` and `vue-tsc`.

### Upgrade notes

See the [4.4 upgrade notes](../upgrade/index.md#44) for the publish/install order, `setup:di:compile`, `twig/twig ^3.31.1`, the new HMR ACL resource, session-bound private sections, `cacheable_shell` payment providers, `CancelOrder`, `etc/view.xml` branding and dev-server filesystem boundaries.

---

## Storefront 4.3.2 — 2026-11-10

A checkout fix. The framework and theme-default do not change, and no theme rebuild is needed.

### Fixed

- **module-checkout** — with terms and conditions enabled (`checkout/options/enable_agreements`), a manual agreement showed on the one-page checkout as plain text, without its checkbox, and **Place order** stayed enabled. The server still requires every manual agreement, so each order was refused with "The order wasn't placed. First, agree to the terms and conditions, then try placing your order again." and the customer had no way to accept them. Magento reads the agreement mode from the database as text, and the checkout compared it with a number. The checkbox is back, and **Place order** waits for it. The multi-address checkout was not affected.

### Upgrade notes

- Run `composer update mage-obsidian/*` and `bin/magento cache:flush`: the checkout's configuration is part of the cached page.

---

## Storefront 4.3.1 — 2026-11-09

Security fixes. The framework and theme-default do not change, and no theme rebuild is needed.

### Fixed

- **module-checkout**, **module-wishlist** — the full-page cache could store the pages that edit a cart item (`checkout/cart/configure`) and a wish list item (`wishlist/index/configure`). They show the options, text and quantity one customer chose, so a second visitor asking for the same URL could be served them. Both pages are now uncacheable, whatever the Varnish or Fastly configuration.
- **module-send-friend** — the "Email to a Friend" form was cacheable, and it fills the sender with the signed-in customer's name and email. It is now uncacheable, as in Magento's own layout.
- **module-search**, **module-checkout**, **module-customer**, **module-catalog** — five request parameters answered with a 500 error, without signing in, when they arrived as an array, for example `?obsidian_fragment[]=1`: `obsidian_fragment` and `obsidian_data` on listings, `obsidian_shell` on the checkout, `referer` on the sign-in and account creation pages, and `ids` on the recently viewed products endpoint. An array is now treated as if the parameter were absent.

### Upgrade notes

- Run `composer update mage-obsidian/*` and `bin/magento cache:flush`.
- Purge from Varnish or Fastly the cart and wish list edit pages and the "Email to a Friend" pages it already holds: a copy stored before the upgrade is served until it expires.

---

## Framework 4.3.0 and storefront 4.3.0 — 2026-11-02 { #4-3-0 }

**Under a MageObsidian theme the storefront's Content Security Policy now enforces, with MageObsidian's recommended policy on top: a hand-written inline script, an `on*=` attribute in markup or an `eval` stops running. Check the storefront in staging before upgrading. To keep the previous behaviour, a module turns the recommended policy off through DI: `MageObsidian\ModernFrontend\Service\Csp\RecommendedPolicy`, argument `enabled` set to `false`.**

### Added

- **module-modern-frontend** — a [recommended policy](../guides/features/content-security-policy.md#the-recommended-policy), on by default: enforce mode, no `'unsafe-eval'`, no `'unsafe-inline'` in `script-src`, `style-src` or `default-src`, and `base-uri 'self'` and `object-src 'none'`. It applies on top of the final policy, including what modules add while the page renders, and stays in report-only while the Vite dev server is on. No admin setting turns it off.
- **module-modern-frontend** — on a response the full-page cache may store, inline scripts are authorized by the sha256 of their content instead of a nonce. Under Varnish or Fastly, a cached page no longer shares one nonce with every visitor. Third-party modules that emit their scripts through `SecureHtmlRenderer` are covered without changes.
- **module-modern-frontend** — Magento's built-in page cache stores, with each entry, the authorizations the page collected while it rendered, and puts them back on every hit. A page served from it no longer blocks its own scripts.

### Changed

- **module-modern-frontend** — the runtime configuration (translations, section data, UX flags, icon base, pre-paint, section prefetch) travels as `<script type="application/json" data-mage-obsidian-config="…">` data blocks instead of inline scripts that set `window.__MAGE_OBSIDIAN_*__`. The browser does not execute them, so the policy has nothing to authorize. The contract schema moves to 1.2.0.
- **module-modern-frontend** — the checkout and the multi-address billing step no longer allow inline styles. The styles the storefront emits there are authorized by hash. A module that needs the exception declares the page through DI; no store configuration allows inline styles on a page the code did not declare.
- **module-storefront** — the password visibility toggle reads its icons with `readPageConfig()`.

### Fixed

- **module-modern-frontend** — a page served from Magento's built-in page cache went out with the platform's default policy (report-only, with `'unsafe-inline'`) instead of MageObsidian's. On a cache hit Magento loads no theme, so the theme detector answered "not a MageObsidian theme". When no theme has been loaded yet on the storefront, the detector now uses the theme configured for the store view. The strict inline policy of 4.1.3 had the same gap.

### Upgrade notes

- Update the framework and the storefront together, and rebuild every theme. Composer enforces it: `module-modern-frontend` 4.3 conflicts with `module-storefront` and `component-modern-frontend` releases before 4.3. The 4.3 harness installs engine 4.2.0, the first that reads contract 1.2.0. An older engine in `vite/` fails the build with *Schema version mismatch*, on purpose: a theme built by it would render pages without translations or section data.
- After deploying, run `bin/magento cache:clean full_page block_html`, and purge Varnish or Fastly. Pages and blocks cached before the upgrade carry a nonce in their HTML. Under the built-in page cache, entries stored before the upgrade are rendered again on their own.
- Place a test order with every payment method the store runs. A payment method that injects its own `<style>` element is blocked; the [payment pages](../guides/features/content-security-policy.md#payment-pages) section explains the options.
- Code that reads `window.__MAGE_OBSIDIAN_*__` keeps finding them once the runtime has started. Code that runs before it reads the data block with `readPageConfig()`.
- A store that had set report-only on purpose gets enforce with this release. Turning the recommended policy off through DI brings back the mode its configuration asks for.
- To roll back, go back to the previous release and run `bin/magento cache:clean full_page`.

---

## Framework 4.2.0 — 2026-11-02

Engine only. It prepares the runtime for the data blocks of 4.3.0 and changes nothing on a store that stays on this release.

### Added

- **js-package-utils** — `mage-obsidian/runtime/pageConfig.ts`, with `readPageConfig()`, to read the configuration the server hands to the runtime. It reads the `data-mage-obsidian-config` data block and, on a server from before the data blocks, falls back to `window.__MAGE_OBSIDIAN_*__`.
- **js-package-utils** — the build engine accepts contract 1.2.0.

### Upgrade notes

Nothing to do. The PHP packages are the 4.1.4 ones apart from their version.

---

## Framework 4.1.4 — 2026-10-25

### Fixed

- **module-modern-frontend** — on Magento Open Source 2.4.7 without patches, every storefront page rendered with an empty body: no header, content or footer. Since 4.1.0 the framework asked Magento for its list of payment pages through a class that `magento/module-csp` only ships from a later 2.4.7 patch on, and the page failed to build without it. The framework now reads that list from Magento when Magento has it, as before, and otherwise uses its own: the checkout, the order confirmation and the multi-address billing step. Scripts on those pages keep their subresource integrity hashes in both cases.

### Upgrade notes

Nothing changes on Magento 2.4.8 or later, on Mage-OS, or on a patched 2.4.7. On a 2.4.7 store, run `bin/magento setup:di:compile` after updating, as for any framework release.

---

## Framework 4.1.3 and storefront 4.2.1 — 2026-10-25

In a store whose store views use different themes, MageObsidian now acts only in the store views whose theme is a MageObsidian theme. A store view on any other theme gets Magento's own behaviour, as if MageObsidian were not installed. Store views on a MageObsidian theme do not change.

### Changed

- **module-modern-frontend** — the strict Content Security Policy, where an inline script or style runs only with a nonce or a hash, is applied while the request runs and only under a MageObsidian theme. `config.xml` no longer sets `csp/policies/storefront/scripts/inline` or `csp/policies/storefront/styles/inline`. The checkout and the multi-address billing step keep inline styles, as before, unless the store configured those pages itself.

### Fixed

- **Widgets** (`module-catalog`, `module-sales`) — under another theme, the product list, new products, recently viewed, recently compared and orders and returns widgets keep Magento's templates. They used to switch to templates only a MageObsidian theme has, and rendered empty.
- **CMS content** (`module-storefront`) — under another theme, pages and blocks are no longer wrapped in `div.cms-content`, and Page Builder content leaves the filter as Magento wrote it: no styles handed over for hashing, no image dimensions added, no behaviour scripts. That includes the emails those store views send.
- **Head metadata** (`module-storefront`) — under another theme, the meta description is not derived, `robots` is not extended and no social metadata is added.
- **Showcase** (`module-showcase`) — a demo profile a visitor brings from another store view of the same domain changes nothing under another theme: no configuration override, no cache variation, no telemetry.

### Upgrade notes

Only a store with a store view on a theme that is not a MageObsidian theme sees a difference. In those store views, after the next `cache:flush`:

- widgets, CMS content and the `<head>` render as Magento renders them;
- the Content Security Policy is the one Magento and the store's own configuration produce. To keep those store views as strict as before, set `csp/policies/storefront/scripts/inline` and `csp/policies/storefront/styles/inline` to `0` for their website. `config:set` rejects these paths, because `Magento_Csp` does not declare them in `system.xml`; write them in the `system` section of `app/etc/env.php` or `app/etc/config.php` instead.

A store view counts as a MageObsidian store view when its theme is in the contract. A theme that inherits from `MageObsidian/default` has to ship its own [`etc/mage_obsidian_compatibility.xml`](../reference/contract.md#etcmage_obsidian_compatibilityxml); inheriting is not enough. To check:

```bash
bin/magento mage-obsidian:frontend:config --show --themes
bin/magento mage-obsidian:frontend:doctor
```

The first lists the themes in the contract. In the second, a *Contract drift* warning means the contract is older than the enabled themes; `bin/magento mage-obsidian:frontend:config --generate` regenerates it, and so does every static content deploy.

---

## Framework 4.1.2 — 2026-10-15

### Fixed

- **module-modern-frontend** — a cached block keeps only the Content Security Policy hashes of the inline styles and scripts it rendered itself, its children's included. Magento's block cache stored every hash collected in the request up to that block and restored them on every hit, so on a listing with layered navigation the `style-src` list grew with each filter combination visited, until the response header outgrew the web server's buffer and the page answered 502.

### Upgrade notes

The fix replaces `Magento\Csp\Model\BlockCache` through a preference. If another module also prefers that class, only one of the two applies.

Blocks cached before the upgrade still carry the hashes they accumulated. Clean the block cache once after deploying:

```bash
bin/magento cache:clean block_html
```

---

## Storefront 4.2.0 and theme-default 4.2.0 — 2026-10-15

`theme-default` 4.2.0 requires storefront `^4.2`: its product page relies on styles that ship in `module-storefront` 4.2.0. Upgrade them together.

### Added

- **Compare and wish list buttons** (`module-storefront`) — they show progress while the request runs: a ring around the round buttons on product cards, and a spinner in place of the icon on wider buttons. Under reduced motion the indicator stays still.
- **Product page** (`theme-default`) — wish list and compare are two buttons side by side under add to cart, and read "Remove from Wish List" and "Remove from Compare" once the product is in the list. The price alert, stock alert and email to a friend links stand in a list of their own.
- **Compare page** (`theme-default`) — each product shows its image with a remove button over it, then add to cart or choose options, and the wish list as an icon.

### Fixed

- **Listings** (`module-storefront`) — on cards that a filter, sort or page change swaps in, the compare and wish list buttons show whether the product is already in the list. Before, they looked unpressed, and pressing one removed the product.
- **Catalog** (`module-catalog`) — the round compare button of a compared product fills with the accent color and keeps its icon visible.
- **Forms** (`module-storefront`) — selects draw their own chevron with room from the border, so the selected text no longer runs into it.
- **Wish list** (`theme-default`, `module-wishlist`) — remove and edit sit over the image as icons, quantity and add to cart share one row that wraps on narrow cards, and the note field is compact.
- **Header** (`theme-default`) — the pinned bar blurs the page scrolling under it again. Since 4.1.0 the content showed through it sharply, because the name the header carries for page transitions kept the blur from reaching the page; the header now carries it only while a transition runs.
- **Search** (`theme-default`) — the related search terms no longer sit between two rules.

### Upgrade notes

Regenerate the critical CSS after upgrading. The inlined copy keeps the header rule from 4.1.0, and with it the header stays without blur until it is regenerated:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle=catalog_category_view
```

Repeat it for every handle you generate critical CSS for; see [Generating the critical CSS](../guides/features/performance.md#generating-the-critical-css).

---

## Framework 4.1.1 — 2026-10-13

### Changed

- **component-modern-frontend** — the Vite harness requires engine `^4.1.0`, so builds get the engine changes of 4.1.0 below.

### Upgrade notes

Install 4.1.1, not 4.1.0 alone. The scripts that `module-modern-frontend` 4.1.0 ships import runtime modules that only exist from engine 4.1.0 on, and the 4.1.0 harness still installs engine 4.0.1, so a theme build with it fails on the import.

Engine 4.1.0 was published on 2026-10-13 at 13:38 UTC. Until 2026-10-14 at 13:38 UTC, pnpm 11 refuses it under `minimumReleaseAge`. Either wait, or exempt that one version for the install:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.1.0"]' pnpm install --frozen-lockfile
```

---

## Framework 4.1.0 — 2026-10-13

### Added

- **js-package-utils** (`mage-obsidian` on npm) — the build writes a `sha384` `integrity` hash for every chunk into the Vite manifest.
- **module-modern-frontend** — on the checkout, the order confirmation and the billing step of multi-address checkout, module scripts, `modulepreload` links and the import map carry `integrity` and `crossorigin`. See [Subresource Integrity on payment pages](../getting-started/deploy.md#subresource-integrity-on-payment-pages).
- **module-modern-frontend** — `setup:static-content:deploy` checks every published script against its manifest hash and warns about the ones that differ, since browsers would refuse to run them on payment pages; with `MAGE_OBSIDIAN_STRICT_DEPLOY=1` it fails the deploy.
- **js-package-utils** — cookies written by the storefront runtime use the path, domain, lifetime and `Secure` flag the store publishes, instead of fixed values.

### Fixed

- **js-package-utils**, **module-modern-frontend** — cached private sections are scoped to the website, store view and currency that produced them. A cache produced by another scope, or stored before scoping existed, is dropped instead of shown.
- **js-package-utils** — clearing a cookie also clears its host-only variant, and the session marker cookie stays host-only.
- **module-modern-frontend**, **module-modern-frontend-twig** — where the page's `style-src` allows inline styles, the `style` Twig tag and the critical CSS are delivered from a nonced script that adopts them as a stylesheet.
- **module-modern-frontend-twig** — the `number` filter returns a non-numeric value unchanged instead of formatting it.
- **js-package-utils** — a theme without `web/theme.config.js` builds as if it had an empty one and inherits its parents' values. Until 4.0.2 the build stopped with `Cannot read properties of null (reading 'ignoredCssFromModules')`.

### Upgrade notes

Superseded by 4.1.1; see above.

---

## Storefront 4.1.0 and theme-default 4.1.0 — 2026-10-13

The storefront packages require framework `^4.1`, and `theme-default` requires storefront `^4.1`. Upgrade them together.

### Added

- **Store configuration followed** — configured customer attributes, address fields and password policy in the account and checkout forms; tax display settings for cart, checkout and product prices; mini cart display limits and the redirect to the cart; layered navigation counts, search length, send-to-friend recipients and other catalog limits; links to features the store disabled are hidden.
- **Checkout and cart** — saved billing addresses, offline payment instructions and the purchase order number, cart validation and line messages, a paged cart, cross-sells that add to the bag, wish list and compare, a carrier renderer extension point, and print, downloads and an account offer on the success page.
- **In-store pickup** — new package `module-inventory-in-store-pickup`: a delivery method selector and a pickup location finder over the MSI pickup endpoints. See [In-store pickup](../guides/modules/in-store-pickup.md).
- **CAPTCHA and reCAPTCHA** — the login CAPTCHA once failed attempts require it, and reCAPTCHA on the cart coupon form and the wish list share form.
- **Catalog** — configurable swatches on listing cards, with the complete variant priced and added from the card; the category image; tier prices, quantity increments and stock on the product page; a click-to-load facade for provider videos; search suggestions; product views and search terms recorded from cached pages; new, recently viewed and recently compared product widgets.
- **Account and sales** — saved wish list options, ratings, notes and quantity updates; comments, status, print, reorder and tracking on order documents; bundle, downloadable and fixed tax lines in order emails; the recently ordered sidebar and the orders and returns widget.
- **Storefront chrome** — store group switcher, configured logo, welcome message and copyright; compare and wish list sidebars; account entry points in the mobile menu; Google Ads tags and conversion reporting; RSS feed discovery and links; stock alert unsubscribe from the email link; full-bleed Page Builder rows; the persistent cart greeting with "not you?".
- **Security** — the storefront's own scripts carry Subresource Integrity on payment pages, with framework 4.1.

### Fixed

- **Checkout** — a guest whose email already has an account is offered to sign in and can still continue as a guest, as on Luma. It was blocked before.
- **Wish list** — sharing sends the wish list being viewed instead of the default one.
- **Catalog** — product cards in a row share one height, with their actions aligned at the bottom.
- **Header** — the main bar stays pinned at the top while scrolling.
- **Cached pages** — the site config publishes the store view and currency, so cached sections from another store view or currency are not shown.

---

## Framework 4.0.2 — 2026-10-07

### Changed

- **component-modern-frontend** — the Vite harness requires engine `^4.0.1` and Vue `^3.5.42`. Builds now get the two engine fixes from 4.0.1: a child theme inherits its parents' `theme.config.js` values, and the ancestor CSS sources stop at `includeCssSourceFromParentThemes: false`.

### Security

- **component-modern-frontend** — the harness lockfile resolves `@vue/server-renderer` 3.5.43, `source-map-js` 1.2.2 and `brace-expansion` 2.1.7, which close the advisories open against the harness.

### Upgrade notes

Run `composer update 'mage-obsidian/*'`, then `pnpm install` in `vite/`. `mage-obsidian` 4.0.2 on npm carries the same engine code as 4.0.1; only its development tooling changed.

---

## Framework 4.0.1 — 2026-10-06

### Fixed

- **js-package-utils** (`mage-obsidian` on npm) — a child theme inherits its parents' `theme.config.js` values. The defaults are applied after the merge, so a parent's `vue.runtimeOnly: true` or `ignoredCssFromModules: "all"` is no longer reset in the child.
- **js-package-utils** — the ancestor themes' CSS sources stop at the nearest ancestor that sets `includeCssSourceFromParentThemes: false`, instead of always reaching the root theme.
- **module-modern-frontend** — a contract regenerated with `mage-obsidian:frontend:config --generate` takes effect without reloading PHP-FPM, also with `opcache.validate_timestamps=0`.
- **module-modern-frontend-cli** — `mage-obsidian:generate:theme` writes `includeCssSourceFromParentThemes`, the key the engine reads, instead of `includeParentThemes`, which nothing read.

### Upgrade notes

`^4.0` already resolves the PHP packages to 4.0.1. The Vite harness still installs engine 3.2, so the two engine fixes reach a build once the harness requires engine 4.0.1.

---

## Storefront 4.0.1 — 2026-10-06

### Fixed

- **theme-base** — nine templates failed with a fatal error on PHP 8.3 and 8.4, because the license header sat in a closed PHP block before `declare(strict_types=1)`.
- **theme-base** — `root.phtml` read `$headAssets`, which Magento 2.4.7 never assigns, so every page returned HTTP 500 on 2.4.7.

### Upgrade notes

Nothing to do: `^4.0` already resolves to 4.0.1.

---

## 4.0.0 — 2026-10-06 { #4-0-0 }

### Highlights

- **Stable.** 4.0.0 is the first stable release of the monorepo era.
- **Two release trains.** The framework and the storefront each release all their packages under one version.
- **Monorepos.** The framework and the storefront now live in one repository each.

### Upgrade notes

See the [upgrade guide from 3.x to 4.0](../upgrade/3-to-4.md).

### Deprecated

Nothing.

### Version map

Last version of each package before 4.0, and the 4.0.0 release.

| Package | Last before 4.0 | 4.0.0 |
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

## Before 4.0

!!! note "Where this starts"
    The whole stack was cut to `2.0.0` together on **22 June 2026**, and that is where this log
    begins. Anything older predates the current line.

---

## September 2026 { #2026-09 }

### Navigation without blank frames

Following a link inside the store no longer flashes a blank screen or a header over an empty body on
a slow phone. The previous page stays on screen until the next one has parsed its main content, and
a thin progress bar and a screen-reader announcement acknowledge the click at once. First visits,
arrivals from other sites and reloads still paint progressively, so first-load metrics do not move.
See [Navigation continuity](../guides/themes/navigation.md).

- **module-storefront** 3.23.0 — hold the previous page until the next has its main content
  (`mage_obsidian/navigation/retain`, on by default); click progress indicator; requires core ^2.22
- **module-modern-frontend** 2.22.0 — inlined head scripts are printed without their source
  file's license header (`RuntimeScriptReader`)
- **module-modern-frontend-twig** 2.7.1 — `inline_view_file` drops a view file's license header
- **theme-default** 3.21.3 — translation of the progress announcement

### Builds without a database

A store can now build MageObsidian in a phase with no database and under another root path, then
deploy the result: the model of Adobe Commerce Cloud and of any pipeline that ships an artifact.
Static deploy regenerates the frontend contract from the filesystem, with paths relative to the
Magento root, and the Vite build can be skipped, checks it can write before emptying anything, and
honours theme exclusions. See [Adobe Commerce](../getting-started/adobe-commerce.md#building-without-a-database).

- **mage-obsidian** 3.2.0 — resolve contract paths against the Magento root; accept schema 1.1.0;
  `MAGE_OBSIDIAN_BUILD_CONCURRENCY`
- **component-modern-frontend** 2.7.0 — require engine ^3.2.0
- **module-modern-frontend** 2.21.0 — themes read from the filesystem; contract regenerated in
  static deploy with root-relative paths (schema 1.1.0); `MAGE_OBSIDIAN_SKIP_VITE_BUILD`, write
  checks and theme exclusions in the Vite build; critical CSS read from `web/critical/`; CMS
  baseline status per theme
- **module-modern-frontend-cli** 2.9.0 — critical CSS written to `<theme>/web/critical/` with
  relative font URLs, which the core resolves for the serving store; CMS baseline row in the
  doctor; requires core ^2.21

**Upgrading:** regenerate each theme's critical CSS after upgrading; the old file under
`web/generated/critical/` is dropped by the next Vite build.

### Guest checkout that asks to sign in, and messages that repeat

With a downloadable product in the bag, Magento refuses guest checkout by default. Natively the
checkout buttons ask the guest to sign in; ours navigated to `/checkout`, which bounced back to the
cart, and the "Guest checkout is disabled." message showed only on the first try. The buttons now
send the guest to sign in with a `referer` back to checkout, the sign-in page returns there, and a
session message the server sends again always shows.

- **module-checkout** 3.12.1 — the cart page and mini-cart checkout buttons lead a guest to sign in
  when the cart refuses guest checkout
- **module-customer** 2.4.1 — a sign-in that carries a `referer` returns to it
- **module-storefront** 3.22.1 — show a repeated session message when its cookie was cleared
- **theme-default** 3.21.2 — pass the sign-in URL to the checkout buttons

### Installs that hold up outside our environment

Fixes found installing the stack on a store it was not built on: defaults that only worked in our
own environment, checks that failed a healthy deploy, and a policy that blocked payment pages.

**A fresh install serves built assets.** `module-modern-frontend` shipped HMR switched on, and
Magento only overrides that flag in production mode, so a new store in the default mode asked a
Vite dev server that was not running for every asset: all of them returned 404 and no island
mounted. HMR is now **off by default** and opt-in. `mage-obsidian:frontend:hmr --enable` and
`mage-obsidian:frontend:dev --up` still turn it on. If you use the dev server and never saved the
flag yourself, run `bin/magento mage-obsidian:frontend:hmr --enable` once after upgrading; the
doctor reports "HMR disabled" until you do.

**The doctor reports Adobe Commerce coverage.** On an Adobe Commerce install,
`mage-obsidian:frontend:doctor` adds a section listing the Commerce-only storefront families, the
Commerce modules behind each one and whether a MageObsidian module covers it.

**A production build no longer asks for dev server settings.** `mage-obsidian` 3.1.0 validates the
dev server variables only with `--dev-server`, and only `VITE_SERVER_HOST` and `VITE_SERVER_PORT`
are required. Without a terminal it never prompts. Before, a build without `vite/.env` opened a
prompt, exited 1 and aborted `setup:static-content:deploy` in any CI.

**PHP 8.3 is required.** Every MageObsidian Magento module now declares `"php": ">=8.3"`, and
`module-modern-frontend` requires Magento 2.4.7 or later. The code uses typed class constants, so
on PHP 8.2 Composer installed the packages and `setup:di:compile` then failed with a parse error.
**PHP 8.2 is no longer supported.**

**A failed compile keeps the CMS delta you had.** When the Tailwind binary was missing, timed out
or failed, `module-modern-frontend` wrote an empty delta over the last good one, and the classes
the build did not cover lost their styles until the next successful save. The previous stylesheet
now stays in place. A compile that fails with the binary installed is logged; a missing binary is left
to the doctor, which already reports it.

**The frontend contract is regenerated only when the module list is written.** Every write to
`config.php` or `env.php` regenerated it, so a failure there broke `deploy:mode:set` and
`setup:config:set`. It now runs only when the `modules` section is written, and a failure is logged
with the command to run instead of failing the write. A contract that fails its schema no longer
leaves the `.php` file rewritten either: both files are written only after validation passes.

**Payment pages allow inline styles again, and the pre-paint survives a strict policy.** Magento
enforces the policy on `checkout_index_index` and `multishipping_checkout_billing`, and our
storefront-wide `styles/inline=0` blocked the inline styles payment extensions inject there. Both
pages are back to Magento's default. The pre-paint now applies its rules through a constructable
stylesheet, which `style-src` does not govern, and falls back to a `<style>` element only in
browsers without them.

**Static deploy reports themes with no Vite build.** A theme whose build output was missing or
empty passed the deploy in silence. It is now named in a warning. Set `MAGE_OBSIDIAN_STRICT_DEPLOY=1`
to turn that warning, and a failure to publish the build, into a failed deploy.

**Source-writing commands refuse production mode.** `mage-obsidian:generate:module`, `:theme`,
`:component` and `mage-obsidian:i18n:collect` exit with an error in production mode instead of
failing halfway through a write. `mage-obsidian:frontend:dev` is unchanged.

**Page Builder classes stay out of the CMS delta.** `pagebuilder-*` classes never resolve to a
Tailwind rule and filled the delta's unresolved list. They are skipped by default; the prefix list
is an `ignoredClassPrefixes` argument of `ContentExporter` in `di.xml`.

**The Vite harness installs outside our own environment.** `component-modern-frontend` shipped
`vite/pnpm-workspace.yaml` with a pnpm store under `/home/www` and the supply-chain release-age
check switched off, both settings of our local environment. On any machine where `/home/www` is not
writable, `pnpm install` failed. Both are gone; if you relied on that store path, set
`pnpm_config_store_dir` in your environment. The harness now declares `engines.node >=22.13`, the
floor of the pnpm version it pins. Upgrading an install whose `vite/node_modules` was created with the old store path: delete
`vite/node_modules` once, or pnpm aborts without a terminal with
`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`.

- **module-modern-frontend** 2.20.0 — HMR off by default; contract validated before writing and
  regenerated only on module-list writes; CMS delta kept on a failed compile and Page Builder classes
  skipped; inline styles back on the payment pages and a CSSOM pre-paint; deploy warning for themes
  with no Vite build; Adobe Commerce storefront inventory; PHP 8.3 and Magento 2.4.7
- **module-modern-frontend-cli** 2.8.0 — Adobe Commerce section in the doctor; source-writing
  commands refuse production mode; requires core ^2.20
- **component-modern-frontend** 2.6.0 — drop our environment's pnpm settings from the harness;
  require engine ^3.1.0 and Node 22.13
- **mage-obsidian** 3.1.0 — validate dev server settings only with `--dev-server`
- **module-catalog** 3.12.0 — place the filter column where the page layout declares it
- **theme-base** 3.13.1 — give the side columns of `2columns-right` and `3columns` the classes
  the filter column needs
- **module-storefront** 3.22.0, **module-showcase** 1.5.0 — ship the collected `en_US` dictionary
- PHP 8.3 floor: **module-catalog-search** 2.2.0, **module-checkout** 3.12.0, **module-customer**
  2.4.0, **module-downloadable** 2.2.0, **module-gift-message** 2.2.0, **module-instant-purchase**
  2.2.0, **module-inventory-stock-visualizer** 1.2.0, **module-modern-frontend-twig** 2.7.0,
  **module-multishipping** 2.1.0, **module-persistent** 2.1.0, **module-product-alert** 2.1.0,
  **module-review** 2.3.0, **module-sales** 2.4.0, **module-search** 1.3.0, **module-send-friend**
  2.2.0, **module-vault** 2.3.0, **module-wishlist** 2.3.0

---

## August 2026 { #2026-08 }

### Checkout served from the full-page cache

The checkout is now a cacheable public shell with the private half delivered through customer-data,
instead of an uncacheable page. The shell can be toggled per store.

- **module-checkout** 3.3.0 — serve the checkout page from the full-page cache; seed the island from
  the customer-data section; fill the shipping form from the customer address book; show selected
  options under each summary line
- **module-modern-frontend** 2.14.0 — cacheable checkout shell flag
- **module-modern-frontend** 2.15.0 — the section store reports whether its cached snapshot is unsynced
- **theme-default** 3.8.0 — inline only the cacheable half of the checkout config; label the saved
  address picker

### Cacheable listing fragments

Layered navigation, sorting and paging are served as cacheable fragments, so a filtered listing no
longer costs a full uncached page render.

- **module-search** 1.0.0 — new module: filters, sorting and paging as cacheable fragments
- **module-storefront** 3.7.0 — announce listing navigation so enhancers rebind after a swap

### Feature switchboard for demo stores

- **module-showcase** 1.0.0 – 1.2.0 — new module: switch MageObsidian features per visitor, offer the
  cacheable checkout as a visitor switch, and report the active feature set as New Relic attributes

### Static deploy verification

**Static deploy verification no longer cries wolf.** The check added in `module-modern-frontend`
2.15.0 read `--language`'s default value, `all`, as if it were a locale, so it looked under a
`pub/static/<area>/<theme>/all/` that Magento never writes and reported a flawless deploy as
entirely missing. It now resolves the sentinel through Magento's own `LocaleResolver`, honours
`--theme`, `--exclude-theme` and `--exclude-language`, and **warns instead of aborting** the deploy.

- **module-modern-frontend** 2.15.1 — resolve `--language all` through `LocaleResolver`; warn
  instead of aborting

---

## July 2026 { #2026-07 }

The month the storefront line moved to `3.x` (21 July) and then grew a reactive layer on top of it.

### Optimistic UI and a typed storefront event bus

Every cart, wishlist, compare, catalog and checkout mutation now dispatches `before` / `after` /
`failed` events on a typed bus. The UI projects the change before the server confirms it and settles
when it does — counters flash, toasts fire, and in-flight operations are tracked centrally.

- **js-package-utils** 2.5.0 — observer-style event manager
- **js-package-utils** 2.6.0 — typed storefront events with sticky dispatch and a DOM mirror;
  `patchSection` for projecting a change ahead of the server; in-flight operation tracking;
  optimistic-UI runtime config
- **module-modern-frontend** 2.11.0 — storefront event manager singleton
- **module-modern-frontend** 2.12.0 — island lifecycle events and section patching wired into the
  runtime; optimistic-UI storefront flag
- **module-storefront** 3.2.0 – 3.4.0 — events around every cart mutation; cart, wishlist and compare
  mutation events; search mutation events from the autocomplete; toasts driven by the notification
  event; the optimistic feedback layer for buttons, notices and value flashes
- **module-checkout** 3.1.0 — cart page driven by the event bus; checkout mutation and step-change
  events; mini-cart items removed optimistically
- **module-catalog** 3.1.0, 3.3.0 — variant, bundle, gallery and product-option events

### Islands that hydrate over server-rendered markup

Islands no longer pop in over an empty container: the server renders the markup the island adopts,
and development builds report hydration drift when the two disagree.

- **module-modern-frontend** 2.9.0 — server-side placeholder inside island markers
- **module-modern-frontend** 2.11.0 — islands rendered with hydratable server markup; hydration drift
  reported in development builds; doctor flags eager islands that render an empty container
- **js-package-utils** 2.5.0 — mount islands from server markup and diff for drift; `island-ssr` CLI
  to render an island's initial markup
- **js-package-utils** 2.6.1 — flag a marker once its island has finished rendering
- **module-modern-frontend-twig** 2.3.0 — island markup and icon classes exposed to templates
- **theme-default** 3.2.0 — server-render the markup hydrating islands adopt

### Personalised content drawn before the first paint

Customer-data counters and the sign-in state are painted from a declaration in `di.xml`, before the
first frame, so personalisation no longer arrives as a visible flicker.

- **module-modern-frontend** 2.12.1 — draw customer-data counters before the first paint
- **module-storefront** 3.4.3 — declare the header counters
- **module-customer** 2.0.4 — account flag declared and the sign-in placeholder gated
- **theme-default** 3.4.5 — the pre-paint runtime owns the sign-in placeholder

### Tailwind for CMS content

Classes typed into CMS pages and blocks were invisible to the build. Content is now exported, scanned
and compiled on demand, served as a delta stylesheet behind a stable URL and an ETag.

- **module-modern-frontend** 2.11.0 — compile Tailwind classes the build never saw; export content for
  scanning; delta stylesheet from a stable URL with an ETag; per-page/block opt-out; the `Icon`
  component and Vue islands placeable from content via widget and directive
- **module-modern-frontend-cli** 2.4.0 — `cms:export` and `cms:jit` commands, wired into the doctor
- **js-package-utils** 2.5.0 — scan exported CMS content for Tailwind classes and pin the list per theme

### Cross-document view transitions

- **module-storefront** 3.3.0, 3.4.0 — transitions scoped to catalog moves; product cards reordered
  with duplicate names guarded
- **module-catalog** 3.2.0, 3.3.0 — the gallery image named as the card morph target; cards classed and
  the gallery swap calmed
- **theme-default** 3.3.0, 3.4.0 — the chrome held still across transitions; rules moved into a
  stylesheet, animating cards and cart lines

### A shared field system and UI primitives

- **module-storefront** 3.4.0 — a shared field component with required and error states; checkbox and
  slot primitives; button, link and field primitives as layered components

### Navigation

- **module-storefront** 2.1.0 — priority+ primary nav island with an overflow menu
- **module-storefront** 2.2.0 — nested mega menu with desktop flyouts and a mobile accordion;
  configurable mobile brand and home link
- **module-storefront** 3.1.0 — cache-tagged nav block for ESI fragments; menu tree cached in
  `block_html` with a 1 h TTL; category URL rewrite lookups batched into one query
- **module-catalog** 3.5.0 — layered navigation as a drawer on mobile
- **theme-default** 3.1.0, 3.4.0, 3.7.0 — nav blocks served as ESI fragments with a TTL; the primary nav
  split by container queries instead of client-side measuring; drawer filters and a two-row mobile toolbar

### One-page checkout layout

The checkout ships in two layouts behind a config flag: the stepped wizard, or a reactive one-page
layout.

- **module-checkout** 2.1.0 — reactive one-page checkout layout
- **module-modern-frontend** 2.8.0 — checkout layout mode config flag
- **module-checkout** 2.2.0 — native checkout configuration respected (agreements, guest login, summary
  cap, `display_billing_address_on`)

### MSI stock visualizer

- **module-inventory-stock-visualizer** 1.0.0 — new module: an availability panel routed by product
  type, redesigned around a segmented source rail, server-rendered and skipped entirely for
  out-of-stock products

### Twig engine

- **module-modern-frontend-twig** 2.1.0 – 2.5.0 — placeholder markup forwarded through `render_vue`;
  namespace aliases and `@parent` template inheritance; `inline_view_file` to embed a view file
  verbatim; `script()` to load a Vite enhancer without a rendering block

### Diagnostics

- **module-modern-frontend** 2.10.0, 2.11.0 — detect a page cache key that ignores `X-Magento-Vary`;
  report the Tailwind binary and unresolved CMS classes
- **module-modern-frontend-cli** 2.3.0, 2.4.0 — page cache vary handling reported; templates scanned for
  eager islands without hydration

### Speculation rules

- **module-storefront** 3.6.0 — configurable speculation rules

---

## June 2026 — the 2.0.0 line { #2026-06 }

The whole stack was cut together on 22 June: core engine, CLI, Vite harness, JS engine, the optional
Twig engine, `module-storefront`, both themes, and the compatibility modules for catalog, search,
checkout, customer, sales, wishlist, reviews, vault, gift message, downloadable, multishipping,
persistent, product alert, send-friend and instant purchase.

### Vue islands

- **module-modern-frontend** 2.0.0 — Vue components rendered as lazy-hydrated islands; `@api` interfaces,
  drift detection and hardening
- **js-package-utils** 2.0.0 — island hydration runtime
- **module-modern-frontend** 2.1.0 — customer-data section hydration deferred to idle, off the critical path
- **module-modern-frontend** 2.2.0, 2.2.1 — `modulepreload` of the eager island dependency graph, emitted
  inline per marker so body-end islands are covered too

### Critical CSS

- **js-package-utils** 2.4.0 — Beasties critical-CSS extractor
- **module-modern-frontend** 2.4.0 — critical-CSS path and per-theme HTML-minify opt-out
- **module-modern-frontend-cli** 2.2.0 — critical-CSS generation command
- **theme-base** 2.1.0 — stylesheet deferred per page when critical CSS exists

### Optional Twig engine

- **module-modern-frontend-twig** 2.0.0 — a `.twig` engine coexisting with `.phtml`, with i18n, eager
  mount and html-safe filters, a responsive `image` helper, a `json_ld` helper and DI-registered extensions

### SEO, images and i18n

- **module-modern-frontend** 2.0.0 — schema.org JSON-LD (Organization, WebSite, BreadcrumbList, Product);
  CWV-friendly image render helper
- **js-package-utils** 2.2.0 — i18n facade for plain ESM enhancers
- **module-modern-frontend-cli** 2.0.2 — `$t` phrases collected from `.ts` and `.js` sources
- **theme-base** 2.0.1 — translation dictionary preloaded off the island bootstrap chain

### Developer workflow

- **module-modern-frontend** 2.0.0, 2.3.0 — dev diagnostics core and client-side dev-server guard; Vite dev
  server lifecycle managed via process group; nginx proxy snippet derived from config; `DevWorkflow` and
  `ThemeSelector`
- **module-modern-frontend-cli** 2.0.0, 2.1.0 — doctor reports ignored config files; `jsconfig` and
  `.gitignore` scaffolding for editor types; one-shot `--up`/`--down` and a theme picker for `frontend:dev`
- **js-package-utils** 2.3.0 — theme prompt when `--dev-server` omits `--theme`
