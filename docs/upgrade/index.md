---
description: "Upgrade notes for each minor release of MageObsidian 4.x, with every manual step and deprecation."
---
# Upgrade notes

One section per minor release of 4.x with any manual step and every deprecation.

## Unreleased { #unreleased }

Framework (*unreleased*), storefront (*unreleased*) and `theme-default` (*unreleased*). See the [changelog](../project/changelog.md#unreleased) for the full list of changes. Manual steps and breaking fixes:

- **HMR `env.php` pin in `default` mode.** Outside `developer` mode, `mage_obsidian/hmr/enabled` now takes effect only when `system/default/mage_obsidian/hmr/enabled` is pinned in `app/etc/env.php` or `app/etc/config.php` (`production` never runs HMR). On `default`-mode development installs, run `bin/magento mage-obsidian:frontend:hmr --enable` once (or `mage-obsidian:frontend:dev --up`) to write the pin into `app/etc/env.php`. See [HMR](../guides/features/hmr.md).
- **Run `setup:di:compile` for updated constructors.** `MageObsidian\ModernFrontend\Model\Config\ConfigProvider`, `MageObsidian\ModernFrontend\Service\Dev\DevWorkflow`, `MageObsidian\ModernFrontendCli\Console\Command\FrontendHmrCommand` and `MageObsidian\Wishlist\Plugin\CustomerData\WishlistSection` have new constructor parameters. Run `bin/magento setup:di:compile` (or remove `generated/code` in `developer` mode) after updating.
- **Interceptor targets validated strictly.** Any JS interceptor whose `target` is not a `Vendor_Module::path` `.js` or `.ts` module identifier (including `@/…` aliases, relative paths, bare specifiers and `.vue` files) now fails the Vite build instead of being skipped with a warning. Review custom `module.config.ts` declarations against [JS interceptors](../guides/modules/interceptors.md).
- **`ADDRESS_FIELD_LABELS` replaced by `addressFieldDefaults()`.** `MageObsidian_Storefront::js/address` replaces the exported `ADDRESS_FIELD_LABELS` constant with `addressFieldDefaults()` so default labels are translated lazily through `i18n.$t()`. Update custom imports to call `addressFieldDefaults()`.
- **`theme-default` brand comes from store configuration.** `theme-default` now ships empty `branding/*` variables in `etc/view.xml` instead of demo copy. Set `general/store_information/name` (**Stores → Configuration → General → General → Store Information → Store Name**) and `design/footer/copyright` (**Content → Design → Configuration → Footer → Copyright**), or define `branding/*` in your child theme's `etc/view.xml`.
- **Compiled Twig prune grace and i18n gate.** Compiled Twig generation directories are kept for `3600` s (1 hour) before cron pruning, and the storefront CI i18n gate now rejects missing `en_US.csv`/`es_ES.csv` entries and literal English fallbacks in components.
- **Optional Cloudflare Turnstile module.** Install `mage-obsidian/module-cloudflare-turnstile` when you want Cloudflare Turnstile as a captcha type in Magento's ReCaptcha framework; see [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md).

## 4.6

Framework, storefront and `theme-default` 4.6.0. The full procedure is [From 4.5 to 4.6](4-5-to-4-6.md). The manual steps in short:

- **Header mode.** `mage_obsidian/storefront/header_mode` is `native` by default. A store with earlier MageObsidian data is kept on `islands` (the 4.5 header) by `setup:upgrade`; check it with `config:show` and `mage-obsidian:frontend:doctor`. A store with no earlier rows starts on `native`. Go back with `config:set mage_obsidian/storefront/header_mode islands`. See [The header](4-5-to-4-6.md#header).
- **Theme overrides.** A theme override of a header Vue component has no effect on `native`; the guide lists them with their Twig equivalents.
- **Browsers.** The native header needs the Popover API, from Safari 17, Chrome and Edge 114 and Firefox 125. See [Browsers](../getting-started/requirements.md#browsers).
- **Update together.** Update the framework, the storefront and `theme-default` in the same `composer update 'mage-obsidian/*'`.
- **Speculation.** `listing_eager_cards` defaults to `2`; set `0` to keep the 4.5 behavior. See [Speculation by surface](../guides/features/performance.md#speculation-surface).
- **Types.** `renderVueComponent()` and `render_vue` take `bool|string`; widen the signature of any plugin on them. A consumer that switches over all analytics events needs a case for `analytics:web_vitals`.

## 4.5

Framework, storefront and `theme-default` 4.5.0. The full procedure is [From 4.4 to 4.5](4-4-to-4-5.md). The manual steps and deprecations in short:

- **Rebuild.** Run `setup:upgrade`, `setup:di:compile` and a theme build, then flush the cache so cached HTML starts emitting `SiteConfig` v2.
- **Update together.** Update the framework and the storefront in the same `composer update 'mage-obsidian/*'`: storefront 4.5.0 needs the 4.5 engine to build.
- **Payment methods.** `withdraw_incompletable_methods` is `1` on every store, including one upgraded from 4.4, so a method the storefront cannot complete disappears from the checkout. To keep the old behaviour, set `0` before `setup:upgrade`. See [Payment methods](../guides/modules/payments.md#withdraw-incompletable).
- **Gateways that redirect.** A gateway with a hosted payment page must have its host in the `allowedHosts` argument of `RedirectPolicy`, which is empty by default; otherwise the shopper lands on the success page with an unpaid order. See [Handover and redirects](../guides/modules/payments.md#handover).
- **Login as Customer.** The opt-in saves the values Magento persists from now on. There is no automatic backfill; customers see a reconfirmation notice.
- **Deprecation, removed in 5.0.0.** The built-in GA4 and Google Ads code of `module-storefront`; install `mage-obsidian/module-google-analytics` to replace it. The package is not on Packagist yet, so add its repository first. See [Analytics](../guides/features/analytics.md#google-analytics).
- **Optional Magento modules.** Layouts no longer name `Magento_Msrp`, `Magento_GoogleAdwords`, `Magento_LoginAsCustomer*`, `Magento_OrderCancellationUi` or `Magento_ReCaptcha*` classes; require explicitly what your store relied on. See [Optional Magento modules](../guides/modules/optional-modules.md).

## 4.4

Framework 4.4.2, storefront 4.4.0 and `theme-default` 4.3.0.

### Publish and install order (`getFsDenyList`)

The Vite harness imports `getFsDenyList` from `mage-obsidian/vite/sharedPlugins.ts`, which ships in engine `mage-obsidian` 4.4.0. Install framework 4.4.2: from 4.4.1 on the harness requires the matching engine, and 4.4.2 also builds several themes in parallel without tripping Vite 8.4's build lock; the 4.4.0 harness still locks engine 4.3.0, and theme builds with it fail to resolve `getFsDenyList`.

When upgrading a store, update Composer packages and then refresh the Vite harness dependencies before building themes:

```bash
composer update 'mage-obsidian/*' twig/twig
pnpm --prefix vite install
```

The 4.4.2 harness installs engine 4.4.2, published on 2026-12-12 at 16:43 UTC. If you install before 2026-12-13 at 16:43 UTC, exempt that version explicitly for pnpm:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@4.4.2"]' pnpm --prefix vite install
```

### Run `setup:di:compile` for updated constructors

`MageObsidian\ModernFrontend\ViewModel\ViteResolver` now injects `Psr\Log\LoggerInterface` in its constructor. Run `bin/magento setup:di:compile` (or clear `generated/code` in developer mode) after updating so regenerated factories and interceptors match the new constructor signature.

### Allow `twig/twig ^3.31.1`

`mage-obsidian/module-modern-frontend-twig` 4.4.0 requires `twig/twig: ^3.31.1` for autoescape and sandbox security fixes. Include `twig/twig` in your `composer update` command so Composer can upgrade it alongside `mage-obsidian/*`.

### New ACL resource for HMR (`MageObsidian_ModernFrontend::hmr`)

The **Enable HMR** setting (`mage_obsidian/hmr/enabled`) moved to its own configuration section (`mage_obsidian_hmr`) protected by the `MageObsidian_ModernFrontend::hmr` ACL resource. Non-administrator roles that previously toggled HMR via `MageObsidian_ModernFrontend::config` must be granted `MageObsidian_ModernFrontend::hmr` explicitly under **System → User Roles**.

HMR remains forced off whenever Magento runs in `production` mode, regardless of the stored flag; it continues to work in `developer` and `default` modes.

### Private sections expire with the session cookie

Cached private sections in `localStorage` now expire once `web/cookie/cookie_lifetime` elapses since the last section load, when `mage-cache-sessid` disappears or carries another session's token (sign-in, sign-out or a closed browser), or when `private_content_version` disappears.

Snapshots stored before 4.4 carry no session marker, so each browser clears its cached private sections once on the first page load after upgrading and reloads them from the server automatically. No manual step is required.

Modules that want specific sections kept only for the current browser tab (`sessionStorage` instead of `localStorage`) can add them to `MageObsidian\ModernFrontend\ViewModel\SectionDataConfig` via the `sessionSections` DI argument.

### Store-scoped payment providers under `cacheable_shell`

When `mage_obsidian/checkout/cacheable_shell` is enabled, `MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders` now caches only providers explicitly listed in its `storeScoped` DI argument (by default `ccform`, `cc_card_config_provider`, `offline_payment_instructions_config_provider` and `offline_payment_checkmo_config_provider`).

If your store uses a third-party payment module whose checkout configuration is store-scoped (containing no customer- or quote-specific data), register its provider name in `etc/frontend/di.xml` so it is included in the cached shell:

```xml
<type name="MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders">
    <arguments>
        <argument name="storeScoped" xsi:type="array">
            <item name="vendor_payment_config_provider" xsi:type="string">vendor_payment_config_provider</item>
        </argument>
    </arguments>
</type>
```

### Order cancellation uses `mageobsidian-sales/order/cancel`

Customer order cancellation now posts to the form-key protected action `mageobsidian-sales/order/cancel` (verifying that the signed-in customer owns the order). Custom themes that mount the `CancelOrder` island should pass `cancelUrl` (`block.getUrl('mageobsidian-sales/order/cancel')`) instead of `graphqlUrl`.

**Deprecation:** passing `graphqlUrl` to `CancelOrder` is deprecated. In 4.4 it still works by routing requests to `mageobsidian-sales/order/cancel` under the given base path, and will be removed in 5.0.

In addition, under a MageObsidian theme, `/graphql` rejects `POST` requests whose `Content-Type` is neither `application/json` nor `application/graphql` as CSRF protection; cross-origin integrations calling `/graphql` must send `application/json`.

### Theme branding moves to `etc/view.xml`

In `theme-default` 4.3.0, the demo wordmark, taglines, footer copy and copyright come from `Magento_Theme` `branding/*` variables in `etc/view.xml` (`branding/name`, `branding/header_tagline`, `branding/footer_tagline`, `branding/footer_note`, `branding/copyright`) instead of being hardcoded in header, footer, logo, checkout and mobile-menu templates.

Child themes can now rebrand by overriding those variables in their own `etc/view.xml` instead of overriding the templates:

```xml
<vars module="Magento_Theme">
    <var name="branding">
        <var name="name">YOUR BRAND</var>
        <var name="header_tagline">Your storefront tagline</var>
        <var name="footer_tagline">Short store description.</var>
        <var name="footer_note">Your footer note</var>
        <var name="copyright">© Your Brand</var>
    </var>
</vars>
```

### Vite dev server no longer serves the Magento root

`server.fs.allow` now filters out any path that exposes the Magento root directory, and `server.fs.deny` blocks sensitive paths (`app/etc/**`, `var/**`, `pub/media/**`, `auth.json`, `.env*`, `*.sql`, `*.gz`, `**/.git/**`, private key/certificate files, `.npmrc` and `.yarnrc.yml`). Any custom Vite setup or module that imported files directly from the Magento root during development must move those assets into a registered module or theme directory.

### Package requirements (`theme-default` 4.3.0 and `module-sales`)

- **`theme-default` 4.3.0 requires storefront 4.4:** `mage-obsidian/theme-default` 4.3.0 requires storefront `^4.4` (and storefront 4.4 requires framework `^4.4`). Upgrade the framework, storefront and `theme-default` together.
- **`module-sales` requires `magento/module-order-cancellation`:** `mage-obsidian/module-sales` 4.4.0 now requires `magento/module-order-cancellation` for the order cancellation action. Ensure that module is available in your Magento or Mage-OS installation before updating.

### Build tooling: Node `>=22.18.0` and `tsconfig.typecheck.json` location

- **Node `>=22.18.0`:** both the build engine (`mage-obsidian` on npm) and the Vite harness (`mage-obsidian/component-modern-frontend`) now require Node.js `>=22.18.0`. Upgrade Node in local and CI build environments before running `pnpm install` or building themes.
- **`tsconfig.typecheck.json` moved to `.precompiled/<theme>/`:** the generated `tsconfig.typecheck.json` moved from the theme directory to `vite/.precompiled/<theme>/tsconfig.typecheck.json`. Update any IDE configuration, scripts or CI commands that pointed at the previous path inside the theme folder.

### `v-html-safe` strips rich HTML from agreements, toasts and prices

Checkout agreements, toast messages and formatted prices now render through [`v-html-safe`](../guides/vue/safe-html.md), which strips `img`, `style`, `id` and any CSS classes outside the allowed price classes. A store whose checkout agreements use rich HTML (images, inline styles, ids or custom classes) will see that markup stripped; update the agreement content to stay within the safe HTML allowlist.

### `theme-base` changes: removed templates/layouts, `rgb()` color tokens and `vue.runtimeOnly`

- **Removed blocks, layouts and templates:** `theme-base` drops the `catalog.topnav` and `search.panel` blocks, the `Magento_Directory` and `Magento_Store` layouts (as well as `Magento_Catalog/layout/default.xml`), and the templates `topmenu.phtml`, `currency.phtml`, `form.mini.phtml` and `search_panel.phtml`. Child themes inheriting directly from `theme-base` that relied on those blocks, layouts or templates must provide their own.
- **`--color-*` tokens switch to `rgb(…)`:** `theme-base`'s `--color-*` CSS custom properties changed from bare RGB channels to complete `rgb(…)` values. Any custom CSS wrapping them as `rgb(var(--color-x))` stops working; reference `var(--color-x)` directly (or use `color-mix()` / Tailwind opacity utilities for alpha).
- **`vue.runtimeOnly` enabled:** `theme-base` now sets `vue.runtimeOnly: true` in `web/theme.config.js` (matching `theme-default` for strict CSP without `'unsafe-eval'`). String `template` options and in-DOM Vue templates stop rendering in child themes; compile them as `.vue` components or render functions.

### JS interceptors now run and fail the build on errors

JS interceptors are now executed during the build (fixing a bug that silently skipped them), and any interceptor error — such as targeting a `.vue` file, a missing target export or non-static exports — now fails the Vite build instead of being silently ignored. Review existing interceptors against [JS interceptors](../guides/modules/interceptors.md).

### Twig loader restrictions and production cache

The Twig template loader now rejects absolute paths outside registered module and theme directories as well as template names containing `..` segments. In addition, Twig `auto_reload` is disabled in `production` mode, so an edited template is not recompiled until you clean the `twig_templates` cache (`bin/magento cache:clean twig_templates`).

### Stricter validation in `hero_icon`

`hero_icon` (and `ViteResolver::getHeroIcon`) now returns an empty string and logs a warning for icon names with uppercase letters or underscores (only lowercase kebab-case with optional `.svg` is accepted) and for nonexistent set/size combinations (`solid`/`outline` matched against the sizes `16`/`20`/`24` shipped on disk).

### Storefront endpoints and `Showcase` changes

- **`Recent/Cards`:** the recently-viewed product cards endpoint (`Recent/Cards`) now returns HTTP `400` for malformed requests (invalid IDs or more than 20 IDs) and HTTP `404` on store views that do not use a MageObsidian theme.
- **`Showcase`:** `mage-obsidian/module-showcase` no longer exposes `cacheable_checkout` as a visitor override (cache and privacy settings are excluded from visitor overrides).

## 4.0

No manual steps beyond [upgrading from 3.x](3-to-4.md). No deprecations.

See the [deprecation policy](../project/versioning.md#deprecation-policy).
