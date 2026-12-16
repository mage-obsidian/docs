{% raw %}
# Shared State (Pinia)

Each Vue island is its own app, but they can share reactive state through a single page-wide [Pinia](https://pinia.vuejs.org) instance. This is **opt-in by design**: Pinia loads only when a component imports a store. The island bootstrap then installs that shared instance on the islands — but a page where no component uses a store ships no Pinia at all.

A store module activates the shared instance on import (via `ensureSharedPinia()`), and because every store resolves against the same active Pinia, any islands that import it share state. Native ESM, pay-per-use.

> **Requirement:** stores import `pinia`, so the theme must expose it in `exposeNpmPackages` (see [JS Configuration](../modules/javascript.md)). If a store is imported without Pinia exposed, the build fails loudly.

---

## Authoring a shared store

Call `ensureSharedPinia()` at the top of your store module, then define stores as usual:

```js
import { defineStore } from 'pinia';
import { ensureSharedPinia } from 'MageObsidian_ModernFrontend::js/store';

ensureSharedPinia();

export const useUiStore = defineStore('ui', {
    state: () => ({ cartDrawerOpen: false }),
    actions: {
        toggleCartDrawer() {
            this.cartDrawerOpen = !this.cartDrawerOpen;
        },
    },
});
```

Two different islands — say a header cart button and a cart drawer — that both `import { useUiStore }` now read and write the same state.

## The customer-data bridge

`useCustomerData` is a ready-made store that mirrors Magento's private content (the `customer-data` sections: `cart`, `customer`, `wishlist`, `compare-products`, …) into reactive state:

```vue
<script setup>
import { computed } from 'vue';
import { useCustomerData } from 'MageObsidian_ModernFrontend::js/customer-data';

const customerData = useCustomerData();
const cartCount = computed(() => customerData.section('cart')?.summary_count ?? 0);
</script>

<template>
    <span class="cart-count">{{ cartCount }}</span>
</template>
```

It is **read-mostly**: MageObsidian's section runtime (`section-store.ts` / `sectionStoreCore.ts`) reads and updates Magento's canonical browser cache (`localStorage['mage-cache-storage']`) and `/customer/section/load/` endpoint while keeping Full Page Cache intact.

| Member | Purpose |
|---|---|
| `sections` | Reactive map of all sections. |
| `section(name)` | A single section, or `null`. |
| `sync()` | Re-read the canonical store (called automatically on storage and lifecycle updates). |
| `reload(names = [], { force })` | Fetch sections from `<store().baseUrl>customer/section/load/` and merge. |
| `patch(name, partial)` | Merge a partial section into the reactive map, in memory only. |
| `snapshot()` | The current map, to go back to. |
| `restore(snapshot)` | Put it back. |
| `registerRequestDecorator(fn)` | Register `(init, url) => RequestInit \| void` on section-load fetches to add headers or options without monkey-patching `window.fetch`. |

## Projecting a change before the server confirms it

`patch` exists so an interaction can show its result immediately instead of waiting out the round trip — bumping `summary_count` the moment an add-to-cart is submitted, dropping a row the moment its trash icon is clicked.

It is deliberately **memory-only**: it never writes to `mage-cache-storage`. Magento's `customer-data.js` remains the owner of the canonical cache, so a projection that turns out to be wrong dies with the page rather than outliving it in local storage. `snapshot()` and `restore()` are the pair that undoes one when the server refuses:

```js
const rollback = customerData.snapshot();
customerData.patch('cart', { summary_count: count.value + qty });

if (!(await addToCart()).ok) {
    customerData.restore(rollback);
}
```

A flow that reloads the section afterwards needs no rollback at all — the reload overwrites the projection with the truth. See [Optimistic UI & Motion](optimistic-ui.md) for the full pattern and the admin flag that governs it.

## How it stays FPC-safe and race-free

Magento serves cached HTML pages and hydrates private content client-side via `customer/section/load/`. MageObsidian hardens both ends of that lifecycle so anonymous traffic never spawns stray sessions and active shoppers never hit cookie or multi-tab races:

- **Cookieless GET guard (`SessionStartChecker`):** on MageObsidian store views, an `afterCheck` plugin on `Magento\Framework\Session\SessionStartChecker` returns `false` for `GET` and `HEAD` requests to `customer/section/load` that carry neither the PHP session cookie nor `persistent_shopping_cart`. Cold anonymous requests never open a fresh PHP session or emit a racing `Set-Cookie` header.
- **Cold-visitor skip, `store().baseUrl`, and `requiredSections`:** when the `private_content_version` cookie is absent and `requiredSections` is empty, both head prefetch and `hydrate()` skip calling `customer/section/load`. When a fetch runs, its URL resolves against `store().baseUrl` (`SiteConfig` v2) so subdirectory store views (such as `/es/`) hit `/es/customer/section/load/`. Modules that genuinely require an initial fetch without a prior version cookie declare `requiredSections` in `SectionStoreConfig`, and integrations attach headers through `registerRequestDecorator(fn)` instead of patching `window.fetch`.
- **Race-free `mage-cache-sessid` re-arming and `cookie_domain`:** on both full `hydrate()` and direct partial `reload(names)` calls (such as `customerData.reload(['obsidian-checkout'])`), `section-store.ts` re-arms `mage-cache-sessid` **strictly before** calling `writeStorage()` and before emitting `SectionReloadAfter`, inheriting `web/cookie/cookie_domain` from `SiteConfig` rather than hardcoding `domain: ''`. Listeners reacting to `SectionReloadAfter` always observe an armed session cookie instead of tripping a spurious session wipe.
- **Cold-start checkout freshness and cross-tab sync:** per-section freshness tracking allows a direct `reload(['obsidian-checkout'])` on a cold tab to hydrate `Checkout.vue` immediately without deadlocking behind global `isStale()`. Across browser tabs, the `storage` listener monitors `storageKey`, `versionKey`, and `storageKeys.session`, invalidating stale tab-scoped `sessionStorage['obsidian-checkout']` whenever another tab mutates the cart or renews the session marker.
- **Clean `cart` section payload:** legacy Luma `extra_actions` HTML is stripped from the `cart` section under MageObsidian themes.

## Next Steps

- [JS Configuration](../modules/javascript.md) — exposing npm packages like `pinia` to the bundle.
- [Vue Islands](islands.md) — the per-island app model this state layer spans.
- [Optimistic UI & Motion](optimistic-ui.md) — what `patch`, `snapshot` and `restore` were built for.
{% endraw %}
