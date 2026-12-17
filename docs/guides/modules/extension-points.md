---
description: "The 4.5 extension points of the storefront: feature availability, account link conditions, Luma-named containers and the mini-cart footer."
---
{% raw %}
# Extension points

!!! info "New in 4.5"
    These seams are available since 4.5. Each one is additive: a store that ignores them behaves as before.

The storefront gives a module four ways to plug into a page without editing a template that someone else owns.

---

## Feature availability { #feature-availability }

Whether the store offers wishlist, compare, reviews and so on depends on the module being enabled **and** on its configuration. Templates used to repeat that test, or skip it. `MageObsidian\Storefront\Api\FeatureAvailabilityInterface` is the single answer:

```php
interface FeatureAvailabilityInterface
{
    public function isAvailable(string $feature): bool;
}
```

The implementation, `MageObsidian\Storefront\Model\FeatureAvailability`, takes a DI map named `checks` of `MageObsidian\Storefront\Api\FeatureCheckInterface` providers (`isAvailable(): bool`). A check that throws counts as unavailable. Most built-in keys are virtual types of `MageObsidian\Storefront\Model\Feature\ConfigCheck`, which needs every module in its `modules` argument enabled and every path in its `flags` argument set for the current store view. It ships these keys:

| Feature | Available when |
|---|---|
| `wishlist` | `Magento_Wishlist` is enabled and `wishlist/general/active` is set |
| `compare` | `Magento_Catalog` is enabled |
| `registration` | `Magento_Customer` is enabled and `Magento\Customer\Model\Registration::isAllowed()` is `true` |
| `reviews` | `Magento_Review` is enabled and `catalog/review/active` is set |
| `newsletter` | `Magento_Newsletter` is enabled and `newsletter/general/active` is set |
| `contact` | `Magento_Contact` is enabled and `contact/contact/enabled` is set |
| `login_as_customer` | `Magento_LoginAsCustomerApi` is enabled and `login_as_customer/general/enabled` is set |
| `order_cancellation` | `Magento_OrderCancellation` is enabled and `sales/cancellation/enabled` is set |

An unknown feature name returns `false`. The seam is **fail-closed**: a typo hides the feature instead of showing a broken one.

