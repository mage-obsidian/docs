---
description: "Mantén los módulos opcionales de Magento fuera de tus layouts: ViewModels propios protegidos con ModuleManager y un Proxy, más composer suggest."
---
# Módulos opcionales de Magento

!!! info "Novedad en 4.5"
    Los paquetes del storefront ya no referencian directamente módulos opcionales de Magento. Esta página describe el patrón que siguen y que tus propios módulos también deberían seguir.

Una tienda puede quitar un módulo de Magento que no usa (`replace` en `composer.json`, o `bin/magento module:disable` más una instalación limpia). Todo lo que nombre una clase de ese módulo se rompe entonces: `setup:di:compile` falla por una clase que no se puede resolver, o una página lanza una excepción al renderizar. El layout XML suele ser el culpable, porque un `<block class="Vendor\Optional\Block\X">` o un argumento `xsi:type="object"` se resuelve tanto si el módulo está presente como si no.

---

## El patrón

Nunca nombres la clase de un módulo opcional en un layout XML ni en un constructor que no esté protegido. Coloca un ViewModel propio entre la plantilla y el módulo opcional:

1. El ViewModel consulta `Magento\Framework\Module\Manager::isEnabled('Vendor_Optional')` antes de hacer nada.
2. El colaborador opcional se inyecta mediante un `\Proxy`, de modo que solo se instancia en el primer uso, una vez superada la guarda.
3. El layout y la plantilla dependen del ViewModel propio, que siempre existe.
4. El paquete declara el módulo opcional en `suggest` de `composer.json`, nunca en `require`.

```php
class OptionalFeature implements ArgumentInterface
{
    public function __construct(
        private readonly Manager $moduleManager,
        private readonly Config $config
    ) {
    }

    public function isActive(): bool
    {
        return $this->moduleManager->isEnabled('Vendor_Optional')
            && $this->config->isEnabled();
    }
}
```

```xml
<type name="Vendor\Module\ViewModel\OptionalFeature">
    <arguments>
        <argument name="config" xsi:type="object">Vendor\Optional\ViewModel\Config\Proxy</argument>
    </arguments>
</type>
```

```json
{
    "suggest": {
        "magento/module-optional": "Enables the optional feature when the module is installed"
    }
}
```

Cuando el módulo no está, la guarda devuelve `false` primero, el proxy nunca se construye y la plantilla no renderiza nada para esa funcionalidad.

---

## Qué aísla el storefront

| Módulo opcional | Qué incluye el storefront en su lugar |
|---|---|
| `Magento_Msrp` | El `render_class` del price box en `catalog_product_prices.xml` y el bloque `Total` en `checkout_cart_index.xml` se registran de forma condicional, tras una guarda y un proxy diferido. `magento/module-msrp` pasa a `suggest`. |
| `Magento_GoogleAdwords` | `checkout_onepage_success.xml` renderiza un `MageObsidian\ModernFrontend\Block\Template` con el ViewModel propio `LegacyGoogleAdsConversion`. Consulta [Analítica](../features/analytics.md#legacy-shim). |
| `Magento_LoginAsCustomer*` | Los layouts de alta y edición de cuenta, y los handles de Login as Customer de `default.xml`, usan ViewModels propios como `MageObsidian\Customer\ViewModel\ShoppingAssistance`. |
| `Magento_OrderCancellationUi` | Los layouts de cuenta de cliente y de pedidos usan un ViewModel propio `OrderCancellation` en lugar del `Config` de Magento. |
| `Magento_ReCaptcha*` | `MageObsidian\Storefront\ViewModel\ReCaptcha` protege cada dependencia de `Magento_ReCaptcha*` con `isEnabled` y un proxy. |

Las plantillas tampoco deberían comprobar estos módulos a mano. Consulta en su lugar la [capa de disponibilidad de funcionalidades](extension-points.md#feature-availability): `feature('login_as_customer')` y `feature('order_cancellation')` ya combinan la comprobación del módulo con su configuración.

---

## Compruébalo

El aislamiento solo es real si una tienda sin el módulo compila y renderiza. El storefront lo protege con `OptionalModuleIsolationTest` en su `tools/tests`: ningún archivo de layout bajo `packages/*/src/view/frontend/layout/` puede nombrar una clase de `Magento\OrderCancellationUi`, `Magento\OrderCancellation`, `Magento\Msrp`, `Magento\GoogleAdwords` o `Magento\LoginAsCustomer*`, y `module-sales`, `module-checkout`, `module-catalog` y `module-storefront` deben listar el módulo de Magento correspondiente en `suggest`. Una tienda que quita el módulo todavía tiene que confirmarlo con su propio código:

Haz lo mismo con un módulo tuyo que añada una integración opcional, quitando el módulo en una copia desechable de la tienda:

```json
{
    "replace": {
        "magento/module-optional": "*"
    }
}
```

```bash
composer update
bin/magento setup:di:compile
```

Añade un caso de PHPUnit para cada ViewModel opcional con el módulo desactivado: debe devolver su respuesta de "apagado" sin tocar el proxy.

---

## Siguientes pasos

- [Puntos de extensión](extension-points.md) — disponibilidad de funcionalidades, enlaces de cuenta y contenedores.
- [Hacer compatible un módulo](compatibility.md) — incorpora un módulo al nuevo frontend.
