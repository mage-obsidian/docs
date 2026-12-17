---
description: "Every bin/magento mage-obsidian command with its options and examples."
---
# CLI commands

Every command runs through `bin/magento` from the Magento root. Besides the options listed, they accept the global Symfony Console options (`--help`, `--quiet`, `--verbose`, `--no-interaction`, `--ansi`).

!!! warning "Production mode safety (`DevelopmentOnly`)"
    These commands are guarded by `DevelopmentOnly` and refuse to run when Magento is in `production` mode (exiting non-zero without changing deploy mode): `mage-obsidian:frontend:dev`, `mage-obsidian:frontend:hmr --enable`, `mage-obsidian:generate:module`, `mage-obsidian:generate:theme`, `mage-obsidian:generate:component` and `mage-obsidian:i18n:collect`. `mage-obsidian:frontend:hmr --disable` and `--show` remain available in `production` mode so an accidentally enabled HMR flag can always be turned off. No MageObsidian CLI command ever switches Magento's deploy mode from `production` to `developer`.

## `mage-obsidian:cms:export` { data-toc-label="cms:export" }

Export CMS page and block content so Tailwind can scan the classes written in it.

```bash
bin/magento mage-obsidian:cms:export
```

No options.

## `mage-obsidian:cms:jit` { data-toc-label="cms:jit" }

Rebuild the CSS delta for Tailwind classes discovered in registered CMS content sources (`ContentSourceInterface` pool: CMS pages, CMS blocks, and custom providers). `TailwindCli` resolves the standalone Tailwind binary via `realpath` strictly confined inside the Magento root directory and never downloads binaries over the network.

```bash
bin/magento mage-obsidian:cms:jit [options]
```

| Option | Description | Default |
|---|---|---|
| `--show` | Report the current state without rebuilding. | — |
| `--pending` | Compile pending CMS deltas only when the `FlagManager` dirty flag is set, clearing the flag on success and exiting `0` as a no-op when nothing is pending. | — |

## `mage-obsidian:frontend:config` { data-toc-label="frontend:config" }

Manage configuration of active modules and themes compatible with the modern frontend. `--generate` discovers enabled modules and themes directly from `app/etc/config.php` and filesystem descriptors without opening a database connection, and aborts with `CONTRACT_SOURCE_MISSING` if any declared `src` path is missing on disk.

```bash
bin/magento mage-obsidian:frontend:config [options]
```

| Option | Description | Default |
|---|---|---|
| `--generate` | Generate or update the configuration file for active compatible modules and themes. | — |
| `--show` | Display the current configuration of compatible modules and themes. | — |
| `--modules` | Display only the modules configuration (requires `--show`). | — |
| `--themes` | Display only the themes configuration (requires `--show`). | — |

## `mage-obsidian:frontend:critical-css` { data-toc-label="frontend:critical-css" }

Extract above-the-fold critical CSS for a layout handle into the theme's `web/critical` dir. Since 4.6 it also runs in `production` mode, where the compiled `style.css` and the production HTML live, so a deploy can extract it. It needs the theme already built.

```bash
bin/magento mage-obsidian:frontend:critical-css [options]
```

| Option | Description | Default |
|---|---|---|
| `--handle=HANDLE` | Layout handle the critical CSS is for. | `cms_index_index` |
| `--url=URL` | URL to render; repeat it once per page shape the handle serves (default: store secure base URL). Can be repeated. | — |
| `--min-coverage=MIN-COVERAGE` | Fail when the critical CSS covers less than this share (0..1) of the styled classes. | `0` |
| `--store=STORE` | Store code/id to emulate (default: default store view). | — |
| `--insecure` | Skip TLS verification (self-signed dev certs). | — |
| `--resolve=RESOLVE` | curl `--resolve` entry `host:port:ip` (dev). | — |
| `--cookie=COOKIE` | Cookie header for handles that need a session (a checkout needs a cart with items). | — |
| `--bin=BIN` | Path to the node critical-css bin. | — |
| `--node=NODE` | node binary. | `node` |

