---
description: "One list of total rows for the bag, checkout, order view and emails: the TotalRowPolicy DI seam and the renderers read from Magento's etc/pdf.xml."
---
# Totals

!!! info "New in 4.5"
    `TotalRowPolicy` and the shared renderers are available since 4.5. A store that declares no policy and no extra totals shows the same rows as before.

The bag, the checkout, the order view and the transactional emails all show a list of total rows: subtotal, shipping, discount, tax, grand total and whatever a module adds. Each surface used to build its own list, so a custom total appeared in one place and not in another.

4.5 builds **one row model** and every surface consumes it. It is the result of two inputs:

1. The totals Magento declares in `etc/pdf.xml`, the same file that drives invoice and credit memo PDFs. A total declared there reaches every surface without more code.
2. `TotalRowPolicy`, a DI-configured policy that decides how each row is shown.

---

## `TotalRowPolicy` { #total-row-policy }

`MageObsidian\Storefront\Model\Totals\TotalRowPolicy` lives in `module-storefront` and reads the `etc/pdf.xml` declarations through `MageObsidian\Storefront\Model\Totals\PdfTotals`. Plugins named `ApplyTotalRowPolicy` apply it to `Magento\Checkout\Block\Cart\Totals` (`module-checkout`) and `Magento\Sales\Block\Order\Totals` (`module-sales`), and `CheckoutConfig` hands the same settings to the checkout's `applyTotalRowPolicy()`. It controls, per total code:

| DI argument | What it decides |
|---|---|
| `hidden` | Codes that are never shown. |
| `order` | A sort key per code; without one, the `sort_order` declared in `pdf.xml` applies. |
| `labels` | A replacement label per code; without one, the label the row already has, then the `pdf.xml` title. |
| `displayZero` | Whether a code is shown when its amount is zero; without an entry, the `display_zero` of `pdf.xml` applies (shown unless it says `false`). |
| `emphasised` | Codes rendered as the emphasised row. Defaults to `grand_total`. |
| `showTax` | `false` hides every code listed in `taxCodes` (`tax`, `tax_detail` and `fixed_tax` by default). |
| `zeroExempt` | Codes shown even at zero (the tax codes by default). |

The policy is a DI seam: a module contributes its entries through `etc/di.xml` with `<type name="MageObsidian\Storefront\Model\Totals\TotalRowPolicy">`, so a store changes a row's visibility, order, label or emphasis without editing a template. A total code the policy does not mention keeps Magento's default order and label.

---

## Declare a total in `etc/pdf.xml` { #pdf-xml }

Declare the total as you would for a PDF:

```xml
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="urn:magento:module:Magento_Sales:etc/pdf_file.xsd">
    <totals>
        <total name="loyalty_discount">
            <title translate="true">Loyalty points</title>
            <source_field>loyalty_discount_amount</source_field>
            <font_size>7</font_size>
            <display_zero>false</display_zero>
            <sort_order>350</sort_order>
        </total>
    </totals>
</config>
```

The row then appears in the bag, checkout, order view and emails, formatted in the order's display currency by the [money helpers](../vue/passing-data.md#formatting-money). The policy can still reorder or relabel it.

---

## Emails { #emails }

The same model renders in transactional emails. There the markup uses the email context (`RenderContext::isEmail()`): no Vue islands, no scripts and no classes that rely on modern CSS, because mail clients ignore them. See [Transactional emails](../themes/emails.md).

---

## Next steps

- [Payment methods](payments.md) — the steps around the review that shows these rows.
- [Transactional emails](../themes/emails.md) — how the rows are styled in a message.
