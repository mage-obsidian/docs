# {{ config.extra.theme_name }}

**{{ config.extra.theme_name }}** is the reference storefront theme built entirely with
**{{ config.extra.components_name }}**. It replaces Magento's Luma frontend with a modern stack —
**Twig** templates, **Vite**, **TailwindCSS 4**, and lazy-hydrated **Vue islands** — while keeping
Magento's native layouts, blocks, and view models. It is already functional and covers the same
ground as Luma (catalog, checkout, customer, search, cart, wishlist, compare, reviews, and sales).

[:material-open-in-new: See OBSIDIAN live]({{ config.extra.demo_url }}){ .md-button .md-button--primary target=_blank rel=noopener }

This page is a practical guide to **using and extending** the theme. For the underlying mechanism
shared by every compatible theme, see [Compatibility Themes](build.md).

!!! warning "Compatibility"

    - ✅ **Magento Open Source 2.4.7+** — supported today.
    - ✅ **Mage-OS 2.4.7 to 2.4.9** — passed the compatibility matrix on 2026-10-06.
    - 🧪 **Adobe Commerce 2.4.9** — the full end-to-end suite runs on it (659 tests passed on 2026-10-13, every failure with a known cause), but it is not in the compatibility matrix; Cloud, payment gateways and Commerce-only features are unverified.

---

## Architecture: two layers

The theme ships as two stacked themes so design is cleanly separated from plumbing:

<div class="grid cards" markdown>

-   :material-cube-outline:{ .lg .middle } __`MageObsidian/theme-base`__

    ---

    The neutral, technical foundation: build wiring and structural templates, **without** any
    design tokens. This is the parent you usually inherit from when starting a brand-new look.

    Package: `mage-obsidian/theme-base`

    [:material-github: View source]({{ config.extra.gh_theme_base_url }}){ .md-button }

-   :material-palette-swatch:{ .lg .middle } __`MageObsidian/default`__

    ---

    The **OBSIDIAN** skin: design tokens, styled Twig templates, and a replaceable apparel demo
    layer. Inherit from it when you want to keep OBSIDIAN and tweak; replace its tokens to rebrand.

    Package: `mage-obsidian/theme-default`

    [:material-github: View source]({{ config.extra.gh_theme_default_url }}){ .md-button }

</div>

The storefront logic — view models, legacy-layout neutralization, and shared Vue islands — lives in
the **[`module-storefront` package]({{ config.extra.gh_storefront_url }})** of the storefront monorepo, pulled
in automatically by `theme-base`.

Inheritance is declared with Magento's native `theme.xml`:

```xml
<theme xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
       xsi:noNamespaceSchemaLocation="urn:magento:framework:Config/etc/theme.xsd">
    <title>MageObsidian — Default (Obsidian)</title>
    <parent>MageObsidian/theme-base</parent>
</theme>
```

A theme directory looks like this:

```text
app/design/frontend/MageObsidian/default/
├── theme.xml                         # title + parent
├── registration.php
├── etc/
│   └── mage_obsidian_compatibility.xml   # opt-in to the MageObsidian build
├── web/
│   ├── theme.config.js               # build options (ESM)
│   ├── css/
│   │   └── theme.source.css          # @theme design tokens + global styles
│   └── generated/                    # Vite build output (do not edit)
└── Magento_Theme/                    # per-module Twig overrides
    └── templates/
        └── html/
            ├── header.twig
            └── footer.twig
```

---

## Install & activate

1. Require the theme with Composer. `mage-obsidian/theme-default` pulls in `theme-base`, the
   modern-frontend engine, and the full storefront module stack (Luma-level parity) automatically:

    ```bash
    composer require mage-obsidian/theme-default
    bin/magento setup:upgrade
    ```

2. Select it in the Admin under **Stores → Configuration → General → Design → Design Theme**
   (or via `bin/magento config:set`), then apply it to your store view.
3. Regenerate the PHP ↔ JS contract so the build engine sees the theme:

    ```bash
    bin/magento mage-obsidian:frontend:config --generate
    ```

4. Build the frontend assets to disk:

    ```bash
    mage-obsidian:build-themes --theme <theme>   # omit --theme to build all
    ```

