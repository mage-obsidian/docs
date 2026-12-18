---
description: "How the product page shows stock messages without depending on MSI: the neutral ProductStockMessageProviderInterface, the optional MSI adapter and how it differs from the stock visualizer."
---
# Stock messages and MSI

!!! info "New in 4.5"
    `ProductStockMessageProviderInterface` and the optional MSI adapter are available since 4.5. A store without MSI behaves as before.

The product page shows an inline availability message ("In stock", "Only 3 left") and, for a configurable product, updates it when the shopper picks a variant. Where the numbers come from depends on the inventory stack: the legacy `CatalogInventory`, or Multi-Source Inventory (MSI). `module-catalog` must work on both, and on a store that removed MSI altogether.

---

## The neutral seam { #seam }

`MageObsidian\Catalog\Api\ProductStockMessageProviderInterface` is the only thing the `ProductStock` ViewModel depends on:

```php
interface ProductStockMessageProviderInterface
{
    public function getAvailability(ProductInterface $product): ?array;

    public function getVariantThresholds(ProductInterface $product): array;

    public function getCacheIdentities(ProductInterface $product): array;
}
```

| Method | Returns |
|---|---|
| `getAvailability()` | The message data for the product, or `null` when there is nothing to show. |
| `getVariantThresholds()` | For a configurable product, a map `childProductId => { inStock, left }`. |
| `getCacheIdentities()` | The cache tags that must invalidate the product block when stock changes. |

The default preference is `LegacyProductStockMessageProvider`, which reads `CatalogInventory` only.

### Zero MSI dependency { #isolation }

`module-catalog` is kept free of any MSI symbol, so `setup:di:compile` succeeds on a store that replaced MSI through Composer:

- `composer.json` does not list `magento/module-inventory-*` under `require`. It may list them under `suggest`.
- No PHP file in the package references `Magento\Inventory*` or `Magento\InventorySalesApi\*`. A static test enforces it.

---

## The optional MSI adapter { #msi-adapter }

A store that uses MSI installs the adapter, `mage-obsidian/module-inventory-catalog`. It is optional and lives outside `module-catalog`, so the core package never imports it. It is active only when `Magento_InventorySalesApi` is enabled.

The adapter provides `MsiProductStockMessageProvider`, which takes over `ProductStockMessageProviderInterface` and:

1. Reads the **salable quantity** for the website's stock channel in **one batch pass** over the SKUs of a configurable product's children.
2. **Precomputes** the map `{ [childProductId]: { inStock, left } }` while the page renders.
3. Attaches stock and product cache tags, so the cached block is invalidated when inventory changes.

```bash
composer config repositories.mage-obsidian-inventory-catalog vcs https://github.com/mage-obsidian/module-inventory-catalog
composer require mage-obsidian/module-inventory-catalog:^4.5
bin/magento setup:upgrade
bin/magento setup:di:compile
```

The package is tagged in its repository (`{{ releases.storefront }}` is the latest) but is not registered on Packagist yet, so a plain `composer require` cannot find it; the first command adds its repository and is not needed once the registration is confirmed.

### What the browser receives { #variant-stock }

The precomputed map is exposed as a small dedicated payload, `variantStock`. `ProductForm.vue` reads it when the selected variant changes:

- **No request per click.** Changing the variant reads the map that is already on the page, so there is no `fetch` and no response that can arrive out of order.
- **No second copy of the configurable JSON.** The payload does not recompute or duplicate Magento's `getJsonConfig()`.

---

## Not the stock visualizer { #stock-visualizer }

`mage-obsidian/module-inventory-stock-visualizer` is a different feature. It shows stock **per source or warehouse** with its own ViewModel (`StockVisualizer`), block and Vue island. `ProductStockMessageProviderInterface` governs only the inline message of `ProductStock`. The two do not share code and can be installed together.

---

## Replace the provider { #replace }

To feed the message from another system, implement the interface and set the preference in your module:

```xml
<preference for="MageObsidian\Catalog\Api\ProductStockMessageProviderInterface"
            type="Vendor\Warehouse\Model\WarehouseStockMessageProvider"/>
```

Return cache identities that cover whatever your provider reads. Without them, the cached product block keeps showing the old message.

---

## Next steps

- [Port an existing extension](porting.md#product-page) — move a stock extension onto the seam.
- [Optional Magento modules](optional-modules.md) — the pattern behind keeping optional symbols out of core packages.