Templates call it through the `feature()` Twig function (see [Twig helpers](../../reference/twig.md#feature-availability)):

```twig
{% if feature('wishlist') %}
    {{ child_html('wishlist.link') }}
{% endif %}
```

To register a feature of your own, implement `FeatureCheckInterface` (or reuse `ConfigCheck` through a virtual type) and add it to the `checks` map in `etc/di.xml`:

```xml
<type name="MageObsidian\Storefront\Model\FeatureAvailability">
    <arguments>
        <argument name="checks" xsi:type="array">
            <item name="loyalty" xsi:type="object">Vendor\Loyalty\Model\LoyaltyFeatureCheck</item>
        </argument>
    </arguments>
</type>
```

If your check needs a class from an optional module, guard it as described in [Optional Magento modules](optional-modules.md).

---

## Account navigation conditions { #account-nav }

`AccountNav` builds the customer account menu from links declared in DI. `AccountNav::isEnabled(array $link)` now evaluates **every criterion the link declares** and shows the link only when all of them pass (logical AND, fail-closed):

| Key | Accepts | Passes when |
|---|---|---|
| `config` | one config path | the path is set (legacy form) |
| `ifconfig` | a path, or a list of paths | every path is set |
| `feature` | a feature key, or a list of them | every feature is available through `FeatureAvailabilityInterface` |
| `condition` | an `AccountLinkConditionInterface`, or a list of them | every `isVisible()` returns `true` |

A `condition` value that does not implement `AccountLinkConditionInterface` fails closed: the link is hidden. Link labels also go through `__()` for the active store view, so a label declared in DI is translated.

```php
final class HasOpenReturns implements AccountLinkConditionInterface
{
    public function isVisible(): bool
    {
        return $this->returns->countOpen() > 0;
    }
}
```

---

## Luma-named containers { #containers }

Extensions written for Luma attach their blocks to well-known containers. The storefront declares the same names in its layouts and renders them in the Obsidian templates, so those extensions keep their layout XML:

| Package | Containers |
|---|---|
| `module-catalog` | `product.info.extra` (several blocks), `product.info.addto`, `product.info.social`, `category.products.list.before`, `category.products.list.after` |
| `module-checkout` | `checkout.cart.form.before`, `checkout.cart.empty.widget`, `checkout.cart.methods`, `cart.discount` |
| `module-sales` | `sales.order.info.links`, `sales.order.info.buttons` |
| `module-customer` | `customer.form.register.fields.before`, `form.additional.info` |
| `module-wishlist` | `wishlist.account.header`, `wishlist.account.item.actions` |
| `module-storefront` (`default.xml`) | `content.bottom` |
| `module-multishipping` | `checkout.multishipping.shipping.address.after` |

```xml
<referenceContainer name="product.info.extra">
    <block class="MageObsidian\ModernFrontend\Block\Template"
           name="vendor.product.badge"
           template="Vendor_Module::product/badge.twig"/>
</referenceContainer>
```

A theme that overrides one of these templates has to keep the `child_html()` call that renders the container, or the blocks attached to it disappear. CI protects the core side of that contract; see [Dead `child_html()` aliases](../../reference/twig.md#dead-child-html).

---

## Mini-cart footer { #mini-cart-footer }

The mini-cart drawer has an extension list below the default **Checkout** and **View bag** buttons. `MageObsidian\Checkout\ViewModel\MiniCartSettings` takes a DI-injected `footer` map. Each entry implements `MiniCartFooterContributionInterface` (`getFooterItems(): array`, returning a list of link definitions) or is itself one link definition. The drawer renders each one as a link:

| Field | Meaning |
|---|---|
| `id` | unique key of the link; defaults to the key in the DI map, and the first link with an id wins |
| `label` | link text, required; a definition without one is dropped |
| `url` | a local path starting with `/` or an `http(s)://` URL; any other value renders as a link without `href` |
| `sortOrder` | position among the links, lowest first (default `0`) |

```xml
<type name="MageObsidian\Checkout\ViewModel\MiniCartSettings">
    <arguments>
        <argument name="footer" xsi:type="array">
            <item name="loyalty" xsi:type="object">Vendor\Loyalty\ViewModel\MiniCartFooter</item>
        </argument>
    </arguments>
</type>
```

`MiniCartSettings::getFooterItems()` sorts the links by `sortOrder` and hands `id`, `label` and `url` to the component that draws the drawer, which escapes the text and renders one `data-minicart-footer-item` per link. In the `native` header (see below) the same list is also written into the server-rendered footer of the dialog, so the links are there before Vue loads. A contribution that throws is skipped.

---

## The native header and its hooks { #native-header }

!!! info "New in 4.6"
    With `mage_obsidian/storefront/header_mode` set to `native` (the default for a new install), the header and the mini-cart are Twig and HTML, and a few Vue components stop being mounted.

**Customize the Twig, not the Vue component.** An override of a header component that the native header no longer mounts has no effect. `mage-obsidian:frontend:doctor` lists them; see [The native header](../themes/components.md#native-header) for the markup and the full list in [From 4.5 to 4.6](../../upgrade/4-5-to-4-6.md#header). The Twig to override is under `Magento_Theme/templates/html/header/native/` (primary navigation, counters, the mobile menu trigger in `mobile-menu.twig` and the mobile menu dialog in `mobile-menu-dialog.twig`), `Magento_Customer/templates/html/native/account-menu.twig`, `Magento_Search/templates/search-form/native.twig` and `Magento_Checkout/templates/cart/mini-cart/native.twig`. The trigger and the dialog are separate pieces: `mobile-menu-dialog.twig` (the `<dialog id="mobile-menu">`) is rendered by the block `obsidian.mobile_menu_dialog` in `before.body.end`, outside `<header>`, so override it there, not in `header.twig`. A child theme that overrides a header template keeps its own markup in both modes.

**Hooks the mini-cart offers.**

| Hook | What it does |
|---|---|
| `[data-minicart-trigger]` | Any link with this attribute opens the mini-cart dialog on a plain click; a modified click (Ctrl, Cmd, Shift) follows the link to the cart. Without JavaScript the link goes to the cart page. |
| `data-minicart-state` on the dialog | `idle`, `loading`, `ready` or `failed`, for styling. |
| `[data-minicart-panel]` | The region the `MiniCartPanel` island fills. Give it server markup (a skeleton of the final height) so opening the dialog moves nothing. |
| `minicart:added` | A `CustomEvent` dispatched on the document after an add to cart succeeded and the panel is ready; `detail.before` maps each item id to its previous quantity, so a listener can highlight what changed. |

An extension that adds to the cart observes the usual `cart_add_before` and `cart_add_after` events; the shell opens the dialog on its own, announces the addition in a polite live region and, when the add already announced itself (`event.result.announced`), keeps the page from showing a second toast. On the cart page itself it does nothing.

**Strategies for your own pieces.** Render anything that is not needed for the first paint with a deferred [island strategy](../vue/islands.md#strategies), and give it server markup that works alone. A script that has to mount an island after its own logic uses `mountIslandNow()` from `MageObsidian_ModernFrontend::js/island-runtime`.

---

## Checkout extension slots { #checkout-slots }

!!! info "New in 4.5"
    A gateway or an extension can take part in the checkout through typed slots and a few public calls, without editing the checkout components.

### `useCheckoutExtension(slot)`

A component mounted in a checkout slot imports `useCheckoutExtension` from `MageObsidian_Checkout::js/useCheckoutExtension`, calls it with its slot name and receives `slot`, the read-only `state`, `privateConfig`, `runQuoteMutation()`, `savePaymentInformation()` and `placeOrder()`:

| What | Notes |
|---|---|
| `state` | A reactive, **read-only** view (`step`, `email`, `isLoggedIn`, `items`, `grandTotal`, `totals`, `totalSegments`, `shippingAddress`, `selectedShippingMethod`, `paymentMethods`, `selectedPayment`, `takesOver`, `placingOrder`, `orderError`). A slot cannot write to it. |
| `runQuoteMutation(task)` | The serialized queue for changing the quote; see [Optimistic UI](../vue/optimistic-ui.md#quote-mutations). |
| `privateConfig` | The `extensions[slot]` entry of the `obsidian-checkout` `customer-data` section, never serialized into cacheable HTML. |

Each slot is wrapped in a Vue **error boundary** (`onErrorCaptured`). A slot that throws while it renders or updates is isolated: the rest of the checkout keeps working.

### Saving the payment before the order

`savePaymentInformation()`, exposed by `useCheckoutApi.ts` and `useCheckout.ts`, calls `POST set-payment-information`. Use it for a flow that stores the method before a confirmation or a 3DS challenge, without placing the order yet.

### Taking over the review

```ts
await placeOrder({ redirect: false, allowTakeover: true });
```

With `allowTakeover: true`, a renderer that reports `takesOver === true` takes control of the review step: the review step renders the `checkout.slot.review` region, where each component registered with `registerCheckoutSlot('checkout.slot.review', Component)` from `MageObsidian_Checkout::js/checkout-slots` is mounted. With `redirect: false`, the checkout does not navigate away after the order is placed. See [Payment methods](payments.md#handover).

### Details on the success page

`checkout_onepage_success.xml` declares the `checkout.result.details` block with `cacheable="false"`; its children render inside `<section data-checkout-result-details>` and the section is omitted when they are empty. Attach children with `<referenceBlock name="checkout.result.details">` for dynamic post-payment content: bank references, a QR code, transfer instructions or the pickup store. Because it is not cacheable, it can differ for each order.

### Address custom attributes

`custom_attributes` of an address are preserved in `address.ts`, sent in the `shipping-information` and `payment-information` payloads (billing and shipping) and included in the serialized key of `estimateShipping`. Changing a custom attribute that affects rates, such as a district or a document type, estimates the shipping again.

---

## Next steps

- [Optional Magento modules](optional-modules.md) — guard what you reference.
- [Scripts and components](../themes/components.md) — containers and `child_html()` from the theme side.
{% endraw %}
