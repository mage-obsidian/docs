---
description: "Keep optional Magento modules out of your layouts: first-party ViewModels guarded by ModuleManager and a Proxy, plus composer suggest."
---
# Optional Magento modules

!!! info "New in 4.5"
    The storefront packages no longer reference optional Magento modules directly. This page describes the pattern they follow and that your own modules should follow too.

A store can remove a Magento module it does not use (`composer.json` `replace`, or `bin/magento module:disable` plus a clean install). Anything that names one of that module's classes then breaks: `setup:di:compile` fails on an unresolvable class, or a page throws while it renders. Layout XML is the usual culprit, because a `<block class="Vendor\Optional\Block\X">` or a `xsi:type="object"` argument is resolved whether or not the module is present.

---

## The pattern

Never name an optional module's class in layout XML or in a constructor you do not guard. Put a first-party ViewModel between the template and the optional module:

1. The ViewModel asks `Magento\Framework\Module\Manager::isEnabled('Vendor_Optional')` before it does anything.
2. The optional collaborator is injected through a `\Proxy`, so it is only instantiated on first use, after the guard passed.
3. The layout and the template depend on the first-party ViewModel, which always exists.
4. The package declares the optional module under `suggest` in `composer.json`, never under `require`.

```php
class OptionalFeature implements ArgumentInterface
{
    public function __construct(
        private readonly Manager $moduleManager,
        private readonly Config $config
    ) {
    }

    public function isActive(): bool
    {
        return $this->moduleManager->isEnabled('Vendor_Optional')
            && $this->config->isEnabled();
    }
}
```

```xml
<type name="Vendor\Module\ViewModel\OptionalFeature">
    <arguments>
        <argument name="config" xsi:type="object">Vendor\Optional\ViewModel\Config\Proxy</argument>
    </arguments>
</type>
```

```json
{
    "suggest": {
        "magento/module-optional": "Enables the optional feature when the module is installed"
    }
}
```

When the module is absent the guard returns `false` first, the proxy is never built, and the template renders nothing for that feature.

---

## What the storefront isolates

| Optional module | What the storefront ships instead |
|---|---|
| `Magento_Msrp` | The `render_class` of the price box in `catalog_product_prices.xml` and the `Total` block in `checkout_cart_index.xml` are registered conditionally, behind a guard and a lazy proxy. `magento/module-msrp` moves to `suggest`. |
| `Magento_GoogleAdwords` | `checkout_onepage_success.xml` renders a `MageObsidian\ModernFrontend\Block\Template` with the first-party `LegacyGoogleAdsConversion` ViewModel. See [Analytics](../features/analytics.md#legacy-shim). |
| `Magento_LoginAsCustomer*` | The account create and edit layouts, and the Login as Customer handles in `default.xml`, use first-party ViewModels such as `MageObsidian\Customer\ViewModel\ShoppingAssistance`. |
| `Magento_OrderCancellationUi` | The customer account and sales order layouts use a first-party `OrderCancellation` ViewModel instead of the Magento `Config` one. |
| `Magento_ReCaptcha*` | `MageObsidian\Storefront\ViewModel\ReCaptcha` guards every `Magento_ReCaptcha*` dependency behind `isEnabled` and a proxy. |

Templates should not test these modules by hand either. Ask the [feature availability seam](extension-points.md#feature-availability) instead: `feature('login_as_customer')` and `feature('order_cancellation')` already combine the module check with its configuration.

---

## Verify it

Isolation is only real if a store without the module compiles and renders. The storefront guards it with `OptionalModuleIsolationTest` in its `tools/tests`: no layout file under `packages/*/src/view/frontend/layout/` may name a class from `Magento\OrderCancellationUi`, `Magento\OrderCancellation`, `Magento\Msrp`, `Magento\GoogleAdwords` or `Magento\LoginAsCustomer*`, and `module-sales`, `module-checkout`, `module-catalog` and `module-storefront` must list the matching Magento module under `suggest`. A store that removes the module still has to confirm it on its own code:

Do the same for a module of yours that adds an optional integration, removing the module in a throwaway copy of the store:

```json
{
    "replace": {
        "magento/module-optional": "*"
    }
}
```

```bash
composer update
bin/magento setup:di:compile
```

Add a PHPUnit case for every optional ViewModel with the module disabled: it must return its "off" answer without touching the proxy.

---

## Next steps

- [Extension points](extension-points.md) — feature availability, account links and containers.
- [Make a module compatible](compatibility.md) — opt a module into the new frontend.
