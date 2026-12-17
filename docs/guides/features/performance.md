{% raw %}
# Performance & native build-config compatibility

**MageObsidian** serves every stylesheet and script through **Vite**, not Magento's legacy Less/RequireJS pipelines. That changes how the native build-configuration flags behave, and it opens one optional optimization worth understanding: the **critical CSS** path.

This page covers both: the opt-in critical-CSS feature, and how Magento's `dev/js/*`, `dev/css/*` and `dev/template/minify_html` flags interact with an Obsidian theme.

---

## Critical CSS (optional)

On an Obsidian theme the only render-blocking resource left in the head is the Vite stylesheet (`style.css`). The critical-CSS path inlines the above-the-fold CSS into the `<head>` and defers that stylesheet, so the first paint no longer waits for it.

It is **off by default** and **opt-in**.

### Reuses the native flag

There is **no MageObsidian-specific config**. The feature reuses Magento's own switch, `dev/css/use_css_critical_path` (off by default). When you turn it on, MageObsidian inlines the critical CSS for the current layout handle and defers the stylesheet.

### The defer is per-page, not global

Magento's native critical-path switch also activates `AsyncCssPlugin`, which rewrites **every** `<link rel="stylesheet">` in the response to an async (`media="print"`) load — globally. On any page that has **no** inlined critical CSS that produces a flash of unstyled content (FOUC).

MageObsidian avoids this:

- It **neutralizes `AsyncCssPlugin` for Obsidian themes only** (legacy and admin themes keep the native behaviour).
- It defers the stylesheet **per page**, in the head template, **coupled to whether critical CSS exists for the active handle**. A page with no critical CSS keeps the stylesheet render-blocking — never deferred without an inline counterpart, so there is never a FOUC.

### Generating the critical CSS

