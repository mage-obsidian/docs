---
description: "How the MageObsidian build engine works inside: the PHP to JavaScript contract, theme inheritance resolution, JS interceptors and how a release is cut. For maintainers and contributors to the framework."
---

# Maintainer guide

How the build engine and the PHP to JavaScript contract work inside, and how a release is cut. It is written for people who change the `framework` monorepo, so that no part of it depends on a single person's memory. What a store owner or a theme author needs is in the [Guides](../guides/index.md) and the [Reference](../reference/index.md); this page links to them instead of repeating them.

Paths are relative to the root of the [`framework`]({{ config.extra.gh_framework_url }}) monorepo, and `engine` means `packages/js-package-utils`, published on npm as `mage-obsidian`.

## The pieces { #pieces }

| Package | Language | What it owns |
|---|---|---|
| `module-modern-frontend` | PHP, TypeScript | Detects compatible modules and themes, generates and validates the contract, and renders the storefront side: islands, CSP, critical CSS, schema.org. |
| `module-modern-frontend-cli` | PHP | The `bin/magento mage-obsidian:*` commands, `frontend:config` and `frontend:doctor` among them. |
| `module-modern-frontend-twig` | PHP | The optional Twig engine. |
| `component-modern-frontend` | JavaScript | The Vite harness (`vite/vite.config.js`, `package.json`), mapped into the Magento root by Composer. It contains no logic of its own: it assembles the engine's plugins. |
| `js-package-utils` (npm `mage-obsidian`) | TypeScript | The build engine: contract reading, theme inheritance, precompilation, Vite plugins, JS interceptors and the browser runtime. |

All five packages share one version. The storefront and `theme-default` are separate trains; see [Versioning & support](versioning.md).

## The one rule: PHP and JavaScript never call each other { #one-rule }

They share exactly two things, both described in [Compatibility XML & contract](../reference/contract.md):

1. The `etc/mage_obsidian_compatibility.xml` that a module or theme ships to opt in.
2. The contract file, `app/etc/mage_obsidian_frontend_modules.json`, that PHP writes from those files and the engine reads.

Every behaviour that crosses the boundary goes through the contract. A feature that needs the engine to know something new about the store adds a key to it; nothing opens a socket, runs `bin/magento` from Node or reads the database. This is what lets the build run in a container with no database, and what keeps the two halves versioned separately.

<ol class="mo-flow">
  <li><code>etc/mage_obsidian_compatibility.xml</code></li>
  <li><span class="mo-flow__via">bin/magento mage-obsidian:frontend:config --generate</span><code>app/etc/mage_obsidian_frontend_modules.json</code></li>
  <li><span class="mo-flow__via">engine reads and validates</span><code>vite build</code> per theme</li>
  <li><span class="mo-flow__via">emits</span><code>web/generated/</code> of each theme</li>
</ol>

## Generating the contract { #generating }

`MageObsidian\ModernFrontend\Service\ConfigManager::generate()` is the only writer. In order:

