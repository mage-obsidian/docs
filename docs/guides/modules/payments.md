---
description: "The 4.5 payment contract of the checkout: the v2 descriptor, withdrawing methods without a renderer, Vault tokens, handover under a strict CSP and the Test/Kit for gateway authors."
---
# Payment methods

!!! info "New in 4.5"
    The v2 descriptor, the safer default for `withdraw_incompletable_methods`, multi-type Vault, the `handover/post` page, the `Test/Kit` and the public `js/payload` decoders are available since 4.5. A v1 descriptor keeps working without changes.

`module-checkout` renders each payment method through a **renderer**: a Vue component that a gateway adapter declares with a descriptor. A method without a renderer can only be completed if Magento can place the order generically, which is not true for most gateways. This page covers what the checkout expects from a gateway adapter and what it does when the adapter falls short.

---

## Methods without a renderer { #withdraw-incompletable }

A payment method that has no Obsidian renderer and cannot be completed generically used to stay in the list. The shopper could pick it, place the order and never be charged. From 4.5 the checkout **withdraws** such a method from the payment step.

`MageObsidian\Checkout\Model\Payment\Withdrawn` withdraws an active method when the platform's own `checkout_index_index` layout declares a UI for it (`NeedsOwnUi`), no module supplies a renderer for it, and its code is not listed in the `completableGenerically` DI argument of `MageObsidian\Checkout\Model\Payment\NeedsOwnUi` (`checkmo`, `banktransfer`, `cashondelivery` and `free` by default). Each withdrawal is written to the log as a notice.

| Path | Default | Scope |
|---|---|---|
| `checkout/mage_obsidian/withdraw_incompletable_methods` | `1` | Store View (read per store view; no admin field, set it with `config:set`) |

- **Every store starts at `1`, including a store upgraded from 4.4.** After `setup:upgrade`, a payment method the storefront cannot complete disappears from the checkout, and it can be a method your customers use today.
- **To keep the 4.4 behaviour, set `0` before you run `setup:upgrade`.** Do not count on `Setup/Patch/Data/PreserveLegacyWithdrawSetting` to write it for you: it only writes the `0` when Magento has stored a data version for `MageObsidian_Checkout`, which does not happen on every store.
- **`bin/magento mage-obsidian:frontend:doctor`** warns for as long as the setting is `0`, because a method that cannot be completed is still offered.

To keep a method selectable while you finish its renderer, set the value to `0`:

```bash
bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 0
```

Set it back to `1` once every gateway you offer has a renderer or is completable generically:

```bash
bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 1
bin/magento cache:flush
```

---

## The v2 descriptor { #descriptor-v2 }

A gateway adapter describes its renderer through `RendererDescriptors`. Every v1 field keeps its meaning. The v2 fields are additive and optional:

| Field | Purpose |
|---|---|
| `scripts` | External scripts the renderer needs, such as a gateway SDK. |
| `storeScopedProviders` | `ConfigProviderInterface` classes whose output belongs to the cacheable, store-scoped half of the config. |
| `placeOrderHeaders` | Extra HTTP headers the `placeOrder` call may send. |

### `scripts`

Each entry declares:

| Key | Meaning |
|---|---|
| `src` | The script URL. Its origin must be an `https:` origin listed in the `allowedOrigins` argument of `ScriptPolicy`, which is empty by default. |
| `integrity` | The Subresource Integrity hash of the file. |
| `reason` | Why there is no `integrity`: the provider serves its SDK dynamically, so no fixed hash exists. Required when `integrity` is missing. |
| `required` | `true` when the method cannot work without the script. |

```php
'scripts' => [
    [
        'src' => 'https://js.acme-pay.example/v3/sdk.js',
        'integrity' => 'sha384-…',
        'required' => true,
    ],
    [
        'src' => 'https://js.acme-pay.example/risk.js',
        'reason' => 'The provider versions this file server-side and publishes no stable hash.',
        'required' => false,
    ],
],
```

`renderer-source.ts` loads the scripts before it mounts the renderer. If a `required` script is refused by the origin allowlist, fails its integrity check or fails to load, the method is **withdrawn cleanly** from the payment step: the shopper never sees a payment radio that cannot work. An optional script that fails is skipped.

The adapter lists the origin it loads from in its `etc/frontend/di.xml`:

```xml
<type name="MageObsidian\Checkout\Model\Payment\ScriptPolicy">
    <arguments>
        <argument name="allowedOrigins" xsi:type="array">
            <item name="acme_pay" xsi:type="string">https://js.acme-pay.example</item>
        </argument>
    </arguments>
</type>
```

An origin that loads a script also has to be authorized by the Content Security Policy; see [Content Security Policy](../features/content-security-policy.md).

### `storeScopedProviders`

`StoreScopedConfigProviders` builds the cacheable half of the payment config per store. A gateway lists its `ConfigProviderInterface` classes under `storeScopedProviders` to be included in that half explicitly, instead of relying on a name match. That keeps a store-wide value (a public key, a merchant id) out of the private, per-customer half, and the per-customer half out of cached HTML. See the cache rules in [Performance](../features/performance.md).

### Output aliases

Magento config often uses camelCase keys (`paypalExpress`), while the method code is snake case (`paypal_express`). `MageObsidian\Checkout\Model\Payment\MethodConfig` takes a `keyAliases` DI map from the config key to the method code. A key listed there is published under the **canonical method code**, so the renderer always reads `config.paypal_express`.

### `placeOrderHeaders`

