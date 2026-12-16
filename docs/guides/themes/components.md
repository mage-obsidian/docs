# Creating Scripts and Components

In **{{ config.extra.components_name }}**, themes carry their own JavaScript and Vue components, under the theme directory:

```
app/design/frontend/Vendor/Theme/web/js          # plain scripts (.ts / .js)
app/design/frontend/Vendor/Theme/web/components  # Vue single-file components
```

Files under a module use `view/frontend/web/` instead. Everything below works the same either way — the only difference is the namespace you refer to them by: `Theme::` for the theme's own files, `Vendor_Module::` for a module's.

---

## Workflow

### 1. Scripts in `web/js`

A script is a module, not a bundle entry. It is loaded once, does its work and exports whatever the rest needs.

```ts
// app/design/frontend/Vendor/Theme/web/js/greeting.ts
export function greetUser(name: string): void {
    console.log(`Hello, ${name}!`);
}
```

Load it from a template with the `script()` helper, which emits a `<script type="module">` pointing at the built file:

{% raw %}
```twig
{{ script('Theme::js/greeting') }}
```
{% endraw %}

Import it from other JS with the framework's specifier — **never a relative path**:

```ts
import { greetUser } from "Theme::js/greeting";
```

The specifier is what makes theme inheritance work: a child theme that ships `web/js/greeting.ts` transparently replaces the parent's for everyone who imports it. A relative path resolves to one specific file on disk and skips that entirely. A typo fails the build with suggestions rather than shipping broken.

### 2. Vue components in `web/components`

Components are single-file components using **`<script setup>`**. TypeScript is the default (`lang="ts"`).

{% raw %}
```vue
<!-- app/design/frontend/Vendor/Theme/web/components/CartSummary.vue -->
<script setup lang="ts">
import { computed } from "vue";

interface Item {
    price: number;
}

const props = defineProps<{ items: Item[] }>();

const total = computed(() => props.items.reduce((sum, item) => sum + item.price, 0));
</script>

<template>
    <div>
        <h2>Total: {{ total }}</h2>
    </div>
</template>
```
{% endraw %}

Mount it from a template as an **island** — a marker the runtime hydrates, not a page-wide app:

{% raw %}
```twig
{{ render_vue('Theme::components/CartSummary', { items: items }) }}
```
{% endraw %}

`render_vue(name, props, eager, serverHtml, hydrate)`:

| Argument | Meaning |
|---|---|
| `name` | `Theme::components/X` or `Vendor_Module::components/X` |
| `props` | Passed to the component as its props |
| `eager` | `true` mounts immediately; the default waits until the island scrolls into view |
| `serverHtml` | Markup for the component's initial state, so the island has something to show before Vue arrives |
| `hydrate` | With `serverHtml`, adopt that markup instead of replacing it — no layout shift |

Generate `serverHtml` with the `mage-obsidian:island-ssr` bin (see [Vue islands](../vue/islands.md)). An eager island that replaces its container shifts the page on mount; `bin/magento mage-obsidian:frontend:doctor` reports every one that does.

---

## Templates: Twig or phtml

With the optional Twig module installed, templates are `.twig` and the helpers above are Twig functions. They are declared `is_safe => html`, so **they never need `|raw`**.

Without it, the same capabilities are ViewModel calls from `.phtml`:

```php
<?= $block->renderVueComponent('Theme::components/CartSummary', ['items' => $items]) ?>
<script type="module" src="<?= $escaper->escapeUrl($block->getViteFileUrl('Theme::js/greeting')) ?>"></script>
```

New themes are expected to be written in Twig; `.phtml` remains supported for compatibility and for the rare block whose PHP the theme has to keep.

---

## Guidelines

