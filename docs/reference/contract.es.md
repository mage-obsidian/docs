---
description: El XML de compatibilidad que aporta un módulo o tema, el archivo generado app/etc/mage_obsidian_frontend_modules.json y lo que valida el motor de build.
---

# XML de compatibilidad y contrato

PHP y el motor de build nunca se llaman entre sí. Comparten dos cosas: el XML de compatibilidad que un módulo o tema aporta para participar, y el archivo de contrato que PHP genera a partir de él y que el motor lee.

## `etc/mage_obsidian_compatibility.xml`

Un módulo o tema participa en el build del frontend solo si aporta este archivo. `bin/magento mage-obsidian:frontend:config --generate` descubre los módulos habilitados desde `app/etc/config.php` y resuelve los directorios de módulos y temas directamente desde el sistema de archivos (`ComponentRegistrar`, `theme.xml` y `etc/mage_obsidian_compatibility.xml`) sin abrir ninguna conexión a MySQL.

=== "Módulo"

    ```xml title="etc/mage_obsidian_compatibility.xml"
    <?xml version="1.0"?>
    <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_compatibility.xsd">
        <features>
            <compatibility>true</compatibility>
        </features>
        <covers>
            <module name="Magento_Catalog"/>
        </covers>
        <adopts module="Magento_CmsUrlRewrite"/>
        <csp handle="catalog_product_view"/>
    </config>
    ```

=== "Tema"

    ```xml title="etc/mage_obsidian_compatibility.xml"
    <?xml version="1.0"?>
    <config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
            xsi:noNamespaceSchemaLocation="urn:magento:module:MageObsidian_ModernFrontend:etc/xsd/mage_obsidian_theme_compatibility.xsd">
        <features>
            <compatibility>true</compatibility>
        </features>
    </config>
    ```

El archivo se valida contra un XSD que viene con `MageObsidian_ModernFrontend` en `etc/xsd/`:

| Esquema | Se usa para | Elementos admitidos |
|---|---|---|
| `mage_obsidian_compatibility.xsd` | Módulos | `<features>` (`compatibility` obligatorio, `universal` opcional), además de `<covers>`, `<adopts>` y `<csp>` opcionales. |
| `mage_obsidian_theme_compatibility.xsd` | Temas | `<features>` (`compatibility` obligatorio). |

| Elemento | Efecto |
|---|---|
| `features/compatibility` | Debe estar presente. Un módulo o tema con `false` queda fuera del contrato. |
| `features/universal` | Solo módulos. Con `true`, el layout del módulo se recoge incluso bajo temas que no son temas de MageObsidian. Se escribe en el contrato como `"universal": true`. |
| `covers/module[@name]` | Solo módulos (opcional, repetible). Declara uno o más módulos de Magento o de terceros a los que este módulo de MageObsidian reemplaza en el storefront. Aparece como `covered` en `bin/magento mage-obsidian:frontend:doctor`. |
| `adopts[@module]` | Solo módulos (opcional, repetible). Declara un módulo nativo de Magento adoptado directamente bajo temas MageObsidian sin módulo envoltorio. Los módulos adoptados deben funcionar sin RequireJS (`requirejs-config.js`, `define(` ni `x-magento-init`). Aparece como `adopted` en `frontend:doctor`. |
| `csp[@handle]` | Solo módulos (opcional, repetible). Asocia metadatos declarativos de Content Security Policy acotados a un handle de layout; consulta [Política de seguridad de contenido](../guides/features/content-security-policy.md). |

## `app/etc/mage_obsidian_frontend_modules.json`

`bin/magento mage-obsidian:frontend:config --generate` (`ConfigManager::generate()`) escribe este archivo, junto con una copia `.php` de sus cuatro primeras claves, y lo valida contra un esquema JSON antes de escribirlo. El motor de build lo resuelve relativo al directorio de trabajo de Vite, en `../app/etc/mage_obsidian_frontend_modules.json`.

### Generación sin base de datos y despliegues de solo lectura { #no-db-generation }

La generación del contrato nunca consulta MySQL:

