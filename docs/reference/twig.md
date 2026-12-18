---
description: "The Twig functions and filters the MageObsidian Twig engine provides for templates."
---
{% raw %}
# Twig Helpers & Filters

The functions and filters listed here are part of the stable surface of 4.x (see [Versioning & support](../project/versioning.md)).

The Twig engine exposes the MageObsidian phtml bridge as Twig **functions**, and Magento's context-aware escapers as **filters**. They mirror the methods you already use in `.phtml`.

The rendering block is read from the Twig context automatically, so nested and recursive renders each address their own block — you never pass `block` to these helpers.

---

## Functions

| Function | Maps to | Returns |
|---|---|---|
| `render_vue(name, props = {}, eager = false, server_html = '', hydrate = false)`, with `eager` a `bool` or a strategy name | `renderVueComponent()` | A [Vue island](../guides/vue/islands.md) marker (safe HTML). |
| `__(text, ...args)` | Magento's `__()` | Translated text with `%1`/`%2` argument substitution (auto-escaped). |
| `feature(name)` | `FeatureAvailabilityInterface::isAvailable()` | `true` when the store offers the feature; see [Feature availability](#feature-availability). |
| `child_html(alias = '', use_cache = true)` | `getChildHtml()` | A child block's HTML (safe). |
| `hero_icon(name, set = 'solid', size = '24', class = '', inline = false)` | `getHeroIcon()` | A Heroicons `<svg>` (safe). With `inline` set to `true`, the icon's paths are embedded in the markup instead of referenced from the sprite, so the icon paints without a sprite request. It falls back to the sprite reference when the icon cannot be read. The paths are also inlined automatically when the static assets are served cross-origin (`isStaticCrossOrigin()`). |
| `vite_url(path)` | `getViteFileUrl()` | URL of a Vite-generated file. |
| `component_path(name)` | `resolveComponentPath()` | Resolved URL of a component by its `Vendor::Component` name. |
| `view_file_url(file_id, params = {})` | `getViewFileUrl()` | URL of a view file. |
| `json_ld(type, data = {})` | `renderJsonLd()` | A [schema.org JSON-LD](../guides/features/structured-data.md) `<script>` for a custom type (safe HTML). |
| `image(src, options = {})` | `Image::render()` | A CWV-friendly [`<img>`/`<picture>`](../guides/features/images.md) (safe HTML). |
| `script(path)` | `ScriptTag::module()` | A CSP-authorized `<script type="module" fetchpriority="low">` tag (with SRI attributes on payment pages) for a Vite-built asset (safe HTML). |
| `style_rules(rules, attributes = {})` | `StyleTag::rules()` | A CSP-authorized inline `<style>` built from a `selector => declarations` map (safe HTML). It builds the CSS and hands it to the same path as `inline_style`, so inside an ESI-rendered block it emits the `data-mage-obsidian-style` carrier too. |
| `inline_style(css, attributes = {})` | `StyleTag::inline()` | A CSP-authorized inline `<style>` tag for raw CSS (safe HTML). Inside an ESI-rendered block (such as `primary-nav.twig`), emits a `data-mage-obsidian-style` attribute instead of `<style>` so the parent response's CSP header stays valid and the client fragment style adopter applies the rules via `CSSStyleSheet`. |
| `adopt_fragment_styles()` | `StyleTag::adoptPending()` | A CSP-authorized inline `<script>` (safe HTML) that adopts the pending `template[data-mage-obsidian-style]` elements of ESI blocks into `document.adoptedStyleSheets` synchronously, before the first paint, and then removes them. Place it right after an ESI block such as `primary_nav` in `header.twig`, so that block's container queries apply on the first frame. Where `adoptedStyleSheets` is missing, it does nothing and the templates stay for the client adopter. |
| `inline_view_file(file_id)` | `ViewFileInliner::inline()` | Contents of a static view file resolved through theme fallback, with any leading SPDX header stripped (safe HTML). |

The markup-emitting helpers (`render_vue`, `child_html`, `hero_icon`, `json_ld`, `image`, `script`, `style_rules`, `inline_style`, `inline_view_file`, `adopt_fragment_styles`) are flagged safe, so Twig's auto-escaping leaves their HTML intact. The URL helpers return plain strings and are auto-escaped like any value.

Twig supports named arguments, which is worth using once a call reaches the tail of `render_vue`'s signature:

```twig
{{ render_vue('Acme_Catalog::BuyBox', props, true, server_html, hydrate = true) }}
```

> **Note:** `render_vue`, `hero_icon`, `vite_url`, `component_path` and `json_ld` require the rendering block to extend `MageObsidian\ModernFrontend\Block\Template`. If a `.twig` is rendered by an unrelated block, the helper raises an actionable error naming the missing method. `child_html` and `view_file_url` work on every Magento block. `style_rules` and `inline_style` work on any block, but read `block` (or `esi`) from the Twig context to detect ESI blocks (`ttl > 0`) — inside `{% include … only %}` without `block`, they lose that detection silently. `__`, `image`, `script`, `inline_view_file` and `adopt_fragment_styles` are block-independent.

### Feature availability { #feature-availability }

`feature(name)` asks `MageObsidian\Storefront\Api\FeatureAvailabilityInterface` whether the current store offers a feature, combining the module being enabled with its configuration. Built-in keys: `wishlist`, `compare`, `registration`, `reviews`, `newsletter`, `contact`, `login_as_customer` and `order_cancellation`. An unknown key is `false` (fail-closed), and the function takes no store argument: it always answers for the store being rendered. Modules add their own keys; see [Extension points](../guides/modules/extension-points.md#feature-availability).

```twig
{% if feature('reviews') %}
    {{ child_html('product.reviews') }}
{% endif %}
```

Prefer `feature()` over testing a config path in a template: it is the same answer the account menu and the layouts use.

### Formatting helpers

A second extension (`FormatExtension`) adds framework-level formatting backed by Magento services (not by the rendering block, so these work in any `.twig`). All output is plain text and is auto-escaped — none are flagged safe. Each tolerates `null`/empty input.

| Helper | Backed by | Use |
|---|---|---|
| `value\|number` | `LocaleFormatter` | Group a number per the store locale (`1234567` → `1,234,567`). |
| `date\|date_format(format = 'medium', part = 'date')` | `FormatExtension::storedDate()` / `TimezoneInterface` | Parse stored `Y-m-d H:i:s` database timestamps explicitly in `UTC`, convert to the active store's configured timezone (`TimezoneInterface::getConfigTimezone()`), and format via `IntlDateFormatter` in the store locale (`ResolverInterface::getLocale()`). `format`: `short\|medium\|long\|full`; `part`: `date\|time\|datetime`. Prevents locale-sensitive parsing overflows (such as the `es_CL` year-2034 shift) and degrades cleanly on empty or invalid inputs. |
| `value\|stored_date(format = 'medium', part = 'date')` | `FormatExtension::storedDate()` | For a timestamp read straight from the database (`Y-m-d H:i:s`, always UTC) or a `DateTimeInterface`: read it as UTC, convert it to the store's time zone and format it in the store locale. `format` and `part` are those of `date_format`. Returns an empty string for an empty, `0000-00-00` or malformed value. `date_format` already routes such strings through it; call `stored_date` when the value is always a stored timestamp. |
| `html\|strip_tags` | `Filter\StripTags` | Strip markup to plain text. |
| `config(path, scope = 'store')` | `ScopeConfigInterface` | A store-config value. |
| `url(route, params = {})` | `UrlInterface` | A framework URL for a route. |
| `media_url(path)` | store media base | A URL under the store's media base. |

Commerce formatting lives in the **storefront** module's `PriceExtension` (registered on the engine via DI — see [Extending the engine](#extending-the-twig-engine)): `amount\|price(include_container = true)` and `amount\|currency(code = null)`, both `is_safe html` because the formatted amount can carry a `<span class="price">`. Since 4.5 both delegate to `MoneyFormatter`, which uses the real precision of the currency (zero decimals for `CLP` or `JPY`) instead of a fixed two.

### Examples

```twig
{# Mount a Vue island (lazy-hydrated by default) #}
{{ render_vue('Acme_Catalog::ProductCard', { id: block.getProductId(), featured: true }) }}

{# Mount an island only when the shopper first interacts with it #}
{{ render_vue('Acme_Shop::ShippingEstimator', props, 'interaction', shell) }}

{# Eager-mount an above-the-fold island (header, mini-cart trigger) #}
{{ render_vue('Acme_Theme::MiniCart', { count: block.getItemCount() }, true) }}

{# Translate text — %1/%2 are substituted, output is escaped #}
<span>{{ __('Items %1 to %2 of %3', first, last, total) }}</span>

{# Render a child block declared in layout #}
{{ child_html('product.reviews') }}

{# Inline an icon #}
{{ hero_icon('shopping-cart', 'outline', '20') }}

{# Resolve URLs #}
<link rel="stylesheet" href="{{ view_file_url('Acme_Catalog::css/extra.css') }}">
<script type="module" src="{{ vite_url('Acme_Catalog::js/widget') }}"></script>

{# Emit a custom schema.org type (@context/@type added for you) #}
{{ json_ld('FAQPage', { mainEntity: [{ '@type': 'Question', name: 'Q?', acceptedAnswer: { '@type': 'Answer', text: 'A.' } }] }) }}

{# CWV-friendly image; width/height auto-detected for Vendor::path assets #}
{{ image('Acme_Catalog::images/hero.jpg', { alt: 'Hero', fetchpriority: 'high' }) }}

{# CSP-authorized module script, inline styles and inlined static asset #}
{{ script('Acme_Catalog::js/widget') }}
{{ style_rules({ '.swatch-1': 'background-color: #111' }) }}
{{ inline_style(inline_view_file('Acme_Theme::critical/cms_index_index.css')) }}

{# Formatting #}
<span>{{ product.getFinalPrice()|price }}</span>
<span>{{ block.getTotalCount()|number }}</span>
<time>{{ order.getCreatedAt()|date_format('long') }}</time>
<a href="{{ url('customer/account') }}">{{ config('general/store_information/name') }}</a>
```

> `render_vue` mounts the component with the default `visible` (lazy) strategy. For an above-the-fold island (header, mini-cart trigger), pass `true` as the third argument to mount it `eager`ly — mirroring `$block->renderVueComponent($name, $props, true)` in `.phtml`.
>
> Since 4.6 the third argument is `bool|string`. A string names a [strategy](../guides/vue/islands.md#strategies): `'eager'`, `'visible'`, `'idle'`, `'interaction'` or `'section:<name>'`. A string that is not one of them is emitted as written and mounts like `visible`. Only `eager` (or `true`) emits a `modulepreload` for the component's chunks.

---

## Filters

HTML escaping is already Twig's default, so there is no `escape_html` filter — just output a value. The Twig environment binds `EscaperRuntime::setEscaper('html', …)` to `Magento\Framework\Escaper::escapeHtml($value, null)` (matching `ImageRenderer` attribute escaping), so already-encoded entities like `&trade;` are preserved without double-encoding into `&amp;trade;` while `<`, `>`, `"`, `'`, and raw `&` are escaped safely. The remaining context-aware escapers mirror Magento's `$escaper->escape*` for the cases where HTML escaping is the wrong context:

| Filter | Maps to | Use for |
|---|---|---|
| `escape_url` | `escapeUrl()` | A value placed in an `href`/`src`. |
| `escape_html_attr` | `escapeHtmlAttr()` | A value placed in an HTML attribute. |
| `escape_js` | `escapeJs()` | A value injected into a JS context. |
| `escape_css` | `escapeCss()` | A value injected into a CSS context. |

Two additional filters wrap server-rendered markup with Vue's hydration anchors so an island can hydrate over Twig output without hardcoding HTML comments:

| Filter | Maps to | Use for |
|---|---|---|
| `island_list` | `IslandMarkup::list()` | Wraps a rendered loop in Vue's fragment anchors (`<!--[-->…<!--]-->`), matching `v-for`. |
| `island_if(condition)` | `IslandMarkup::if()` | Emits the wrapped markup when `condition` is truthy or Vue's empty-branch anchor (`<!---->`) when falsy, matching a `v-if` without `v-else`. |

Both `island_list` and `island_if` declare `pre_escape => 'html'` with `is_safe => ['html']`: unsafe strings are HTML-escaped before wrapping, while markup already marked safe (such as an `{% apply %}` block containing rendered HTML) passes through intact.

### Examples

```twig
<a href="{{ block.getLink() | escape_url }}">Details</a>

<div data-label="{{ label | escape_html_attr }}"></div>

<script>
    const term = "{{ query | escape_js }}";
</script>

<style>
    .promo { color: {{ brandColor | escape_css }}; }
</style>

{% apply island_list %}
    {% for item in items %}
        <li>{{ item.name }}</li>
    {% endfor %}
{% endapply %}

{% apply island_if(showBadge) %}
    <span class="badge">{{ __('New') }}</span>
{% endapply %}
```

---

## Naming a template: namespaces

A template reference can be written as `Vendor_Module::path.twig`, or with a namespace: `@catalog/path.twig`. Both resolve through Magento's theme fallback, so a child theme overrides any of them exactly like a `.phtml`.

Namespaces are derived from the enabled module list rather than declared, so there is nothing to register:

| Module | Always | Also, while no other module claims it |
|---|---|---|
| `Magento_Catalog` | `@magento-catalog` | `@catalog` |
| `MageObsidian_Storefront` | `@mage-obsidian-storefront` | `@storefront` |

The vendor-qualified form never collides and never changes, so it is the one a template can rely on unconditionally. The short form is the convenience.

When two vendors ship the same module name, the tie goes to whichever of them actually contains templates — `MageObsidian_Catalog` extends `Magento_Catalog` with code and JS but ships no `view/*/templates`, so `@catalog` is the core module's. A tie neither or both can break is left unregistered rather than decided silently; declare it in `di.xml` to settle it:

```xml
<type name="MageObsidian\ModernFrontendTwig\Model\Template\TemplateNamespaces">
    <arguments>
        <argument name="namespaces" xsi:type="array">
            <item name="catalog" xsi:type="string">MageObsidian_Catalog</item>
        </argument>
    </arguments>
</type>
```

`bin/magento mage-obsidian:twig:namespaces` prints the resolved table and flags the short names lost to a collision. An unknown namespace fails at load time with the closest matches suggested.

---

## Composition: includes, embeds & macros

Prefer composing templates over copy-pasting markup.

**`{% extends %}` + `{% block %}`** — a base layout with overridable regions:

```twig
{% extends 'Acme_Catalog::layout/base.twig' %}
{% block content %}
    {{ render_vue('Acme_Catalog::ProductCard', { id: block.getProductId() }) }}
{% endblock %}
```

**`@parent` — extend the template you are overriding.** A theme override cannot `{% extends %}` its own name: the fallback resolves it right back to the override and Twig recurses. `@parent` is the copy one level up the chain — the parent theme's, or the module's if there is none:

```twig
{# app/design/frontend/Acme/child/Magento_Theme/templates/html/header.twig #}
{% extends '@parent' %}

{% block nav %}
    {{ parent() }}
    <a href="/outlet">Outlet</a>
{% endblock %}
```

Each copy resolves its own level, so a three-theme chain works: the child extends the parent's, the parent extends the base's, the base extends the module's. `TemplateHierarchy` scans `@parent` templates with a delimiter-aware tokenizer that tracks quoted strings, backslash escapes, `#{…}` string interpolation, Twig comments (`{# … #}`), and nested hash/object literals (`{{ {'a': {'b': 1}} }}`), so inner braces inside expressions never terminate outer delimiter scanning prematurely. In a module template `@parent` is an error — nothing is above it.

**`{% include %}` with `with`/`only`** — a parameterized partial (the `only` keeps the partial's scope isolated):

```twig
{% include '@catalog/partials/badge.twig' with { label: 'New', tone: 'accent' } only %}
```

!!! warning "`only` drops `block` too — and `style_rules` / `inline_style` lose ESI detection silently"
    `render_vue`, `child_html`, `hero_icon`, `json_ld`, `vite_url`, `component_path` and `view_file_url` all read the rendering block from the context. A partial included with `only` does not inherit it, so pass it through — `with { block: block, … } only` — or the helper raises an error saying exactly this.

    `style_rules` and `inline_style` also read `block` (or `esi: true`) from the context to detect whether the template renders inside an ESI block (`ttl > 0`). Inside `{% include … only %}` without `block` (or `esi: true`), they do **not** throw: they silently fall back to non-ESI mode and emit an inline `<style>` tag instead of the `data-mage-obsidian-style` carrier, which breaks CSP when the ESI fragment is fetched separately. Pass `block: block` (or `esi: true`) whenever a partial included with `only` calls `style_rules` or `inline_style`. `image`, `script`, `inline_view_file`, `adopt_fragment_styles` and `__` do not read the block and work inside any partial.

**`{% embed %}` — the Twig equivalent of slots.** Include a shell and fill its blocks at the call site. Ideal for cards/sections whose chrome is shared but whose contents vary:

```twig
{# Acme_Catalog::components/card.twig #}
<article class="card">
    {% block media %}{% endblock %}
    <div class="card__body">{% block body %}{% endblock %}</div>
</article>

{# call site — fills the slots #}
{% embed 'Acme_Catalog::components/card.twig' %}
    {% block media %}{{ image(product.getImage()) }}{% endblock %}
    {% block body %}<h3>{{ product.getName() }}</h3>{% endblock %}
{% endembed %}
```

**`{% macro %}` — reusable fragments without a layout round-trip.** Import once, call many times:

```twig
{% from 'Magento_Theme::macros/ui.twig' import nav_list %}
<nav>{{ nav_list(block.getNavigation().getItems(), 'nav-link') }}</nav>
```

---

## ViewModels in Twig

Keep data logic out of templates: put it in a ViewModel (`ArgumentInterface`), register it as a block `<argument>` in layout, and read it from Twig via the block's magic getter.

```xml
<referenceBlock name="header-content" template="Acme_Theme::html/header.twig">
    <arguments>
        <argument name="navigation" xsi:type="object">Acme\Theme\ViewModel\Navigation</argument>
    </arguments>
</referenceBlock>
```

```twig
{# the argument name `navigation` → block.getNavigation() #}
{% for item in block.getNavigation().getItems() %}
    <a href="{{ item.url|escape_url }}">{{ item.label }}</a>
{% endfor %}
```

The same ViewModel can be registered on several blocks (header, footer, …) so they share one source of truth — no duplicated data in templates.

---

## Extending the Twig engine

The shared Twig environment is built by `EnvironmentFactory`, whose `extensions` array argument **merges across modules by item key** — like `TemplateEngineFactory`'s `engines`. Any module adds its own filters/functions by registering a `Twig\Extension\ExtensionInterface` on that array, without editing the engine:

```xml
<!-- Acme_Catalog/etc/di.xml — GLOBAL scope, not etc/frontend (see note) -->
<type name="MageObsidian\ModernFrontendTwig\Model\Template\EnvironmentFactory">
    <arguments>
        <argument name="extensions" xsi:type="array">
            <item name="acme_catalog" xsi:type="object">Acme\Catalog\Twig\CatalogExtension</item>
        </argument>
    </arguments>
</type>
```

This is exactly how the storefront's `PriceExtension` adds `price`/`currency`.

> **Declare it at global scope, not `etc/frontend/di.xml`.** Array arguments merge cumulatively *within* a scope, but an area scope **replaces** a global array instead of merging — which would drop the engine's own extensions in the frontend. The extension is only instantiated when the (frontend) environment is built, so a global declaration is inert elsewhere. Filter/function names are a shared namespace; prefix third-party names to avoid collisions (last one wins).

---

## Dead `child_html()` aliases { #dead-child-html }

`child_html('alias')` renders nothing when no layout declares a block or container with that name or `as` alias, and nothing reports it. Since 4.5 a static check in the storefront's CI scans every `.twig` file in `storefront/packages/*` and `theme-default` for `child_html('…')` and `getChildHtml('…')`, collects the `name` and `as` attributes declared in the layout XML (plus a list of documented Magento core aliases) and fails when a call names an alias that is undeclared. The same check is worth running on your own theme.

---

## Next Steps

- [Twig Engine](../guides/twig.md) — installation and how Twig coexists with phtml.
- [Vue Islands](../guides/vue/islands.md) — what `render_vue` emits and how it hydrates.
{% endraw %}
