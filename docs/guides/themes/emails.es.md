---
description: "Estiliza los correos transaccionales con tokens de diseño mediante email.css y email-inline.css, y qué muestran los correos de pedido: mensajes de regalo, bundles agrupados y la tienda de recogida."
---
{% raw %}
# Correos transaccionales

!!! info "Novedad en 4.5"
    `theme-base` y `theme-default` ahora incluyen las hojas de estilo de correo, y los correos de pedido muestran mensajes de regalo, opciones de bundle agrupadas y la tienda de recogida. Antes de 4.5 un tema Obsidian enviaba correos sin estilos.

Magento envía los correos de pedido, factura, envío y nota de crédito por su propio pipeline. Renderiza la plantilla, reúne las hojas de estilo del correo y pasa el resultado por un **inliner** que copia el CSS en cada elemento como atributo `style="…"`, porque la mayoría de los clientes de correo ignoran una hoja de estilo. Esta página explica las dos hojas que aporta el tema y la información del pedido que ahora llevan los correos.

---

## `email.css` y `email-inline.css` { #stylesheets }

Cada tema tiene dos archivos en `web/css/`, con funciones distintas:

| Archivo | Va | Contiene |
|---|---|---|
| `email-inline.css` | Por el inliner, al atributo `style` de cada elemento. | Propiedades estáticas: colores, escala tipográfica, espaciado, bordes, la tabla de ítems, la tabla de totales, botones, el bloque de direcciones y el pie. |
| `email.css` | En una etiqueta `<style>` del `<head>`, sin tocar. | Lo que un inliner no puede expresar: reglas `@media`, resets para clientes de correo y `:hover` progresivo. |

La regla que mantiene ambos funcionando: **escribe valores concretos, nunca `var(--…)`**. Los clientes de correo no resuelven propiedades personalizadas y el inliner no las sustituye, así que un `var()` llegaría a la bandeja del cliente como una declaración rota. Los valores se derivan de los tokens de diseño (colores de superficie y de texto, bordes, la escala tipográfica), pero escritos de forma explícita.

```css
.email-item-name {
    color: #1f2933;
    font-size: 15px;
    font-weight: 600;
    line-height: 22px;
}
```

### Herencia { #inheritance }

- **`theme-base`** incluye `web/css/email.css` y `web/css/email-inline.css` con una apariencia neutra.
- **`theme-default`** (`MageObsidian/default`) incluye su propio par, que sobrescribe la paleta y los acentos de marca.
- Un **tema hijo** que añade esos mismos dos archivos los reemplaza. Mantén la regla anterior en tus archivos.

No intervienen LESS ni RequireJS: ningún tema compila el LESS de correos de Luma.

### Comprueba el resultado { #verify }

No te fíes del CSS de origen: revisa el mensaje **después** del inliner. Envía un pedido, una factura, un envío y una nota de crédito a una bandeja de captura como Mailpit y busca:

- Un atributo `style` que aún contenga `var(`.
- Tablas que se desbordan, o un diseño que se rompe en anchos estrechos.
- Reglas pensadas para el inliner que terminaron solo en la etiqueta `<style>`, o al revés.

---

## Mensajes de regalo { #gift-messages }

El correo del pedido muestra el mensaje de regalo del **pedido** y de cada **ítem**. Las plantillas de ítems (`Magento_Sales/templates/email/items.twig`, `items/order/default.twig` e `items/order/bundle.twig`) los leen mediante `OrderGiftMessage`, y la salida se escapa para el contexto de correo (`RenderContext::isEmail()`). Cuando no hay mensaje de regalo el bloque se omite por completo, así que no queda ningún contenedor vacío.

En el storefront, `useGiftMessage.ts` conserva los `extension_attributes` de un mensaje de regalo al guardarlo, tanto del pedido como de un ítem. Una integración que añade datos ahí, como la elección de un envoltorio o una nota personal, ya no los pierde al guardar.

---

## Bundles agrupados por opción { #bundles }

Un bundle listaba sus hijos como una sola tanda plana. `MageObsidian\Sales\ViewModel\ItemOptions` ahora lee las opciones de bundle del ítem del pedido y agrupa las selecciones por su **etiqueta de opción**:

```
Choose your base
  1 × Oak desk
Choose your accessories
  2 × Cable tray
  1 × Monitor arm
```

La vista del pedido y `bundle.twig`, en páginas y en correos, renderizan estos grupos. Los consumidores existentes de `ItemOptions` siguen funcionando. Si sobrescribes `bundle.twig`, renderiza los grupos, o los hijos aparecerán sin su encabezado.

---

## El estado `received` { #received }

Un pedido en estado `received` rechaza en el backend algunas acciones del comprador, como volver a pedir o cancelar. `OrderPresentation` ahora oculta esos controles para un pedido así, de modo que el cliente ya no ve un botón que siempre falla. Un tema que sobrescribe las plantillas de pedido de la cuenta conserva esa comprobación.

---

## Detalles de la recogida { #pickup }

Para un pedido enviado con In-Store Pickup, la página de éxito y los correos de pedido y de envío muestran el **nombre y la dirección de la tienda de recogida**. Consulta [Recogida en tienda](../modules/in-store-pickup.md#order-details). Esos mismos correos renderizan los totales unificados descritos en [Totales](../modules/totals.md#emails).

---

## Páginas de impresión { #print }

`Magento_Theme/templates/html/print.phtml` abre el diálogo de impresión del navegador para los documentos imprimibles del pedido. Antes llamaba a `window.print()` de inmediato, antes de que se aplicaran las hojas de estilo diferidas (`[data-obsidian-sheet]`), así que el documento se imprimía sin estilos.

Ahora la plantilla espera a que se apliquen **todas** las hojas diferidas y a que ocurra el evento `load` de la ventana, luego a que se pinte un fotograma, y solo entonces llama a `window.print()`. Una hoja que dispara `error` o que nunca responde no bloquea la impresión para siempre: un tiempo de espera defensivo la deja continuar. El script se renderiza con `SecureHtmlRenderer`, así que está permitido bajo la Política de seguridad de contenido sin una excepción en línea.

Si sobrescribes `print.phtml`, conserva esa espera.

---

## Siguientes pasos

- [CSS y Tailwind](css.md) — los tokens de diseño de los que salen los valores de los correos.
- [Política de seguridad de contenido](../features/content-security-policy.md) — cómo el script de impresión sigue autorizado.
{% endraw %}
