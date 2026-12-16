# Building Static Assets

**MageObsidian** uses Vite to process and bundle frontend assets (CSS, JavaScript, Vue components). This page covers building those assets to disk — for local inspection without HMR, for CI, and for production deployment.

---

## Build a Theme to Disk (no HMR)

To build a single theme once to disk — the same artifacts a browser would get, but written to `web/generated` instead of served by the dev server — use the dev command with `--no-watch`:

```bash
bin/magento mage-obsidian:frontend:dev --start --no-watch --theme=Vendor/theme
```

This is the inverse of `--start` (HMR): no daemon, no watching — it runs one build and exits. Useful to inspect the real output or to reproduce a CI build locally.

> Leaving the dev loop with `bin/magento mage-obsidian:frontend:dev --down` runs this same build for you (HMR off + rebuild to disk). Reach for `--no-watch` directly when you only want a one-off build without touching HMR. Note that `mage-obsidian:frontend:dev` is guarded by `DevelopmentOnly` and refuses to execute when Magento is in `production` mode — in CI or production build images, invoke `mage-obsidian:build-themes` directly or run `bin/magento setup:static-content:deploy`.

### The underlying engine bin

`frontend:dev` wraps the build engine's own bin, which you can also run directly from the `vite/` harness (this is what CI uses):

```bash
# from the component's vite/ directory
mage-obsidian:build-themes                  # build every compatible theme
mage-obsidian:build-themes --theme Vendor/theme   # build one
```

`frontend:dev` is the Magento-side entry point (it derives the Vite `.env` from your config first); `build-themes` is the lower-level engine command. Either produces the same output.

### Build validation, concurrency, and dev boundaries

- **Contract source validation (`CONTRACT_SOURCE_MISSING`):** both `mage-obsidian:frontend:config --generate` (which runs without a database from `app/etc/config.php` and filesystem descriptors) and `build-themes` verify that every module and theme `src` path in the contract exists on disk, aborting immediately with `CONTRACT_SOURCE_MISSING` if a directory was moved or deleted.
- **Validated concurrency (`MAGE_OBSIDIAN_BUILD_CONCURRENCY`):** `build-themes` parses `MAGE_OBSIDIAN_BUILD_CONCURRENCY` strictly as a positive integer (`>= 1`). Non-integer, zero, negative, or non-finite values emit a `console.warn` diagnostic naming the invalid value and fall back to the default concurrency (CPU cores minus 1, capped at the theme count). Each theme resolves an isolated Vite cache directory anchored to `vite.config.js` (`import.meta.dirname`) regardless of the working directory.
- **Dev server filesystem boundary (`server.fs.allow`):** in dev mode, `getFsAllowList()` resolves paths via `fs.realpathSync` and exposes only each module's `view/frontend/web` directory (plus theme `web/` and engine runtime files) — never module roots containing PHP or XML sources.
- **Child-theme isolation and `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1`:** each child theme produces and deploys its own `web/generated/` bundle without inheriting parent `web/generated/` files. When `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` is set during `setup:static-content:deploy`, `ViteOutputVerifier` traverses every entry, `imports`, `dynamicImports`, `css`, and `assets` link in each theme's `.vite/manifest.json` and fails fast if any reachable file is missing.
- **Magento JS minification exclusion:** `web/generated/` is registered under `dev/js/minify_exclude` so enabling `dev/js/minify_files` never double-minifies Vite output.

!!! tip "Run the CMS export first"
    ```bash
    bin/magento mage-obsidian:cms:export
    ```
    Tailwind scans files, and CMS content lives in a database. The export writes it out so the build
    covers the classes written in pages and blocks; without it, those classes fall to the runtime
    delta instead. See [CMS Content](cms.md).

---

## Production Deployment

Production builds run inside Magento's static-content deploy. See [Deploy to production](../../getting-started/deploy.md).

---

## Benefits

- **Optimized output** — minified, tree-shaken, hashed assets ready for production.
- **Native integration** — production builds happen inside `setup:static-content:deploy`; no extra step in your deploy pipeline.
- **Coexistence** — legacy themes keep using Magento's native static deploy; only modern themes use Vite.

---

See [Development Workflow](../../getting-started/development.md) for the HMR dev server and the full command set, and [HMR](hmr.md) for live reloading during development.
