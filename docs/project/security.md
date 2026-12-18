---
description: "How to report a vulnerability in MageObsidian privately, which versions receive security patches and the proposed response timelines."
---

# Security policy

!!! warning "Draft: the response timelines are a proposal"
    The versions and the way to report below describe how the project works today. The **timelines in [Response and disclosure](#response-and-disclosure) are a proposal** that the project owner has not confirmed yet: read them as targets, not as commitments.

## Reporting a vulnerability { #reporting }

**Do not** report security vulnerabilities through public GitHub issues, pull requests, Discussions or Discord.

Report them privately with GitHub's private vulnerability reporting (**Security → Advisories → Report a vulnerability**) on the repository that owns the affected code:

- **Framework packages and npm `mage-obsidian`:** [`mage-obsidian/framework`]({{ config.extra.gh_framework_url }}/security/advisories/new)
- **Storefront modules and `theme-base`:** [`mage-obsidian/storefront`]({{ config.extra.gh_storefront_monorepo_url }}/security/advisories/new)
- **Default theme (`theme-default`):** [`mage-obsidian/theme-default`]({{ config.extra.gh_theme_default_url }}/security/advisories/new)

If you are not sure which repository owns the code, use `framework`; the maintainers will move the report.

Include as much of the following as you can, so the issue can be reproduced and assessed quickly:

- The affected package or packages and their versions.
- The Magento Open Source, Mage-OS or Adobe Commerce version, plus the PHP and Node.js versions.
- Step-by-step reproduction instructions or a minimal proof of concept.
- The potential impact and any remediation you suggest.

## Supported versions { #supported-versions }

Security patches follow the [Versioning & support](versioning.md#supported-versions) policy. The latest 4.x minor is currently framework {{ releases.framework }}, storefront {{ releases.storefront }} and `theme-default` {{ releases.theme_default }}.

| Release line | Security support |
|---|---|
| Latest 4.x minor (framework, storefront, `theme-default`) | Receives security patches. |
| Earlier 4.x minors | Upgrade to the latest 4.x minor, which is compatible with them. Backports only when announced explicitly. |
| 3.x | Frozen. Emergency hotfixes only for critical vulnerabilities, published from a `3.x` branch of the affected repository. |
| Older than 3.x | Not supported. |

A patch release never changes the contract, so updating inside 4.x is the supported way to receive a fix; see the [upgrade notes](../upgrade/index.md) for the steps of each minor.

## Response and disclosure { #response-and-disclosure }

!!! warning "Proposal, pending confirmation by the project owner"
    These targets are a draft. They assume a small team that answers on a best-effort basis, so a fix can take longer when it needs a coordinated change in more than one repository.

| Stage | Proposed target |
|---|---|
| Acknowledgement of the report | Within 3 business days. |
| Triage: reproduction, scope and severity | Within 10 days of the acknowledgement. |
| Fix and patch release for a Critical or High severity issue | Within 30 days of the confirmation. |
| Fix and patch release for a Medium or Low severity issue | In the next regular release, and within 90 days of the confirmation. |
| Public disclosure | When the fixed release is available, or 90 days after the report, whichever comes first, unless the reporter and the maintainers agree on another date. |

Severity follows [CVSS v3.1](https://www.first.org/cvss/v3.1/specification-document) and takes into account how the storefront is deployed.

### Coordinated disclosure

1. The report is confirmed privately and the fix is developed in a private advisory branch.
2. The patched release is published on Packagist and npm, with upgrade notes when manual steps are needed.
3. Once the fix is available, the GitHub Security Advisory and a [changelog](changelog.md) entry are published, and the reporter is credited if they wish.

## Scope { #scope }

**In scope:** all the packages maintained under the `mage-obsidian` organisation: `framework`, `storefront`, `theme-default` and the `mage-obsidian` npm package.

**Out of scope:**

- Vulnerabilities in Magento Open Source, Adobe Commerce, Mage-OS or third-party extensions. Report those to the upstream vendor.
- Issues that need existing administrator privileges and do not escalate beyond the role's intended permissions.
- Findings limited to the demonstration data of the public demo store.
