---
description: "Offer in-store pickup in the MageObsidian checkout with the optional module-inventory-in-store-pickup package, and add your own carrier renderer."
---
# In-store pickup

`mage-obsidian/module-inventory-in-store-pickup` adds Magento's in-store pickup (Multi-Source Inventory) to the checkout: a choice between shipping to an address and picking up in a store, and a finder for the pickup location. It is optional and `theme-base` does not require it, so a store without MSI never installs it.

## Install

```bash
composer require mage-obsidian/module-inventory-in-store-pickup
bin/magento setup:upgrade
bin/magento mage-obsidian:frontend:config --generate
```

Then rebuild the theme. The package needs the MSI pickup modules (`Magento_InventoryInStorePickupApi` and `Magento_InventoryInStorePickupShippingApi`).

## What the shopper sees

Pickup appears only when the **In-Store Pickup Delivery** carrier is active (`carriers/instore/active`) and the cart can be served from at least one pickup location.

- The shipping step offers **Ship to my address** and **Pick up in store**.
- Choosing pickup shows a search box for a postal code or a city, and lists the pickup locations that can serve every product in the cart. The shopper does not have to fill in a personal address first.
- Choosing a location sets it as the shipping destination. The billing address is the shopper's own, entered separately, and the order is placed with the location's `pickup_location_code`.
- With the carrier inactive, or when no location can serve the cart, the checkout looks as if the package was not installed.

The search uses the core endpoint `GET /V1/inventory/in-store-pickup/pickup-locations/` (see [the search request](#search-request)). Searching by postal code or city needs a geocoder: set `cataloginventory/source_selection_distance_based/provider` to `offline` and import the geonames of your country (`bin/magento inventory-geonames:import`), or configure the Google provider with a key. Without one the endpoint answers with no location for an area search.

## The search request { #search-request }

!!! info "Changed in 4.5"
    Before 4.5 the package sent a `POST` with a JSON body, which the Magento endpoint does not accept, so the search failed against a real MSI install. It now sends the `GET` that Magento defines.

`findPickupLocations()` in `pickup-locations.ts` builds the query string in the style of the Magento Web API:

| Parameter | Content |
|---|---|
| `searchRequest[scopeCode]` | The website scope. |
| `searchRequest[pageSize]` | `50`. |
| `searchRequest[area][radius]` | The search radius. |
| `searchRequest[area][searchTerm]` | The postal code or city the shopper typed. |
| `searchRequest[extensionAttributes][productsInfo][i][sku]` | One entry per product in the cart. |

`PAGE_SIZE` is `50` in both `InStorePickupRenderer.php` and `pickup-locations.ts`.

When Magento answers with an error, the shopper sees its message: the `{ message, parameters }` of the REST error is parsed and its `%1` and `%key` placeholders are filled in, instead of a generic `Pickup locations request failed (<status>)`.

---

## Pickup without a personal address { #without-address }

The pickup choice is offered in the shipping step on its own. It does not wait for the shopper to enter a personal address, and it does not wait for `estimateShipping()`. Selecting pickup sets `sameAsShipping` to `false` on the billing address, so the checkout asks for the buyer's own billing address instead of reusing the store's.

When `instore` is the **only** active carrier, `leaveCarrier()` no longer resets the selected carrier or triggers an empty re-estimate.

The chosen store is remembered in `sessionStorage` under `obsidian:pickup:<cartKey>`, where the key is the masked cart ID or the customer's quote. Reloading the checkout with the same cart restores the choice. A new cart does not inherit it, and entries of earlier carts are discarded.

---

## The map { #map }

The pickup list can show every candidate store on a map. `map.ts` in `module-storefront` accepts a list of markers `{ id, lat, lng, label, selected }`, fits the view to all the pins and emits selection events in both directions: picking a pin selects its card in `InStorePickup.vue`, and picking a card highlights its pin.

---

## Order details { #order-details }

For an order shipped with the `instore_pickup` method, the **name and address of the store** appear in two places:

- The `checkout.result.details` region of the success page (`Magento_Checkout/templates/checkout/success.twig`).
- The order and shipment emails (`Magento_Sales/templates/email/`).

A ViewModel reads the order through `Magento\Sales\Api\OrderRepositoryInterface`, never through a model loaded by hand or a private collection. It checks the shipping method and the `pickup_location_code` of the order and reads the store's name and physical address from the order's shipping address or from the pickup location repository. The email markup contains no Vue islands, scripts or modern-CSS classes. See [Transactional emails](../themes/emails.md#pickup).

---

## Add your own carrier renderer

The package is built on a generic extension point of `module-checkout`, the shipping counterpart of the payment method renderers. A carrier that declares a renderer is no longer listed as a plain radio button: its component draws the carrier's interface inside the shipping step.

Declare the renderer in the layout, under the `checkout.shipping.carriers` container of `checkout_index_index`:

```xml
<referenceContainer name="checkout.shipping.carriers">
    <block class="MageObsidian\ModernFrontend\Block\Template" name="acme.shipping.locker"
           ifconfig="carriers/acme_locker/active">
        <arguments>
            <argument name="renderer" xsi:type="object">AcmeLockerRenderer</argument>
        </arguments>
    </block>
</referenceContainer>
```

```xml
<virtualType name="AcmeLockerRenderer" type="MageObsidian\Checkout\ViewModel\ShippingRenderer">
    <arguments>
        <argument name="carriers" xsi:type="array">
            <item name="acme_locker" xsi:type="string">acme_locker</item>
        </argument>
        <argument name="component" xsi:type="string">Acme_Locker::shipping/LockerFinder</argument>
        <argument name="config" xsi:type="array">
            <item name="radius" xsi:type="number">50</item>
        </argument>
    </arguments>
</virtualType>
```

`component` is a qualified `Vendor_Module::path` reference to a Vue component, so a theme override stays reachable. For logic that needs the store, implement `MageObsidian\Checkout\Api\ShippingRendererInterface` yourself, as the pickup package does.

The component receives these props:

| Prop | Meaning |
|---|---|
| `code` | The carrier code. |
| `methods` | The carrier's rates for the current address. |
| `selected` | `true` while one of those rates is the chosen shipping method. |
| `config` | The array the renderer returned from `getConfig()`. |
| `address` | The shopper's shipping address, read-only. |
| `skus` | The SKUs in the cart. |

and emits:

| Event | Effect |
|---|---|
| `select(method)` | Chooses one of the carrier's rates. |
| `deselect` | Hands the choice back to the plain methods. |
| `destination(destination)` | Sets the address and `extensionAttributes` sent as the shipping address, or `null` to clear them. |

While a renderer's carrier is selected and no destination was given, the checkout does not save the shipping step and the payment methods stay hidden. A renderer that fails to load is withdrawn together with the carrier's rates.
