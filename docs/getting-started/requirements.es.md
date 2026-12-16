---
description: "Las versiones de Magento, PHP, Node.js y pnpm y el acceso a terminal que necesitas antes de instalar MageObsidian."
---
# Requisitos

Antes de comenzar con **{{ config.extra.components_name }}**, asegúrate de cumplir con los siguientes requisitos:

- **Magento:** Magento Open Source o Mage-OS 2.4.7 o superior, instalado y configurado. Consulta [Compatibilidad](compatibility.md) para ver las versiones en las que se probó cada release.
- **Adobe Commerce:** 2.4.7 o superior, con sus propias claves de Composer. Consulta [Instalar en Adobe Commerce](adobe-commerce.md).
- **PHP:** Versión 8.3 o superior.
- **Node.js:** Versión 22.18 o superior instalada en tu entorno.
- **pnpm:** Versión 11 o superior. pnpm es el gestor de paquetes para el que está configurado el harness de Vite (`packageManager` está fijado en `vite/package.json`).
- **Acceso a la terminal:** Permisos para ejecutar comandos en el servidor donde esté alojado Magento.

> El motor de build (`mage-obsidian`) es **solo ESM y está escrito en TypeScript estricto**, compilado con `tsc` (`tsconfig.build.json`) a JavaScript y declaraciones de tipos `.d.ts` en `dist/` cuando se publica en npm. Se ejecuta sobre Node ≥ 22.18 y orquesta **Vite** por debajo mediante el arnés `vite/` de los componentes.

## Navegadores { #browsers }

!!! info "Novedad en 4.6"
    La cabecera por defecto usa capas HTML nativas, así que ahora se declara el mínimo de navegadores.

El storefront se prueba en las versiones actuales de Chromium, Firefox y WebKit. El mínimo que obtiene la experiencia completa es la primera versión con la **API Popover**: **Safari 17**, Chrome y Edge 114 y Firefox 125. La cabecera nativa se apoya en dos piezas de HTML:

- **`popover`** para los paneles de navegación, el panel «Más», el menú de cuenta y el panel de búsqueda.
- **`<dialog>`** para el menú móvil y el minicarrito.

Las funciones más recientes se usan solo donde el navegador las tiene, y cada una tiene un respaldo:

| Función | Sin ella |
|---|---|
| Invoker Commands (`command`, `commandfor`) | Un pequeño script abre y cierra los diálogos con `showModal()` y `close()`. |
| Posicionamiento por anclas de CSS (`position-area`) | El script mide el disparador y coloca el panel por su cuenta. |
| `closedby="any"` en un diálogo | El script cierra el diálogo al hacer clic en su fondo, y `Escape` ya lo cierra. |
| `@starting-style` | El panel se abre sin su animación de entrada. |
| El propio Popover | Los paneles de navegación quedan ocultos y los enlaces principales se muestran en línea, repartidos en más filas. El menú móvil y el minicarrito son `<dialog>` y siguen funcionando. |

Una tienda que deba atender a un navegador anterior al mínimo puede fijar `mage_obsidian/storefront/header_mode` en `islands`, que conserva la cabecera de 4.5; consulta [De 4.5 a 4.6](../upgrade/4-5-to-4-6.md#header). Las métricas de visitantes reales son opcionales y simplemente no aparecen en un navegador que carezca de las APIs de rendimiento que leen.
