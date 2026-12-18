---
description: "Protect storefront forms with Cloudflare Turnstile through Magento's ReCaptcha framework using the optional module-cloudflare-turnstile package."
---
# Cloudflare Turnstile

`mage-obsidian/module-cloudflare-turnstile` (`MageObsidian_CloudflareTurnstile`) adds Cloudflare Turnstile as a captcha type (`turnstile`) of Magento's native ReCaptcha framework, rendered by the MageObsidian storefront. It is not a parallel captcha stack: Magento's existing per-form selectors choose it, and the storefront slots, the checkout island and the ajax login enhancer keep working unchanged.

The package is optional and `theme-base` does not require it, so stores that do not use Turnstile never install it.

## Requirements

- MageObsidian 4.6 or later (`module-storefront`, `module-modern-frontend` and `module-modern-frontend-twig`).
- Magento's `Magento_ReCaptchaUi`, `Magento_ReCaptchaFrontendUi`, `Magento_ReCaptchaAdminUi`, `Magento_ReCaptchaValidationApi` and `Magento_ReCaptchaValidation` modules enabled, plus the per-form `Magento_ReCaptcha*` modules you want to protect (`Magento_ReCaptchaCustomer`, `Magento_ReCaptchaContact`, `Magento_ReCaptchaCheckout`, and so on).
- A Turnstile widget in the Cloudflare dashboard whose hostname allowlist contains the storefront host (Managed, Non-Interactive or Invisible mode).

## Install

1. In the Cloudflare dashboard, create a Turnstile widget for your storefront hostname and copy the site key and secret key.
2. Install the package and enable the module:

   ```bash
   composer require mage-obsidian/module-cloudflare-turnstile
   bin/magento module:enable MageObsidian_CloudflareTurnstile
   bin/magento setup:upgrade
   ```

3. Open **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile** and set the site key and secret key at the website scope (the secret key is encrypted at rest), or configure them from the CLI:

   ```bash
   bin/magento config:set --scope=websites --scope-code=base recaptcha_frontend/type_turnstile/public_key 0x4AAAA...
   bin/magento config:sensitive:set --scope=websites --scope-code=base recaptcha_frontend/type_turnstile/private_key 0x4AAAA...
   ```

4. In the **Storefront** group of the same section, choose **Cloudflare Turnstile** in the **Enable for …** selector of each form you want to protect.
5. Regenerate the frontend contract, rebuild your theme and clean the caches:

   ```bash
   bin/magento mage-obsidian:frontend:config --generate
   bin/magento cache:clean config full_page block_html
   ```

!!! warning "Cloudflare test keys are rejected"
    Cloudflare's published dummy test keys always return `example.com` as the verified `hostname` and omit the `action` field on `siteverify`, so [hostname and action validation](#validation) rejects every token they produce. Create a real Turnstile widget for development and staging environments and add those hostnames to the widget's hostname list in Cloudflare.

## Configuration paths { #configuration }