1. **Location.** Scripts in `web/js`, components in `web/components`. Under a module, the same two directories inside `view/frontend/web/`.
2. **Naming.** kebab-case for `web/js`, PascalCase for components.
3. **Imports.** Always `Theme::` / `Vendor_Module::`. Relative paths across a module or theme boundary break inheritance.
4. **Composition API only.** `<script setup>`; the Options API is not used anywhere in the shipped storefront.
5. **Dynamic imports** work with the same specifiers, and are how an island's code stays out of the critical path:
   ```ts
   const { greetUser } = await import("Theme::js/greeting");
   ```
6. **Vite processes both directories** — bundled, tree-shaken, and fingerprinted into `web/generated`.

---

## Accessibility behavior to keep { #accessibility }

The shipped components meet WCAG 2.2 AA. A theme that overrides one of them keeps its behavior:

- **Toasts** (`Toast.vue`). Persistent errors and warnings, timing of at least `5000 + 60 × characters` ms for the rest, pause on hover, focus and hidden tab, and `Escape` to dismiss. The rules live in `resolveToastPolicy()`; see [Notification policy](../vue/events.md#notification-policy). Call the policy rather than copying numbers.
- **Checkout** (`OnePageCheckout.vue`, `Checkout.vue`, `PaymentStep.vue`, `ShippingStep.vue`):
    - The Place Order button is not natively `disabled` while a payment method blocks it. It gets `aria-disabled="true"` and an `aria-describedby` that points at the `[data-method-blocker]` container, and its click handler returns early and moves focus to the blocker. A natively disabled button cannot be focused, so a keyboard user would never learn why.
    - When the step changes, focus moves to the new step's `<h2 tabindex="-1">` and a polite `role="status"` region announces it, for example "Step 2 of 3: Payment".
    - Validation errors are collected in a `role="alert"` summary (`data-checkout-error-summary`) whose entries are links that focus the field.
- **Search autocomplete** (`SearchAutocomplete.vue`). A visually hidden `role="status"` `aria-live="polite"` line announces "N suggestions available" or "No suggestions" after each response. Each request goes with an `AbortController` signal; a newer keystroke, closing the panel and unmounting abort the previous one, and an `AbortError` is ignored.
- **Header** (`header.twig`, `AccountMenu.vue`). The account trigger slot has a fixed `min-width` and `min-height` in `module-customer`'s `module.extend.css`, defined for both `:root[data-mo-auth="0"]` and `:root[data-mo-auth="1"]`. The guest and signed-in skeletons painted before Vue mounts occupy the same box as the mounted trigger, so switching state causes no layout shift. If you restyle the trigger, change both states together.

---

## Containers and `child_html()` { #containers }

Layout XML attaches blocks to named containers, and the template that owns a container renders it with `child_html()`. The storefront declares and renders the Luma-named containers listed in [Extension points](../modules/extension-points.md#containers). In your theme:

- Keep every `child_html('…')` call of the template you override. A container you drop silently removes the blocks other modules attached to it.
- Do not call `child_html()` with an alias no layout declares. It renders nothing and hides a typo. CI fails on such calls in the storefront and in `MageObsidian/default`; see [Dead `child_html()` aliases](../../reference/twig.md#dead-child-html).
- `Magento_CatalogSearch/templates/result.twig` renders `block.getAdditionalHtml()` in its zero-results branch, before the "Continue shopping" link. That is where Magento's `search_suggestions` ("Did you mean") and `search_recommendations` blocks attach, so keep the call when you override the template.

---

## The canonical buy form { #buy-form }

!!! info "New in 4.5"
    Wishlist, Instant Purchase and compare used to guess the product form from the DOM. They now read one canonical form.

The main purchase form of a product page is marked `form[data-buy-form][data-product-id="<id>"]`. Its `action` points to `checkout/cart/add`, it carries the `form_key`, and its controls are the native, named ones: `super_attribute[...]`, `options[...]`, `bundle_option[...]`, `links[]` and `qty`. That makes it a working form without JavaScript.

- **`buyFormData(productId)`.** A shared module of `module-catalog` finds the form for a product ID and serializes its `FormData` and the current options. `useWishlist.ts`, `useInstantPurchase.ts` and the compare logic call it, so none of them keeps its own selectors. Use it in your own code instead of querying the inputs.
- **The cart interceptor is narrow.** The submit listener intercepts only a form whose resolved `action` is `checkout/cart/add` (the pathname is normalized before it is compared). A form that posts to the wishlist, a stock alert or a custom endpoint submits normally. Mark only the real purchase form with `data-buy-form`.
- **`ProductFormRegistry`.** `MageObsidian\Catalog\Model\Product\ProductFormRegistry` maps a product type to the template that renders its form, through a DI `templates` map with a safe fallback. `theme-default`'s `Magento_Catalog/templates/product/view.twig` asks the registry instead of chaining `if/elseif` on `product.type_id`. It ships `simple`, `configurable`, `grouped`, `bundle`, `virtual` and `downloadable`; add your own type in `etc/di.xml`:

```xml
<type name="MageObsidian\Catalog\Model\Product\ProductFormRegistry">
    <arguments>
        <argument name="templates" xsi:type="array">
            <item name="rental" xsi:type="string">Vendor_Rental::product/form/rental.twig</item>
        </argument>
    </arguments>
</type>
```

- **Fixed Product Tax per variant (Magento 2.4.9).** Each configurable variant carries its FPT (Weee) attributes and amounts, honouring the display settings of 2.4.9, and `ProductForm.vue` refreshes the price and FPT block when the shopper changes a swatch.

---

## Variant videos { #variant-videos }

A configurable product can have a video on a child product. Before 4.5 the variant switch dropped it. Now:

- **The video survives the switch.** `ProductForm.vue` keeps `video` (`embed`, `title`, `provider`) when it maps `config.images[id]` to gallery tiles. In `gallery.ts`, `buildThumb(tile, index)` fills `data-video-embed` and `data-video-title` and keeps the `[data-gallery-video-badge]` badge, and `onGalleryChange(detail)` calls `offerVideo(mainTile.video?.embed, mainTile.video?.title)` after it rebuilds the strip.
- **CSP follows the children.** `ProductGallery::allowVideoFrames()` also reads the media of the configurable's children, from data already loaded. If any child has a YouTube or Vimeo video, the page emits the matching `frame-src` policy, even when the parent has none. See [Content Security Policy](../features/content-security-policy.md).
- **Vimeo private videos.** `VideoEmbed` takes the hash from the path (`/<id>/<hash>`) or from `?h=<hash>` and adds `&h=<hash>` to the `player.vimeo.com` embed.
- **Core settings.** `catalog/product_video/show_related` sets `rel=1` or `rel=0`, and `catalog/product_video/video_auto_restart` sets `loop=1` (with `playlist=<id>` on YouTube).
- **`play_if_base` is ignored on purpose.** Autoplaying the base video would load a third party in the first paint and hurt LCP. The product page keeps its guarantee of no third-party request on load; the video loads when the shopper asks for it.

---

## Report beacons { #report-beacons }

`ReportBeacons` sends the "product viewed" report. It accepts any `ProductInterface` and checks that the `reports/report_product/view` action exists before it returns the payload. Magento 2.4.7 and 2.4.8 do not have it, so `productView()` returns `null` there and the page makes no `POST` that would end in a 404. The send is still deferred with `requestIdleCallback` and `navigator.sendBeacon`, with the `form_key`.

---

## Adding to an existing page

A component that has to appear inside a block someone else owns does not need that block edited. Declare a child block in layout XML and render it where the parent template calls `child_html`:

```xml
<referenceBlock name="product.info.main">
    <block class="MageObsidian\ModernFrontend\Block\Template"
           name="vendor.cart.summary" as="cart_summary"
           template="Vendor_Module::cart/summary.twig"/>
</referenceBlock>
```

If the parent template has no hook for it, an **interceptor** can wrap the JS instead, without editing the module that owns it.