See [Installation](../../getting-started/installation.md) for first-time setup.

---

## Develop with live reload (HMR)

For day-to-day work, run the Vite dev server so edits to `.vue`, CSS, and Twig hot-reload in the
browser. Enable HMR and wire nginx once, then start the server per session:

```bash
bin/magento deploy:mode:set developer
bin/magento mage-obsidian:frontend:hmr --enable                # once: HMR is a developer-mode flag
bin/magento mage-obsidian:frontend:dev --print-nginx           # once: paste the snippet into your nginx server block
bin/magento mage-obsidian:frontend:dev --start --theme=Vendor/theme   # per session
```

The nginx snippet proxies `/static` requests to the Vite dev server — host and port come from your
config, you don't hand-pick them. HMR is ignored in production mode. Full walkthrough and
troubleshooting in [HMR Configuration](../features/hmr.md) and
[Development Workflow](../../getting-started/development.md).

---

## Deploy to production

MageObsidian hooks into Magento's standard static-content deploy, so there is no separate build step. See [Deploy to production](../../getting-started/deploy.md).

---

## Re-theme it: design tokens

Re-skinning OBSIDIAN is **CSS-first**: every color, font, radius, and easing lives in the
`@theme` block of `web/css/theme.source.css`. Change these tokens and the whole theme follows —
no JavaScript config involved.

```css
@import "tailwindcss";

@theme {
  /* — Obsidian: vitreous near-black, cool violet undertone — */
  --color-obsidian-950: #08070b;
  --color-obsidian-900: #0d0c12;
  --color-obsidian-800: #16151d;

  /* — Alabaster: cool mineral light base (not warm cream) — */
  --color-alabaster-deep: #e9e7ee;
  --color-alabaster: #eceaf0;
  --color-alabaster-raised: #f6f5f8;
  --color-paper: #ffffff;

  /* — Ink (text) + restrained functional accents — */
  --color-ink: #141319;
  --color-accent: #2f6e66;
  --color-sale: #9a5b3f;

  /* — Typography — */
  --font-display: "Bodoni Moda", Georgia, serif;
  --font-body: "Hanken Grotesk", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;

  /* — Sharpened conchoidal edge + signature easing — */
  --radius-edge: 2px;
  --ease-obsidian: cubic-bezier(0.22, 0.61, 0.36, 1);
}
```

`theme-default` 4.6.2 ships the Bodoni Moda and JetBrains Mono font files subsetted to the 400–700 weight axis and to the Latin characters of the English and Spanish sites, which takes them from 45.41 KiB to 34.65 KiB (−23.7 %).

Templates consume these as Tailwind utilities (`font-display`, `text-ink`, `bg-alabaster`,
`rounded-edge`, …), so editing a token re-flows every screen at once.

!!! tip "Don't edit `default` in place"

    To rebrand, create your own child theme (below) and override only the tokens you need. That
    keeps your changes upgrade-safe. For the full set of CSS options and module-CSS exclusion, see
    [CSS Configuration](css.md).

---

## Light and dark appearance

OBSIDIAN can offer the shopper a **light**, **automatic** or **dark** storefront. It ships
**turned off**: a dark storefront is a brand decision, and catalogue photography on a white
background looks very different against a dark page. Check yours before you enable it.

=== "CLI"

    ```bash
    bin/magento config:set mage_obsidian/appearance/enabled 1
    bin/magento cache:flush
    ```

=== "Admin"

    **Stores → Configuration → MageObsidian → Frontend → Appearance → Enable the Appearance
    Selector**

Enabled, a three-state control appears in the header — sun, monitor, moon — with the automatic
state in the middle. Automatic follows the operating system and keeps following it if the shopper
changes it mid-visit. The choice lives in `localStorage`, never in a cookie.

### It never varies the served document

The appearance is decided in the browser, after the HTML has been delivered. **Two shoppers with
opposite appearances receive the same bytes**, so a page stays as cacheable as it was: no
`X-Magento-Vary`, no duplicated Varnish entries, no `Vary` header of its own.

