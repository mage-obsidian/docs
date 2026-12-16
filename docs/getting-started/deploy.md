---
description: "Deploy MageObsidian to production with Magento's standard static-content deploy, with no separate build step."
---
# Deploy to production

There is **no separate build step**. MageObsidian hooks into Magento's standard static-content deploy: its deploy plugins exclude modern themes from the legacy Less/RequireJS pipeline and produce and inject the Vite output (minified, tree-shaken, hashed) as part of the normal command:

```bash
bin/magento deploy:mode:set production
bin/magento setup:static-content:deploy
```

The Vite-generated assets land in the deployed static content alongside everything else. Vite handles minification, tree-shaking and asset hashing for cache-busting automatically.

> **Compatible themes only.** Only themes that ship `etc/mage_obsidian_compatibility.xml` (and have been picked up by `mage-obsidian:frontend:config --generate`) go through the Vite pipeline. Themes without it follow Magento's native deploy untouched.

If you have not installed the theme yet, start with [Installation](installation.md). To build a theme to disk without deploying, see [Building Static Assets](../guides/features/vite-build.md).

## How fast is it?

Legacy static deploys are infamous for taking minutes. Because the Vite build replaces the whole Less/RequireJS pipeline, a MageObsidian theme deploys in seconds, not minutes. Absolute times vary with hardware and theme size, but the Vite build is fast and file materialization dominates.

## Server requirements

Because the Vite build runs *inside* `setup:static-content:deploy`, whatever machine runs that command needs the JS toolchain from [Requirements](requirements.md) — Node ≥ 22 and pnpm ≥ 11 — in addition to PHP. This applies to your deploy box, CI image or build server, not just developer machines. If your pipeline builds static content on a separate build host, only that host needs Node and pnpm.

> **Corepack version mismatch.** `vite/package.json` pins the exact pnpm version via the `packageManager` field. If the server has corepack enabled with a different pnpm active, the build aborts with a version-mismatch error before doing any work. Fix it by activating the pinned version:
>
> ```bash
> corepack prepare pnpm@11.7.0 --activate
> ```
>
> (Match the version to the current `packageManager` pin in `vite/package.json`.)

## Child-theme bundle isolation and deep manifest verification

Every MageObsidian theme builds and deploys its own isolated `web/generated/` bundle tree:

- **No ancestor `web/generated/` fallback:** `PackageFilePlugin` and `Fallback\StaticFile` stop Magento's static fallback chain at the active theme boundary for `web/generated/*`. A child theme never inherits a parent theme's `.vite/manifest.json` or compiled chunks during `setup:static-content:deploy` or static asset lookup.
- **Deep manifest graph check (`ViteOutputVerifier`):** for every enabled MageObsidian theme, `ViteOutputVerifier` parses `<theme>/web/generated/.vite/manifest.json`, traverses all entries along with `file`, `imports`, `dynamicImports`, `css`, and `assets`, enforces canonical path confinement inside that theme's `web/generated/` directory (rejecting `..` or symlinks escaping the folder), and confirms every reachable file exists on disk.
- **Pre-built artifacts (`MAGE_OBSIDIAN_SKIP_VITE_BUILD=1`):** when your CI pipeline builds `web/generated/` in an earlier step and sets `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` during `setup:static-content:deploy`, Vite compilation is skipped and `ViteOutputVerifier` runs **unconditionally**, failing the deploy immediately if any manifest or reachable chunk is missing. There is no degraded runtime fallback.
- **No-DB contract and read-only `app/etc/`:** contract generation reads `app/etc/config.php` and filesystem descriptors without MySQL (failing with `CONTRACT_SOURCE_MISSING` if a declared `src` path is missing). During `setup:upgrade` on an immutable deploy filesystem where `app/etc/` is read-only, `RecurringData` logs a warning and continues when a valid pre-built contract already exists, or fails loudly when no valid contract is present.

## Magento JS and HTML minification compatibility

- **JS minification exclusion (`dev/js/minify_exclude`):** `MageObsidian_ModernFrontend` adds `web/generated/` to `dev/js/minify_exclude` automatically so enabling `dev/js/minify_files` never double-minifies Vite bundles. The island loader also normalizes `.js` and `.min.js` module specifiers to identical component keys.
- **Global HTML minification scoping (`MinifyHtmlThemePlugin`):** registered in global `etc/di.xml` so `@parent` Twig template resolution remains protected when HTML minification is enabled across `crontab`, queue consumers, and transactional email renders — not just storefront HTTP requests.
- **CDN origins and edge caches:** when `base_static_url` or `base_media_url` points to an external CDN host, MageObsidian authorizes exact CDN origins under enforced Content Security Policy (never adding them to `script-src`), handles cross-origin SVG sprites safely, and integrates with Varnish or custom CDNs through `EdgeCacheCapabilitiesInterface`; see [Content Security Policy](../guides/features/content-security-policy.md) and [Performance & critical CSS](../guides/features/performance.md).

## Subresource Integrity on payment pages

The Vite build writes a `sha384` hash for every chunk into the build manifest. On the pages Magento lists in `SriEnabledActions` (the checkout, the order confirmation and the billing step of multi-address checkout), `ViteResolver` adds `integrity` and `crossorigin` to the module scripts and `modulepreload` links. Chunks that load through a dynamic `import()` cannot carry the attribute, so they are declared in the import map's `integrity` section. A merchant bound by PCI DSS 4.0 requirement 6.4.3 can show that every script the browser runs on those pages is the one that was deployed, and a file changed after the deploy is refused by the browser.

The deploy checks it too: after `setup:static-content:deploy`, the Vite output verifier compares the hashes in the manifest with the deployed files and warns when one differs; with `MAGE_OBSIDIAN_STRICT_DEPLOY=1` it fails the deploy instead. Other pages are served without the attributes and do not depend on them.

This needs framework 4.1.1, whose harness installs engine 4.1.0: an older engine writes no hashes, and the pages are then served without the attributes.

## Benefits

- **Optimized output** — minified, tree-shaken, hashed assets ready for production.
- **Native integration** — production builds happen inside `setup:static-content:deploy`; no extra step in your deploy pipeline.
- **Coexistence** — legacy themes keep using Magento's native static deploy; only modern themes use Vite.
