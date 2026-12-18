---
description: "Cómo muestra la página de producto los mensajes de stock sin depender de MSI: la ProductStockMessageProviderInterface neutra, el adaptador MSI opcional y en qué se distingue del visualizador de stock."
---
# Mensajes de stock y MSI

!!! info "Novedad en 4.5"
    `ProductStockMessageProviderInterface` y el adaptador MSI opcional están disponibles desde 4.5. Una tienda sin MSI se comporta como antes.

La página de producto muestra un mensaje de disponibilidad en línea ("En stock", "Solo quedan 3") y, en un producto configurable, lo actualiza cuando el cliente elige una variante. De dónde salen los números depende de la pila de inventario: el `CatalogInventory` heredado o Multi-Source Inventory (MSI). `module-catalog` debe funcionar con ambos, y en una tienda que eliminó MSI por completo.

---

## La costura neutra { #seam }

`MageObsidian\Catalog\Api\ProductStockMessageProviderInterface` es lo único de lo que depende el ViewModel `ProductStock`:

```php
interface ProductStockMessageProviderInterface
{
    public function getAvailability(ProductInterface $product): ?array;

    public function getVariantThresholds(ProductInterface $product): array;

    public function getCacheIdentities(ProductInterface $product): array;
}
```

| Método | Devuelve |
|---|---|
| `getAvailability()` | Los datos del mensaje del producto, o `null` cuando no hay nada que mostrar. |
| `getVariantThresholds()` | Para un producto configurable, un mapa `childProductId => { inStock, left }`. |
| `getCacheIdentities()` | Las etiquetas de caché que deben invalidar el bloque del producto cuando cambia el stock. |

La preferencia por defecto es `LegacyProductStockMessageProvider`, que lee solo `CatalogInventory`.

### Cero dependencia de MSI { #isolation }

`module-catalog` se mantiene libre de cualquier símbolo de MSI, de modo que `setup:di:compile` funciona en una tienda que reemplazó MSI mediante Composer:

- `composer.json` no lista `magento/module-inventory-*` en `require`. Puede listarlos en `suggest`.
- Ningún archivo PHP del paquete referencia `Magento\Inventory*` ni `Magento\InventorySalesApi\*`. Una prueba estática lo verifica.

---

## El adaptador MSI opcional { #msi-adapter }

Una tienda que usa MSI instala el adaptador, `mage-obsidian/module-inventory-catalog`. Es opcional y vive fuera de `module-catalog`, así que el paquete del core nunca lo importa. Solo está activo cuando `Magento_InventorySalesApi` está habilitado.

El adaptador aporta `MsiProductStockMessageProvider`, que asume `ProductStockMessageProviderInterface` y:

1. Lee la **cantidad vendible** del canal de stock del website en **una sola pasada por lote** sobre los SKU de los hijos de un producto configurable.
2. **Precalcula** el mapa `{ [childProductId]: { inStock, left } }` mientras se renderiza la página.
3. Adjunta etiquetas de caché de stock y de producto, de modo que el bloque cacheado se invalida cuando cambia el inventario.

```bash
composer config repositories.mage-obsidian-inventory-catalog vcs https://github.com/mage-obsidian/module-inventory-catalog
composer require mage-obsidian/module-inventory-catalog:^4.5
bin/magento setup:upgrade
bin/magento setup:di:compile
```

El paquete tiene tags en su repositorio (`{{ releases.storefront }}` es el último), pero todavía no está registrado en Packagist, así que un `composer require` simple no lo encuentra; el primer comando añade su repositorio y deja de hacer falta cuando se confirme el registro.

### Qué recibe el navegador { #variant-stock }

El mapa precalculado se expone como un payload pequeño y dedicado, `variantStock`. `ProductForm.vue` lo lee cuando cambia la variante seleccionada:

- **Ninguna petición por clic.** Cambiar de variante lee el mapa que ya está en la página, así que no hay `fetch` ni una respuesta que pueda llegar desordenada.
- **Ninguna segunda copia del JSON del configurable.** El payload no recalcula ni duplica el `getJsonConfig()` de Magento.

---

## No es el visualizador de stock { #stock-visualizer }

`mage-obsidian/module-inventory-stock-visualizer` es otra funcionalidad. Muestra el stock **por fuente o almacén** con su propio ViewModel (`StockVisualizer`), su bloque y su isla Vue. `ProductStockMessageProviderInterface` gobierna únicamente el mensaje en línea de `ProductStock`. Los dos no comparten código y se pueden instalar juntos.

---

## Reemplaza el proveedor { #replace }

Para alimentar el mensaje desde otro sistema, implementa la interfaz y define la preferencia en tu módulo:

```xml
<preference for="MageObsidian\Catalog\Api\ProductStockMessageProviderInterface"
            type="Vendor\Warehouse\Model\WarehouseStockMessageProvider"/>
```

Devuelve identidades de caché que cubran lo que lea tu proveedor. Sin ellas, el bloque de producto cacheado sigue mostrando el mensaje anterior.

---

## Siguientes pasos

- [Portar una extensión existente](porting.md#product-page) — lleva una extensión de stock a la costura.
- [Módulos opcionales de Magento](optional-modules.md) — el patrón detrás de mantener los símbolos opcionales fuera de los paquetes del core.
