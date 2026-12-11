---
description: "Notas de actualización de cada versión menor de MageObsidian 4.x, con cada paso manual y cada deprecación."
---
# Notas de actualización

Una sección por cada versión menor de 4.x, con cualquier paso manual y cada deprecación.

## 4.4

Framework 4.4.0, storefront 4.4.0 y `theme-default` 4.3.0.

### Orden de publicación e instalación (`getFsDenyList`)

El arnés de Vite (`mage-obsidian/component-modern-frontend` 4.4.0) importa `getFsDenyList` desde `mage-obsidian/vite/sharedPlugins.ts`, que se incluye en el paquete npm `mage-obsidian` 4.4.0. Publica `mage-obsidian` 4.4.0 en npm antes de publicar el arnés 4.4.0.

Al actualizar una tienda, actualiza los paquetes de Composer y luego refresca las dependencias del arnés de Vite antes de compilar los temas:

```bash
composer update 'mage-obsidian/*' twig/twig
pnpm --prefix vite install
```

### Ejecuta `setup:di:compile` por constructores nuevos

`MageObsidian\ModernFrontend\ViewModel\ViteResolver` recibe ahora un `Psr\Log\LoggerInterface` en su constructor. Ejecuta `bin/magento setup:di:compile` (o borra `generated/code` en modo developer) tras actualizar para que las factories y los interceptores generados coincidan con la nueva firma.

### Permite `twig/twig ^3.31.1`

`mage-obsidian/module-modern-frontend-twig` 4.4.0 requiere `twig/twig: ^3.31.1` por correcciones de seguridad en autoescape y sandbox. Incluye `twig/twig` en el comando `composer update` para que Composer pueda actualizarlo junto con `mage-obsidian/*`.

### Nuevo recurso ACL para HMR (`MageObsidian_ModernFrontend::hmr`)

El ajuste **Enable HMR** (`mage_obsidian/hmr/enabled`) pasó a su propia sección de configuración (`mage_obsidian_hmr`) protegida por el recurso ACL `MageObsidian_ModernFrontend::hmr`. Los roles que no son administradores y antes activaban o desactivaban HMR mediante `MageObsidian_ModernFrontend::config` deben recibir explícitamente `MageObsidian_ModernFrontend::hmr` en **System → User Roles**.

HMR sigue desactivado de forma forzosa en modo `production`, independientemente del valor guardado; sigue funcionando en modos `developer` y `default`.

### Las secciones privadas caducan con la cookie de sesión

Las secciones privadas guardadas en `localStorage` caducan ahora cuando transcurre `web/cookie/cookie_lifetime` desde la última carga de secciones, cuando `mage-cache-sessid` desaparece o lleva el token de otra sesión (inicio de sesión, cierre de sesión o cierre del navegador) o cuando desaparece `private_content_version`.

Las copias guardadas antes de 4.4 no tienen marcador de sesión, así que el navegador de cada visitante borra sus secciones privadas guardadas una vez en la primera carga tras actualizar y las vuelve a pedir al servidor de forma automática. No hace falta ningún paso manual.

Los módulos que necesiten mantener ciertas secciones solo en la pestaña actual (`sessionStorage` en lugar de `localStorage`) pueden declararlas en `MageObsidian\ModernFrontend\ViewModel\SectionDataConfig` mediante el argumento de DI `sessionSections`.

### Proveedores de pago store-scoped con `cacheable_shell`

Cuando `mage_obsidian/checkout/cacheable_shell` está activo, `MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders` cachea ahora solo los proveedores declarados explícitamente en su argumento de DI `storeScoped` (por defecto `ccform`, `cc_card_config_provider`, `offline_payment_instructions_config_provider` y `offline_payment_checkmo_config_provider`).

Si tu tienda usa un módulo de pago de terceros cuya configuración de checkout es de alcance de tienda (sin datos del cliente ni de la cotización), declara el nombre de su proveedor en `etc/frontend/di.xml` para que entre en el shell cacheado:

```xml
<type name="MageObsidian\Checkout\Model\Payment\StoreScopedConfigProviders">
    <arguments>
        <argument name="storeScoped" xsi:type="array">
            <item name="vendor_payment_config_provider" xsi:type="string">vendor_payment_config_provider</item>
        </argument>
    </arguments>
</type>
```

### Cancelar pedido usa `mageobsidian-sales/order/cancel`

La cancelación de pedidos por parte del cliente envía ahora una petición protegida por form key a `mageobsidian-sales/order/cancel` en lugar de GraphQL. Los temas propios que montan la isla `CancelOrder` deben pasar `cancelUrl` (`block.getUrl('mageobsidian-sales/order/cancel')`) en vez de `graphqlUrl`.

**Deprecación:** pasar `graphqlUrl` a `CancelOrder` queda deprecado. En 4.4 sigue funcionando al redirigir las peticiones a `mageobsidian-sales/order/cancel` bajo la ruta base recibida, y se eliminará en 5.0.

### El branding del tema sale de `etc/view.xml`

En `theme-default` 4.3.0, el nombre de la demo, los subtítulos, los textos del pie y el copyright se leen desde variables `branding/*` de `Magento_Theme` en `etc/view.xml` (`branding/name`, `branding/header_tagline`, `branding/footer_tagline`, `branding/footer_note`, `branding/copyright`) en lugar de estar fijos en las plantillas de cabecera, pie, logo, checkout y menú móvil.

Los temas hijos pueden cambiar la marca sobrescribiendo esas variables en su propio `etc/view.xml` sin tener que sobrescribir las plantillas:

```xml
<vars module="Magento_Theme">
    <var name="branding">
        <var name="name">TU MARCA</var>
        <var name="header_tagline">Subtítulo de tu tienda</var>
        <var name="footer_tagline">Descripción breve de tu tienda.</var>
        <var name="footer_note">Nota del pie</var>
        <var name="copyright">© Tu Marca</var>
    </var>
</vars>
```

### El servidor de desarrollo de Vite ya no sirve la raíz de Magento

`server.fs.allow` excluye ahora cualquier ruta que exponga la raíz de Magento y `server.fs.deny` bloquea rutas sensibles (`app/etc/**`, `var/**`, `pub/media/**`, `auth.json`, `.env*`, `*.sql`, `*.gz`, `**/.git/**`, archivos de claves o certificados, `.npmrc` y `.yarnrc.yml`). Si una configuración propia de Vite o un módulo importaba archivos directamente desde la raíz de Magento en desarrollo, mueve esos archivos a un directorio de módulo o tema registrado.

## 4.0

Ningún paso manual más allá de [actualizar desde 3.x](3-to-4.md). Sin deprecaciones.

Consulta la [política de deprecación](../project/versioning.md#deprecation-policy).
