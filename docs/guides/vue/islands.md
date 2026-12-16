# Vue Islands

In **{{ config.extra.components_name }}**, every Vue component rendered from a `.phtml` (or `.twig`) template is mounted as an **island**: a self-contained Vue app attached to a single marker in the page, hydrated independently from the rest of the document.

The `.phtml` bridge method [`renderVueComponent`](../modules/phtml.md#2-rendering-vue-components) does not emit an inline mount script. It emits a marker that a single page-level bootstrap discovers and mounts — by default only when the marker scrolls into view.

Here it is on a real product page over a throttled connection: the server-rendered HTML paints first — readable before a single byte of Vue executes — then the islands hydrate as their chunks arrive:

<video controls muted playsinline preload="none" poster="/assets/islands-hydration.poster.png" aria-label="A product page loading over a throttled connection: server-rendered HTML paints first, then Vue islands hydrate as their chunks arrive" style="max-width:100%;border-radius:8px" src="/assets/islands-hydration.mp4"></video>

<details class="mo-video-note"><summary>What the video shows</summary>
<p>A product page over a throttled connection: the server-rendered HTML paints first and is readable before any Vue runs, then the islands hydrate as their chunks arrive.</p>
</details>

---

!!! stable "Stable since 4.0"
    Vue islands are stable from 4.0. See [Versioning & support](../../project/versioning.md) for what the 4.x guarantee covers.

## Why Islands

- **One bootstrap per page, not one per component.** The Vue runtime and the i18n plugin are imported **once** and shared by every island, instead of each `renderVueComponent` call re-importing them.
- **Zero cost when no island mounts.** The bootstrap checks the page for markers first; if there are none, it returns before importing Vue or the dictionary. Since 4.6 the Vue runtime is loaded by the first island that actually mounts, so a page whose islands all wait for an interaction or for data ships no Vue until that happens.
- **Lazy by default.** Below-the-fold components do not hydrate — and their component module is not even fetched — until they enter the viewport. Components that the shopper may never touch can wait for an [interaction or for data](#strategies).
- **Isolation is preserved.** Each island is still its own Vue app, so one component crashing or re-rendering never touches another.

---

## The Two Modes

An island can either **own** its markup or **adopt** markup the server rendered. Which one you pick decides whether the component appears out of nowhere or is simply there from the first paint.

| Mode | Who owns the markup | Use it for |
|---|---|---|
| **mount** (default) | the component | UI that does not exist without JS: modals, drawers, toasts, autocomplete. Keep it lazy, or outside the document flow. |
| **hydrate** | the template, adopted by the component | anything above the fold and in the flow: buy boxes, navigation, forms. |

### mount

The marker is empty (or carries a placeholder), and Vue renders the component into it, replacing whatever was there:

```php
<?= $block->renderVueComponent('Vendor_Module::Toast', $props, true) ?>
```

This is right when the component has no meaningful server-side state — a toast host has nothing to show until something happens. It is wrong for anything occupying space in the page: the container is empty when the document paints and grows when the chunk arrives, pushing everything below it down.

### hydrate

The template renders the component's initial state, and Vue attaches to that DOM instead of recreating it:

```php
<?= $block->renderVueComponent('Vendor_Module::BuyBox', $props, true, $serverHtml, true) ?>
```

Nothing moves, because nothing is inserted — the markup was already on screen, and it stays readable if the chunk is slow or never arrives.

That is not the same as the page *working* without JavaScript. Whether it does depends on the markup: the product card's add-to-cart is a real `<form>` that posts to `checkout/cart/add`, so it works either way; the configurable island's form has no action and its swatches are buttons, so it still ships a `<noscript>`. Hydration preserves whatever the server rendered — it does not make it functional.

Hydration is **opt-in** through that fifth argument, and deliberately so. Vue adopts server markup only if it matches what the component would render; markup that merely approximates it fails to match and gets re-rendered, which is the exact reflow this mechanism exists to avoid. Passing markup without `$hydrate` keeps it a placeholder that Vue clears on mount — safe, and no worse than an empty container.

---

## Writing the Server Markup

The initial state has to match what the component renders. Structure is what counts: **element sequence, fragment anchors and text**. Classes, styles and attributes are compared semantically, so class order and style formatting are free.

### Generating it

Vue's SSR output marks a `v-for` with `<!--[-->` / `<!--]-->` and a falsy `v-if` with `<!---->`, because a fragment owns no element of its own and hydration needs to know where it starts and ends. Nobody should transcribe that by hand, so the engine renders the component for you:

```bash
mage-obsidian:island-ssr --component path/to/BuyBox.vue --state ./state.mjs
```

- `--state` is a `.mjs` (or `.json`) with the values the template reads. A `.mjs` can carry the methods the template calls and a `components` map for child components; run it from the Vite harness so its imports resolve.
- `--props` passes the island's props as JSON.

Only the component's `<template>` is used — its `<script setup>` never runs — so this needs no bundler and no browser. Nothing about it ships to a storefront.

### The anchors

Paste the generated markup, replace the values with template variables, and express the anchors with the helpers instead of hardcoding HTML comments:

{% raw %}
```twig
{% apply island_list %}
    {% for option in group.options %}<button …>{{ option.label }}</button>{% endfor %}
{% endapply %}

{% apply island_if(oldPrice) %}<span class="regular">{{ oldPrice }}</span>{% endapply %}
```
{% endraw %}

| Helper | Mirrors | Emits |
|---|---|---|
| `island_list` | `v-for` | `<!--[-->` … `<!--]-->` |
| `island_if(cond)` | `v-if` with no `v-else` | the markup, or `<!---->` |

A `v-if`/`v-else` needs no helper: Vue renders the taken branch with no anchor at all, so a plain {% raw %}`{% if %}`{% endraw %} matches. In `.phtml`, the equivalents are `$block->islandList()` and `$block->islandIf()`.

Indentation is handled for you — `renderVueComponent` strips the whitespace between tags, which Vue's compiler does not expect and which would otherwise fail to hydrate on every island.

---

## How It Works

<ol class="mo-flow">
  <li>Twig <code>render_vue</code></li>
  <li><code>data-mage-island</code> marker</li>
  <li>Page bootstrap</li>
  <li>Mount or hydrate</li>
</ol>

### 1. The marker (server side)

```html
<div data-mage-island
     data-component="/static/.../generated/Vendor_Module/components/NavBar.js"
     data-props="{&quot;title&quot;:&quot;Welcome&quot;}"
     data-strategy="visible"
     data-hydrate>…server markup…</div>
```

| Attribute | Meaning |
|---|---|
| `data-mage-island` | Marks the element so the bootstrap can discover it. |
| `data-component` | URL of the compiled component module to import. |
| `data-props` | Attribute-safe JSON of the props. The browser decodes the entities back to JSON before `JSON.parse`. |
| `data-strategy` | `visible` (lazy), `eager`, `idle`, `interaction` or `section:<name>`; see [Island strategies](#strategies). |
| `data-hydrate` | Present when the contents are the component's initial state, not a placeholder. |

Props are encoded by the `PropsEncoder` service: it `json_encode`s them and entity-escapes `<`, `>`, `&`, `"` and `'` so the value cannot break out of the attribute. An un-encodable value (malformed UTF-8, a resource, `NAN`/`INF`) throws instead of emitting a broken marker.

### 2. The page bootstrap (browser side)

A single module script is injected once per page, just before `</body>`, by the `IslandsRuntime` block. On load it:

1. Queries the document for `[data-mage-island]`. **If there are none, it stops here** — Vue is never imported.
2. Otherwise it hands the markers to the framework's hydration runtime, providing the concrete browser behavior: dynamic component import, app creation, i18n and `v-html-safe` wiring, an `IntersectionObserver` for the `visible` strategy, an idle callback for `idle`, the event listeners of `interaction` and a section watcher for `section:<name>`.
3. When an island is about to mount, `loadIslandRuntime()` imports the Vue runtime, the i18n plugin and the [safe HTML directive](safe-html.md) once, in parallel with the component's own chunk. Every later island reuses them.

Apps are created with `createSSRApp`, so a marker with `data-hydrate` is adopted and one without it is cleared and mounted. Vue picks the path from the container itself, which is why nothing here needs a flag.

Component specifiers normalize `(\.min)?\.js` suffixes automatically so `.js` and `.min.js` URLs resolve to identical component keys. In development mode, if an individual island fails to mount (unknown component key, dynamic import error, or setup exception), `islands.ts` logs a `console.warn` naming the component and failure reason and continues mounting all remaining sibling islands on the page.

### 3. Hydration strategies { #strategies }

The strategy comes from the `$eager` argument of `renderVueComponent()` and the third argument of `render_vue`. A boolean keeps working: `true` is `eager` and `false` is `visible`. Since 4.6 a string names a strategy:

| Strategy | The island mounts… | Use it for |
|---|---|---|
| `eager` | at once, on page load. Its chunks are preloaded. | Above-the-fold components that need Vue to be correct, with server markup to hydrate. |
| `visible` (default) | the first time the marker enters the viewport. | Below-the-fold components. |
| `idle` | when the browser is idle (`requestIdleCallback`, or a short timeout where it is missing). | Something that must be ready soon but is not in the first paint. |
| `interaction` | on the shopper's first pointer, key, focus or input in the marker, which is replayed once the island is up. | A control that is rarely used: a search box, a drawer, an estimator. |
| `section:<name>` | when the marker is visible **and** the customer section `<name>` has content. | A block that only exists for some shoppers: a wishlist or compare sidebar, last ordered items. |

{% raw %}
```twig
{{ render_vue('Acme_Shop::cart/ShippingEstimator', props, 'interaction', estimatorShell) }}
{{ render_vue('Acme_Shop::wishlist/Sidebar', props, 'section:wishlist') }}
```
{% endraw %}

A string that is not one of these is rendered as it is and, at runtime, treated as `visible`; in development the engine warns with the unrecognized name. A `section:` name may contain letters, digits, `_` and `-`.

#### `interaction`

The island stays as the server rendered it, and the page gives the shopper the same controls as before. The first time the pointer enters, a touch starts or focus lands anywhere in the marker, the engine **prefetches** the component and the Vue runtime, so that most of the download is over by the time the shopper commits. A `click`, a `keydown`, an `input` or a focus on a text field is the **activation**: the island mounts, and then the engine puts things back as they were.

- A text field keeps its value, its caret and its selection, and regains focus.
- A click on a plain button or on a `<summary>` is repeated once on the mounted island, or on its equivalent when the DOM was replaced.
- A click on a link, a submit button or a label is left to the browser, which already does the right thing.

So that nothing is lost while Vue loads, the server markup should be usable on its own: a real `<form method="get">` for a search box, or a `<details><summary>` that opens natively. The island adds to it, it does not rescue it.

#### `section:<name>`

The island does nothing until the customer section `<name>` has content: a non-empty `items` list, or a positive `count`, `counter` or `summary_count`. It then waits for the marker to be visible, and mounts. A shopper with no wishlist items downloads nothing for the wishlist sidebar. The section watcher uses the [neutral section store](state.md#without-vue), so it needs no Vue to decide.

#### Mounting from code

A script that opens an island on its own, such as a shell that handles a click and then fills a panel, imports `mountIslandNow` and `prefetchIsland` from `MageObsidian_ModernFrontend::js/island-runtime`. `mountIslandNow(element)` mounts once, returns the same promise to later calls and rejects if the island did not mount. `prefetchIsland(element)` starts the downloads without mounting.

#### What each strategy costs

Only `eager` emits a `modulepreload` for the component's chunks. `visible`, `idle`, `interaction` and `section:<name>` emit none, so the browser spends its first seconds on the page and not on code the shopper may never run. Use `eager` sparingly, and pick the cheapest strategy that is still correct.

Hydration is **idempotent**: the first mount claims the element, so a second observer callback for the same marker is a no-op.

### 4. Lifecycle events

Every island announces itself on the [event bus](events.md), so anything that needs to react to hydration — analytics, a third-party widget, a measurement — does it without patching the bootstrap.

| Event | Payload |
|---|---|
| `island_mount_before` | `{ component, strategy, element }` |
| `island_mount_after` | `+ durationMs` |
| `island_mount_failed` | `+ error` |
| `page_ready` *(sticky)* | `{ url, islands }` — how many markers the bootstrap found |

`durationMs` measures the import and the mount together, which makes it a profiler that needs no build flag and no extension:

```js
events.observe('island_mount_after', ({ component, durationMs }) => {
    if (durationMs > 50) console.warn(component, durationMs);
});
```

A page with no markers still dispatches `page_ready` with `islands: 0`, before the early return that keeps Vue out of the page. And because it is sticky, a snippet that registers *after* the bootstrap ran still receives it — the usual case for a deferred tag manager.

---

## Verifying It

### The drift detector

The server markup restates what the component's `<template>` renders, and nothing stops the two from diverging — worse, a class that only exists on the client is reported by Vue and then dropped, so it fails invisibly. That is what the runtime check is for.

A hydration that matched leaves the DOM untouched: Vue compares `class` as a set and `style` as a map, and a difference there only logs. Anything it cannot adopt goes through `handleMismatch`, which removes the server node and patches the right one in. So the markup having changed **is** the mismatch, exactly, with no fixtures to keep up to date. In a development build the bootstrap snapshots each hydration target, mounts, compares, and reports the first differing byte:

```
[MageObsidian] Island "MageObsidian_Catalog::catalog/ProductForm" hydrated with a mismatch — Vue replaced the server markup.
server: <button class="pdp__swatch pdp__swatch--text">
client: <button class="pdp__swatch">
                       ^ first difference at offset 412
```

A subtree marked with Vue's `data-allow-mismatch` is cut from both sides, so a value the server cannot predict is exempted rather than reported on every page load.

The same pass reports an **eager island that changed size on mount**, which is the shift this whole mechanism exists to prevent. Size is the honest test: an empty container that occupies no space — a drawer, a toast host — moves nothing and is not a defect.

Both are development-only. They are gated on `__MAGE_OBSIDIAN_DEV__`, which the Vite config defines from `NODE_ENV` — **not** `import.meta.env.DEV`, which is false in any `vite build` because Vite always builds in production mode.

### At the command line

**`bin/magento mage-obsidian:frontend:doctor`** reports eager islands that still replace their container, across module templates and theme overrides.

### Do not gate on CLS

A buy box appearing 200 ms after the page paints can score 0.02 — comfortably "good" — while showing a visibly broken page, because the metric weighs the fraction of the viewport that moved. Measure what actually matters: whether any island changes size after the first paint.

---

## Dynamic Fragments & ESI Styles { #dynamic-fragments }

When a feature fetches server-rendered HTML after initial load (AJAX filters, drawer fragments, or live partial refreshes), never assign raw strings to `innerHTML`. Use the runtime's fragment lifecycle primitives (`mage-obsidian/runtime/islands.ts` and `MageObsidian_ModernFrontend::js/islands`):

- **`mountIslands(region: ParentNode = document)`:** discovers and mounts `[data-mage-island]` markers within `region`. Mounted elements are tracked idempotently (via `WeakSet` / mounted sentinel), so calling `mountIslands` repeatedly on the same DOM subtree skips already-mounted islands without duplicating Vue apps or listeners.
- **`swapRegion(target: Element, source: string | DocumentFragment)`:** updates a container safely and atomically:
  1. Parses HTML strings inside an **inert document** (`document.implementation.createHTMLDocument('')`), ensuring scripts never execute and subresources never prefetch during parsing.
  2. Strips all `<script>` elements and `on*` event handler attributes.
  3. Extracts `[data-mage-obsidian-style]` payloads and adopts them via **`createFragmentStyleAdopter()`** using `CSSStyleSheet` / `document.adoptedStyleSheets` keyed by content hash (deduplicated and strict-CSP compliant).
  4. Replaces `target` children atomically and calls `mountIslands(target)`.
- **ESI inline styles (`StyleTag::inline()`):** when Twig's `inline_style()` renders inside an ESI block (such as `primary-nav.twig`), it emits `data-mage-obsidian-style` attributes instead of inline `<style>` tags so the parent page's CSP header stays valid and `createFragmentStyleAdopter()` applies the styles cleanly via CSSOM.

---

## Sharing Logic Across the Engine

The discovery/hydration logic lives in the JS build engine (`mage-obsidian/runtime/islands.ts`) and is fully dependency-injected — no direct reference to the DOM, a bundler, or Vue — so it is unit-tested in Node. The concrete wiring (the actual dynamic `import`, `createSSRApp`, `app.use(i18n)`, and the observer) lives in the module's `web/js/islands.ts`.

---

## Key Notes

- A page with no islands loads no Vue — keep that property in mind when deciding between an island and the [inline Vue pattern](../modules/phtml.md).
- Default to `visible`; reserve `eager` for above-the-fold components, and hydrate those. For a control a shopper may never use, `interaction` is cheaper still, provided its server markup works without the island.
- Props must be JSON-encodable. Pass plain data (scalars, arrays, maps), not objects with resources or non-UTF-8 strings.
- The i18n dictionary is Magento's native per-locale `js-translation.json`, so islands share the same translations as the rest of the storefront.
- A value the server cannot predict (a generated id, a locale-formatted number) can be exempted with Vue's `data-allow-mismatch` rather than chased.
- **Icons must come from the same source on both sides.** `hero_icon()` emits `<svg><use href>`; a component importing `@heroicons/vue` emits an inline `<path>`. They can never match, so a hydrating component uses the engine's `Icon` component instead, which emits the same `<use>` when `base_static_url` shares the page origin. When `base_static_url` lives on a cross-origin CDN host (where browsers block cross-origin SVG `<use href>`), both `ViteResolver` (server) and `Icon.vue` (client) detect the origin difference and fall back symmetrically to same-origin/inline SVG rendering so icons display visibly without hydration mismatches. Pass the classes to `hero_icon`'s fourth argument as well — a class only the client would have set is reported and then dropped, so it would silently never land.

---

## Next Steps

- An island can also be placed from CMS content — by a merchant through a widget, or by hand with the `{% raw %}{{island}}{% endraw %}` directive. See [CMS Content](../features/cms.md).
- See [Using JavaScript and Vue Components in `.phtml` Templates](../modules/phtml.md) for the full `renderVueComponent` reference.
- The same island can be mounted from a `.twig` template via the `render_vue` helper — see the [Twig Engine](../twig.md).