1. Lists the enabled compatible modules and themes. Enabled modules come from `app/etc/config.php`, and modules and themes are located on disk through `ComponentRegistrar` and each `theme.xml`. Nothing queries MySQL; see [No-DB generation](../reference/contract.md#no-db-generation).
2. Builds the entries: `src` (and `universal` when the module's XML sets it) for each module, and `src` plus `parent` for each theme. `allModules` is every enabled Magento module, compatible or not.
3. Adds the constants of `Api\Data\ConfigInterface`: the folders and file names the engine must agree on (`components`, `js`, `module.config.ts`, `theme.config.js`, and so on).
4. Makes the paths relative to the Magento root (`Service\Contract\ContractPaths`) and validates the result against `etc/mage_obsidian_frontend_contract.schema.json`.
5. Checks that every `src` exists, and aborts with `CONTRACT_SOURCE_MISSING` otherwise.
6. Writes the JSON file and a `.php` copy (the first four keys plus `written_at`) through a temporary file and a rename, so a reader never sees half a file.

The `.php` copy is what PHP reads at runtime (`ConfigManager::get()`). It carries `written_at`, which must equal the file's modification time; when it does not, PHP may be holding an older copy in OPcache, and `ContractFileRefresher` invalidates that entry (when the OPcache API is allowed) before the file is read again. In production mode a missing contract is an error, never silently regenerated. `RecurringData` refreshes the contract on `setup:upgrade`, and tolerates a read-only `app/etc/` only when a valid contract is already on disk.

`bin/magento mage-obsidian:frontend:doctor` uses `ConfigManager::detectDrift()` to compare the file with what a fresh generation would write.

## Validating and reading it in the engine { #reading }

The same contract is checked twice, once by each side, because each side must be able to refuse a file the other produced:

| Side | Where | What it rejects |
|---|---|---|
| PHP | `ConfigManager::assertValidContract()` and `assertSourcesExist()` | Anything that does not match the JSON schema (it rejects unknown keys too), and a `src` that is not a directory. |
| Engine | `core/contractValidator.ts` and `core/configResolver.ts` | A non-object, an unsupported `schema_version`, a missing required key, a theme that is its own ancestor (`findThemeCycles`) and a `src` that is not a directory. |

`configResolver.ts` is the only reader. It stats the file on every access and parses it again only when the modification time changed, then makes every `src` absolute with `withAbsoluteSources` against `MAGENTO_ROOT` (the `MAGE_OBSIDIAN_MAGENTO_ROOT` environment variable, or the parent of the working directory, which is the harness folder). Each failure is a `ConfigResolverError` with one of four codes: `CONTRACT_READ_ERROR`, `CONTRACT_PARSE_ERROR`, `CONTRACT_INVALID` and `CONTRACT_SOURCE_MISSING`, and a hint to regenerate the file.

`getContractHash()` is a SHA-1 of `modules`, `themes` and `allModules`. The file map, the module and theme configuration and the precompile step include it in their cache keys, so regenerating the contract invalidates them without any explicit call. The interceptor caches are keyed by theme only and are dropped by `invalidateTheme()`.

### Changing the contract { #changing-the-contract }

- **Adding a key:** add the constant in `ConfigInterface`, the property and the `required` entry in the JSON schema, the key in `ConfigManager::generate()`, the entry in `REQUIRED_CONTRACT_KEYS` and the field in `FrontendContract`. Then document it in the [reference](../reference/contract.md).
- **Bumping `schema_version`:** change `ConfigInterface::SCHEMA_VERSION`, the `enum` in the schema, and `EXPECTED_SCHEMA_VERSION` and `SUPPORTED_SCHEMA_VERSIONS` in `core/contractValidator.ts`. PHP accepts exactly the current version; the engine accepts a list, so a new engine keeps reading what an older framework wrote. An engine that predates the bump stops the build with the version mismatch message, so the changelog must say which engine version first reads the new schema, as it did for `1.2.0`.
- **The parity test:** `src/__tests__/service/phpContractParity.test.ts` reads `ConfigInterface.php`, `ConfigManager.php` and the schema from the sibling `module-modern-frontend` package and fails when the version, the required keys or the shared paths drift. It is skipped when those files are not next to the engine, which is the case in the published npm package and not in the monorepo.

## The build lifecycle { #build }

`cli/buildThemes.ts` is the entry point, published as the `mage-obsidian:build-themes` binary. The scripts of the harness (`pnpm build`, `pnpm build:theme`, `pnpm dev` and `pnpm dev:theme`) run it from the installed engine, and a production deploy runs the build as part of `setup:static-content:deploy`; see [Deploy to production](../getting-started/deploy.md).

1. Reads the contract; any `ConfigResolverError` prints its details and stops the process.
2. For `--theme all`, takes every theme in the contract; for one theme, checks it exists.
3. Starts one `vite build` process per theme with `CURRENT_THEME` set, with a concurrency limit (`MAGE_OBSIDIAN_BUILD_CONCURRENCY`; the default depends on the number of themes and CPUs). Each theme has its own Vite cache under `node_modules/.vite/<theme>`, because Vite refuses to run two builds that share one.
4. After every build succeeded, writes the CMS baseline of each theme.

`--dev-server` starts `vite` for one theme, and `--typecheck` runs `vue-tsc` on the precompiled `tsconfig` instead of building.

The harness `vite.config.js` is thin on purpose. For `CURRENT_THEME` it:

1. Calls `ensurePrecompiled()`, which empties `.precompiled/<theme>/` and regenerates it: the file map of every module and theme file after inheritance (`allJsVueFilesWithInheritance.json`), `precompiled.css` with the CSS imports, `precompiled.js`, the `tsconfig` for the type check and, outside production, the theme's `jsconfig.json`. It is skipped when the contract hash has not changed in the same process.
2. Reads the merged theme configuration and turns the file map into the Rollup inputs.
3. Registers the engine's plugins: `getResolverPlugins()` (interceptors, then the `Vendor_Module::path` resolvers, the island component map, the default Node resolver and the guard that fails on unresolved imports), `themeSourceWatcher`, Vue, `magentoHrmRewrite`, Tailwind and `subresourceIntegrity`.
4. Writes to `<theme>/web/generated/`, with `manifest: true`, which PHP reads to know each island's chunks and hashes.

The order of the resolver plugins matters: `interceptorsPlugin` goes first so that it can ask the rest of the chain to resolve an import (`this.resolve` with `skipSelf`) and swap the answer for a virtual module when it is an intercepted target.

## Inheritance resolution { #inheritance }

Magento's theme fallback applies to templates and layouts. The engine reimplements it for JavaScript, Vue components and configuration, because Vite does not know about modules or themes. It lives in `core/moduleResolver.ts`, `core/themeChain.ts`, `core/themeResolverSync.ts` and `vite/inheritModuleResolver.ts`.

### The theme chain

`getThemeChain(theme)` follows `parent` in the contract from the theme to the root and stops at a missing entry or a repeated one, which is the second line of defense after the cycle check. The chain is leaf first; `getThemeChainFromRoot()` reverses it.

### The file map

`getAllJsVueFilesWithInheritance(theme)` builds one object that maps a key to an absolute file, in two layers:

1. **Modules.** For every module in the contract, the files under `view/frontend/web/components` (`.vue`, `.ts`, `.js`) and `view/frontend/web/js` (`.ts`, `.js`), skipping `*.test.*` and `*.spec.*` files. The key is `Vendor_Module/<folder>/<path without extension>`.
2. **Themes.** For each theme from the root to the leaf, the same folders under `<theme>/<Vendor_Module>/web/` for each enabled module that has a directory there, plus `<theme>/web/` under the pseudo-module `Theme`.

The layers are merged with `Object.assign`, so a later layer wins. That is the whole override rule: a theme replaces a module's file by shipping the same path, and a child theme replaces its parent's. Two files in the same directory that differ only by extension (`Foo.ts` and `Foo.js`) produce the same key and fail the build with `Duplicate file names detected`.

The result is cached per theme and contract hash, and written to `.precompiled/<theme>/allJsVueFilesWithInheritance.json`, which the Vite plugins read synchronously (`getAllJsVueFilesWithInheritanceCached`, re-read when its modification time changes).

### Resolving `Vendor_Module::path`

`inheritModuleResolver` handles an import that contains `::`. It prefixes `components/` unless the path already starts with `components/` or `js/`, drops the extension, and looks the key up in the cached map. An id it does not know is left for the next resolver, and `unresolvedModuleGuard`, which runs last, turns the leftovers into a build error that names the importer and suggests the closest keys.

### Configuration

Two configuration files are merged with `mergeConfig` (`core/mergeConfig.ts`): objects merge recursively, **arrays are concatenated**, any other value is replaced by the later one, and the keys `__proto__`, `constructor` and `prototype` are discarded.

- **`theme.config.js`** (`getThemeConfig`): loads the leaf, then each ancestor up to the root, merging so that the child wins and the ancestor's arrays come first. Defaults (`ignoredCssFromModules`, `exposeNpmPackages`, `vue.runtimeOnly`) are applied after the merge, so a child that omits a key inherits the parent's value. `includeCssSourceFromParentThemes` is the exception: it is read from the leaf only, before the merge. The result is cached by a signature of the chain, the contract hash and the modification time of every file in the chain.
- **`module.config.ts`** (`getModuleConfigByThemeConfig`): for each module in `allModules`, takes the first of `<theme>/<Vendor_Module>/web/module.config.ts` along the chain, or the module's own `view/frontend/web/module.config.ts`, and merges the results in `allModules` order. A theme therefore overrides a module's whole file, not a key of it.

`invalidateTheme()` in each of these modules drops the caches of one theme, and the dev server calls it when a `module.config.*` or `theme.config.*` file changes or a file is added or removed.

## JS interceptors { #interceptors }

The user-facing behaviour is in [JS interceptors](../guides/modules/interceptors.md). Internally, an interceptor is code generated at build time, in four steps.

<ol class="mo-flow">
  <li><code>interceptors</code> in the merged <code>module.config.ts</code></li>
  <li><span class="mo-flow__via">core/generateInterceptors.ts</span>Generated module source per target</li>
  <li><span class="mo-flow__via">vite/interceptorsPlugin.ts</span>Virtual module <code>\0interceptor:&lt;target&gt;</code></li>
  <li><span class="mo-flow__via">runtime/interceptorManager.ts</span>Hook chain at run time</li>
</ol>

1. **Registration** (`registerInterceptors`). The `interceptors` key of the merged module configuration is read entry by entry; the object key is the interceptor's name unless the entry sets `name`. Entries without a string `target` and `interceptor` are ignored. Two modules that declare the same key were already merged field by field by `mergeConfig`, which is how a module or a theme changes the `sortOrder` of, or deactivates, an interceptor it does not own. Entries with `active: false` are dropped and the rest are grouped by target and sorted by `sortOrder` (default `10`).
2. **Generation** (`generateInterceptors`). For each target, resolves `Vendor_Module::path` through the file map, which is why theme overrides of the target or of the interceptor apply. Both files are read **statically** with `es-module-lexer`, plus a scanner for exported variables and lists, and never executed. For every export of an interceptor module named `before…`, `around…` or `after…`, the target export it refers to (`beforeFormatPrice` to `formatPrice`, `…Default` to the default export) must exist, or the build fails. Targets that are `.vue` files fail too. The result, per target, is the source of a wrapper module.
3. **Substitution** (`interceptorsPlugin`). In `resolveId`, with `order: "pre"`, it resolves each import normally (`this.resolve` with `skipSelf`); when the result is an intercepted target, it returns the virtual id `\0interceptor:<absolute path>` instead. The wrapper imports the real file as `<path>?originalIntercepted`, which the plugin does not intercept again, and `load` returns the generated source. The file on disk is never modified.
4. **Run time** (`runtime/interceptorManager.ts`). The wrapper registers each hook with `addInterceptor(target::method, name, type, handler, sortOrder)` and exports a proxy of the original module. A call runs every `before` hook in order, where a returned array replaces the arguments, then the `around` hooks from the highest `sortOrder` inward so that the lowest is the outermost, then the original function, then the `after` hooks. The proxy is always asynchronous, which is why every intercepted function returns a `Promise`.

In the dev server, `interceptorsPlugin` watches for added, changed and removed `.js`, `.ts`, `.mjs` and `.cjs` files outside `generated`, `.precompiled` and `node_modules`. It regenerates the interceptors and, when a target is affected, invalidates its virtual, original and `?originalIntercepted` modules and sends a full reload. Refreshes are serialized and a burst of changes collapses into one queued run.

## Where to change what { #where }

| To change | Start in | Tests |
|---|---|---|
| What PHP writes into the contract | `Service/ConfigManager.php`, `Api/Data/ConfigInterface.php`, the schema | `Test/Unit/Service/ConfigManagerTest.php`; engine `phpContractParity.test.ts` |
| How the engine validates or reads it | `core/contractValidator.ts`, `core/configResolver.ts` | `__tests__/service/contractValidator.test.js`, `configResolver.test.js` |
| Which file wins in a theme chain | `core/moduleResolver.ts`, `core/themeChain.ts` | `moduleResolver.test.js`, `inheritModuleResolver.test.js` |
| How configuration merges | `core/mergeConfig.ts`, `core/themeResolverSync.ts` | `core/mergeConfig.test.ts`, `themeResolverSync.test.js` |
| Interceptor generation and substitution | `core/generateInterceptors.ts`, `vite/interceptorsPlugin.ts` | `generateInterceptors.test.js`, `vite-plugins/interceptorsPlugin.test.js`, `interceptorsBuild.test.js` |
| Interceptor semantics at run time | `runtime/interceptorManager.ts` | `interceptorManager_magento_behavior.test.js` |
| The order of Vite plugins and the dev-server file rules | `vite/sharedPlugins.ts` | `vite-plugins/sharedPlugins.test.js` |
| The CLI entry point | `cli/buildThemes.ts` | `__tests__/cli/` |
| The Vite harness | `packages/component-modern-frontend/vite/vite.config.js` | The fixture build (`tools/fixture-build.mjs`) |

The engine tests live in `packages/js-package-utils/src/__tests__`, with Magento module trees for the scenarios under `magento_scenarios/`.

## Checks before you push { #checks }

CI runs these on every pull request; run the ones for the part you changed.

| Part | Commands |
|---|---|
| PHP | `vendor/bin/phpunit`, `vendor/bin/phpstan analyse` |
| Engine, from `packages/js-package-utils` | `pnpm test`, `pnpm run typecheck`, `pnpm run lint`, `pnpm run format:check` |
| Vite harness | `node tools/fixture-build.mjs` and `node --test tools/tests/fixture-build.test.mjs` |
| Monorepo | `vendor/bin/monorepo-builder validate` |

Dependency audits and the expiry of their exceptions are described in [Contributing](contributing.md#supply-chain-audits).

## Releasing { #releasing }

A framework release is two tags, and the order matters: the Vite harness pins the engine to `^X.Y.Z`, so the engine must be on npm before the Composer packages that depend on it are tagged. Both steps are scripts in `bin/`, run from a clean `master` that equals `origin/master`, and each asks for confirmation before it commits, tags and pushes. Run them yourself, in a terminal; they read the answer from `/dev/tty`.

<ol class="mo-flow">
  <li><code>bin/release-engine X.Y.Z</code></li>
  <li><span class="mo-flow__via">Release workflow</span><code>mage-obsidian@X.Y.Z</code> on npm</li>
  <li><code>bin/release X.Y.Z</code></li>
  <li><span class="mo-flow__via">Release workflow</span>Mirrors, Packagist, GitHub Release</li>
</ol>

1. **Prepare.** The version is the next patch or minor of the line; the release-line manifest of that line is `release/X.Y.json`. Make sure the [compatibility table](../getting-started/compatibility.md) has been exercised for the candidate, because both scripts refuse to continue without a passing receipt from that run for the exact commit, no more than a day old.
2. **`bin/release-engine X.Y.Z`.** Checks the working tree and branch (`bin/release-preflight`), the release-line manifest and the receipt; refuses if the version is already on npm; bumps `packages/js-package-utils/package.json`; verifies the result with `bin/release-guard`; and after you confirm commits `chore(release): engine X.Y.Z`, tags `engine-X.Y.Z` and pushes the commit and the tag in one atomic push.
3. **The Release workflow on `engine-X.Y.Z`.** Runs the guard, then publishes `mage-obsidian` to npm from the `release` environment. It skips the publish when that version is already on npm. Wait until `npm view mage-obsidian@X.Y.Z version` answers.
4. **`bin/release X.Y.Z`.** Repeats the preflight and the checks, and also requires that the `engine-X.Y.Z` tag exists, that `packages/js-package-utils` has not changed since it, and that the version is on npm. It then raises the constraints between the Composer packages to `^X.Y`, sets every package version, pins the harness to `mage-obsidian@^X.Y.Z` and refreshes its lockfile, runs `bin/release-guard` once more and, after you confirm, commits `chore(release): X.Y.Z`, tags `X.Y.Z` and pushes both.
5. **The Release workflow on `X.Y.Z`.** Runs the guard again, tags each of the five mirror repositories (`mage-obsidian/module-modern-frontend` and the others) so that Packagist picks the release up, and creates the GitHub Release with generated notes. Do not push to `master` until it finishes: a push triggers the mirror sync, which skips only commits whose message starts with `chore(release):`.
6. **After the release.** Update `docs/data/releases.yml`, the [changelog](changelog.md) and the [upgrade notes](../upgrade/index.md), in English and Spanish, and run the compatibility matrix for the published version so that the table matches what was released. The documentation checks fail when `releases.yml` names a framework version other than the one in the framework repository.

The storefront follows the same two-step shape with a single `bin/release X.Y.Z` in its repository, after the framework release it requires, and `theme-default` is released from its own repository.

### If a step fails { #release-failures }

- **The engine is on npm but `bin/release` stopped.** Fix what it reported and run it again; the engine step is never repeated. If `packages/js-package-utils` changed after the engine tag, the engine needs a new patch version, and you start again from `bin/release-engine`.
- **The mirrors did not update.** Re-run the failed `Tag <package>` job of the Release workflow. The jobs are independent, so one mirror can fail without blocking the others.
- **A bad release.** A version published on npm cannot be replaced, and a tag that Packagist has read should not be moved. Publish the next patch with the fix, and note the bad version in the [changelog](changelog.md). A security problem follows the [security policy](security.md).

## Invariants worth knowing { #invariants }

- The harness imports specifiers such as `mage-obsidian/core/configResolver.ts`, which the `exports` map of the engine's `package.json` serves from the compiled `dist/`; inside the engine, `#core/*` and the other `imports` map entries point at `src/`. A change that type-checks in `src/` can still fail in `dist/`, so run `pnpm build` before you tag. The Release workflow runs it before `pnpm publish`.
- A cache that depends on the modules or themes must include the contract hash in its key, as the file map and the configuration caches do. One that does not serves a stale build the first time a store enables a module.
- The dev-server file allow list and deny list (`getFsAllowList`, `getFsDenyList`) are a security boundary: `app/etc`, `var`, `pub/media`, keys and `.env` files stay unreachable. A change to them needs a test.
