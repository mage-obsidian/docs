---
description: "Una sola lista de filas de totales para la bolsa, el checkout, la vista del pedido y los correos: la costura DI TotalRowPolicy y los renderizadores que leen el etc/pdf.xml de Magento."
---
# Totales

!!! info "Novedad en 4.5"
    `TotalRowPolicy` y los renderizadores compartidos están disponibles desde 4.5. Una tienda que no declara ninguna política ni totales extra muestra las mismas filas de antes.

La bolsa, el checkout, la vista del pedido y los correos transaccionales muestran una lista de filas de totales: subtotal, envío, descuento, impuestos, total general y lo que añada un módulo. Cada superficie construía su propia lista, así que un total personalizado aparecía en un lugar y en otro no.

4.5 construye **un solo modelo de filas** y todas las superficies lo consumen. Es el resultado de dos entradas:

1. Los totales que Magento declara en `etc/pdf.xml`, el mismo archivo que gobierna los PDF de facturas y notas de crédito. Un total declarado ahí llega a todas las superficies sin más código.
2. `TotalRowPolicy`, una política configurada por DI que decide cómo se muestra cada fila.

---

## `TotalRowPolicy` { #total-row-policy }

`MageObsidian\Storefront\Model\Totals\TotalRowPolicy` vive en `module-storefront` y lee las declaraciones de `etc/pdf.xml` mediante `MageObsidian\Storefront\Model\Totals\PdfTotals`. Los plugins `ApplyTotalRowPolicy` la aplican a `Magento\Checkout\Block\Cart\Totals` (`module-checkout`) y a `Magento\Sales\Block\Order\Totals` (`module-sales`), y `CheckoutConfig` entrega la misma configuración al `applyTotalRowPolicy()` del checkout. Controla, por código de total:

| Argumento de DI | Qué decide |
|---|---|
| `hidden` | Códigos que nunca se muestran. |
| `order` | Una clave de orden por código; sin ella, se aplica el `sort_order` declarado en `pdf.xml`. |
| `labels` | Una etiqueta de reemplazo por código; sin ella, la etiqueta que la fila ya tiene y después el título de `pdf.xml`. |
| `displayZero` | Si un código se muestra cuando su importe es cero; sin entrada, se aplica el `display_zero` de `pdf.xml` (se muestra salvo que diga `false`). |
| `emphasised` | Códigos que se renderizan como la fila destacada. Por defecto, `grand_total`. |
| `showTax` | `false` oculta todos los códigos de `taxCodes` (`tax`, `tax_detail` y `fixed_tax` por defecto). |
| `zeroExempt` | Códigos que se muestran incluso en cero (por defecto, los códigos de impuestos). |

La política es una costura de DI: un módulo aporta sus entradas mediante `etc/di.xml` con `<type name="MageObsidian\Storefront\Model\Totals\TotalRowPolicy">`, de modo que una tienda cambia la visibilidad, el orden, la etiqueta o el énfasis de una fila sin editar una plantilla. Un código de total que la política no menciona conserva el orden y la etiqueta por defecto de Magento.

---

## Declara un total en `etc/pdf.xml` { #pdf-xml }

Declara el total como lo harías para un PDF:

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

La fila aparece entonces en la bolsa, el checkout, la vista del pedido y los correos, con el formato de la moneda de visualización del pedido mediante los [helpers de dinero](../vue/passing-data.md#formatting-money). La política todavía puede reordenarla o cambiarle la etiqueta.

---

## Correos { #emails }

El mismo modelo se renderiza en los correos transaccionales. Allí el marcado usa el contexto de correo (`RenderContext::isEmail()`): sin islas Vue, sin scripts y sin clases que dependan de CSS moderno, porque los clientes de correo las ignoran. Consulta [Correos transaccionales](../themes/emails.md).

---

## Siguientes pasos

- [Métodos de pago](payments.md) — los pasos alrededor de la revisión que muestra estas filas.
- [Correos transaccionales](../themes/emails.md) — cómo se estilan las filas en un mensaje.