All five settings live under **Stores → Configuration → Security → Google reCAPTCHA Storefront → Cloudflare Turnstile** (also listed in [Configuration paths](../../reference/config-paths.md#cloudflare-turnstile)):

| Path | Admin label | Default | Scope | Meaning |
|---|---|---|---|---|
| `recaptcha_frontend/type_turnstile/public_key` | Turnstile Site Key | — | Website | Public site key rendered into the storefront slot. |
| `recaptcha_frontend/type_turnstile/private_key` | Turnstile Secret Key | — | Website | Secret key stored encrypted via `Encrypted` backend model; never sent to the browser. |
| `recaptcha_frontend/type_turnstile/theme` | Theme | `auto` | Website | Widget color theme: `auto`, `light` or `dark`. |
| `recaptcha_frontend/type_turnstile/size` | Widget Size | `normal` | Website | Widget dimensions: `normal`, `flexible` or `compact`. |
| `recaptcha_frontend/type_turnstile/lang` | Language Code | — | Store View | Forces a widget language code (for example `es` or `pt-br`). Empty follows the visitor's browser. |

## Supported forms and token transport { #forms }

Turnstile works with every storefront form supported by Magento's ReCaptcha modules:

- Customer login (standard form and ajax login), create account, forgot password and account edit.
- Contact form, newsletter subscription, product review, send to a friend and wishlist sharing.
- Checkout place order and cart or checkout coupon codes.

*(PayPal Payflow Pro and resend-confirmation settings have no storefront form; see [Known scope](../../project/known-scope.md).)*

On the browser, `MageObsidian_CloudflareTurnstile::js/turnstile` registers the `turnstile` provider with `MageObsidian_Storefront::js/recaptcha`. The provider script is emitted only on store views where Turnstile is selected for at least one form, and Cloudflare's `api.js` is injected only when a Turnstile slot actually mounts (`turnstile.render()` with explicit rendering and `refresh-expired: auto`).

The widget writes its token into a `g-recaptcha-response` field, so Magento's native form observers read it without custom glue, and the storefront runtime forwards it through the existing channels: the `X-ReCaptcha` HTTP header on REST place-order and coupon requests, and the `g-recaptcha-response` field on ajax login requests.

## Content Security Policy { #csp }

No Cloudflare host is allowlisted globally in advance, and no admin setting accepts extra CSP origins. When a Turnstile widget renders on a block, `TurnstilePolicy` adds `https://challenges.cloudflare.com` to `script-src`, `frame-src` and `connect-src` through Magento's `DynamicCollector`. MageObsidian records those policies with the block and page cache entries and replays them on cache hits (see [Content Security Policy](../features/content-security-policy.md)).

## Hostname, action and fail-closed validation { #validation }

On the server, the UI and validation config providers register under `turnstile` in the `frontend` area and under `frontend_turnstile` in the global scope (for REST, SOAP and GraphQL operations such as placing an order or applying a coupon). `TurnstileValidator` verifies tokens against `https://challenges.cloudflare.com/turnstile/v0/siteverify`:

- **Hostname binding:** after Cloudflare returns `success: true`, the verified `hostname` in the response must match the host of the current store view's secure or unsecure base URL. Tokens issued for any other host fail with `hostname-mismatch`.
- **Action binding:** when the validation belongs to a form, the verified `action` must match that form's normalized key (`FormAction::forForm()`, up to 32 `[A-Za-z0-9_-]` characters such as `customer_login` or `place_order`), which the storefront passes to `turnstile.render()` and mirrors in `data-action`. Tokens solved on one form cannot be replayed on another (`action-mismatch`).
- **Fail-closed on timeout and errors:** `siteverify` uses a 3-second connect timeout, a 5-second total timeout and a 2048-byte maximum token length. A missing token, an unconfigured secret key, a network error or timeout (`connection-failed`), a non-`200` HTTP response (`bad-response`), invalid JSON (`invalid-json`) or a Cloudflare rejection all fail validation. Technical failures and hostname/action mismatches are logged at `error` level in `var/log/system.log` without the secret key or token; expired, missing or duplicate shopper tokens (`missing-input-response`, `invalid-input-response`, `timeout-or-duplicate`) are not logged as errors.

## Admin forms and limits { #limits }

- **Admin panel forms are rejected:** Turnstile is for the storefront only. Selecting **Cloudflare Turnstile** under **Stores → Configuration → Security → Google reCAPTCHA Admin Panel** (`recaptcha_backend`) is blocked on save with an exception naming the affected forms. If `turnstile` reaches `core_config_data` directly (for example via `config:set` or database import), `KeepOutOfAdminPanel` resolves it to `null` ("no captcha") in `adminhtml` so administrators cannot lock themselves out.
- **No numeric score:** Turnstile has no reCAPTCHA v3 score threshold; a failed challenge fails validation directly.
- **GraphQL `recaptchaFormConfig`:** Magento's `recaptchaFormConfig` GraphQL query does not list the `turnstile` type.
