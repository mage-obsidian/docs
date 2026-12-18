---
description: "Every MageObsidian package, where it is published, which release train it belongs to and whether a store needs it."
---

# Package map

Everything MageObsidian publishes, with its registry, release train and role. The two trains are described in [Versioning & support](../project/versioning.md#two-release-trains).

## Framework

The framework train is at {{ releases.framework }}. All five packages carry the same version.

| Package | Registry | Train | Required / optional | Source |
|---|---|---|---|---|
| `mage-obsidian/module-modern-frontend` | Packagist | Framework | Required | [`module-modern-frontend`]({{ config.extra.gh_framework_url }}/tree/master/packages/module-modern-frontend) |
| `mage-obsidian/module-modern-frontend-cli` | Packagist | Framework | Required (installed by `component-modern-frontend`) | [`module-modern-frontend-cli`]({{ config.extra.gh_framework_url }}/tree/master/packages/module-modern-frontend-cli) |
| `mage-obsidian/module-modern-frontend-twig` | Packagist | Framework | Required by `theme-base` and `theme-default`; optional for `.phtml`-only themes ([can be disabled](../guides/twig.md#disabling-twig)) | [`module-modern-frontend-twig`]({{ config.extra.gh_framework_url }}/tree/master/packages/module-modern-frontend-twig) |
| `mage-obsidian/component-modern-frontend` | Packagist | Framework | Required (the Vite build harness) | [`component-modern-frontend`]({{ config.extra.gh_framework_url }}/tree/master/packages/component-modern-frontend) |
| `mage-obsidian` | npm | Framework | Required (the JS build engine) | [`js-package-utils`]({{ config.extra.gh_js_utils_url }}) |

## Storefront

The storefront train is at {{ releases.storefront }}. All twenty-three packages carry the same version. `theme-base` is pulled in by `theme-default`; the modules that `theme-base` requires come with it.

| Package | Registry | Train | Required / optional | Source |
|---|---|---|---|---|
| `mage-obsidian/module-catalog` | Packagist | Storefront | Required by `theme-base` | [`module-catalog`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-catalog) |
| `mage-obsidian/module-catalog-search` | Packagist | Storefront | Required by `theme-base` | [`module-catalog-search`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-catalog-search) |
| `mage-obsidian/module-checkout` | Packagist | Storefront | Required by `theme-base` | [`module-checkout`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-checkout) |
| `mage-obsidian/module-cloudflare-turnstile` | Packagist | Storefront | Optional (Cloudflare Turnstile captcha type — see [Cloudflare Turnstile](../guides/modules/cloudflare-turnstile.md)) | [`module-cloudflare-turnstile`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-cloudflare-turnstile) |
| `mage-obsidian/module-customer` | Packagist | Storefront | Required by `theme-base` | [`module-customer`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-customer) |
| `mage-obsidian/module-downloadable` | Packagist | Storefront | Required by `theme-base` | [`module-downloadable`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-downloadable) |
| `mage-obsidian/module-gift-message` | Packagist | Storefront | Required by `theme-base` | [`module-gift-message`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-gift-message) |
| `mage-obsidian/module-google-analytics` | Repository only, Packagist pending | Storefront | Optional (suggested by `module-storefront`; the GA4 and Google Ads consumer of the [analytics bus](../guides/features/analytics.md#google-analytics)) | [`module-google-analytics`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-google-analytics) |
| `mage-obsidian/module-instant-purchase` | Packagist | Storefront | Required by `theme-base` | [`module-instant-purchase`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-instant-purchase) |
| `mage-obsidian/module-inventory-catalog` | Repository only, Packagist pending | Storefront | Optional (suggested by `module-catalog`; the [MSI stock message adapter](../guides/modules/inventory.md#msi-adapter)) | [`module-inventory-catalog`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-inventory-catalog) |
| `mage-obsidian/module-inventory-in-store-pickup` | Packagist | Storefront | Optional (suggested by `theme-base`; requires the MSI pickup modules — see [In-store pickup](../guides/modules/in-store-pickup.md)) | [`module-inventory-in-store-pickup`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-inventory-in-store-pickup) |
| `mage-obsidian/module-multishipping` | Packagist | Storefront | Required by `theme-base` | [`module-multishipping`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-multishipping) |
| `mage-obsidian/module-persistent` | Packagist | Storefront | Required by `theme-base` | [`module-persistent`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-persistent) |
| `mage-obsidian/module-product-alert` | Packagist | Storefront | Required by `theme-base` | [`module-product-alert`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-product-alert) |
| `mage-obsidian/module-review` | Packagist | Storefront | Required by `theme-base` | [`module-review`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-review) |
| `mage-obsidian/module-sales` | Packagist | Storefront | Required by `theme-base` | [`module-sales`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-sales) |
| `mage-obsidian/module-search` | Packagist | Storefront | Required by `theme-base` | [`module-search`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-search) |
| `mage-obsidian/module-send-friend` | Packagist | Storefront | Required by `theme-base` | [`module-send-friend`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-send-friend) |
| `mage-obsidian/module-showcase` | VCS only, not on Packagist | Storefront | Optional (demo tool) | [`module-showcase`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-showcase) |
| `mage-obsidian/module-storefront` | Packagist | Storefront | Required by `theme-base` | [`module-storefront`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-storefront) |
| `mage-obsidian/module-vault` | Packagist | Storefront | Required by `theme-base` | [`module-vault`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-vault) |
| `mage-obsidian/module-wishlist` | Packagist | Storefront | Required by `theme-base` | [`module-wishlist`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/module-wishlist) |
| `mage-obsidian/theme-base` | Packagist | Storefront | Required (the base theme) | [`theme-base`]({{ config.extra.gh_storefront_monorepo_url }}/tree/master/packages/theme-base) |

!!! warning "Two packages are not on Packagist yet"
    `module-google-analytics` and `module-inventory-catalog` are tagged in their repositories (`{{ releases.storefront }}` is the latest) but are not registered on Packagist yet, so a plain `composer require` cannot find them. Until the registration is confirmed, add the repository first, for example `composer config repositories.mage-obsidian-google-analytics vcs https://github.com/mage-obsidian/module-google-analytics`, and then require the package.

## Outside the two trains

Versioned on their own.

| Package | Registry | Train | Required / optional | Source |
|---|---|---|---|---|
| `mage-obsidian/theme-default` ({{ releases.theme_default }}) | Packagist | Own versioning | Required for the OBSIDIAN skin; optional if you write your own theme | [`theme-default`]({{ config.extra.gh_theme_default_url }}) |
| `mage-obsidian/module-inventory-stock-visualizer` (2.0.0) | Private repository, not on Packagist | Own versioning | Optional | Private repository |

`module-showcase` is the feature switchboard of the demo store. Install it from its repository, not with `composer require`. `module-inventory-stock-visualizer` adapts a panel of the MSI fork `jeanmarcos/inventory` and does not apply to Adobe Commerce.

## Licensing & distribution artifacts { #licensing-and-distribution-artifacts }

- **`mage-obsidian/theme-base`:** ships a `NOTICE` file that lists the 12 templates and layout files derived from Magento Open Source under OSL-3.0 / AFL-3.0, next to the license texts in `licenses/OSL-3.0.txt` and `licenses/AFL-3.0.txt`.
- **`mage-obsidian` (`js-package-utils`):** merges module and theme configuration with its own `core/mergeConfig.ts`, which discards `__proto__`, `constructor` and `prototype` keys. The `deepmerge` dependency is gone.
- **`mage-obsidian/component-modern-frontend`:** the Vite build keeps the license notices of the bundled runtime libraries (`vue`, `pinia`, `@vueuse/core` and `@heroicons/vue`) under `web/generated/`.
