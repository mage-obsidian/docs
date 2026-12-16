{% raw %}
# Rendering HTML Safely

Some values reach a component as HTML it did not write: a price the platform already formatted, terms and conditions a merchant typed in the admin, a session message from another module. Vue's `v-html` inserts that markup exactly as it arrives. **MageObsidian** gives every island `v-html-safe` instead, which paints the same value through a fixed allowlist of tags and attributes.

---

## Using It

```vue
<template>
    <span class="minicart-price" v-html-safe="item.product_price"></span>
    <div class="terms" v-html-safe="agreement.content"></div>
</template>
```

The directive is installed in every [Vue island](islands.md), next to the i18n plugin, so there is nothing to import or register. That also holds for child components and for components that ship in third-party modules.

- When the value changes, the element is repainted with the new value. When it repeats, the element is left alone.
- `null` and `undefined` leave the element empty. Any other value that is not a string is painted as its text.
- Text that is never HTML still belongs in `{{ }}`. Reach for `v-html-safe` only when the value carries markup.

The storefront packages do not use `v-html` at all, and a test in their CI fails if one appears.

---

## What It Keeps

| Group | Tags |
|---|---|
| Inline | `a`, `b`, `i`, `em`, `strong`, `s`, `u`, `span`, `small`, `mark`, `abbr`, `cite`, `q`, `sup`, `sub`, `br`, `code`, `kbd`, `samp`, `var`, `wbr` |
| Blocks | `p`, `div`, `h1`–`h6`, `ul`, `ol`, `li`, `dl`, `dt`, `dd`, `blockquote`, `pre`, `hr` |
| Tables | `table`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`, `caption`, `colgroup`, `col` |

On any of those tags, these attributes survive: `title`, `hidden`, `role`, `lang`, `dir`, `class`, `data-price-type` (and every `data-*`), plus accessible ARIA state, live-region, and relation attributes: `aria-label`, `aria-labelledby`, `aria-describedby`, `aria-live`, `aria-hidden`, `aria-atomic`, `aria-current`, and `aria-sort`. A few tags keep a few more:

| Tag | Attribute | Kept when |
|---|---|---|
| `a` | `href` | it resolves to `https:`, `http:`, `mailto:` or `tel:` |
| `a` | `target` | it is `_blank`, `_self`, `_parent` or `_top` |
| `a` | `rel` | always, as written |
| `blockquote`, `q` | `cite` | same rule as `href` |
| `li` | `value` | it is an integer |
| `ol` | `start`, `reversed` | `start` is an integer, negative included |
| `td`, `th` | `colspan`, `rowspan` | 1–1000 and 1–65534 |
| `th` | `scope`, `headers` | accessible table header associations (`col`, `row`, `colgroup`, `rowgroup` / header cell tokens) |
| `colgroup`, `col` | `span` | 1–1000 |

### Links

A link is judged by the address it resolves to on the page, not by how its text begins. `javascript:` and `data:` are refused however they are spelled, with mixed case, spaces or control characters in between. A refused link keeps its text and loses its destination.

A link to another origin gets `noopener` and `noreferrer` added to its `rel`, whatever its `target`. That includes addresses written to look relative, such as `//host/path` or `/\host/path`: they resolve to another origin, so they are treated as one. Links within the store, `mailto:` and `tel:` keep their `rel` as written.

---

## What It Drops

- **A tag outside the list** loses the tag and keeps its text in the same place: `<font>Sale</font>` paints as `Sale`.
- **Content that is not readable text** goes with its tag: `script`, `style`, `template`, `iframe`, `frame`, `frameset`, `object`, `embed`, `noscript`, `link`, `meta`, `title`, and anything outside the HTML namespace, such as SVG and MathML. Comments are dropped too.
- **Images are not supported.** `img` and `picture` are dropped and never downloaded.
- **Every other attribute** is dropped, and `id`, `name` and `style` always are: the first two can overwrite globals the page relies on, and inline styles can rearrange the page. Event handlers such as `onclick` never survive.

Merchant content that relied on images, inline styles or ids loses them and has to be adjusted to the list.

---

## Extensible Sanitization Profiles { #custom-profiles }

When a module needs opt-in attributes or tags beyond the default baseline for a specific surface, register a named profile via `registerSafeHtmlProfile(name, policyExtension)` from `MageObsidian_ModernFrontend::js/safe-html` rather than weakening the global default:

```ts
import { registerSafeHtmlProfile } from 'MageObsidian_ModernFrontend::js/safe-html';

registerSafeHtmlProfile('catalog-specs', {
    extraAttributes: {
        abbr: ['data-unit'],
    },
});
```

```vue
<template>
    <div v-html-safe:catalog-specs="product.specTableHtml"></div>
</template>
```

Named profiles apply **only** at call sites that specify the profile argument (`v-html-safe:<profile>`), leaving the default `v-html-safe` baseline untouched. Every profile still enforces inert-document parsing and refuses `<script>`, `on*` event handlers, and unsafe URL schemes (`javascript:`, `data:`).

---

## How It Works

The value is parsed with `DOMParser` into a document that has no browsing context: nothing runs and nothing is fetched while it is read. The directive then walks that tree and builds new nodes in the page, one by one, copying only what the list allows, and inserts them with `replaceChildren`.

It never assigns `innerHTML` and never turns the result back into a string. A sanitizer that cleans markup, serializes it and lets the browser parse it again leaves room for the second parse to disagree with the first. Building nodes directly removes that step.

---

## In Tests

Components that use the directive need it registered when they are mounted in a unit test:

```ts
import { mount } from "@vue/test-utils";
import safeHtml from "MageObsidian_ModernFrontend::js/safe-html";

mount(MiniCart, { global: { plugins: [safeHtml] } });
```

Map `MageObsidian_ModernFrontend::js/safe-html` in `vitest.config.js` the same way as the other framework modules. The module also exports `sanitizeHtml(value)`, which returns the `DocumentFragment` the directive would insert.

---

## Key Notes

- **Not in server markup.** The directive paints on mount, so the HTML it renders is not part of an island's server-rendered initial state. In a hydrated island, put `data-allow-mismatch` on the element so the drift detector ignores it.
- **Overriding a component.** A theme that overrides a storefront component should keep `v-html-safe` where the original uses it. The storefront's CI only covers its own packages.
- **Inline styles still reach the CSP report.** Chromium reports a `style-src` violation against the page's policy while it parses a value that carries a `style` attribute, even though the parsed document is inert and the style is dropped. The console error is the parser reading the attribute, not the style being applied.
- **`class` is copied as written.** It can only reuse classes the build already produced, but those are enough to move or cover parts of the page, so the value still has to come from a source you trust.

---

## Next Steps

- [Vue Islands](islands.md) — the runtime that installs the directive.
- [Vue Components](components.md) — authoring components.
{% endraw %}