## `mage-obsidian:frontend:dev` { data-toc-label="frontend:dev" }

Manage the MageObsidian dev workflow (one-shot `--up`/`--down`, Vite `.env`, dev server). Restricted by `DevelopmentOnly` (refuses execution in `production` mode and never switches `production` to `developer`).

```bash
bin/magento mage-obsidian:frontend:dev [options]
```

| Option | Description | Default |
|---|---|---|
| `--up` | One shot: developer mode + HMR on + sync `.env` + flush + start the dev server (probe-first). | — |
| `--down` | One shot: stop the dev server + HMR off + flush + rebuild assets to disk. | — |
| `--no-start` | With `--up`: set state only, do not start the dev server (the environment runs it). | — |
| `--production` | With `--down`: also switch Magento to production mode (`di:compile` + static deploy). | — |
| `--sync-env` | Write the Vite harness `.env` (`vite/.env`) from the current Magento config. | — |
| `--show` | Print the env vars derived from Magento config without writing any file. | — |
| `--start` | Start the local Vite dev server. Picks a theme interactively if `--theme` is omitted. | — |
| `--stop` | Stop the local Vite dev server started by `--start`. | — |
| `--status` | Report whether the local dev server process is running and reachable. | — |
| `--print-nginx` | Print the nginx proxy snippet (derived from config) to paste into your server block. | — |
| `--theme=THEME` | Theme to serve/build (e.g. `Vendor/theme`). Prompted when omitted on a terminal. | — |
| `--watch` | With `--start`: run the HMR dev server. | Default for `--start` |
| `--no-watch` | With `--start`: build the theme once to disk instead of running the dev server. | — |

## `mage-obsidian:frontend:doctor` { data-toc-label="frontend:doctor" }

Diagnose the MageObsidian environment: HMR state, Vite dev server reachability, contract drift, CMS baseline, Tailwind CLI confinement and version drift against `@tailwindcss/oxide` (warning on version mismatch without downloading binaries), and the **storefront module coverage matrix** (`native-obsidian`, `covered` via `<covers>`, `adopted` via `<adopts>`, and `uncovered`).

```bash
bin/magento mage-obsidian:frontend:doctor
```

No options. It reports these rows:

| Row | Warns when |
|---|---|
| `Page cache vary` | The built-in full-page cache key ignores `X-Magento-Vary`, so visitors can get another variant's cached page. |
| `Island hydration` | Eager islands replace their container on mount and shift the page. |
| `JS engine` | The `mage-obsidian` version `vite/package.json` requires is not the one installed under `vite/node_modules`. |
| `Config files` | A module or theme config file has an extension the engine does not load, so it is ignored; rename it to `module.config.ts` or `theme.config.js`. |

Since 4.5, it also reports:

| Row | Warns when |
|---|---|
| `Checkout payment withdrawal` | `checkout/mage_obsidian/withdraw_incompletable_methods` is `0`, so payment methods the storefront cannot complete stay selectable. The fix it prints is `bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 1`; see [Payment methods](../guides/modules/payments.md#withdraw-incompletable). |

Since 4.6, it also reports:

| Row | Warns when |
|---|---|
| `Header mode` | `mage_obsidian/storefront/header_mode` is `islands` in at least one scope: the 4.5 Vue islands header is active there. It lists the scopes and prints `bin/magento config:set mage_obsidian/storefront/header_mode native` followed by `bin/magento cache:clean`. Nothing is reported while every store view is on `native`. |
| `Header overrides` | A theme overrides a Vue component that the native header no longer mounts (`PrimaryNav`, `MobileMenu`, `NavAccordion`, `Switcher`, `CartCount`, `WishlistCount`, `CompareCount`, `AccountMenu` or `MiniCart`) while a store view is on `native`, so the override has no effect. It lists the files. Keep the customization by setting the mode to `islands`, or move it into the header Twig templates. Reported only when the contract file exists. |
| `Typecheck config` | A theme versions its own `tsconfig.typecheck.json` at its root (`app/design/frontend/<Vendor>/<Theme>/`). The engine generates that file on every build under `.precompiled/<theme>/`, so the versioned copy goes stale without notice. It lists the files; delete them and keep any custom compiler option in the theme `tsconfig.json`. Reported only when the contract file exists. |
| `Critical CSS freshness` | A `web/critical/*.css` file of a theme is older than that theme's `web/generated/css/style.css`, so it describes the previous build. It lists the files. Regenerate each handle after every theme build with `bin/magento mage-obsidian:frontend:critical-css --handle <handle>`. Reported only when the contract file exists. |

See [The native header](../guides/themes/components.md#native-header) and [From 4.5 to 4.6](../upgrade/4-5-to-4-6.md#header).

## `mage-obsidian:frontend:hmr` { data-toc-label="frontend:hmr" }

Manage Hot Module Replacement (HMR) configuration for modules and themes compatible with the modern frontend.

```bash
bin/magento mage-obsidian:frontend:hmr [options]
```

| Option | Description | Default |
|---|---|---|
| `--show` | Show the current status of HMR. | — |
| `--enable` | Enable HMR. Restricted by `DevelopmentOnly` (refuses execution in `production` mode). | — |
| `--disable` | Disable HMR (allowed in all deploy modes, including `production`). | — |

## `mage-obsidian:generate:component` { data-toc-label="generate:component" }

Generate a Vue component wired for the MageObsidian frontend.

```bash
bin/magento mage-obsidian:generate:component [options] [--] <name>
```

| Argument | Description |
|---|---|
| `name` | Component name or path under `components/` (for example `Button` or `elements/Button`). |

| Option | Description | Default |
|---|---|---|
| `--module=MODULE` | Target module (`Vendor_Module`). | — |
| `--theme=THEME` | Target theme (`Vendor/theme`). | — |
| `--wire` | Also generate a phtml stub that renders the component. | — |
| `-f, --force` | Overwrite files if they already exist. | — |

## `mage-obsidian:generate:module` { data-toc-label="generate:module" }

Generate a new module under `app/code` pre-wired for the MageObsidian frontend.

```bash
bin/magento mage-obsidian:generate:module [options] [--] <name>
```

| Argument | Description |
|---|---|
| `name` | Module name in `Vendor_Module` form. |

| Option | Description | Default |
|---|---|---|
| `-f, --force` | Overwrite files if they already exist. | — |

## `mage-obsidian:generate:theme` { data-toc-label="generate:theme" }

Generate a new frontend theme under `app/design` pre-wired for MageObsidian.

```bash
bin/magento mage-obsidian:generate:theme [options] [--] <path>
```

| Argument | Description |
|---|---|
| `path` | Theme code in `Vendor/theme` form (for example `Acme/aurora`). |

| Option | Description | Default |
|---|---|---|
| `--parent=PARENT` | Parent theme (for example `Magento/blank`). | — |
| `--title=TITLE` | Human-readable theme title. | — |
| `-f, --force` | Overwrite files if they already exist. | — |

## `mage-obsidian:i18n:collect` { data-toc-label="i18n:collect" }

Collect translatable phrases from `.php` (literal `__()` calls tokenized via `PhpToken::tokenize()` without evaluating code), `.vue`, `.ts`, `.js`, and `.twig` sources, merging them idempotently into each component's i18n CSV dictionary.

```bash
bin/magento mage-obsidian:i18n:collect [options]
```

| Option | Description | Default |
|---|---|---|
| `--locale=LOCALE` | Locale of the CSV dictionary to write (for example `en_US`). | `en_US` |

## `mage-obsidian:twig:namespaces` { data-toc-label="twig:namespaces" }

Show the Twig template namespaces (`@alias/path.twig`) and their modules.

```bash
bin/magento mage-obsidian:twig:namespaces [options]
```

| Option | Description | Default |
|---|---|---|
| `-f, --filter=FILTER` | Only show aliases or modules containing this string. | — |