- **Los módulos habilitados** se leen únicamente de `app/etc/config.php` (entradas `modules` con valor `1`). Un módulo deshabilitado en `app/etc/config.php` (`0`) queda excluido aunque sus archivos sigan en `vendor/` o `app/code/`.
- **Los temas y sus cadenas de herencia** se descubren en disco mediante `ComponentRegistrar` y los archivos `theme.xml` (`<parent>`) y `etc/mage_obsidian_compatibility.xml` de cada tema.
- **Verificación de rutas `src`:** antes de escribir el contrato, PHP comprueba que cada directorio `src` emitido para módulos y temas exista en disco. Si falta alguna ruta `src`, la generación se detiene con el código de error `CONTRACT_SOURCE_MISSING`.
- **`app/etc/` de solo lectura durante `setup:upgrade`:** `RecurringData::install()` intenta refrescar el contrato al ejecutar `setup:upgrade`. Cuando `app/etc/` es de solo lectura (como en contenedores de despliegue inmutables) y ya existe un contrato válido pregenerado en disco, `RecurringData` registra una advertencia y continúa con normalidad. Si `app/etc/` es de solo lectura y no existe ningún contrato válido, lanza una excepción para que el despliegue falle de inmediato en vez de servir un storefront sin configurar.

Versión actual del esquema: **`1.2.0`** (`ConfigInterface::SCHEMA_VERSION`).

`1.2.0` no agrega claves. Marca un framework que entrega la configuración del runtime en bloques de datos JSON en lugar de script en línea: lo escriben el framework 4.3.0 y posteriores, y lo leen el motor 4.2.0 y posteriores. Un motor anterior armaría una tienda sin traducciones ni datos de secciones, así que detiene la compilación con el mensaje de incompatibilidad de abajo.

| Clave | Tipo | Contenido |
|---|---|---|
| `schema_version` | string | La versión de la forma del archivo, `1.2.0`. |
| `mode` | string | El modo de Magento: `developer`, `default` o `production`. El motor trata todo lo que no sea `production` como desarrollo. |
| `modules` | objeto | Una entrada por módulo compatible, indexada por nombre de módulo. Cada entrada tiene `src`, la ruta del módulo, y opcionalmente `universal`. |
| `themes` | objeto | Una entrada por tema compatible, indexada por código de tema. Cada entrada tiene `src`, la ruta del tema, y `parent`, el código del tema padre o `null`. |
| `allModules` | string[] | Todos los nombres de módulos de Magento habilitados, sean compatibles o no. |
| `VUE_COMPONENTS_PATH` | string | Carpeta de componentes Vue: `components`. |
| `JS_PATH` | string | Carpeta de archivos JavaScript: `js`. |
| `FOLDERS_TO_WATCH` | string[] | Carpetas que vigila el servidor de desarrollo: `components` y `js`. |
| `ALLOWED_EXTENSIONS` | string[] | Extensiones de archivo que recoge el build: `js`, `vue`, `cjs`, `ts`. |
| `MODULE_CSS_EXTEND_FILE` | string | `module.extend.css`. |
| `MODULE_CONFIG_FILE` | string | `module.config.ts`. |
| `THEME_CONFIG_FILE` | string | `theme.config.js`. |
| `THEME_CSS_SOURCE_FILE` | string | `theme.source.css`. |
| `THEME_FILES_PATH` | string | `Theme`. |
| `LIB_PATH` | string | `lib`. |

Las rutas de `modules` y `themes` se guardan relativas a la raíz de Magento y el motor las vuelve absolutas al cargar el archivo.

```json title="app/etc/mage_obsidian_frontend_modules.json (abreviado)"
{
    "schema_version": "1.2.0",
    "mode": "production",
    "modules": {
        "MageObsidian_ModernFrontend": { "src": "vendor/mage-obsidian/module-modern-frontend/src" }
    },
    "themes": {
        "MageObsidian/default": {
            "src": "app/design/frontend/MageObsidian/default",
            "parent": "MageObsidian/theme-base"
        }
    },
    "allModules": ["Magento_Catalog", "MageObsidian_ModernFrontend"],
    "MODULE_CONFIG_FILE": "module.config.ts",
    "THEME_CONFIG_FILE": "theme.config.js"
}
```

Las rutas de arriba son ilustrativas; el archivo generado lista los módulos y temas de tu tienda. El esquema JSON contra el que valida PHP rechaza cualquier clave que no esté en la tabla.

## Qué valida el motor

Cuando el build arranca, el motor lee el archivo y se niega a continuar si falla alguna comprobación. El error lista cada problema y sugiere volver a ejecutar `bin/magento mage-obsidian:frontend:config --generate`.

