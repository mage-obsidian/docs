{% raw %}
# Passing Data to Islands

An island reads data it did not write: the props a template hands it, the customer-data sections, configuration embedded in the page, the answer of a JSON endpoint. Most of that data comes from Magento's database, and Magento's database adapter returns every column as a string, whatever its type and whatever the interface docblock says. TypeScript types are not checked when the page runs, so a field declared as `number` can hold `"1"` and nothing complains until a comparison quietly fails.

This guide sets one rule for each side of the wire, and shows the decoders in `MageObsidian_ModernFrontend::js/payload` that turn a value as the platform sends it into the type the component compares it with.

---

## What Goes Wrong

Storefront 4.3.2 fixed a bug that blocked every order on the one-page checkout of a store with manual terms and conditions. It needed three things at once:

- the checkout configuration forwarded the agreement rows the core built, without converting them;
- the database delivered each agreement's `mode` as the text `"1"`;
- the checkout read the list with `as Agreement[]` and compared `mode === 1`.

The manual agreement never got its checkbox, so the order went out without it and the server refused it. Each layer looked right on its own, and the unit tests passed because their fixture said `mode: 1`, a value the platform never sends.

---

## The Channels

| Channel | Who builds it | How it reaches the code |
|---|---|---|
| Island props | a ViewModel, encoded by `PropsEncoder` with `json_encode` | `defineProps<…>()`, with no runtime check |
| Customer-data sections | mostly the core: `cart`, `customer`, `wishlist`, `compare-products`… | `customerData.section(name)`, a `Record<string, unknown>` |
| Embedded configuration | ViewModels, in `data-*` attributes or `<script type="application/json">` | `JSON.parse(…)` |
| JSON outside the webapi | controllers such as the ajax login or search suggestions, and cookies the core writes | `response.json()` or a parsed cookie value |

Responses from the REST webapi are the exception. Magento casts each field to the type its service interface declares before it sends the response, so the declared type is the real one and there is nothing to decode.

---

## On the Server: Build Each Field

A ViewModel that builds data for an island converts every field it sends, one by one, and never forwards an array the core built. This is the 4.3.2 fix:

```php
'items' => array_map(
    static fn (array $agreement): array => [
        'agreementId' => (int)($agreement['agreementId'] ?? 0),
        'mode' => (int)($agreement['mode'] ?? 0),
        'content' => (string)($agreement['content'] ?? ''),
        'checkboxText' => (string)($agreement['checkboxText'] ?? ''),
        'contentHeight' => (string)($agreement['contentHeight'] ?? ''),
    ] + $agreement,
    array_values($data['agreements'] ?? [])
),
```

The `+ $agreement` at the end keeps the fields another module added, so a component that overrides the storefront's can still read them.

One payload is exempt: the configuration of each payment method. It belongs to the method's module and the storefront does not know its shape, so it is passed on as it arrives, and the component that reads it decodes the fields it uses.

PHP encodes an empty array as `[]` and an array whose keys are 0, 1, 2… as a JSON array, even when the code means a map. `map()` reads both.

---

## In Tests: Feed What the Platform Sends

Fixtures carry the values the way the platform delivers them:

- ids and quantities as text: `"7"`, `"2.0000"`;
- flags as `"0"` and `"1"`.

The test then expects the converted value. A fixture that already holds the converted value, like `mode: 1`, tests the code against data it never receives. The same goes for a PHP test of a ViewModel: feed it strings and assert the types it returns with `assertSame`.

---

## In TypeScript: Decode Once, Where It Enters

Decode each payload once, in the composable or component that reads it, with a decoder declared next to it. Do not assert it with `as Type`. The TypeScript type comes from the decoder, so the two cannot drift apart.

```ts
import { computed } from 'vue';
import { useCustomerData } from 'MageObsidian_ModernFrontend::js/customer-data';
import { list, shape, text, type Decoded } from 'MageObsidian_ModernFrontend::js/payload';

const compareItem = shape({ id: text(''), name: text(''), product_url: text(''), remove_url: text('') });
const compareSection = shape({ items: list(compareItem), listUrl: text('') });

export type CompareItem = NonNullable<Decoded<typeof compareItem>>;

const customerData = useCustomerData();
const section = computed(() => compareSection(customerData.section('compare-products')));
const items = computed(() => section.value?.items ?? []);
```

The decoder runs inside the same `computed` that reads the section, so it runs again only when the section changes. Embedded configuration works the same way:

