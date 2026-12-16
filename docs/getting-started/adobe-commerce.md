---
description: "What differs when you install MageObsidian on Adobe Commerce 2.4.9: Composer keys, packages that do not apply and known problems."
---
# Adobe Commerce

{{ verified('adobe-commerce') }}

**{{ config.extra.components_name }}** installs and runs on **Adobe Commerce 2.4.9** with the
same packages as Magento Open Source. This page covers what differs: the Composer keys, the
packages that do not apply, and the problems you may meet on the way.

## What "compatible" means here

The published packages were installed on Adobe Commerce 2.4.9 (PHP 8.5, `default` mode) and
the storefront was walked end to end in a browser: home, search, category, product page, cart,
a guest checkout through to a placed order, sign-up, the customer account, sign-out and
sign-in. No console, network or server log errors appeared, and the order was recorded with
the right totals.

Since 2026-10-13 the full end-to-end verification suite also runs on Adobe Commerce 2.4.9, the
same one that runs on Magento Open Source and Mage-OS: 659 tests passed, and every failure has a
known cause. Two come from how that environment is set up and are registered as such; one is the
MSI bug described under [Troubleshooting](#troubleshooting).

What that does **not** cover:

- **Commerce-only storefront features** — gift cards, store credit, reward points, gift
  registry, order by SKU, invitations and the rest — have no MageObsidian storefront yet. Run
  `bin/magento mage-obsidian:frontend:doctor` to inspect the **module coverage matrix**
  (`native-obsidian`, `covered`, `adopted`, and `uncovered`) for your store. Core packages carry
  zero Adobe Commerce EE classes; Commerce product types (such as `giftcard`) integrate with
  Product JSON-LD by registering a `PriceRangeProviderInterface` entry in `di.xml`.
- **Adobe Commerce Cloud (live infrastructure unverified).** No-DB contract generation,
  read-only `app/etc/` handling in `RecurringData`, child-theme `web/generated/` isolation, and
  `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` deep manifest verification are implemented and automated in
  the test suite ([Building without a database](#building-without-a-database)), **but this guide
  has not yet been verified end to end on live Adobe Commerce Cloud infrastructure** — specifically
  `ece-tools` artifact transfer from build to deploy, Node.js and pnpm on the Cloud build image
  `PATH`, and Cloud build container memory limits. See the [verified recipe](#verified-recipe) for
  what has and has not been run, and [roll back a failed deployment](#rollback) if one goes wrong.
- **Payment gateways.** Only Check / Money order was exercised.

## Requirements

- **Adobe Commerce 2.4.7 or later.** The core package requires Magento 2.4.7.
- **PHP 8.3 or later.** Every MageObsidian Magento module declares `"php": ">=8.3"`.
- **Node.js 22.13 or later** and **pnpm 11**, the version the Vite harness pins.
- **Keys for `repo.magento.com` with Commerce entitlement**, in the project's `auth.json`.
  MageObsidian itself comes from Packagist and needs no keys.

## Installation

```bash
composer require mage-obsidian/component-modern-frontend mage-obsidian/theme-default
bin/magento setup:upgrade
bin/magento mage-obsidian:frontend:config --generate
pnpm --prefix vite install --frozen-lockfile
```

Assign the theme under **Content → Design → Configuration** (**MageObsidian — Default
(Obsidian)**), then build and publish the assets:

```bash
bin/magento setup:static-content:deploy -f en_US
bin/magento cache:flush
```

`setup:static-content:deploy` runs the Vite build for every MageObsidian theme and checks that
its output was published. A theme with no build is reported; set
`MAGE_OBSIDIAN_STRICT_DEPLOY=1` to turn that report into a failed deploy.

In production mode, run `bin/magento setup:di:compile` before the static content deploy, as
for any Magento store.

## Development

HMR is **off by default**, so a fresh install serves the built assets. To work with the Vite
dev server, follow [Development](development.md):

```bash
bin/magento mage-obsidian:frontend:dev --up
```

## Building without a database

!!! warning "Live Adobe Commerce Cloud status"
    While no-database contract generation (`ConfigManager::generate()`), read-only `app/etc/`
    tolerance during `setup:upgrade` (`RecurringData`), and fail-fast manifest verification
    (`ViteOutputVerifier`) are covered by automated tests, the `ece-tools` and `.magento.app.yaml`
    workflow below remains **unverified on a live Adobe Commerce Cloud environment**. Validate
    Node.js/pnpm availability, build-to-deploy file transfer, and container memory in an
    integration branch before promoting to production.

Adobe Commerce Cloud, and any pipeline that builds an artifact and copies it to the server, runs
`setup:static-content:deploy` in a phase with no database and under a different root path.
MageObsidian supports that:

- Commit `app/etc/config.php` with every module listed and with the `scopes` and `themes`
  sections: `bin/magento app:config:dump scopes themes`.
- Node.js 22.13 or later and pnpm must be available in the build phase, and the Vite harness
  installed with `pnpm --prefix vite install --frozen-lockfile`.
- `ConfigManager::generate()` (`mage-obsidian:frontend:config --generate` and
  `setup:static-content:deploy`) discovers enabled modules and themes directly from
  `app/etc/config.php` and filesystem descriptors (`ComponentRegistrar`, `theme.xml`, and
  `etc/mage_obsidian_compatibility.xml`) with zero MySQL queries, failing fast with
  `CONTRACT_SOURCE_MISSING` if any declared `src` path is missing on disk. Paths inside the
  Magento root are written relative to it, so the built tree can be moved.
- During the deploy phase (`setup:upgrade`), if `app/etc/` is mounted read-only and a valid
  pre-built contract already exists on disk, `RecurringData` logs a warning and continues cleanly;
  if no valid contract exists, it throws an exception to block an incomplete deploy.
- Every child theme builds and deploys its own `web/generated/` assets without inheriting parent
  `web/generated/` bundles.

| Variable | Use |
|---|---|
| `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` | Skip spawning Vite during `setup:static-content:deploy` when an earlier build step already compiled `web/generated/`, and **unconditionally** run `ViteOutputVerifier` (deep manifest graph check across every entry, import, dynamic import, CSS file, and asset) to fail fast if any output is missing. |
| `MAGE_OBSIDIAN_STRICT_DEPLOY=1` | Fail standard `setup:static-content:deploy` runs when `ViteOutputVerifier` detects a missing build or SRI hash mismatch instead of logging a warning. |
| `MAGE_OBSIDIAN_BUILD_CONCURRENCY=<n>` | Themes built in parallel (positive integer `>= 1`; invalid values log a warning and fall back to one less than the CPU count). Lower it when the build container has limited memory. |

**CMS content.** Without a database the build cannot read CMS content, so the themes are built
with an empty class baseline and classes written in CMS content are compiled into the CMS delta:

1. Install the Tailwind standalone CLI at `bin/tailwindcss` (strictly inside the Magento root —
   `TailwindCli` resolves the binary with `realpath` and rejects any path escaping the Magento
   root, and PHP never downloads binaries over the network) in the version matching the Vite
   harness (`frontend:doctor` warns if the Tailwind binary version drifts from
   `@tailwindcss/oxide`):

    ```bash
    V=$(node -p "require('./vite/node_modules/tailwindcss/package.json').version")
    curl -sL -o bin/tailwindcss "https://github.com/tailwindlabs/tailwindcss/releases/download/v$V/tailwindcss-linux-x64"
    chmod +x bin/tailwindcss
    ```

2. Run `bin/magento mage-obsidian:cms:jit` in the first phase that has a database, before the
   store takes traffic (`post_deploy` on Cloud, or after `setup:upgrade` in your own pipeline).
   Subsequent CMS edits in the admin mark a pending flag via `FlagManager` and compile
   asynchronously via Magento cron (or on demand with `bin/magento mage-obsidian:cms:jit --pending`).

The **CMS baseline** row of `bin/magento mage-obsidian:frontend:doctor` reports each theme's
baseline.

**Critical CSS.** `mage-obsidian:frontend:critical-css` writes to
`<theme>/web/critical/<handle>.css`, in the theme sources. Generate it in development and commit it
with the theme; the deploy publishes it like any other static file.

A `.magento.app.yaml` along these lines puts it together. It has not been run on a real Cloud
project yet:

```yaml
hooks:
    build: |
        set -e
        composer install
        pnpm --prefix vite install --frozen-lockfile
        V=$(node -p "require('./vite/node_modules/tailwindcss/package.json').version")
        curl -sL -o bin/tailwindcss "https://github.com/tailwindlabs/tailwindcss/releases/download/v$V/tailwindcss-linux-x64"
        chmod +x bin/tailwindcss
        php ./vendor/bin/ece-tools run scenario/build/generate.xml
        php ./vendor/bin/ece-tools run scenario/build/transfer.xml
    deploy: |
        php ./vendor/bin/ece-tools run scenario/deploy.xml
    post_deploy: |
        php ./vendor/bin/ece-tools run scenario/post-deploy.xml
        php bin/magento mage-obsidian:cms:jit
```

## Configure `.magento.env.yaml` { #magento-env-yaml }

`ece-tools` reads `.magento.env.yaml` from the project root. Its static-content variables decide **when** `setup:static-content:deploy` runs, and the MageObsidian Vite build runs inside that command (`DeployViteContentPlugin`, before Magento deploys the files). So the same variables decide when Vite runs. Vite writes to `vite/` and to each theme's `web/generated/`, and on Cloud only the build phase can write to the code tree; the deploy phase is read-only.

| Variable | Stage | Default | With MageObsidian |
|---|---|---|---|
| `SCD_ON_BUILD` | none: a mode, not a key | | The name used for generating static content in the build phase, the case `ece-tools` validates as `ScdOnBuild`. It holds when `SCD_ON_DEMAND` and `stage.build.SKIP_SCD` are both off and `app/etc/config.php` is committed with its modules, scopes and themes. **Recommended**: Vite runs once, in the phase that can write. `ece-tools` defines no key called `SCD_ON_BUILD` (checked in version 2002.2.12 and in Adobe's variable reference), so there is nothing to set; MageObsidian's "not writable" error refers to this mode. |
| `SCD_ON_DEMAND` | `global` | `false` | Skips static content in **both** build and deploy and generates files when a visitor requests them. `setup:static-content:deploy` never runs, so the Vite build never runs and `web/generated/` is missing: every island and stylesheet answers 404. Do not use it for a MageObsidian theme. At most it is a fallback for non-Vite static files, and only after an earlier build step compiled every MageObsidian theme; nothing verifies that output in this mode. |
| `SKIP_SCD` | `global`, `build`, `deploy` | `false` | `stage.build.SKIP_SCD: true` removes SCD, and the Vite build with it, from the build phase. `stage.deploy.SKIP_SCD: true` is the safe setting once the build phase generated the files: the deploy phase never tries to build Vite on a read-only tree. Pair it with `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` only when an earlier step already built Vite. |
| `SCD_MATRIX` | `global`, `build`, `deploy` | `{}` | Lists each theme with the locales to deploy. `ece-tools` first runs one SCD command for every theme **not** in the matrix, in the default locales, then one command per listed theme (`--theme <theme> <locales>`). A theme with an empty value (`"Magento/luma": []`) is left out. Every SCD command that includes a MageObsidian theme runs the Vite build for it, so list the MageObsidian theme with the locales you serve and leave out the themes you do not use, such as Luma. |

A starting point for a store that builds everything in the build phase:

```yaml
stage:
  global:
    SCD_ON_DEMAND: false
  build:
    SKIP_SCD: false
    SCD_MATRIX:
      MageObsidian/default:
        language:
          - en_US
      Magento/luma: []
  deploy:
    SKIP_SCD: true
```

Use the theme code exactly as **Content → Design → Themes** shows it, and add every locale the store serves. Keep `Magento/backend` out of the exclusions if the project uses the admin.

The two MageObsidian variables from [the table above](#building-without-a-database) are environment variables, not `ece-tools` keys. Set them where the build and deploy hooks can read them, for example in `.magento.app.yaml`:

```yaml
variables:
    env:
        MAGE_OBSIDIAN_STRICT_DEPLOY: "1"
```

| Setup | Variables | Result |
|---|---|---|
| **Recommended.** SCD in the build phase | `stage.build.SKIP_SCD: false`, `stage.deploy.SKIP_SCD: true`, `MAGE_OBSIDIAN_STRICT_DEPLOY=1` | Vite runs inside the build SCD; a missing or broken output fails the deploy instead of logging a warning. |
| Vite built by an earlier step | The same, plus `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` | SCD skips spawning Vite and verifies every manifest, chunk and asset of every enabled MageObsidian theme; it fails fast when one is missing. `MAGE_OBSIDIAN_STRICT_DEPLOY=1` is then implied. |
| SCD skipped in the build phase | `stage.build.SKIP_SCD: true` or `SCD_ON_DEMAND: true` | Not supported for a MageObsidian theme unless an earlier step compiled it. |

Lower `MAGE_OBSIDIAN_BUILD_CONCURRENCY` if the build container runs out of memory, and `MAGE_OBSIDIAN_VITE_BUILD_TIMEOUT` (seconds, `1800` by default, `0` for no limit) bounds a stuck build. See [Environment variables](../reference/env.md).

## Verified recipe { #verified-recipe }

Every row is a run that happened, with its date, its environment and what it covered. Nothing here comes from a live Adobe Commerce Cloud project.

| Date | Environment / version | Scope | Result |
|---|---|---|---|
| 2026-10-06 | Adobe Commerce 2.4.9, PHP 8.5, `default` mode (not Cloud) | Storefront walked end to end with the published 4.x packages: home, search, category, product, cart, guest checkout to a placed order, account | ✅ Passed |
| 2026-10-13 | Adobe Commerce 2.4.9 (not Cloud) | Full end-to-end suite | ✅ 659 tests passed; every failure has a known cause |
| Not run | Local simulation of the Cloud build phase | No-database contract generation and Vite build with the database stopped | ⏳ Not run |
| Not run | Adobe Commerce Cloud project with `ece-tools` | Build, transfer, deploy and `post_deploy` with the recipe on this page | ⏳ Not run |

!!! warning "Not verified on live Adobe Commerce Cloud"
    The `.magento.env.yaml` and `.magento.app.yaml` recipe on this page has **not** been run on a real Adobe Commerce Cloud environment, and the local no-database simulation has not been run. What is covered is the code that supports it: no-database contract generation, read-only `app/etc/` tolerance and the Vite output verifier are tested in the package suites. Run the recipe on an integration branch first. When it runs on Cloud, a dated row with the exact Cloud and `ece-tools` versions and the outcome is added here before this notice is removed.

## Roll back a failed deployment { #rollback }

Do this on the environment that failed, in this order. Never force-push to undo a deploy; add a commit.

1. **Find the failing phase.** `magento-cloud activity:list -e <environment>` shows the last activities and `magento-cloud log -e <environment> deploy` shows the deploy log (use `build` or `post_deploy` for the others). A failed **build** never replaced the running release, so the storefront still serves the previous one: fix the cause and push, and skip to step 6.
2. **Take a snapshot** before changing anything else, so the data can be restored: `magento-cloud snapshot:create -e <environment>`. A failed deploy may already have run `setup:upgrade`.
3. **Revert the change that introduced the failure** and push it: `git revert <commit>` for the commit that upgraded MageObsidian or changed `.magento.env.yaml`, `composer.lock`, `vite/package.json` or `vite/pnpm-lock.yaml`, then `git push`. Reverting `composer.lock` and the lockfiles together returns the packages and the Vite harness to the previous versions. Cloud builds and deploys the reverted tree.
4. **Restore the theme assignment** if it changed. Under **Content → Design → Configuration**, assign the previous theme again to the affected scopes, or revert the commit that changed `app/etc/config.php`. A missing `web/generated/` shows as `404` on `…/vite_generated/…`; the reverted build generates it again.
5. **Restore the data only if the deploy changed it** and the storefront is still broken after the revert: `magento-cloud snapshot:restore <snapshot-id> -e <environment>`. A configuration value that the upgrade changed, such as `withdraw_incompletable_methods`, needs no restore: set it again with `config:set`.
6. **Clear the caches and validate.** Run `bin/magento cache:flush` (and purge the CDN for the environment). Then check the home page, a category, a product, the cart and the checkout; `bin/magento mage-obsidian:frontend:doctor` must show no new failure; `var/log/exception.log` must not grow; no asset may answer `404` under `…/vite_generated/…`; and `bin/magento mage-obsidian:frontend:hmr --disable` must have been applied if the page loads from a dev server.

If the same failure repeats, keep the reverted state, reproduce the build locally with `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` unset and `MAGE_OBSIDIAN_STRICT_DEPLOY=1` set, and fix it on an integration branch before you merge again.

## Packages that do not apply

The standard install above pulls only what the theme needs. Two packages in the MageObsidian
organisation are not part of it and should stay out of an Adobe Commerce store:

- **`mage-obsidian/module-inventory-stock-visualizer`** adapts a panel from the MSI fork
  `jeanmarcos/inventory`. Adobe Commerce does not ship the module it depends on, so Composer
  refuses it. That is expected.
- **`mage-obsidian/module-showcase`** is the feature switchboard of the demo store.

## Troubleshooting

**Every asset returns 404 under `…/vite_generated/…` and no island mounts.** HMR is on without a
dev server running. Releases before core 2.20.0 shipped HMR enabled. Turn it off:

```bash
bin/magento mage-obsidian:frontend:hmr --disable
```

**`There are no commands defined in the "mage-obsidian" namespace`.** Look in
`var/log/exception.log` for `Failed to load core Magento commands`. Magento drops every
module command when one of them cannot be built, which happens when `generated/code` holds an
interceptor for an older constructor. Rebuild the generated code with
`bin/magento setup:di:compile`, or delete `generated/code` and run `bin/magento cache:clean config`.

**`Cannot build Vite assets: "…" is not writable`.** The Vite build writes into `vite/` and into
each theme's `web/generated/`. Run the static deploy in a phase that can write to the code tree; on
Cloud, that is the build phase.

**`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY` after upgrading `component-modern-frontend`.**
Versions before 2.6.0 placed the pnpm store elsewhere, and pnpm refuses to rebuild
`vite/node_modules` without a terminal. Delete `vite/node_modules` once and install again.

**`ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION`.** pnpm refuses a package published less than a
day ago. Wait, or exempt that one version for the install:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@3.1.0"]' pnpm --prefix vite install --frozen-lockfile
```

**A guest is sent to sign in instead of reaching checkout.** The cart holds a downloadable
product and `catalog/downloadable/disable_guest_checkout` is on, which is Magento's default.
This is native behaviour; set that option to **No** to let guests buy downloadable products.

**Related, up-sell and cross-sell products stop being salable after an order or a stock save.**
`magento/module-inventory-grouped-product-indexer` 1.2.7, the version Adobe Commerce 2.4.9
resolves, reads every product link as if it were a grouped product's child. Each partial
inventory reindex then deletes the linked products from the stock index, and they disappear
from the cart, the checkout and the order emails. This is a platform bug, not a MageObsidian
one; Adobe's patch ACP2E-4741 fixes it. Re-apply the patch after every `composer install`.
