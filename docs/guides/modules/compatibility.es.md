# Hacer compatible un módulo

## Enfoque

El uso de **{{ config.extra.components_name }}** implica un cambio radical en la integración del frontend en Magento. Todos los módulos que no sean declarados explícitamente como compatibles con este nuevo formato serán ignorados, incluyendo sus layouts, bloques y cualquier configuración relacionada con el frontend.

Este enfoque permite eliminar el peso del código heredado y las prácticas obsoletas asociadas a temas tradicionales como **Luma** y **Blank**, abriendo camino a un desarrollo más limpio, moderno y eficiente.

## Configuración de Compatibilidad

Para hacer que un módulo sea compatible con **{{ config.extra.components_name }}**, sigue estos pasos. El proceso es el mismo tanto si estás creando un nuevo módulo como si estás añadiendo compatibilidad a uno existente.

Si estás creando un nuevo módulo, consulta la documentación oficial de Magento:  
[Creación de un módulo en Magento](https://experienceleague.adobe.com/en/docs/commerce-learn/tutorials/backend-development/create-module)

Una vez que el módulo esté listo, incluye la configuración de compatibilidad como se describe a continuación.

---

### Pasos para Configurar la Compatibilidad

1. **Crear el Archivo de Compatibilidad**  
    - Nombre del archivo:  
        `mage_obsidian_compatibility.xml`

    - Ruta del archivo:  
        
        > Guarda el archivo en la siguiente ubicación:  
        
        ```
        app/code/Vendor/ModuleName/etc/mage_obsidian_compatibility.xml
        ```

2. **Agregar el Contenido del Archivo**  
    - Copia y pega el siguiente contenido en el archivo:
    
        ```xml
        <?xml version="1.0"?>
        <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                    xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
                <features>
                    <compatibility>true</compatibility>
                </features>
        </config>
        ```

---

### Pasos Finales

Después de configurar el archivo de compatibilidad, debes ejecutar los siguientes comandos para integrar el módulo en Magento y generar los metadatos necesarios:

1. **Cargar el Módulo en Magento**  
    ```bash
    bin/magento setup:upgrade
    ```

2. **Generar metadatos para {{ config.extra.components_name }}**  
    ```bash
    bin/magento mage-obsidian:frontend:config --generate
    ```

---

### Detalles Clave

- El archivo de compatibilidad debe guardarse en la siguiente ruta:  
  `Vendor/ModuleName/etc/mage_obsidian_compatibility.xml`

- La declaración `xsi:noNamespaceSchemaLocation` ya apunta al esquema requerido:  
  `urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd`

- El nodo `<features>` incluye la etiqueta `<compatibility>`, que debe configurarse como `true` para indicar compatibilidad con **{{ config.extra.components_name }}**.

---

### Opcional: flag `universal` (convivencia multi-tema)

Por defecto, el layout de un módulo compatible se recolecta **solo** bajo un tema **{{ config.extra.components_name }}**. Bajo un tema legacy (no-Obsidian) su layout se suprime, de modo que habilitar el módulo nunca rompe una tienda que sigue en Luma/Blank. Esto es lo que hace segura una migración por website: el tema activo de cada request decide si el módulo participa.

Configura `<universal>true</universal>` para que el módulo aplique en **todos** los temas, legacy incluido:

```xml
<features>
    <compatibility>true</compatibility>
    <universal>true</universal>
</features>
```

Úsalo solo en módulos cuyo layout sea agnóstico del tema. Un módulo universal aporta su layout **completo** a los temas legacy —tanto sus islas Vue como cualquier neutralización de bloques legacy (`remove="true"`)—, así que todo lo específico del tema que contenga también llegará al tema legacy. Omitir el flag (o ponerlo en `false`) mantiene el comportamiento por defecto, gateado por tema.

Vuelve a ejecutar `mage-obsidian:frontend:config --generate` después de cambiar el flag para que el contrato lo recoja.

---

### Declarar cobertura (`<covers>`), adopción nativa (`<adopts>`) y CSP por handle (`<csp>`) { #coverage-and-adoption }

Además de `<features>`, `etc/mage_obsidian_compatibility.xml` permite que un módulo declare a qué módulos de Magento o de terceros reemplaza, qué módulos nativos libres de RequireJS adopta directamente y metadatos CSP acotados por handle:

```xml
<?xml version="1.0"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
    <features>
        <compatibility>true</compatibility>
    </features>
    <covers>
        <module name="Magento_Catalog"/>
        <module name="Magento_CatalogUrlRewrite"/>
    </covers>
    <adopts module="Magento_CmsUrlRewrite"/>
    <csp handle="catalog_product_view"/>
</config>
```

- **`<covers><module name="…"/></covers>`:** registra que este módulo de MageObsidian aporta la implementación de storefront para los módulos de Magento o de terceros indicados.
- **`<adopts module="…"/>`:** adopta un módulo nativo directamente bajo temas MageObsidian sin módulo envoltorio. Todo módulo adoptado debe funcionar **sin RequireJS** (`requirejs-config.js`, `define(` ni `x-magento-init`), condición que se comprueba mediante pruebas automatizadas en los descriptores oficiales.
- **`<csp handle="…"/>`:** asocia metadatos declarativos de CSP acotados a un handle de layout; consulta [XML de compatibilidad y contrato](../../reference/contract.md) y [Política de seguridad de contenido](../features/content-security-policy.md).

#### Consultar la matriz de cobertura (`frontend:doctor`)

Ejecuta `bin/magento mage-obsidian:frontend:doctor` para imprimir la **matriz de cobertura de módulos** sobre todos los módulos habilitados del storefront, clasificándolos en:

| Estado | Significado |
|---|---|
| `native-obsidian` | Incluye su propio `etc/mage_obsidian_compatibility.xml` con `<compatibility>true</compatibility>`. |
| `covered` | Reemplazado en el storefront por un módulo compatible que declara `<covers><module name="…"/></covers>`. |
| `adopted` | Adoptado explícitamente sin módulo envoltorio mediante `<adopts module="…"/>` (libre de RequireJS). |
| `uncovered` | Habilitado en Magento con layouts o assets de frontend, pero sin compatibilidad propia, cobertura ni adopción. |

#### Postura frente a `/swagger` { #swagger-ui-posture }

`/swagger` (`Magento_Swagger`) sirve el paquete independiente de desarrollo de Swagger UI fuera del modo producción. Al tratarse de un explorador de API para desarrollo con sus propios scripts autónomos y no de una pantalla comercial del storefront, permanece intencionalmente fuera de la capa de temas de MageObsidian (ni se adopta mediante `<adopts>` ni se convierte en islas Vue); consulta [Alcance conocido](../../project/known-scope.md#swagger-ui).

---

### Handles de layout exclusivos de Obsidian (`mage_obsidian_*`) { #obsidian-only-layout-handles }

En `layout_load_before`, `MageObsidian\ModernFrontend\Observer\AddObsidianLayoutHandles` añade dos handles de layout siempre que la store view activa use un tema MageObsidian:

- `mage_obsidian_default`
- `mage_obsidian_<full_action_name>` (por ejemplo `mage_obsidian_catalog_product_view` cuando `full_action_name` no está vacío)

Bajo temas que no son de MageObsidian (como `Magento/luma`), ninguno de los dos handles se añade. Un módulo marcado con `<universal>true</universal>` —o una extensión compartida que deba dejar intactos los handles por defecto de Luma— puede ubicar sus bloques y ajustes exclusivos de Obsidian en `view/frontend/layout/mage_obsidian_default.xml` o `view/frontend/layout/mage_obsidian_<full_action_name>.xml`.

---

### Detección de tema independiente del área (`ObsidianThemeDetector`) { #area-independent-theme-detection }

Cuando código de backend fuera del ciclo de petición del storefront (endpoints REST, tareas cron, acciones del admin o renderizado de correos transaccionales) necesita saber si una store view usa un tema MageObsidian, inyecta `MageObsidian\ModernFrontend\Service\Theme\ObsidianThemeDetector`:

| Método | Comportamiento |
|---|---|
| `isActive(): bool` | Comprueba si la petición activa del storefront usa un tema MageObsidian habilitado. (`Manager::isThemeEnabled()` recurre además a `DesignInterface::getConfigurationDesignTheme(Area::AREA_FRONTEND)` cuando `getDesignTheme()->getCode()` aún no se ha hidratado al inicio del ciclo de la petición.) |
| `isStoreObsidian(int $storeId): bool` | Resuelve `design/theme/theme_id` para `$storeId` sin depender del área activa de Magento (`frontend`, `webapi_rest`, `crontab`, `adminhtml`, correo o sin área inicializada). Queda memoizado por `$storeId` y ante cualquier fallo degrada de forma segura a `false` registrando un warning. |
| `isThemeObsidian(string $code): bool` | Comprueba si un código de tema (como `'MageObsidian/default'`) está habilitado en el contrato, con la misma degradación segura a `false`. |
| `reset(): void` | Limpia el mapa memoizado por tienda en tests de integración o workers PHP de larga duración (RoadRunner, Swoole) tras recargar configuración. |

```php
use MageObsidian\ModernFrontend\Service\Theme\ObsidianThemeDetector;

final class OrderNotificationService
{
    public function __construct(
        private readonly ObsidianThemeDetector $themeDetector
    ) {
    }

    public function usesObsidianFrontend(int $storeId): bool
    {
        return $this->themeDetector->isStoreObsidian($storeId);
    }
}
```

---

### Filtrado de secciones privadas exclusivas de Obsidian (`obsidianOnlySections`) { #filtering-obsidian-only-private-sections }

Magento registra las secciones de `customer-data` de forma global para toda el área `frontend` en `Magento\Customer\CustomerData\SectionPoolInterface`. En instalaciones multi-website donde conviven store views con MageObsidian y con Luma, `MageObsidian\ModernFrontend\Plugin\CustomerData\FilterObsidianSections` excluye las secciones exclusivas de Obsidian en store views no-Obsidian **antes** de que `SectionPool` resuelva o instancie sus clases `SectionSourceInterface` (tanto en listas explícitas de secciones como en cargas completas `null`, y a lo largo de peticiones consecutivas Obsidian → Luma en procesos persistentes).

`MageObsidian_Checkout` registra ahí `obsidian-checkout` por defecto. Declara tus propias secciones exclusivas de Obsidian mediante el argumento DI `obsidianOnlySections` en `etc/frontend/di.xml`:

```xml
<?xml version="1.0"?>
<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="urn:magento:framework:ObjectManager/etc/config.xsd">
    <type name="MageObsidian\ModernFrontend\Plugin\CustomerData\FilterObsidianSections">
        <arguments>
            <argument name="obsidianOnlySections" xsi:type="array">
                <item name="acme-badge" xsi:type="string">acme-badge</item>
            </argument>
        </arguments>
    </type>
</config>
```

---

### Propósito

Esta configuración asegura que solo los módulos declarados explícitamente como compatibles puedan interactuar con las funcionalidades y la arquitectura de **{{ config.extra.components_name }}**, logrando un proceso de desarrollo más organizado y confiable.

---

### Flexibilidad Futura

Esta estructura está diseñada para soportar mejoras futuras. Al actualizar este archivo XML, será posible activar o desactivar nuevas funcionalidades introducidas en **{{ config.extra.components_name }}**. Este enfoque ofrece mayor flexibilidad y control sobre el comportamiento de los módulos, permitiendo una adopción fluida de las nuevas características.
