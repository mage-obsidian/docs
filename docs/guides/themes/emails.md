---
description: "Style transactional emails from design tokens with email.css and email-inline.css, and what the order emails show: gift messages, grouped bundles and the pickup store."
---
{% raw %}
# Transactional emails

!!! info "New in 4.5"
    `theme-base` and `theme-default` now ship the email stylesheets, and the order emails show gift messages, grouped bundle options and the pickup store. Before 4.5 an Obsidian theme sent unstyled mail.

Magento sends order, invoice, shipment and credit memo emails through its own pipeline. It renders the template, collects the email stylesheets and runs the result through an **inliner** that copies the CSS onto each element as a `style="…"` attribute, because most mail clients ignore a stylesheet. This page covers the two stylesheets the theme provides and the order information the emails now carry.

---

## `email.css` and `email-inline.css` { #stylesheets }

Each theme has two files under `web/css/`, with a different job:

| File | Goes | Holds |
|---|---|---|
| `email-inline.css` | Through the inliner, onto each element's `style` attribute. | Static properties: colours, type scale, spacing, borders, the item table, the totals table, buttons, the address block and the footer. |
| `email.css` | In a `<style>` tag in the `<head>`, untouched. | What an inliner cannot express: `@media` rules, mail-client resets and progressive `:hover`. |

The rule that keeps both working: **write concrete values, never `var(--…)`**. Mail clients do not resolve custom properties, and the inliner does not substitute them, so a `var()` would reach the shopper's inbox as a broken declaration. The values are derived from the design tokens (surface and text colours, borders, the type scale), but written out.

```css
.email-item-name {
    color: #1f2933;
    font-size: 15px;
    font-weight: 600;
    line-height: 22px;
}
```

### Inheritance { #inheritance }

- **`theme-base`** ships `web/css/email.css` and `web/css/email-inline.css` with a neutral look.
- **`theme-default`** (`MageObsidian/default`) ships its own pair that overrides the palette and brand accents.
- A **child theme** that adds the same two files replaces them. Keep the rule above in your files.

LESS and RequireJS are not involved: neither theme compiles Luma's email LESS.

### Check the result { #verify }

Do not trust the source CSS: check the message **after** the inliner. Send an order, an invoice, a shipment and a credit memo to a capture inbox such as Mailpit, then look for:

- A `style` attribute that still contains `var(`.
- Overflowing tables, or a layout that breaks at narrow widths.
- Rules that were meant for the inliner but ended up only in the `<style>` tag, or the other way round.

---

## Gift messages { #gift-messages }

The order email shows the gift message of the **order** and of each **item**. The item templates (`Magento_Sales/templates/email/items.twig`, `items/order/default.twig` and `items/order/bundle.twig`) read them through `OrderGiftMessage`, and the output is escaped for the email context (`RenderContext::isEmail()`). When there is no gift message the block is omitted entirely, so there is no empty container.

On the storefront, `useGiftMessage.ts` keeps the `extension_attributes` of a gift message when it saves it, for the order and for an item. An integration that adds data there, such as a gift wrap choice or a personal note, no longer loses it on save.

---

## Bundles grouped by option { #bundles }

A bundle used to list its children as one flat run. `MageObsidian\Sales\ViewModel\ItemOptions` now reads the bundle options of the order item and groups the selections by their **option label**:

```
Choose your base
  1 × Oak desk
Choose your accessories
  2 × Cable tray
  1 × Monitor arm
```

The order view and `bundle.twig`, in pages and emails, render these groups. Existing consumers of `ItemOptions` keep working. If you override `bundle.twig`, render the groups, or the children appear without their heading.

---

## The `received` state { #received }

An order in the `received` state rejects some buyer actions in the backend, such as reordering or cancelling. `OrderPresentation` now hides those controls for such an order, so the shopper no longer sees a button that always fails. A theme that overrides the account order templates keeps the check.

---

## Pickup details { #pickup }

For an order shipped with In-Store Pickup, the success page and the order and shipment emails show the **name and address of the pickup store**. See [In-store pickup](../modules/in-store-pickup.md#order-details). The same emails render the unified totals described in [Totals](../modules/totals.md#emails).

---

## Print pages { #print }

`Magento_Theme/templates/html/print.phtml` opens the browser's print dialog for the printable order documents. It used to call `window.print()` at once, before the deferred stylesheets (`[data-obsidian-sheet]`) were applied, so the document printed without styles.

The template now waits for **all** deferred stylesheets to be applied and for the window's `load` event, then for a frame to paint, and only then calls `window.print()`. A stylesheet that fires `error` or never reports back does not block printing forever: a defensive timeout lets it go ahead. The script is rendered through `SecureHtmlRenderer`, so it is allowed under the Content Security Policy without an inline exception.

If you override `print.phtml`, keep that wait.

---

## Next steps

- [CSS & Tailwind](css.md) — the design tokens the email values come from.
- [Content Security Policy](../features/content-security-policy.md) — how the print script stays authorized.
{% endraw %}
