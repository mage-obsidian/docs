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
- **Notice region in dialogs** (`data-dialog-notices`). A modal `<dialog>` that can raise errors, such as a filter panel, a confirmation or a form in a drawer, contains one `<div data-dialog-notices role="alert"></div>`. Persistent notices raised while it is open land there instead of behind the backdrop, and the other notices wait until it closes. The router is `routeNotification()`; see [Notices while a dialog is open](../vue/events.md#dialog-notices). The toast host stays a `popover="manual"` element in the top layer; keep that attribute if you override `Toast.vue`.
- **Checkout** (`OnePageCheckout.vue`, `Checkout.vue`, `PaymentStep.vue`, `ShippingStep.vue`):
    - The Place Order button is not natively `disabled` while a payment method blocks it. It gets `aria-disabled="true"` and an `aria-describedby` that points at the `[data-method-blocker]` container, and its click handler returns early and moves focus to the blocker. A natively disabled button cannot be focused, so a keyboard user would never learn why.
    - When the step changes, focus moves to the new step's `<h2 tabindex="-1">` and a polite `role="status"` region announces it, for example "Step 2 of 3: Payment".
    - Validation errors are collected in a `role="alert"` summary (`data-checkout-error-summary`) whose entries are links that focus the field.
- **Search autocomplete** (`SearchAutocomplete.vue`). A visually hidden `role="status"` `aria-live="polite"` line announces "N suggestions available" or "No suggestions" after each response. Each request goes with an `AbortController` signal; a newer keystroke, closing the panel and unmounting abort the previous one, and an `AbortError` is ignored.
- **Header** (`header.twig`, `AccountMenu.vue`). The account trigger slot has a fixed `min-width` and `min-height` in `module-customer`'s `module.extend.css`, defined for both `:root[data-mo-auth="0"]` and `:root[data-mo-auth="1"]`. The guest and signed-in skeletons painted before Vue mounts occupy the same box as the mounted trigger, so switching state causes no layout shift. If you restyle the trigger, change both states together.

---

## The native header { #native-header }

!!! info "New in 4.6"
    `theme-default` renders its header with native HTML: popover panels, a modal `<dialog>` for the mobile menu and two small scripts. No Vue island is needed for the header to open, close or count.

The mode is a store setting, `mage_obsidian/storefront/header_mode`, with two values: `native` (the 4.6 header, the default on a new install) and `islands` (the 4.5 header, kept for the whole 4.x line). A template reads it through the `HeaderMode` ViewModel and branches once; the `islands` branch of every template is the 4.5 markup, untouched. See [Configuration paths](../../reference/config-paths.md#storefront) and, for a store that is upgrading, [From 4.5 to 4.6](../../upgrade/4-5-to-4-6.md#header).

### Markup contract

The two scripts find what they drive through attributes, so a child theme that writes its own header keeps the behavior by keeping the attributes:

| Attribute | On | Meaning |
|---|---|---|
| `popover="auto"` and `data-layer-panel` | a panel (`<ul>` or `<div>`) | A layer that opens from a trigger and closes on light dismiss and on `Escape`. |
| `data-layer-trigger` and `popovertarget="<panel id>"` | a `<button>` | Opens the panel. It works without JavaScript wherever the browser supports Popover. |
| `data-layer-hover` | the item that wraps trigger and panel | On a mouse and a hover-capable screen the panel also opens after 120 ms of hover and closes 180 ms after the pointer leaves. Touch and keyboard use the trigger. |
| `data-layer-align="end"` | a panel | Aligns the panel to the end edge of its trigger. |
| `<dialog data-layer-dialog>` | the mobile menu, the mini-cart | A modal dialog. The script locks page scroll while it is open and closes it when its backdrop is clicked. |
| `data-dialog-open`, `data-dialog-close` with `command` and `commandfor` | a `<button>` | Opens (`show-modal`) or closes (`close`) the dialog with that id. |
| `data-accordion-toggle` with `aria-controls` | a `<button>` | Expands or collapses the `hidden` region it controls and keeps `aria-expanded` in step. |
| `data-dialog-notices` | an element inside a dialog | The [notice region](../vue/events.md#dialog-notices). |

The mobile menu is made of two templates. The trigger button is in `native/mobile-menu.twig`, inside the header. The `<dialog id="mobile-menu">` is in `native/mobile-menu-dialog.twig`, outside `<header>`: the block `obsidian.mobile_menu_dialog` renders it in `before.body.end`, and checkout removes it. A child theme that writes its own header must keep that block in `before.body.end`, or the trigger has no dialog to open.

`header-layers` also closes every open panel on `pagehide`, so a page restored from the back/forward cache never comes back with a menu open.

Where the browser lacks a piece, the script supplies it. Without Invoker Commands (`command` / `commandfor`) it opens and closes the dialogs with `showModal()` and `close()`. Without CSS anchor positioning (`position-area`) it measures the trigger and places the panel itself. Without Popover at all, the panels are hidden and the primary navigation links are shown inline and wrap. See [Requirements](../../getting-started/requirements.md#browsers).

### Counters, names and prices

Counters and texts are bound to customer sections by attribute, and `section-bindings` keeps them current:

| Attribute | Effect |
|---|---|
| `data-section-count="cart:summary_count"` | Writes the number into the element and hides it when it is zero. |
| `data-section-label="cart:summary_count"` with `data-section-template="{count} in your bag"` | Sets an accessible label by replacing `{count}`. |
| `data-section-text="customer:firstname"` | Replaces the element's text with the value, when there is one. |
| `data-section-price="cart:subtotal"` | Shows the formatted amount of a price field. |
| `data-section-busy="cart"` | Adds `is-syncing` while the activity tracker reports the scope as busy. |

The value is `section:path`, where the path walks dotted keys. Mark the element `hidden` in the markup: until the section has a value, the binding changes nothing, so a counter never shows a wrong zero. The count badges of `theme-default` are the exception since 4.6, see [First paint](#header-first-paint).

{% raw %}
```twig
<span class="cart-count" data-section-busy="cart">
    <span class="mo-badge" aria-hidden="true" data-section-count="cart:summary_count" hidden></span>
    <span class="sr-only" data-section-label="cart:summary_count"
          data-section-template="{count} {{ __('in your bag')|escape_html_attr }}"></span>
</span>
{{ script('MageObsidian_Storefront::js/section-bindings') }}
```
{% endraw %}

### First paint { #header-first-paint }

`theme-default` keeps the header still while the page paints:

- **Styles before the first paint.** `header.twig` calls `adopt_fragment_styles()` right after `child_html('primary_nav')`. The overflow rules of the navigation are container queries inside an ESI block, and this call adopts them synchronously, so they apply on the first frame.
- **A header end anchor.** The block `obsidian.header_expect` in the head emits `<link rel="expect" href="#obsidian-header-end" blocking="render">` only when `header_mode` is `native` and the layout contains `header.container`; in any other case no link is emitted, so nothing waits for an anchor that is not there. `header.twig` and `header-checkout.twig` both end with `<span id="obsidian-header-end" hidden></span>`. Where the browser implements `expect`, it holds the first render until the anchor is parsed, so the header is painted whole. Other browsers ignore the link. Keep the anchor after the header markup in any copy of either template.
- **The mobile dialog is not in the header.** `<dialog id="mobile-menu">` is rendered in `before.body.end` by `obsidian.mobile_menu_dialog`, so the HTML ahead of `<main>` and `#obsidian-header-end` is smaller. Child themes keep that block; see [Markup contract](#markup-contract).
- **Counters from the prepaint.** The prepaint script writes each cached count on `<html>` as `--mo-count-<name>`, and sets `data-mo-count-<name>` to `"1"` when the count is above zero. The badges `cart-count__badge`, `wishlist-count__badge` and `compare-count__badge` stay empty and without `hidden` in the markup, and a CSS counter paints the number from the first frame. `section-bindings` then writes the live count, or clears a zero, which hides the badge.
- **Icons inline.** Header icons pass `inline` to `hero_icon()` and embed their paths, so they paint without a sprite request.
- **Breakpoints in `em`.** The overflow breakpoints of the navigation are sized in `em` (0.6em per glyph plus the tracking), not in `ch`, so they do not move when the web font replaces the fallback.

### Signed-in and guest variants

The account menu is rendered twice, guest and signed-in, and CSS picks one from the `data-mo-auth` attribute of `<html>`, which a small script in the `<head>` sets before the first paint from the cached `customer` section (`1` when it has a first name, `0` otherwise). The server never has to know who is looking, so the page stays cacheable.

### Panel styles

Panel styles live in the theme CSS. They animate in with `@starting-style` only under `prefers-reduced-motion: no-preference`, anchor with `position-area` inside an `@supports` block, and fall back to the script's placement when anchoring is missing.

### Mini-cart and search

In `native` mode the mini-cart is a server-rendered `<dialog id="minicart">` with a skeleton of reserved height, the totals and the links already in the HTML, and a notice region. The cart lines are a Vue island, `MiniCartPanel`, mounted [on interaction](../vue/islands.md#strategies): the first hover, touch, focus or click on the bag prefetches Vue and the panel, and `minicart-shell` opens the dialog at once, shows the skeleton and fills it when the panel is ready. If the load fails, the dialog shows a message and keeps the links to the bag and the checkout. The header search is a popover with the same shape: its form is plain HTML that works as a `GET` form, and the autocomplete mounts on interaction.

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
