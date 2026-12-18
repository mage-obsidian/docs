---
description: "How to report bugs, propose improvements and contribute code or documentation to MageObsidian."
---
# How to Contribute

Thank you for your interest in contributing to **{{ config.site_name }}**! This is an Open Source project aimed at revolutionizing frontend development in Magento. Your contributions are essential to improving the experience and expanding the theme's capabilities.

Report bugs, propose improvements, send code, improve the documentation or help other users in the discussions. To talk with other contributors in real time, join the [Discord server]({{ config.extra.discord_link }}).

---

## Where to contribute

The code lives in two monorepos, one per release train. Open issues and pull requests in the repository that owns the code, and use its Discussions for questions and ideas.

| Repository | What goes there | Issues and PRs | Discussions |
|---|---|---|---|
| [`framework`]({{ config.extra.gh_framework_url }}) | The engine, the core module, the CLI, the Twig module and the Vite harness | [Issues]({{ config.extra.gh_framework_url }}/issues) · [Pull requests]({{ config.extra.gh_framework_url }}/pulls) | [Discussions]({{ config.extra.gh_discussions_framework }}) |
| [`storefront`]({{ config.extra.gh_storefront_monorepo_url }}) | The domain modules, `theme-base` and the UI | [Issues]({{ config.extra.gh_storefront_monorepo_url }}/issues) · [Pull requests]({{ config.extra.gh_storefront_monorepo_url }}/pulls) | [Discussions]({{ config.extra.gh_discussions_storefront }}) |

Two things live in their own repositories:

- The OBSIDIAN skin, `theme-default`, in [its repository]({{ config.extra.gh_theme_default_url }}).
- This documentation, in the [docs repository]({{ config.extra.gh_docs_url }}).

---

## The package repositories are mirrors

Every package is also published as its own repository, such as `mage-obsidian/module-modern-frontend`, so that Composer and npm can resolve it. These 24 repositories are read-only mirrors of the monorepos: they have issues disabled and accept no pull requests. Open the issue or the pull request in `framework` or `storefront` instead.

---

## Running the checks

Run the checks of the part you changed before you open a pull request. If you change the build engine or the PHP to JavaScript contract, read the [Maintainer guide](maintainers.md) first.

In the `framework` and `storefront` monorepos:

```bash
vendor/bin/phpunit
```

To run the `storefront` suites against a local `framework` checkout, set `MAGE_OBSIDIAN_FRAMEWORK_DIR` to its path (it defaults to `../framework`).

In `packages/js-package-utils`:

```bash
npm test
```

For the Vite harness fixture build (installs from the locked `pnpm-lock.yaml` and compiles two themes in parallel without Magento):

```bash
node tools/fixture-build.mjs
node --test tools/tests/fixture-build.test.mjs
```

In `theme-default` (also enforced in CI on pushes and pull requests):

```bash
pnpm install --frozen-lockfile
pnpm test
```

In this documentation repository:

```bash
pytest scripts/tests
mkdocs build --strict
```

---

## Supply-chain audits { #supply-chain-audits }

CI workflows across `framework`, `storefront` and `theme-default` enforce dependency audits on locked manifests:

```bash
composer audit --locked
pnpm audit --prod
```

Temporary exceptions for upstream advisories without a fix yet are tracked in `.github/audit-exceptions.json` in each repository:

```json
{
    "composer": [
        {
            "advisory": "PKSA-xxxx-xxxx-xxxx",
            "package": "vendor/package",
            "reason": "Upstream fix scheduled; code path unused in MageObsidian.",
            "expiresAt": "2027-01-15"
        }
    ],
    "pnpm": [
        {
            "advisory": "GHSA-xxxx-xxxx-xxxx",
            "package": "example-pkg",
            "reason": "Transitive CLI dependency not shipped to storefronts.",
            "expiresAt": "2027-01-15"
        }
    ]
}
```

Every entry requires a non-empty `reason` and an ISO `expiresAt` date (`YYYY-MM-DD`, kept short — typically 30 days or less). The CI audit runner fails immediately if any entry lacks `reason`, if `expiresAt` is on or before the current UTC date, or if an advisory reported by Composer or pnpm has no active exception.

---

## Recognition

All contributions are valuable and will be acknowledged in the release notes of the corresponding version. Thank you for being part of this community and for helping improve **{{ config.site_name }}**!