The critical CSS is extracted from the **real rendered page** (so it reflects the actual above-the-fold markup) with [Beasties](https://github.com/danielroe/beasties), by a console command:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle cms_index_index
```

The command renders the URL, extracts the critical subset, rewrites the `@font-face` `url(...)` to an absolute (root-relative) static URL so the self-hosted fonts resolve once inlined in `<head>`, and writes `<theme>/web/critical/<handle>.css` (deployed with the theme's static assets). Note that `mage-obsidian:frontend:critical-css` is guarded by `DevelopmentOnly` and refuses to run when Magento is in `production` mode — extract critical CSS in a development/staging environment and commit the generated files with your theme, or run it before switching deploy mode to `production`.

| Option | Default | Purpose |
|---|---|---|
| `--handle` | `cms_index_index` | Layout handle the critical CSS is for. |
| `--url` | store secure base URL | The page to render. |
| `--store` | default store view | Store to emulate. |
| `--insecure` | off | Skip TLS verification (self-signed dev certs). |
| `--resolve` | — | A curl `host:port:ip` entry, for local setups behind a custom host. |
| `--node` / `--bin` | `node` / shipped bin | Override the Node binary or the extractor script. |

### Which pages to cover — it depends on your traffic

Critical CSS is generated **per layout handle** — one file per handle, and only pages whose handle has a generated file get the inline treatment. It is not a global switch; think of it as a per-entry-page optimization:

- The benefit concentrates on the **first page of a visit, with a cold cache**. From the second page on, `style.css` is already in the browser cache and the render-blocking request costs close to nothing.
- If visitors mostly enter through the home page, the default `cms_index_index` covers most of the win.
- If organic search or ads land visitors **directly on products and categories**, those are first pages too — generate their handles as well:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle catalog_product_view --url https://store.example/a-product.html
bin/magento mage-obsidian:frontend:critical-css --handle catalog_category_view --url https://store.example/a-category.html
```

One granularity caveat: a handle's critical CSS is extracted from **one representative page** and applied to every page sharing that handle (all product pages share `catalog_product_view`). The above-the-fold structure is normally identical across them; anything a specific page needs beyond the extract simply arrives with the deferred stylesheet — correctness is guaranteed, the optimization is partial.

Any handle without a generated file degrades to the render-blocking stylesheet.

The extractor keeps the `:root[data-*]` state rules, such as the appearance switcher, the dark theme and the auth and count prepaint rules. Beasties drops them from the static HTML, so without them the first paint of a page would ignore its state.

### Regenerate on every deploy

`web/generated/critical/` is **build output, not shipped source**: a `composer update` of the theme — or any deploy that replaces it — wipes the generated files. Bake the generation into your deploy pipeline as its **last step**, once the site is already serving the new release (caches flushed, PHP-FPM restarted):

```text
setup:static-content:deploy  →  cache:flush + restart FPM  →  critical-css (per handle)  →  cache:clean full_page
```

Generating earlier extracts the CSS from the *previous* release — or fails outright against a half-deployed site. The final `cache:clean full_page` matters because pages cached before the file existed were rendered with the fallback stub.

`mage-obsidian:frontend:doctor` warns with **Critical CSS freshness** when a file in `web/critical/` is older than the theme's `web/generated/css/style.css`, which is what a build that skipped this step leaves behind. See the [CLI reference](../../reference/cli.md#mage-obsidianfrontenddoctor).

### Read-only infrastructure (Adobe Commerce Cloud)

The generated file is written into the active theme's directory, which is **read-only at runtime** on Adobe Commerce Cloud and similar immutable deployments — while generation needs the live site, which only exists after the build phase. On those platforms, leave `dev/css/use_css_critical_path` off for now: pages stay correct with the render-blocking stylesheet. A runtime-writable storage location (so generation can run in a `post_deploy` hook) is under consideration.

### Enabling it

```bash
bin/magento config:set dev/css/use_css_critical_path 1
bin/magento mage-obsidian:frontend:critical-css --handle cms_index_index
bin/magento cache:flush
```

The flag is scoped per store view. If the generated file is missing or unreadable, the head falls back to a tiny `[v-cloak]` stub and the normal render-blocking stylesheet — the page is always correct.

### When not to use it

Critical CSS is a trade-off: it inlines CSS into every cached page (more HTML) to remove one render-blocking request. If a project does not want it, **leave `dev/css/use_css_critical_path` off** — the stylesheet stays render-blocking, which behind Varnish with gzip/brotli and HTTP/2 already loads in tens of milliseconds. Nothing else needs to change.

---

## Native build-config flags

### JS/CSS merge & minify — inert (and `web/generated/` excluded)

`dev/js/merge_files`, `dev/js/minify_files`, `dev/css/merge_css_files`, `dev/css/minify_files` have **no effect** on an Obsidian theme's asset tags. Those flags act on Magento's `AssetCollection`; MageObsidian emits its CSS and JS straight from Vite output (the importmap, the `<link>`, the `<script type="module">`), which never enters that collection. In addition, `MageObsidian_ModernFrontend` registers `web/generated/` under `dev/js/minify_exclude` so Magento's static-content deploy never re-minifies Vite bundles when `dev/js/minify_files` is enabled for legacy themes.

### HTML minification — disabled globally for Obsidian themes

`dev/template/minify_html` is **turned off for Obsidian themes** via `MinifyHtmlThemePlugin` wired in **global** `etc/di.xml` (admin and legacy themes still minify, while Obsidian/Twig templates stay protected across storefront requests, `crontab`, queue consumers, and transactional emails). Two reasons:

- In production, with neither `force_html_minification` nor SCD-on-demand set, Magento returns the path to a pre-generated `.min` template **without creating it**; that file never exists for the Vite/Twig pipeline (and corrupts `@parent` resolution in background areas if left unscoped), so the include would fail with HTTP 500.
- The regex minifier can corrupt the inline JSON the runtime emits — island `data-props`, `SiteConfig` v2, the importmap, JSON-LD — which is risky for no real gain (Varnish + gzip/brotli already collapse whitespace; the post-compression delta is ~1–3%).

You can leave the flag on globally; the storefront and queued Obsidian emails are unaffected.

---

## Runtime network & DOM efficiency

- **Zero cold `customer/section/load` requests:** when a visitor has no `private_content_version` cookie (and no module declares `requiredSections`), both head prefetch and `hydrate()` skip `GET customer/section/load` completely. On the server, an `afterCheck` plugin on `SessionStartChecker` ensures any cookieless `GET`/`HEAD customer/section/load` returns without opening a PHP session; see [Shared State](../vue/state.md).
- **Zero-reflow fragment swaps & CSSOM style adoption:** dynamic HTML updates (catalog filter/pagination fragments and ESI blocks) run through `swapRegion(target, source)` and `createFragmentStyleAdopter()`, parsing markup in an inert document, adopting `[data-mage-obsidian-style]` payloads via `CSSStyleSheet` (`document.adoptedStyleSheets`), and mounting new markers idempotently via `mountIslands(target)`; see [Vue Islands](../vue/islands.md#dynamic-fragments).
- **Listing swaps show progress and move the cards:** a filter, sort or pagination swap on a listing raises the top progress bar until the request settles, and overlapping swaps keep it on until the last one ends. Cards that stay on the page slide to their new place with a non-blocking Web Animations FLIP, and new cards fade in. The swap never waits for these animations, and under `prefers-reduced-motion` the cards are swapped without motion.
- **Header first paint:** the native header adopts its navigation styles before the first paint, paints its count badges from the prepaint values and, where the browser supports it, holds the first render until its end anchor. See [First paint](../themes/components.md#header-first-paint).
- **Duplicate module script tags are removed:** since 4.6.2 the assembled HTML response drops repeated empty external `<script type="module" src="...">` tags. Inline scripts, `<template>` contents and ESI fragments are left untouched.
- **Pre-importmap `head.critical` slot:** `theme-base` renders `$block->getChildHtml('head.critical')` strictly before `<script type="importmap">` so early RUM/APM instrumentation (such as New Relic Browser) initializes without blocking or delaying module specifier resolution.

## Varnish and the back/forward cache

Magento's generated VCL ends every non-static response with

```vcl
set resp.http.Cache-Control = "no-store, no-cache, must-revalidate, max-age=0";
```

whatever the application sent. `no-store` is the one directive Chrome reads as
"you may not keep this page", so behind Varnish the **back/forward cache is off
for the whole storefront**: every Back is a fresh document instead of the page
the shopper left, scroll position and all.

Nothing is broken without it. An Obsidian storefront renders its islands from
markup the server already sent, so a page arrives finished whether it comes from
the back/forward cache, from Varnish or from PHP — the end-to-end suite asserts
exactly that, and it passes with the stock VCL. What the header costs is the
*instant* Back, not a correct one.

Turning it back on is a change to the VCL, which belongs to whoever runs the
edge, not to this package. Two lines:

```vcl
sub vcl_deliver {
    # Not letting browser to cache non-static files.
    if (resp.http.Cache-Control !~ "private" && req.url !~ "^/(pub/)?(media|static)/") {
        set resp.http.Pragma = "no-cache";
        set resp.http.Expires = "-1";
        if (obj.uncacheable) {
            set resp.http.Cache-Control = "no-store, no-cache, must-revalidate, max-age=0";
        } else {
            set resp.http.Cache-Control = "no-cache, must-revalidate, max-age=0";
        }
    }
```

`obj.uncacheable` is already read a few lines above in Magento's own template, so
this adds no new concept. A page Varnish cached is by definition the same for
every visitor, so it holds nothing that `no-store` protects; the cart, the
checkout, the account and `customer/section/load` stay `no-store` because they
are uncacheable and take the first branch. The browser still revalidates before
reusing anything — `no-cache` forbids serving it without asking.

Regenerate and reload after changing it:

```bash
bin/magento varnish:vcl:generate --backend-host=<host> --backend-port=<port> --export-version=7 --output-file=/etc/varnish/default.vcl
```

### The `/checkout` bypass

The same template refuses to cache anything under `/checkout`:

```vcl
if (req.url ~ "/customer" || req.url ~ "/checkout") {
    return (pass);
}
```

MageObsidian's checkout is a **cacheable shell** with its private half loaded
from customer-data, so this line silently throws that away — the page is rebuilt
by PHP on every view. Dropping `|| req.url ~ "/checkout"` restores it. The cart
and the success page are not cached either way: they answer with `no-store`
themselves and Varnish passes them on that basis, which is the check that
actually protects a shopper.

---

## Edge cache capabilities and request boundaries { #edge-cache-and-boundaries }

### Vendor-neutral `EdgeCacheCapabilitiesInterface`

Core packages check edge cache capabilities exclusively through `MageObsidian\ModernFrontend\Api\EdgeCacheCapabilitiesInterface`, whose six boolean methods answer whether an edge cache is configured (`isEdgeCacheConfigured()`) and active (`isEdgeCacheActive()`), whether the built-in cache is configured (`isBuiltinCacheConfigured()`), whether the edge handles `Vary` (`handlesVaryAtEdge()`), and whether it supports ESI (`supportsEsi()`) and tag purge (`supportsTagPurge()`). Core ships built-in and Varnish implementations with **zero Fastly class names or constants in core**; stores using Fastly or another CDN plug in an adapter implementing `EdgeCacheCapabilitiesInterface`.

### Cache safety across endpoints and Speculation Rules

- **Search JSON fragments (`module-search`):** emit explicit `Vary` headers aligned with store, currency, customer-group (`X-Magento-Vary`), and fragment differentiation so edge or browser caches never mix responses across store views or customer segments.
- **Recently viewed/compared cards (`/mageobsidian-catalog/recent/cards`):** omits unvaried browser `Cache-Control: public, max-age` on HTML containing customer-group- and currency-dependent prices.
- **CMS delta stylesheet (`/mage-obsidian/cms/css`):** marked `NotCacheable` for Full Page Cache / Varnish (avoiding `X-Magento-Vary` corruption and stale cross-store CSS) while revalidating browsers conditionally via `ETag`.
- **ESI switchers (`CurrencySwitcher`, `StoreSwitcher`, `switcher.ts`):** compute `uenc` client-side from `window.location.href` rather than embedding one request's `uenc` inside shared ESI HTML.
- **Speculation Rules hard exclusions:** `SpeculationRules` always enforces fixed non-overridable exclusions for state-mutating and auth routes (`directory/currency/switch`, `stores/store/switch`, `customer/account/logout`, `customer/account/logoutSuccess`, and `checkout/*`), preventing speculative prefetch or prerender from flipping currency/store views or logging out a shopper regardless of admin configuration.
- **Staging, cache tags, dimensions, and request boundaries:**
  - `MenuTree` honors `BlockCacheGuard` so Content Staging previews and non-cacheable states are never persisted into the navigation block cache.
  - Web App Manifest responses carry Magento cache identity tags, and `PageBuilder\ImageDimensions` caches probed image dimensions in Magento cache.
  - `etc/webrestrictions.xml` covers MageObsidian endpoints under Magento Website Restrictions; `RequireJsonContentType` runs strictly after `StoreProcessor` in `etc/graphql/di.xml` so `Store` HTTP headers resolve before content-type enforcement (`HTTP 415`); storefront shell gating routes consistently through `passesPath`; and legacy Luma `extra_actions` HTML is stripped from the `cart` section.

---

## Catalog query budgets { #catalog-query-budgets }

!!! info "New in 4.5"
    Four catalog paths that used to grow with the size of the data now have a fixed cost.

- **Wishlist section.** `WishlistSection` no longer hydrates every wishlist item. It runs a light query (`wishlist_item_id`, `product_id`) over `wishlist_item` joined to the product, limited to the wishlist's shared store IDs and to products visible in catalog or search. The private section carries `ids` (the product IDs), `itemIds` (a map `product_id => wishlist_item_id`), `saved` (kept for compatibility) and a `count` that matches the filtered set. The cost does not depend on how many items the wishlist holds.
- **Product reviews.** `ProductReviews` paginates in the collection (`setPageSize` and `setCurPage`) and loads the votes of the reviews on the current page only. The average and the total come from Magento's aggregated review summary, not from iterating every review. Page links are plain `<a href>` with `?review_page=N`, so paging works without JavaScript.
- **Category landing.** `CategoryLanding::getItems()` runs at most **two queries**, however many subcategories there are: the active subcategories included in the menu, ordered by position, and one aggregated query over the visible, salable products of the current website that returns the product count and a representative image per subcategory. The result is cached per store, category and customer group, tagged `Category::CACHE_TAG_<id>` and `Product::CACHE_TAG_<id>` of the representative product, so a catalog change invalidates it.
- **Search fragments.** `MageObsidian\Search\Api\Fragment\SectionGateInterface` decides whether a fragment section may be built:

```php
interface SectionGateInterface
{
    public function isAllowed(string $sectionName, RequestInterface $request): bool;
}
```

Gates are injected as a pool into `SectionPool` and `Renderer`. The gate for the listing section denies it when the current category has `display_mode = PAGE` (`Category::DM_PAGE`), so the JSON fragment of a static-block category returns no listing and runs no product collection query. A module that needs the same rule for its own section registers a gate in that pool.

{% endraw %}

---

## Speculation by surface { #speculation-surface }

!!! info "New in 4.6"
    The speculation rules are no longer one rule for the whole page. A category or search page can prepare its first product cards sooner, and a store can opt into rendering the product page behind the scenes.

Speculative loading (`mage_obsidian/speculation/*`, see [Configuration paths](../../reference/config-paths.md#speculative-loading)) still emits one base rule, with your mode and eagerness, for every internal link. On a listing page (a category or a search result) it can add rules for the product cards, and all of them share the same exclusions: your excluded paths, extensions and selectors and the fixed exclusions for state-changing routes. The card rules also skip any link with a `#` fragment.

| Setting | Path | Default | Effect on a listing page |
|---|---|---|---|
| Listing Cards Loaded Early | `mage_obsidian/speculation/listing_eager_cards` | `2` | The first N product cards, from `0` (off) to `4`, are **prefetched** as soon as the browser allows, without waiting for a hover. |
| Prerender Products From Listings | `mage_obsidian/speculation/product_prerender` | `0` | A product page is **prerendered** with `moderate` eagerness, that is, when the visitor is about to open it. Ignored when the base mode is already `prerender`. |

Both settings need speculative loading to be enabled, and neither changes a page that is not a listing.

**What it costs.** A prefetch fetches a document that is probably cacheable. A prerender runs the page: one uncacheable `customer/section/load`, its scripts and the images in its viewport, for a page the visitor may never open. That is why `product_prerender` is off by default; turn it on for a store with a warm full-page cache, watch the origin load, and lower `listing_eager_cards` if the extra prefetches are not paying back.

**What the page does while it is prepared.** A prerendered page waits for activation before it starts the work that only makes sense for a page being viewed: the analytics DOM markers (`view_item_list`, `select_item`) and the report beacons that count a product view are held until the visitor actually arrives. Real-visitor metrics report such a visit with `navigation: "prerender"`; see [Real visitor metrics](analytics.md#web-vitals).

### A prepared page that has gone stale

A prefetched or prerendered page was built for the visitor's context at that moment. If the context changes before it is opened, for example the currency or the store view, the prepared copy would show the old one.

When a response sets a new context (the `X-Magento-Vary` cookie differs from the one the request carried) and the response is not publicly cacheable, the storefront adds `Clear-Site-Data: "prefetchCache", "prerenderCache"`. The browser then discards what it had prepared, and the next navigation fetches a fresh page. It applies only on stores with speculative loading enabled and a MageObsidian theme, and never on a public, cacheable response, so it does not interfere with Varnish or the built-in full-page cache.

---

## Vue only when it is needed { #vue-on-demand }

!!! info "New in 4.6"
    Several pieces that used to mount a Vue island on every page now render as plain HTML and load Vue only when the visitor uses them.

Three changes combine, and each can be adopted on its own:

1. **Islands wait for a reason to mount.** Besides `eager` and `visible`, an island can be `idle`, wait for an `interaction`, or wait for a customer section to have content (`section:<name>`). The Vue runtime is loaded by the first island that actually mounts. See [Island strategies](../vue/islands.md#strategies).
2. **Private data does not need Vue.** Counters and names read customer sections through a neutral store, so the header can show a cart count without Pinia. See [Reading sections without Vue](../vue/state.md#without-vue).
3. **The header does not need Vue.** With `header_mode` set to `native`, navigation, account menu, mobile menu and counters are HTML, popovers and two small scripts; the mini-cart is a `<dialog>` whose lines are filled by an island mounted on first interaction; the search panel and the toast host also load on interaction or on the first notice. See [The native header](../themes/components.md#native-header).

On the product listing, the three side islands (compare, wishlist and last ordered items) mount only when their section has content, and the cart's shipping estimator mounts on interaction, with its summary already in the HTML.

The practical result is that a page whose islands are all deferred downloads no Vue and no Pinia until the visitor uses one of them. A page that still has an `eager` or `visible` island, such as a buy box, loads Vue for it as before. How much that saves depends on the theme, the store's own islands and the network, so measure your pages with the real-visitor metrics above or with Lighthouse rather than assuming a figure. The measurements for 4.6.0 are in the [changelog](../../project/changelog.md#4-6-0).

!!! tip "Keep your own islands off the critical path"
    If you add an island to a page, give it the cheapest strategy that is still correct, and render server markup that already works. See the cost of each strategy in [Island strategies](../vue/islands.md#strategies).