```ts
const agreement = shape({ agreementId: int(0), mode: int(0), checkboxText: text(''), content: text('') });

const agreements = list(agreement)(config.agreements?.items);
```

`list(agreement)` drops an entry that is not an object, so a broken row never paints an empty agreement.

- **Ids are text** unless the code does arithmetic with them. Sections send ids as text and props send them as numbers, and `text('')` turns `"7"` and `7` into the same key.
- **Defaults are explicit.** Each factory takes the value to use when the field is missing or does not fit. Keep the one the component already shows when the data is missing.
- **Fields you do not declare survive.** A theme that overrides a component and needs a field another module added decodes the value again with a shape that declares it. A decoded value decodes to itself:

```ts
const region = shape({ region: text('') })(agreement)?.region ?? '';
```

---

## The `js/payload` API { #payload-api }

Each factory returns a decoder, a function that takes any value and never throws.

| Factory | Accepts | Otherwise |
|---|---|---|
| `int(fallback)` | an integer; decimal text whose value is whole, such as `"7"` or `"2.0000"` | `fallback` |
| `num(fallback)` | a finite number; decimal text such as `"19.9900"` | `fallback` |
| `bool(fallback)` | `true`, `1`, `"1"`, `"true"` as on; `false`, `0`, `"0"`, `"false"`, `""` as off | `fallback` |
| `text(fallback)` | text; a finite number, converted to text | `fallback` |
| `list(item)` | an array: decodes each entry and drops the ones that come out `null` | `[]` |
| `map(item)` | an object or an array: decodes each value and drops the ones that come out `null` | `{}` |
| `shape(fields)` | an object that is not an array: a copy with each declared field decoded, and every other field kept | `null` |
| `strictShape(fields)` | an object that is not an array: a new plain object containing **only** the declared, decoded fields (every undeclared key is dropped) | `null` |

Decimal text means digits with an optional minus sign and an optional fraction. `Number()` is not used, because it accepts what the database never sends: `""` and `"  "` become `0`, `"0x1A"` becomes `26` and `"1e3"` becomes `1000`.

The fallback can be of another type. `int(null)` gives `number | null`, and inside `list` or `map` the `null` entries are dropped. `Decoded<typeof decoder>` gives the type a decoder returns.

Use `shape(fields)` for extensible ViewModel or section objects where a child theme override may decode extra fields added by another module. Use `strictShape(fields)` for closed runtime contracts (such as `SiteConfig`) or untrusted client/DOM payloads where undeclared keys must be discarded at the boundary. `shape`, `strictShape` and `map` build new objects and leave the value they were given untouched; a `__proto__` key never mutates `Object.prototype`.

To use the module in a unit test, map `MageObsidian_ModernFrontend::js/payload` in `vitest.config.js` the same way as the other framework modules.

---

## Store Context: `store()` and `resetStore()` { #store-context-store-and-resetstore }

Instead of reading `window.*` globals or reparsing `#mage-obsidian-site-config` by hand, import `store()` from `mage-obsidian/runtime/store.ts`:

```ts
import { store } from 'mage-obsidian/runtime/store.ts';

const context = store();
const baseUrl = context?.baseUrl ?? '/';
const locale = context?.locale ?? 'en_US';
const currencyPattern = context?.currency.pattern ?? '%s';
```