A small inline script in the `<head>` — emitted through Magento's `SecureHtmlRenderer`, so it
carries the CSP nonce — reads the stored choice and stamps `data-theme` on `<html>` before the
first paint. The appearance tokens are inlined next to it, so the first frame is already correct
even while the deferred stylesheet is still in flight.

!!! warning "The automatic state needs JavaScript"

    The script is what translates the system preference into an appearance. With scripts disabled
    the storefront stays light. That is also what makes the off switch absolute: no script, no
    `data-theme`, no dark appearance.

### The dark palette

The dark appearance **redefines the same tokens** rather than introducing new ones, so every
template that already reads `text-ink` or `bg-alabaster` follows along untouched. The palette lives
in its own file, `web/css/appearance.css`:

```css
:root {
  --dark-page: #08070b;
  --dark-surface: #1a1922;
  --dark-surface-raised: #211f2a;
  --dark-text: #ecebf0;
  --dark-accent: #45a195;
}

:root[data-theme="dark"] {
  --color-page: var(--dark-page);
  --color-alabaster-deep: var(--dark-surface-raised);
  --color-alabaster: var(--dark-surface);
  --color-alabaster-raised: var(--dark-surface-raised);
  --color-ink: var(--dark-text);
  --color-accent: var(--dark-accent);

  color-scheme: dark;
}
```

The indirection is deliberate. Token names describe the **light** appearance — `--color-ink` means
"dark ink", `--color-alabaster` means "pale stone" — so in the dark appearance their values say the
opposite of their names. Assigning them from role variables (`--dark-text`, `--dark-surface`) is
what keeps that readable instead of looking like a mistake.

To rebrand the dark appearance, override the role variables in your child theme; you never need to
touch the mapping.

!!! tip "Two things to check on a dark storefront"

    **Product photography.** Catalogue images with white backgrounds become bright rectangles on a
    dark page. No token fixes this — decide whether to mitigate it or accept it, with the grid in
    front of you.

    **Surface separation.** Contrast ratio is a text-legibility metric and compresses between dark
    surfaces: two surfaces a shopper distinguishes easily can measure 1.1:1. Compare perceptual
    lightness (CIELAB `L*`) instead — OBSIDIAN keeps adjacent surfaces at least 7 `L*` apart, the
    same separation its light palette already uses.

---

## Build your own theme on top

Create a theme under `app/design/frontend/Vendor/Custom/` and inherit from `theme-base` (clean
slate) or `default` (keep OBSIDIAN and tweak):

!!! tip "`theme-base` or `default`?"

    Inherit from **`default`** when OBSIDIAN is close to what you want — retheme its tokens and
    override a few templates. It's the fastest path and you keep the styled, parity-complete
    storefront. Start from **`theme-base`** only when you want a clean slate and will design every
    surface from zero.

1. **`registration.php`** and **`theme.xml`** with the parent of your choice:

    ```xml
    <theme xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
           xsi:noNamespaceSchemaLocation="urn:magento:framework:Config/etc/theme.xsd">
        <title>Acme — Storefront</title>
        <parent>MageObsidian/theme-base</parent>
    </theme>
    ```

2. **Opt in** to the MageObsidian build with `etc/mage_obsidian_compatibility.xml`:

    ```xml
    <?xml version="1.0"?>
    <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_theme_compatibility.xsd">
        <features>
            <compatibility>true</compatibility>
        </features>
    </config>
    ```

3. **`web/theme.config.js`** — build options (ESM). Tokens go in CSS, not here:

    ```javascript
    export default {
        includeCssSourceFromParentThemes: true,
        ignoredCssFromModules: [],
        exposeNpmPackages: [
            { package: 'pinia', exposePath: 'pinia' },
        ],
    }
    ```

4. **`web/css/theme.source.css`** — your `@theme` tokens (and any overrides).

Then run `--generate` and `mage-obsidian:build-themes` again. Full reference:
[Compatibility Configuration](build.md) and
[Theme Configuration](configuration.md).

---

## Override templates (Twig)

Templates live at `<Vendor>_<Module>/templates/**/*.twig`. To override one, recreate the same path
in your theme — Magento's fallback resolves the most specific version. For example, the page title:

