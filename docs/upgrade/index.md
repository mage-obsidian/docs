---
description: "Upgrade notes for each minor release of MageObsidian 4.x, with every manual step and deprecation."
---
# Upgrade notes

One section per minor release of 4.x with any manual step and every deprecation.

## 4.4

Framework 4.4.0, storefront 4.4.0 and `theme-default` 4.3.0.

### Publish and install order (`getFsDenyList`)

The Vite harness (`mage-obsidian/component-modern-frontend` 4.4.0) imports `getFsDenyList` from `mage-obsidian/vite/sharedPlugins.ts`, which ships in npm package `mage-obsidian` 4.4.0. Publish `mage-obsidian` 4.4.0 to npm before releasing the 4.4.0 harness.

When upgrading a store, update Composer packages and then refresh the Vite harness dependencies before building themes:

```bash
composer update 'mage-obsidian/*' twig/twig
pnpm --prefix vite install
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

Customer order cancellation now posts to the form-key protected action `mageobsidian-sales/order/cancel` instead of GraphQL. Custom themes that mount the `CancelOrder` island should pass `cancelUrl` (`block.getUrl('mageobsidian-sales/order/cancel')`) instead of `graphqlUrl`.

**Deprecation:** passing `graphqlUrl` to `CancelOrder` is deprecated. In 4.4 it still works by routing requests to `mageobsidian-sales/order/cancel` under the given base path, and will be removed in 5.0.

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

## 4.0

No manual steps beyond [upgrading from 3.x](3-to-4.md). No deprecations.

See the [deprecation policy](../project/versioning.md#deprecation-policy).