| Comprobación | Fallo |
|---|---|
| El archivo es un objeto JSON. | `Contract is not a JSON object.` |
| `schema_version` es una que el motor entiende. Este motor acepta `1.0.0`, `1.1.0` y `1.2.0`. | `Schema version mismatch: this build engine supports "1.0.0", "1.1.0", "1.2.0" but the contract is "…".` |
| Está presente cada clave de primer nivel de la tabla de arriba. | `Missing required key "…".` |
| La herencia de temas termina: ningún tema es ancestro de sí mismo. | `Theme inheritance is cyclic: A -> B -> A.` |
| Cada directorio `src` listado en `modules` y `themes` existe en disco. | Falla de inmediato con el código `CONTRACT_SOURCE_MISSING`, indicando la ruta `src` ausente y el módulo o tema propietario. |

Los mensajes de error del motor están en inglés. Regenera el archivo cada vez que habilites, deshabilites o muevas un módulo o tema. `bin/magento mage-obsidian:frontend:doctor` informa de un contrato que se desvió de los módulos y temas habilitados de la tienda.

## `SiteConfig` v2 (`#mage-obsidian-site-config`) { #siteconfig-v2 }

En cada respuesta del storefront bajo un tema MageObsidian, `MageObsidian\Storefront\ViewModel\SiteConfig` publica el contexto de la tienda dentro de un bloque de datos JSON no ejecutable:

```html
<script id="mage-obsidian-site-config" type="application/json">
{
    "version": 2,
    "cookie": {
        "domain": ".store.example",
        "path": "/",
        "lifetime": 3600,
        "secure": true,
        "sameSite": "lax"
    },
    "websiteId": 1,
    "storeId": 1,
    "storeCode": "default",
    "baseUrl": "https://store.example/",
    "locale": "en_US",
    "currency": {
        "code": "USD",
        "precision": 2,
        "decimalSymbol": ".",
        "groupSymbol": ",",
        "groupLength": 3,
        "pattern": "$%s"
    },
    "noCookiesUrl": "https://store.example/cookie/index/noCookies/"
}
</script>
```

Como el navegador nunca ejecuta elementos `type="application/json"`, `SiteConfig` v2 requiere **cero hashes de Content Security Policy** y expone **cero variables globales en `window.*`**.

| Clave | Tipo | Origen / notas |
|---|---|---|
| `version` | number | Versión de esquema del bloque: `2`. |
| `cookie` | objeto | Atributos de la cookie de sesión (`domain`, `path`, `lifetime`, `secure`, `sameSite`). |
| `websiteId` | number | ID del website activo en Magento. |
| `storeId` | number | ID de la store view activa en Magento. |
| `storeCode` | string | Código de la store view activa en Magento. |
| `baseUrl` | string | URL base de la tienda (`Store::getBaseUrl()`). |
| `locale` | string | Código de locale activo desde `Magento\Framework\Locale\ResolverInterface`. |
| `currency` | objeto | `code`, `precision`, `decimalSymbol`, `groupSymbol`, `groupLength` y `pattern`, obtenidos directamente de `Magento\Framework\Locale\FormatInterface::getPriceFormat()`. |
| `noCookiesUrl` | string | URL de respaldo cuando el navegador tiene las cookies deshabilitadas (`cookie/index/noCookies`). |

Los módulos del frontend leen este payload mediante `store()` desde `mage-obsidian/runtime/store.ts`, que decodifica `v2` (y normaliza payloads `v1` durante despliegues graduales) con `strictShape()`; consulta [Pasar datos a las islas](../guides/vue/passing-data.md#store-context-store-and-resetstore).

## Handles de layout de Obsidian (`mage_obsidian_*`) { #obsidian-layout-handles }

En `layout_load_before`, `MageObsidian\ModernFrontend\Observer\AddObsidianLayoutHandles` comprueba `ObsidianThemeDetector::isActive()`. Cuando la store view activa usa un tema MageObsidian, añade hasta dos handles al layout:

1. `mage_obsidian_default`
2. `mage_obsidian_<full_action_name>` (cuando `full_action_name` no está vacío, por ejemplo `mage_obsidian_catalog_product_view`)

En store views con otros temas (como `Magento/luma`), el observer retorna sin modificar el layout.