{% raw %}
```twig
{# Page heading (<h1>). `block` is Magento\Theme\Block\Html\Title. #}
{% set heading = block.getPageHeading() %}
{% if heading|trim %}
<div class="page-title-wrapper mb-6{{ block.getCssClass() ? ' ' ~ block.getCssClass() }}">
    <h1 class="page-title font-display text-3xl leading-tight tracking-[0.01em] text-ink md:text-4xl">
        <span class="base" data-ui-id="page-title-wrapper" {{ block.getAddBaseAttribute()|raw }}>{{ heading }}</span>
    </h1>
    {{ child_html() }}
</div>
{% endif %}
```
{% endraw %}

Notice the design tokens surfacing as utility classes (`font-display`, `text-ink`). For the Twig
runtime, helpers, and filters, see [Twig Engine](../twig.md) and
[Helpers & Filters](../../reference/twig.md).

---

## Vue islands & JavaScript

The `default` theme mounts interactive **Vue islands** for the dynamic bits — product forms, the
cart, the checkout, search suggestions, the mini-cart lines and toasts — each hydrated lazily so the
page stays fast. Since 4.6 the header itself is not one of them: with `header_mode` on `native`,
navigation, account menu, mobile menu, store switcher and counters are HTML with two small scripts, and
the mini-cart, the search panel and the toast host load Vue on first use. See
[The native header](components.md#native-header). You extend the theme by adding or overriding components and
exposing the NPM packages you need (Pinia is exposed out of the box).

- Add components and scripts under `web/` — see
  [Creating Scripts and Components](components.md).
- Learn how islands are mounted in
  [Vue Islands](../vue/islands.md).

---

## Header, footer and feature gates { #gates }

!!! info "New in 4.5"
    The `default` theme asks the storefront whether a feature exists instead of assuming it.

- **Feature gates.** `header.twig`, `mobile-menu.twig`, the product cards and the account forms call `feature('wishlist')`, `feature('compare')`, `feature('registration')` and the other keys, so a link never points to a module that is disabled or switched off in configuration. See [Extension points](../modules/extension-points.md#feature-availability).
- **Footer "More" column.** Links and lists that other modules contribute to the column (rendered with `getChildHtmlWithExclusions`) get the theme's stacked layout (`flex flex-col gap-2`), the footer text colors (`text-on-obsidian-soft`, `hover:text-on-obsidian`), the same font size as the other columns and a visible `:focus-visible` outline, so a contributed link looks native.
- **Header mode.** `mage_obsidian/storefront/header_mode` chooses between the native header (4.6) and the Vue islands header (4.5, kept for the whole 4.x line). The templates keep both, so a child theme that overrides one of them stays in charge of its own markup. See [The native header](components.md#native-header) and [Configuration paths](../../reference/config-paths.md#storefront).
- **Mini-cart footer.** The drawer renders the contributions registered in `footer`; see [Mini-cart footer](../modules/extension-points.md#mini-cart-footer).
- **Account trigger.** The header reserves the trigger's box for both authentication states, so signing in or out does not move the page; see [Accessibility behavior to keep](components.md#accessibility).

---

## What's included (Luma parity)

The theme covers the same storefront surface as Luma, rebuilt in Twig + Vue:

- **Chrome:** header, footer, navigation, mobile menu, store/currency switcher.
- **Catalog:** category listing, layered navigation, product detail page, swatches.
- **Purchase:** cart, checkout, instant purchase, gift messages, multishipping.
- **Account:** customer login & account, wishlist, compare, reviews, sales/orders.
- **Search:** quick search with autocomplete.

---

## Next steps

<div class="grid cards" markdown>

-   :material-puzzle-outline:{ .lg .middle } __Compatibility Themes__

    ---

    The full mechanism behind compatible themes: compatibility, CSS, config, and components.

    [:octicons-arrow-right-24: Overview](build.md)

-   :material-leaf:{ .lg .middle } __Twig Engine__

    ---

    Write and override templates in Twig, with helpers and filters.

    [:octicons-arrow-right-24: Explore Twig](../twig.md)

-   :material-rocket-launch:{ .lg .middle } __Getting started__

    ---

    Install the components and build a theme from scratch.

    [:octicons-arrow-right-24: Requirements](../../getting-started/requirements.md)

</div>
