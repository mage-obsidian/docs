---
description: "Unpublished draft security policy for MageObsidian: how to report a vulnerability privately, supported versions and response timelines."
published: false
status: unpublished-draft
---

# Security policy (Unpublished draft)

!!! warning "Unpublished draft"
    This security policy is an **unpublished draft** excluded from the site navigation and build. Response and disclosure timelines marked with `[PLAZO]` are pending confirmation, and the `/security/advisories/new` links require GitHub private vulnerability reporting to be enabled on each repository before publication.

## Reporting a vulnerability

**Do not** report security vulnerabilities through public GitHub issues, pull requests, Discussions or Discord.

Report vulnerabilities privately using GitHub's private vulnerability reporting (**Security → Advisories → Report a vulnerability**) on the affected repository:

- **Framework packages & npm `mage-obsidian`:** [`mage-obsidian/framework`]({{ config.extra.gh_framework_url }}/security/advisories/new)
- **Storefront modules & `theme-base`:** [`mage-obsidian/storefront`]({{ config.extra.gh_storefront_monorepo_url }}/security/advisories/new)
- **Default theme (`theme-default`):** [`mage-obsidian/theme-default`]({{ config.extra.gh_theme_default_url }}/security/advisories/new)

Include as much of the following as you can so we can reproduce and assess the issue quickly:

- Affected package(s) and version(s).
- Magento Open Source, Mage-OS or Adobe Commerce version, plus PHP and Node.js versions.
- Step-by-step reproduction instructions or a minimal proof of concept.
- Potential impact and any suggested remediation.

## Supported versions

Security patches follow the [Versioning & support](versioning.md#supported-versions) policy:

| Release line | Security support |
|---|---|
| Latest 4.x minor (framework, storefront, `theme-default`) | Receives security patches. |
| Earlier 4.x minors | Upgrade to the latest 4.x minor (4.x is contract-compatible); backports only when explicitly announced. |
| 3.x | Frozen. Emergency hotfixes only for critical vulnerabilities, published from a `3.x` branch of the affected repository. |
| Older than 3.x | Not supported. |

## Response and disclosure timelines

| Stage | Target timeline |
|---|---|
| Initial acknowledgement of the report | `[PLAZO]` |
| Triage and severity assessment (reproducibility and scope) | `[PLAZO]` |
| Fix and patch release — Critical / High severity | `[PLAZO]` |
| Fix and patch release — Medium / Low severity | `[PLAZO]` |
| Public disclosure (GitHub Security Advisory and changelog entry) | `[PLAZO]` |

## Coordinated disclosure

We follow coordinated vulnerability disclosure:

1. We confirm the report privately and work on a fix in a private advisory branch.
2. We publish the patched release on Packagist and/or npm, together with upgrade notes when manual steps are needed.
3. Once the fix is available, we publish the GitHub Security Advisory and credit the reporter if they wish to be named.

## Scope

**In scope:** all packages maintained under the `mage-obsidian` organisation (`framework`, `storefront`, `theme-default` and the `mage-obsidian` npm package).

**Out of scope:**

- Vulnerabilities in Magento Open Source, Adobe Commerce, Mage-OS or third-party extensions (report those to the upstream vendor).
- Issues that require existing administrator privileges without escalating beyond the role's intended permissions.
- Findings limited to demonstration data on the public demo store.
