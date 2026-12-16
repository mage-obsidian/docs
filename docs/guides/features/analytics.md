---
description: "The typed analytics event bus, the consent gate, declarative data-analytics markup and the Google Analytics consumer package."
---
# Analytics

!!! info "New in 4.5"
    The storefront emits vendor-neutral `analytics:*` events on its event bus. Vendors consume them from a separate package; the Google Analytics and Google Ads code in `module-storefront` is deprecated and goes away in 5.0.

The storefront does not know which analytics vendor a store uses. It announces what the shopper did, with one stable payload, and any number of consumers translate that into their own schema.

---

## The event bus

Events are declared in `MageObsidian_Storefront::js/analytics-events`, which augments `StorefrontEventMap` from `mage-obsidian/runtime/eventManager.ts`. Emitters and consumers get compile-time checking. Every payload carries `schema: 1`.

| Event | Payload |
|---|---|
| `analytics:view_item_list` | `currency`, `listId?`, `listName?`, `items` |
| `analytics:select_item` | `currency`, `listId?`, `listName?`, `item` |
| `analytics:add_to_cart` | `currency`, `value`, `items` |
| `analytics:remove_from_cart` | `currency`, `value`, `items` |
| `analytics:begin_checkout` | `currency`, `value`, `coupon?`, `items` |
| `analytics:add_shipping_info` | `currency`, `value`, `shippingTier`, `coupon?`, `items` |
| `analytics:add_payment_info` | `currency`, `value`, `paymentType`, `coupon?`, `items` |
| `analytics:purchase` | `transactionId`, `currency`, `value`, `tax`, `shipping`, `coupon?`, `items` |
| `analytics:view_promotion` | `promotionId?`, `promotionName?`, `creativeName?`, `creativeSlot?`, `items?` |
| `analytics:select_promotion` | `promotionId?`, `promotionName?`, `creativeName?`, `creativeSlot?`, `items?` |

Items are vendor-neutral and carry no personal data:

```ts
export interface AnalyticsItem {
    id: string;
    sku: string;
    name: string;
    price: number;
    quantity: number;
    category?: string;
    variant?: string;
    index?: number;
    discount?: number;
}
```

Every amount (`price`, `value`, `tax`, `shipping`, `discount`) is in the store's **display currency**, read from `store().currency`. Base and display currency are never mixed in one payload.

### Emitting and listening

```ts
import { emitAnalytics, onAnalytics } from 'MageObsidian_Storefront::js/analytics-events';

emitAnalytics('analytics:add_to_cart', {
    schema: 1,
    currency: 'EUR',
    value: 34,
    items: [{ id: '12', sku: '24-MB01', name: 'Joust Duffle Bag', price: 34, quantity: 1 }],
});

const stop = onAnalytics((event) => {
    console.log(event);
}, { replay: true });
```

`onAnalytics(handler, { replay })` subscribes to every `analytics:*` event and returns a function that unsubscribes.

### Replay

A vendor bundle that loads on first interaction or when the browser is idle cannot know what happened before it arrived. The bus keeps a bounded log of the current document, 50 entries at most. With `replay: true`, a new subscriber receives that log first, in the original order, and then the live events, so `view_item_list`, `begin_checkout` and `purchase` are never lost.

The log and the subscriptions live in module scope. The bus writes no `window.*` global.

