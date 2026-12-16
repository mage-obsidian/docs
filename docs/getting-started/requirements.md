---
description: "The Magento, PHP, Node.js and pnpm versions and the terminal access you need before installing MageObsidian."
---
# Requirements

Before starting with **{{ config.extra.components_name }}**, make sure you meet the following requirements:

- **Magento:** Magento Open Source or Mage-OS 2.4.7 or higher, installed and configured. See [Compatibility](compatibility.md) for the versions each release was tested on.
- **Adobe Commerce:** 2.4.7 or higher, with its own Composer keys. See [Install on Adobe Commerce](adobe-commerce.md).
- **PHP:** Version 8.3 or higher.
- **Node.js:** Version 22.18 or higher installed in your environment.
- **pnpm:** Version 11 or higher. pnpm is the package manager the Vite harness is set up for (`packageManager` is pinned in `vite/package.json`).
- **Terminal access:** Permissions to run commands on the server where Magento is hosted.

> The build engine (`mage-obsidian`) is **ESM-only and written in strict TypeScript**, compiled with `tsc` (`tsconfig.build.json`) to JavaScript and `.d.ts` type declarations under `dist/` when published to npm. It runs on Node ≥ 22.18 and drives **Vite** under the hood via the components' `vite/` harness.

## Browsers { #browsers }

!!! info "New in 4.6"
    The default header uses native HTML layers, so the browser floor is now stated.

The storefront is tested on current Chromium, Firefox and WebKit. The minimum that gets the complete experience is the first version with the **Popover API**: **Safari 17**, Chrome and Edge 114 and Firefox 125. The native header relies on two pieces of HTML:

- **`popover`** for the navigation panels, the "More" panel, the account menu and the search panel.
- **`<dialog>`** for the mobile menu and the mini-cart.

Newer features are used only where the browser has them, and each has a fallback:

| Feature | Without it |
|---|---|
| Invoker Commands (`command`, `commandfor`) | A small script opens and closes the dialogs with `showModal()` and `close()`. |
| CSS anchor positioning (`position-area`) | The script measures the trigger and positions the panel itself. |
| `closedby="any"` on a dialog | The script closes the dialog when its backdrop is clicked, and `Escape` already closes it. |
| `@starting-style` | The panel opens without its entrance animation. |
| Popover itself | The navigation panels stay hidden and the primary links are shown inline, wrapping onto more lines. The mobile menu and the mini-cart are `<dialog>`s and keep working. |

A store that must serve a browser older than the floor can set `mage_obsidian/storefront/header_mode` to `islands`, which keeps the 4.5 header; see [From 4.5 to 4.6](../upgrade/4-5-to-4-6.md#header). The real-visitor metrics are optional and simply absent in a browser that lacks the performance APIs they read.
