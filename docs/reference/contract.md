---
description: The compatibility XML a module or theme ships, the generated app/etc/mage_obsidian_frontend_modules.json, and what the build engine validates.
---

# Compatibility XML & contract

PHP and the build engine never call each other. They share two things: the compatibility XML that a module or theme ships to opt in, and the contract file that PHP generates from it and the engine reads.

## `etc/mage_obsidian_compatibility.xml`

A module or theme takes part in the frontend build only if it ships this file. `bin/magento mage-obsidian:frontend:config --generate` discovers enabled modules from `app/etc/config.php` and resolves module and theme directories directly from the filesystem (`ComponentRegistrar`, `theme.xml` and `etc/mage_obsidian_compatibility.xml`) without opening a MySQL connection.

=== "Module"

    ```xml title="etc/mage_obsidian_compatibility.xml"
    <?xml version="1.0"?>
    <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
        <features>
            <compatibility>true</compatibility>
        </features>
        <covers>
            <module name="Magento_Catalog"/>
        </covers>
        <adopts module="Magento_CmsUrlRewrite"/>
        <csp handle="catalog_product_view"/>
    </config>
    ```

=== "Theme"

    ```xml title="etc/mage_obsidian_compatibility.xml"
    <?xml version="1.0"?>
    <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_theme_compatibility.xsd">
        <features>
            <compatibility>true</compatibility>
        </features>
    </config>
    ```

The file is validated against an XSD that ships with `MageObsidian_ModernFrontend` under `etc/xsd/`:

| Schema | Used for | Supported elements |
|---|---|---|
| `mage_obsidian_compatibility.xsd` | Modules | `<features>` (`compatibility` required, `universal` optional), plus optional `<covers>`, `<adopts>` and `<csp>`. |
| `mage_obsidian_theme_compatibility.xsd` | Themes | `<features>` (`compatibility` required). |

| Element | Effect |
|---|---|
| `features/compatibility` | Must be present. A module or theme with `false` is left out of the contract. |
| `features/universal` | Modules only. With `true`, the module's layout is collected even under themes that are not MageObsidian themes. Written to the contract as `"universal": true`. |
| `covers/module[@name]` | Modules only (optional, repeatable). Declares one or more Magento or third-party modules that this MageObsidian module supersedes on the storefront. Surfaced as `covered` in `bin/magento mage-obsidian:frontend:doctor`. |
| `adopts[@module]` | Modules only (optional, repeatable). Declares a native Magento module adopted directly under MageObsidian themes without a wrapper module. Adopted modules must operate without RequireJS (`requirejs-config.js`, `define(` or `x-magento-init`). Surfaced as `adopted` in `frontend:doctor`. |
| `csp[@handle]` | Modules only (optional, repeatable). Associates declarative handle-scoped Content Security Policy metadata with a layout handle; see [Content Security Policy](../guides/features/content-security-policy.md). |

## `app/etc/mage_obsidian_frontend_modules.json`

`bin/magento mage-obsidian:frontend:config --generate` (`ConfigManager::generate()`) writes this file, together with a `.php` copy of its first four keys, and validates it against a JSON schema before writing. The build engine resolves it relative to the Vite working directory, at `../app/etc/mage_obsidian_frontend_modules.json`.

### No-DB generation and read-only deploys { #no-db-generation }

Contract generation never queries MySQL:

- **Enabled modules** come exclusively from `app/etc/config.php` (`modules` entries set to `1`). A module disabled in `app/etc/config.php` (`0`) is excluded even when its files remain in `vendor/` or `app/code/`.
- **Themes and inheritance chains** are discovered on disk via `ComponentRegistrar` and each theme's `theme.xml` (`<parent>`) and `etc/mage_obsidian_compatibility.xml`.
- **Source path verification:** before writing the contract, PHP verifies that every emitted module and theme `src` directory exists on disk. If any `src` path is missing, generation aborts with error code `CONTRACT_SOURCE_MISSING`.
- **Read-only `app/etc/` during `setup:upgrade`:** `RecurringData::install()` attempts to refresh the contract on `setup:upgrade`. When `app/etc/` is read-only (as in immutable deploy containers) and a valid pre-built contract already exists on disk, `RecurringData` logs a warning and continues cleanly. If `app/etc/` is read-only and no valid contract exists, it throws an exception so deployment fails loudly instead of serving an unconfigured storefront.

Current schema version: **`1.2.0`** (`ConfigInterface::SCHEMA_VERSION`).

`1.2.0` adds no key. It marks a framework that delivers the runtime configuration as JSON data blocks instead of inline script: framework 4.3.0 and later write it, and engine 4.2.0 and later read it. An engine that predates it would build a storefront without translations or section data, so it stops the build with the mismatch message below instead.

| Key | Type | Content |
|---|---|---|
| `schema_version` | string | The version of the file shape, `1.2.0`. |
| `mode` | string | The Magento mode: `developer`, `default` or `production`. The engine treats everything except `production` as development. |
| `modules` | object | One entry per compatible module, keyed by module name. Each entry has `src`, the module path, and optionally `universal`. |
| `themes` | object | One entry per compatible theme, keyed by theme code. Each entry has `src`, the theme path, and `parent`, the parent theme code or `null`. |
| `allModules` | string[] | Every enabled Magento module name, compatible or not. |
| `VUE_COMPONENTS_PATH` | string | Folder of Vue components: `components`. |
| `JS_PATH` | string | Folder of JavaScript files: `js`. |
| `FOLDERS_TO_WATCH` | string[] | Folders the dev server watches: `components` and `js`. |
| `ALLOWED_EXTENSIONS` | string[] | File extensions the build picks up: `js`, `vue`, `cjs`, `ts`. |
| `MODULE_CSS_EXTEND_FILE` | string | `module.extend.css`. |
| `MODULE_CONFIG_FILE` | string | `module.config.ts`. |
| `THEME_CONFIG_FILE` | string | `theme.config.js`. |
| `THEME_CSS_SOURCE_FILE` | string | `theme.source.css`. |
| `THEME_FILES_PATH` | string | `Theme`. |
| `LIB_PATH` | string | `lib`. |

