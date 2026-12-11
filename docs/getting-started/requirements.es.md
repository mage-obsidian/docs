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