This is separate from the [mutation events](../vue/events.md#analytics-bus) (`cart_add_after` and the rest): those announce a mutation and can be amended; `analytics:*` events are a finished, vendor-neutral record meant only to be read.

---

## Consent gate

Neither Google Analytics nor Google Ads may load a script or push a payload before the shopper consents. `consentGate(category)` in `MageObsidian_Storefront::js/consent` is the one place that decides:

```ts
import { consentGate } from 'MageObsidian_Storefront::js/consent';

const gate = consentGate('analytics');

gate.whenAllowed(() => {
    loadVendor();
});
```

| Member | Purpose |
|---|---|
| `isAllowed()` | `true` when the category is allowed right now |
| `whenAllowed(callback)` | runs `callback` at once if allowed, otherwise when the shopper accepts the cookie banner; returns a function that cancels the wait |

The category is `"analytics"` or `"ads"`. By default the gate follows Magento's cookie restriction mode. A store that uses an external consent manager (OneTrust, Cookiebot, Consent Mode v2) plugs it in with `registerConsentProvider(provider)`, which returns a function that unregisters it.

---

## Declarative markup

Templates describe what is on screen with attributes; the runtime emits the events. A template needs no script.

```twig
<section data-analytics-list='{"listId":"category-4","listName":"Gear"}'>
    <article data-analytics-item='{"id":"12","sku":"24-MB01","name":"Joust Duffle Bag","price":34,"index":0}'>
        …
    </article>
</section>
```

- A container with `data-analytics-list` emits `view_item_list` once, when it becomes visible. A promotion container works the same way and emits `view_promotion`.
- A click on an element with `data-analytics-item` emits `select_item` (or `select_promotion`) synchronously, before navigation starts.
- Attributes are decoded with the [`payload` decoders](../vue/passing-data.md#payload-api). Malformed JSON is dropped without an error.
- An `IntersectionObserver` and a `WeakSet` make each container fire once, even when a fragment update replaces the markup around it.

### Cart and checkout

`module-checkout` emits `add_to_cart`, `remove_from_cart`, `begin_checkout`, `add_shipping_info` and `add_payment_info` after the mutation or step transition is confirmed, never before.

### Purchase

The order success page renders a non-cacheable block built by the `PurchasePayload` ViewModel, with display-currency totals and items and no personal data:

```html
<script type="application/json" data-analytics-purchase>{ … }</script>
```

Because it is `application/json` and not executable, it needs no CSP hash or nonce. When the DOM is ready, the runtime decodes it and emits `analytics:purchase`; replay delivers it to consumers that arrive later.

---

## Google Analytics and Google Ads { #google-analytics }

The `mage-obsidian/module-google-analytics` package (Magento module `MageObsidian_GoogleAnalytics`) is a pure consumer of the bus. Install it to send events to Google:

```bash
composer config repositories.mage-obsidian-google-analytics vcs https://github.com/mage-obsidian/module-google-analytics
composer require mage-obsidian/module-google-analytics:^4.5
bin/magento setup:upgrade
```

The package is tagged `4.5.0` but is not registered on Packagist yet, so a plain `composer require` cannot find it; the first command adds its repository and is not needed once the registration is confirmed.

- It keeps the existing admin configuration paths: `google/gtag/analytics4/*`, `google/gtag/adwords/*` and the legacy `google/adwords/*`.
- It reads the measurement ID, conversion ID and label, `deferUntil` and consent settings from server-rendered `application/json` or `data-*` payloads.
- GA4 waits on `consentGate("analytics")`; Google Ads waits on `consentGate("ads")`.
- It subscribes with `onAnalytics(handler, { replay: true })` and maps each event to the official GA4 `gtag("event", …)` call, or to `gtag("event", "conversion", …)` for Google Ads.
- It validates every external `src` against an explicit allowlist of HTTPS Google hosts.
- On the order success page it keeps `defer_until="now"`, so a purchase never waits for an interaction.

### Legacy shim { #legacy-shim }

`analytics.ts`, the `[data-google-ads]` loader and the `LegacyGoogleAdsConversion` ViewModel in `module-storefront` are **deprecated since 4.5.0** and will be removed in 5.0.0. In 4.5 they keep working. When `MageObsidian_GoogleAnalytics` is enabled, it disables those legacy blocks and a claim flag stops a second initialization, so a store that upgrades never sends an event twice.

### The `dataLayer` fix

`gtag.js` recognizes commands pushed as an `Arguments` object and ignores a plain array, so every command queued before the script ran was silently dropped. The shim pushed `args`. Both the shim and the new package now queue the way Google's snippet does:

```ts
const gtag: Gtag =
    holder.gtag ??
    function () {
        holder.dataLayer?.push(arguments);
    };
```

`arguments` needs a regular `function`; an arrow function does not have it. To check a store, run this in the browser console and expect `[object Arguments]`:

```js
Object.prototype.toString.call(window.dataLayer[0]);
```

---

## Next steps

- [Storefront events](../vue/events.md) — the mutation events and the analytics bus side by side.
- [Content Security Policy](content-security-policy.md) — why the purchase block needs no hash.
- [From 4.4 to 4.5](../../upgrade/4-4-to-4-5.md#analytics-event-bus) — what to change when you upgrade.