- **Zero `window.*` globals and zero CSP hashes.** `store()` reads `<script id="mage-obsidian-site-config" type="application/json">` directly from the DOM once, validates it with `strictShape()` and memoizes the result in module scope without reading or writing any `window.*` property.
- **Full currency formatting metadata.** Under [`SiteConfig` v2](../../reference/contract.md#siteconfig-v2), `context.currency` provides `{ code, precision, decimalSymbol, groupSymbol, groupLength, pattern }` generated on the server from `Magento\Framework\Locale\FormatInterface::getPriceFormat()`, alongside `baseUrl`, `storeCode`, `locale`, `websiteId`, `storeId`, `cookie` and `noCookiesUrl`.
- **`v1` → `v2` backward compatibility.** If a page during a rolling upgrade still carries a `version: 1` payload (where `currency` is a plain currency code string and `baseUrl`, `storeCode` and `locale` are absent), `store()` normalizes `currency` to `{ code, precision: 2, decimalSymbol: ".", groupSymbol: ",", groupLength: 3, pattern: "%s" }` and defaults `baseUrl`, `storeCode` and `locale` to `""` without throwing.
- **Resetting in tests (`resetStore()`).** Because `store()` memoizes the parsed DOM block, call `resetStore()` whenever a Vitest case replaces `#mage-obsidian-site-config`:

```ts
import { afterEach, expect, it } from 'vitest';
import { resetStore, store } from 'mage-obsidian/runtime/store.ts';

afterEach(() => {
    resetStore();
    document.head.innerHTML = '';
});

it('reads the v2 store context from the DOM', () => {
    document.head.innerHTML = `<script id="mage-obsidian-site-config" type="application/json">${JSON.stringify({
        version: 2,
        cookie: { domain: '', path: '/', lifetime: 3600, secure: true, sameSite: 'lax' },
        websiteId: 1,
        storeId: 2,
        storeCode: 'es',
        baseUrl: 'https://store.example/es/',
        locale: 'es_ES',
        currency: {
            code: 'EUR',
            precision: 2,
            decimalSymbol: ',',
            groupSymbol: '.',
            groupLength: 3,
            pattern: '%s €',
        },
        noCookiesUrl: 'https://store.example/es/cookie/index/noCookies/',
    })}</script>`;

    expect(store()?.currency.code).toBe('EUR');
    expect(store()?.storeCode).toBe('es');
});
```

---

## Formatting Money: `formatCurrency` { #formatting-money }

!!! info "New in 4.5"
    `formatCurrency()` reproduces Magento's price algorithm and reads the format from `store().currency`.

The server formats with `MoneyFormatter`; the browser must print the same text, because a price that changes when an island hydrates is a visible bug. `currency.ts` exports the `PriceFormat` that `store().currency` provides, the complete `FormatInterface::getPriceFormat()` result:

```ts
export interface PriceFormat {
    pattern: string;
    precision: number;
    requiredPrecision: number;
    decimalSymbol: string;
    groupSymbol: string;
    groupLength: number;
    integerRequired: boolean;
}
```

```ts
import { formatCurrency } from 'MageObsidian_Storefront::js/currency';
import { store } from 'mage-obsidian/runtime/store.ts';

formatCurrency(1234.5);
formatCurrency(store()?.currency, -42.5);
formatCurrency('$%s', 12.5);
```

`formatCurrency(formatOrAmount, maybeAmount?)` follows `Magento_Catalog/js/price-utils.js`: it places the minus sign the way the pattern does, rounds to `precision` and `requiredPrecision`, groups the digits by `groupLength` with `groupSymbol`, uses `decimalSymbol` and substitutes the result for `%s` in `pattern`. With a number alone, or a `PriceFormat` object, it uses the store's format. The old string-pattern call, `formatCurrency('$%s', 12.5)`, still works.

### Same output in PHP and JavaScript

Both implementations are tested against one JSON fixture file, shared by `MoneyFormatterParityTest` (PHPUnit) and `currency.test.ts` (Vitest). It covers `USD/en_US`, `EUR/de_DE`, `CLP/es_CL`, `JPY/ja_JP` and `BRL/pt_BR` with `0`, `12.5`, `1234.56`, `1234567.89`, `-42.5` and the rounding edges `12.005` and `999.995`, and the two suites assert byte-for-byte equal strings. If you add a currency or locale to your store, add its rows to the fixture before you trust a price on screen.

---

## What the Storefront's CI Checks

A test in the storefront's CI fails when the result of `JSON.parse(…)`, `response.json()` or `customerData.section(…)` is asserted with `as Type` instead of going through a decoder, and lists each one with its file and line. It ignores `as const`, `as unknown` and assertions on DOM types.

What it does not see:

- **An assertion on a variable.** `const raw = JSON.parse(value);` followed later by `raw as Config` gets past it. Code review covers that case.
- **Code outside the storefront.** The check covers the storefront's own packages. A theme or a third-party module follows this guide on its own.
- **PHP.** The server rule has no automated check; code review applies it.

---

## Key Notes

- **Props are not decoded in TypeScript.** The storefront's ViewModels convert them at the source. A module that renders an island with props built from core data applies the server rule.
- **Overriding a component.** Decoded fields have the type the storefront's own components compare with. A component copied from the storefront keeps working; one that compared the raw value, such as `is_saleable === "1"`, has to compare the decoded one.

---

## Next Steps

- [Vue Islands](islands.md) — how props reach an island.
- [Shared State](state.md) — the customer-data bridge.
- [Rendering HTML Safely](safe-html.md) — the other half of reading values a component did not write.
{% endraw %}
