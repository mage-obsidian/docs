# Make a module compatible

## Approach

The use of **{{ config.extra.components_name }}** represents a radical shift in frontend integration within Magento. Any modules not explicitly declared as compatible with this new format will be ignored, including their layouts, blocks, and any frontend-related configuration.

This approach eliminates the burden of legacy code and outdated practices associated with traditional themes like **Luma** and **Blank**, paving the way for cleaner, more modern, and efficient development.

## Compatibility Configuration

To make a module compatible with **{{ config.extra.components_name }}**, follow these steps. The process is the same whether you are creating a new module or adding compatibility to an existing one.

If you are creating a new module, refer to the official Magento documentation for the standard setup process:  
[Creating a module in Magento](https://experienceleague.adobe.com/en/docs/commerce-learn/tutorials/backend-development/create-module)

Once the module is prepared, include the compatibility configuration as described below.

---

### Steps to Configure Compatibility

1. **Create the Compatibility File**  
      - File Name:  
         
         `mage_obsidian_compatibility.xml`

      - File Path:  
         
         > Save the file in the following location: 
          
         ```
         app/code/Vendor/ModuleName/etc/mage_obsidian_compatibility.xml
         ```

2. **Add the File Content**  
      - Copy and paste the following content into the file:
         ```xml
         <?xml version="1.0"?>
         <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                     xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
                  <features>
                     <compatibility>true</compatibility>
                  </features>
         </config>
         ```

---

### Final Steps

After configuring the compatibility file, you must run the following commands to integrate the theme into Magento and generate the necessary metadata:

1. **Load Module in Magento**  
    ```bash
    bin/magento setup:upgrade
    ```

2. **Generate metadata for {{ config.extra.components_name }}**  
    ```bash
    bin/magento mage-obsidian:frontend:config --generate
    ```

---

### Key Details

- The compatibility file must be saved at:  
  `Vendor/ModuleName/etc/mage_obsidian_compatibility.xml`

- The declaration `xsi:noNamespaceSchemaLocation` already points to the required schema:  
  `urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd`

- The `<features>` node includes the `<compatibility>` tag, which must be set to `true` to indicate compatibility with **{{ config.extra.components_name }}**.

---

### Optional: `universal` flag (multi-theme coexistence)

By default a compatible module's layout is collected **only** under a **{{ config.extra.components_name }}** theme. Under a legacy (non-Obsidian) theme its layout is suppressed, so enabling the module never breaks a store that still runs Luma/Blank. This is what makes a per-website migration safe: the active theme of each request decides whether the module participates.

Set `<universal>true</universal>` to opt a module into **every** theme, legacy included:

```xml
<features>
    <compatibility>true</compatibility>
    <universal>true</universal>
</features>
```

Use it only for modules whose layout is theme-agnostic. A universal module contributes its **entire** layout to legacy themes — both its Vue islands and any legacy-block neutralization (`remove="true"`) — so anything theme-specific there will reach the legacy theme too. Omitting the flag (or setting it to `false`) keeps the default, theme-gated behavior.

Re-run `mage-obsidian:frontend:config --generate` after changing the flag so the contract picks it up.

---

### Declaring coverage (`<covers>`), native adoption (`<adopts>`), and handle CSP (`<csp>`) { #coverage-and-adoption }

Beyond `<features>`, `etc/mage_obsidian_compatibility.xml` lets a module declare which Magento or third-party modules it supersedes, which RequireJS-free native modules it adopts directly, and any handle-scoped CSP metadata:

```xml
<?xml version="1.0"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
    <features>
        <compatibility>true</compatibility>
    </features>
    <covers>
        <module name="Magento_Catalog"/>
        <module name="Magento_CatalogUrlRewrite"/>
    </covers>
    <adopts module="Magento_CmsUrlRewrite"/>
    <csp handle="catalog_product_view"/>
</config>
```

- **`<covers><module name="…"/></covers>`:** records that this MageObsidian module provides the storefront implementation for the named Magento or third-party module(s).
- **`<adopts module="…"/>`:** adopts a native module directly on MageObsidian themes without a wrapper module. Every adopted module must operate completely **without RequireJS** (`requirejs-config.js`, `define(`, or `x-magento-init`), which is enforced by automated verification tests across first-party descriptors.
- **`<csp handle="…"/>`:** associates declarative handle-scoped CSP metadata with a layout handle; see [Compatibility XML & contract](../../reference/contract.md) and [Content Security Policy](../features/content-security-policy.md).

#### Inspecting the coverage matrix (`frontend:doctor`)

Run `bin/magento mage-obsidian:frontend:doctor` to print a structured **module coverage matrix** across every enabled storefront module, classifying each one as:

| Status | Meaning |
|---|---|
| `native-obsidian` | Ships its own `etc/mage_obsidian_compatibility.xml` with `<compatibility>true</compatibility>`. |
| `covered` | Superseded on the storefront by a compatible module declaring `<covers><module name="…"/></covers>`. |
| `adopted` | Explicitly adopted without a wrapper via `<adopts module="…"/>` (RequireJS-free). |
| `uncovered` | Enabled in Magento with frontend assets/layout, but neither compatible, covered, nor adopted. |

#### `/swagger` UI posture { #swagger-ui-posture }

`/swagger` (`Magento_Swagger`) serves Magento's standalone Swagger UI development bundle outside production mode. Because it is a developer API explorer with its own standalone scripts rather than a storefront shopping screen, it is intentionally kept outside the MageObsidian theme layer (neither adopted via `<adopts>` nor converted to Vue islands); see [Known scope](../../project/known-scope.md#swagger-ui).

---

### Obsidian-only layout handles (`mage_obsidian_*`) { #obsidian-only-layout-handles }

On `layout_load_before`, `MageObsidian\ModernFrontend\Observer\AddObsidianLayoutHandles` appends two layout handles whenever the active store view uses a MageObsidian theme:

- `mage_obsidian_default`
- `mage_obsidian_<full_action_name>` (for example `mage_obsidian_catalog_product_view` when `full_action_name` is non-empty)

Under non-Obsidian themes (such as `Magento/luma`), neither handle is added. A module marked `<universal>true</universal>` — or a shared extension that must keep Luma's default handles untouched — can place Obsidian-specific blocks and overrides in `view/frontend/layout/mage_obsidian_default.xml` or `view/frontend/layout/mage_obsidian_<full_action_name>.xml`.

---

### Area-independent theme detection (`ObsidianThemeDetector`) { #area-independent-theme-detection }

When backend code outside the storefront request lifecycle (REST endpoints, cron jobs, admin actions or transactional email rendering) needs to check whether a store view runs a MageObsidian theme, inject `MageObsidian\ModernFrontend\Service\Theme\ObsidianThemeDetector`:

| Method | Behavior |
|---|---|
| `isActive(): bool` | Checks whether the active storefront request uses an enabled MageObsidian theme. (`Manager::isThemeEnabled()` also falls back to `DesignInterface::getConfigurationDesignTheme(Area::AREA_FRONTEND)` when `getDesignTheme()->getCode()` is not hydrated yet early in the request lifecycle.) |
| `isStoreObsidian(int $storeId): bool` | Resolves `design/theme/theme_id` for `$storeId` independently of Magento's active area (`frontend`, `webapi_rest`, `crontab`, `adminhtml`, email or uninitialized area). Memoized per `$storeId` and degrades safely to `false` (logging a warning) on errors. |
| `isThemeObsidian(string $code): bool` | Checks whether a theme code (such as `'MageObsidian/default'`) is enabled in the contract, with the same safe `false` fallback. |
| `reset(): void` | Clears the per-store memoization map for integration tests or long-running PHP workers (RoadRunner, Swoole) after configuration reloads. |

```php
use MageObsidian\ModernFrontend\Service\Theme\ObsidianThemeDetector;

final class OrderNotificationService
{
    public function __construct(
        private readonly ObsidianThemeDetector $themeDetector
    ) {
    }

    public function usesObsidianFrontend(int $storeId): bool
    {
        return $this->themeDetector->isStoreObsidian($storeId);
    }
}
```

---

### Filtering Obsidian-only private sections (`obsidianOnlySections`) { #filtering-obsidian-only-private-sections }

Magento registers `customer-data` sections globally across the `frontend` area in `Magento\Customer\CustomerData\SectionPoolInterface`. On a multi-website installation that serves both MageObsidian and Luma store views, `MageObsidian\ModernFrontend\Plugin\CustomerData\FilterObsidianSections` strips Obsidian-only sections on non-Obsidian store views **before** `SectionPool` resolves or instantiates their `SectionSourceInterface` classes (both for explicit section lists and full-pool `null` loads, and across consecutive Obsidian → Luma requests in long-running workers).

`MageObsidian_Checkout` registers `obsidian-checkout` there by default. Declare your own Obsidian-only sections through the `obsidianOnlySections` DI argument in `etc/frontend/di.xml`:

```xml
<?xml version="1.0"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="urn:magento:framework:ObjectManager/etc/config.xsd">
    <type name="MageObsidian\ModernFrontend\Plugin\CustomerData\FilterObsidianSections">
        <arguments>
            <argument name="obsidianOnlySections" xsi:type="array">
                <item name="acme-badge" xsi:type="string">acme-badge</item>
            </argument>
        </arguments>
    </type>
</config>
```

---

### Purpose

This setup ensures that only modules explicitly declared as compatible can interact with the features and architecture of **{{ config.extra.components_name }}**, resulting in a more organized and reliable development process.

---

### Future Flexibility

This structure is designed to support future enhancements. By updating this XML file, it will be possible to activate or deactivate new features introduced in **{{ config.extra.components_name }}**. This approach provides greater flexibility and control over module behavior, enabling seamless adoption of upcoming functionality.