A gateway that needs a header on the order call, such as a device-fingerprint token, declares it in `placeOrderHeaders`. `MageObsidian\Checkout\Model\Payment\HeaderAllowlist` drops every name that is not in its `allowed` DI argument, and always drops `Authorization`, `Cookie`, `Host`, `Content-Type` and the other reserved names, so a descriptor cannot set a dangerous or unauthorized header. Out of the box `allowed` holds only `X-Idempotency-Key`; the adapter adds its own header from its `etc/frontend/di.xml`:

```xml
<type name="MageObsidian\Checkout\Model\Payment\HeaderAllowlist">
    <arguments>
        <argument name="allowed" xsi:type="array">
            <item name="acme_device_token" xsi:type="string">X-Acme-Device-Token</item>
        </argument>
    </arguments>
</type>
```

---

## Vault { #vault }

`module-vault` lists a customer's saved methods in the checkout through `CheckoutVaultTokenProvider`.

- **Several token types.** The provider no longer accepts only `TOKEN_TYPE_CREDIT_CARD`. The accepted types are the `tokenTypes` DI argument of `CheckoutVaultTokenProvider` (credit card by default), so a gateway that stores another kind of token adds its type instead of patching the provider.
- **Payflow Pro keys.** The token details (`getTokenDetails()`) of a Payflow Pro token are normalized next to the standard Vault ones:

| Payflow Pro key | Normalized key |
|---|---|
| `cc_type` | `type` |
| `cc_last_4` | `maskedCC` |
| `cc_exp_month`, `cc_exp_year` | `expirationDate` |

---

## Shortcut buttons { #shortcut-buttons }

Magento's `Magento\Catalog\Block\ShortcutButtons` makes gateways inject their express-checkout buttons, with Luma and RequireJS markup, into `cart.extra_actions`. Under an Obsidian theme a plugin on that block prevents it, so the legacy markup never reaches the cart. A Luma store view is unaffected.

---

## Handover and redirects { #handover }

Some gateways take the shopper to a hosted page after the order is placed. Two forms are supported, and both are validated:

- **Redirect.** `PlaceRedirect` and `Handover` navigate only to an `https:` URL on the store's own host or on a host listed in the `allowedHosts` argument of `RedirectPolicy`. `allowedHosts` is empty by default and accepts exact hosts and `*.example.com` wildcards. Any other destination is refused: the shopper lands on `checkout/onepage/success` while the order stays created and unpaid.
- **POST handover.** `handover/post` renders a `<form method="post">` and a visible continue button. It has **no inline script**. The form's `action` is checked against the `form-action` directive of the store's effective Content Security Policy; see [Content Security Policy](../features/content-security-policy.md).

A gateway with a hosted payment page must be allowed before it goes live. Without this entry the redirect that worked in 4.4 sends the shopper to the success page instead:

```xml
<type name="MageObsidian\Checkout\Model\Handover\RedirectPolicy">
    <arguments>
        <argument name="allowedHosts" xsi:type="array">
            <item name="acme_pay" xsi:type="string">pay.acme.example</item>
        </argument>
    </arguments>
</type>
```

`PlaceRedirect::remember()` stores the URL with `setData(self::SESSION_KEY, …)` on the checkout session, symmetric with the `getData(self::SESSION_KEY, true)` that reads it, so it no longer depends on a magic setter.

A gateway that has to **take over** the review step, or keep the shopper on the page after the order is placed, uses `savePaymentInformation()` and `placeOrder({ redirect: false, allowTakeover: true })`. Both are described in [Checkout extension slots](extension-points.md#checkout-slots).

---

## Rules for payment adapters

A gateway adapter is a package of its own. Two rules decide whether an adapter may be called compatible. They are normative: an adapter that breaks one is not compatible, however well it works in a demo.

1. **Fix provider defects only inside the adapter package.** A workaround for a defect of the payment provider, its SDK or its Magento module (a malformed config key, a script that needs a header, a response that arrives in an unexpected shape) belongs to the adapter's own package: its descriptor, its DI configuration, its plugins and its renderer. Never patch `module-checkout`, `module-modern-frontend` or any other MageObsidian package for one gateway. If the contract itself falls short, open an issue against the framework instead of working around it in the core.
2. **Verify one complete order in the provider's sandbox.** Before an adapter is declared compatible, place an order from the storefront all the way through the provider's **sandbox**: pick the method, pay, return to the success page, and confirm in the provider's dashboard and in the Magento admin that the payment and the order totals match. Run the [Test/Kit](#test-kit) checks too; they prove the contract, the sandbox order proves the gateway.

The first rule keeps a framework upgrade from breaking every other store. The second keeps "compatible" from meaning "the unit tests pass". No commercial gateway has been verified this way yet; see the [roadmap](../../project/roadmap.md).

---

## Test/Kit { #test-kit }

`module-checkout` publishes `src/Test/Kit/`: PHPUnit traits and doubles, and TypeScript fixtures. An integrator uses them to assert the contract instead of copying fixtures:

- v2 descriptors, including `scripts` and `placeOrderHeaders`.
- `MethodConfig` and its aliases.
- `Withdrawn`, the rule that removes a method.
- `StoreScopedConfigProviders`.
- The flow of the payment method renderer.

Run them in your adapter's test suite so a framework update that changes the contract fails there.

---

## `js/payload` { #js-payload }

`MageObsidian_ModernFrontend::js/payload` holds the typed decoders for the JSON a payment extension receives (the `strictShape()` family). In 4.5 it is a **public API**: its exports follow semantic versioning, so a gateway or checkout extension can depend on them.

---

## Next steps

- [Checkout extension slots](extension-points.md#checkout-slots) — `useCheckoutExtension(slot)`, `checkout.slot.review` and `checkout.result.details`.
- [Totals](totals.md) — the rows the review step shows.
- [From 4.4 to 4.5](../../upgrade/4-4-to-4-5.md#checkout-payments-and-pickup) — what to check when you upgrade.