Paths in `modules` and `themes` are stored relative to the Magento root and made absolute by the engine when it loads the file.

```json title="app/etc/mage_obsidian_frontend_modules.json (abridged)"
{
    "schema_version": "1.2.0",
    "mode": "production",
    "modules": {
        "MageObsidian_ModernFrontend": { "src": "vendor/mage-obsidian/module-modern-frontend/src" }
    },
    "themes": {
        "MageObsidian/default": {
            "src": "app/design/frontend/MageObsidian/default",
            "parent": "MageObsidian/theme-base"
        }
    },
    "allModules": ["Magento_Catalog", "MageObsidian_ModernFrontend"],
    "MODULE_CONFIG_FILE": "module.config.ts",
    "THEME_CONFIG_FILE": "theme.config.js"
}
```

The paths above are illustrative; the generated file lists the modules and themes of your store. The JSON schema that PHP validates against rejects any key that is not in the table.

## What the engine validates

When the build starts, the engine reads the file and refuses to continue if any check fails. The error lists each problem and suggests running `bin/magento mage-obsidian:frontend:config --generate` again.

| Check | Failure |
|---|---|
| The file is a JSON object. | `Contract is not a JSON object.` |
| `schema_version` is one the engine understands. This engine accepts `1.0.0`, `1.1.0` and `1.2.0`. | `Schema version mismatch: this build engine supports "1.0.0", "1.1.0", "1.2.0" but the contract is "…".` |
| Every top-level key in the table above is present. | `Missing required key "…".` |
| Theme inheritance ends: no theme is its own ancestor. | `Theme inheritance is cyclic: A -> B -> A.` |
| Every `src` directory under `modules` and `themes` exists on disk. | Fails fast with error code `CONTRACT_SOURCE_MISSING`, naming the missing `src` path and owning module or theme. |

Regenerate the file whenever a module or theme is enabled, disabled or moved. `bin/magento mage-obsidian:frontend:doctor` reports a contract that has drifted from the store's enabled modules and themes.

## `SiteConfig` v2 (`#mage-obsidian-site-config`) { #siteconfig-v2 }

On every storefront response under a MageObsidian theme, `MageObsidian\Storefront\ViewModel\SiteConfig` renders the store context inside a non-executable JSON data block:

```html
<script id="mage-obsidian-site-config" type="application/json">
{
    "version": 2,
    "cookie": {
        "domain": ".store.example",
        "path": "/",
        "lifetime": 3600,
        "secure": true,
        "sameSite": "lax"
    },
    "websiteId": 1,
    "storeId": 1,
    "storeCode": "default",
    "baseUrl": "https://store.example/",
    "locale": "en_US",
    "currency": {
        "code": "USD",
        "precision": 2,
        "decimalSymbol": ".",
        "groupSymbol": ",",
        "groupLength": 3,
        "pattern": "$%s"
    },
    "noCookiesUrl": "https://store.example/cookie/index/noCookies/"
}
</script>
```

Because the browser never executes `type="application/json"` elements, `SiteConfig` v2 requires **zero Content Security Policy hashes** and exposes **zero `window.*` globals**.

| Key | Type | Source / notes |
|---|---|---|
| `version` | number | Schema version of the block: `2`. |
| `cookie` | object | Session cookie attributes (`domain`, `path`, `lifetime`, `secure`, `sameSite`). |
| `websiteId` | number | Active Magento website ID. |
| `storeId` | number | Active Magento store view ID. |
| `storeCode` | string | Active Magento store view code. |
| `baseUrl` | string | Store base URL (`Store::getBaseUrl()`). |
| `locale` | string | Active locale code from `Magento\Framework\Locale\ResolverInterface`. |
| `currency` | object | `code`, `precision`, `decimalSymbol`, `groupSymbol`, `groupLength` and `pattern`, populated directly from `Magento\Framework\Locale\FormatInterface::getPriceFormat()`. |
| `noCookiesUrl` | string | Fallback URL used when browser cookies are disabled (`cookie/index/noCookies`). |

Frontend modules read this payload through `store()` from `mage-obsidian/runtime/store.ts`, which decodes `v2` (and normalizes legacy `v1` payloads during gradual upgrades) using `strictShape()`; see [Passing data to islands](../guides/vue/passing-data.md#store-context-store-and-resetstore).

## Obsidian layout handles (`mage_obsidian_*`) { #obsidian-layout-handles }

On `layout_load_before`, `MageObsidian\ModernFrontend\Observer\AddObsidianLayoutHandles` checks `ObsidianThemeDetector::isActive()`. When the active store view uses a MageObsidian theme, it appends up to two handles to the layout update:

1. `mage_obsidian_default`
2. `mage_obsidian_<full_action_name>` (whenever `full_action_name` is non-empty, for example `mage_obsidian_catalog_product_view`)

On non-Obsidian store views (such as `Magento/luma`), the observer returns without modifying the layout.
