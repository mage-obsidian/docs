---
description: "Cómo reportar de forma privada una vulnerabilidad de MageObsidian, qué versiones reciben parches de seguridad y los plazos de respuesta propuestos."
---

# Política de seguridad

!!! warning "Borrador: los plazos de respuesta son una propuesta"
    Las versiones y la forma de reportar de abajo describen cómo funciona el proyecto hoy. Los **plazos de [Respuesta y divulgación](#response-and-disclosure) son una propuesta** que el propietario del proyecto todavía no ha confirmado: léelos como objetivos, no como compromisos.

## Cómo reportar una vulnerabilidad { #reporting }

**No** reportes vulnerabilidades de seguridad mediante issues públicos de GitHub, pull requests, Discussions ni Discord.

Repórtalas de forma privada con el reporte privado de vulnerabilidades de GitHub (**Security → Advisories → Report a vulnerability**) en el repositorio que contiene el código afectado:

- **Paquetes del framework y npm `mage-obsidian`:** [`mage-obsidian/framework`]({{ config.extra.gh_framework_url }}/security/advisories/new)
- **Módulos del storefront y `theme-base`:** [`mage-obsidian/storefront`]({{ config.extra.gh_storefront_monorepo_url }}/security/advisories/new)
- **Tema por defecto (`theme-default`):** [`mage-obsidian/theme-default`]({{ config.extra.gh_theme_default_url }}/security/advisories/new)

Si no sabes qué repositorio contiene el código, usa `framework`; los mantenedores moverán el reporte.

Incluye toda la información posible para reproducir y evaluar el problema con rapidez:

- El paquete o los paquetes afectados y sus versiones.
- La versión de Magento Open Source, Mage-OS o Adobe Commerce, además de las versiones de PHP y Node.js.
- Pasos concretos de reproducción o una prueba de concepto mínima.
- El impacto potencial y cualquier corrección que sugieras.

## Versiones con soporte { #supported-versions }

Los parches de seguridad siguen la política de [Versiones y soporte](versioning.md#supported-versions). La última minor 4.x es hoy framework {{ releases.framework }}, storefront {{ releases.storefront }} y `theme-default` {{ releases.theme_default }}.

| Línea de versiones | Soporte de seguridad |
|---|---|
| Última minor 4.x (framework, storefront, `theme-default`) | Recibe parches de seguridad. |
| Minors 4.x anteriores | Actualiza a la última minor 4.x, que es compatible con ellas. Backports solo cuando se anuncian de forma explícita. |
| 3.x | Congelada. Solo hotfixes de emergencia para vulnerabilidades críticas, publicados desde una rama `3.x` del repositorio afectado. |
| Anteriores a 3.x | Sin soporte. |

Una versión de parche nunca cambia el contrato, así que actualizar dentro de 4.x es la forma soportada de recibir una corrección; consulta las [notas de actualización](../upgrade/index.md) para los pasos de cada minor.

## Respuesta y divulgación { #response-and-disclosure }

!!! warning "Propuesta, pendiente de confirmación por el propietario del proyecto"
    Estos objetivos son un borrador. Asumen un equipo pequeño que responde con el mejor esfuerzo, así que una corrección puede tardar más cuando exige un cambio coordinado en más de un repositorio.

| Etapa | Objetivo propuesto |
|---|---|
| Acuse de recibo del reporte | En un plazo de 3 días hábiles. |
| Triaje: reproducción, alcance y severidad | En un plazo de 10 días desde el acuse de recibo. |
| Corrección y versión de parche para una severidad Crítica o Alta | En un plazo de 30 días desde la confirmación. |
| Corrección y versión de parche para una severidad Media o Baja | En la siguiente versión regular, y en un plazo de 90 días desde la confirmación. |
| Divulgación pública | Cuando la versión corregida esté disponible, o 90 días después del reporte, lo que ocurra primero, salvo que quien reporta y los mantenedores acuerden otra fecha. |

La severidad sigue [CVSS v3.1](https://www.first.org/cvss/v3.1/specification-document) y tiene en cuenta cómo se despliega el storefront.

### Divulgación coordinada

1. El reporte se confirma de forma privada y la corrección se desarrolla en una rama privada del aviso.
2. La versión corregida se publica en Packagist y npm, con notas de actualización cuando hacen falta pasos manuales.
3. Cuando la corrección está disponible, se publican el GitHub Security Advisory y una entrada en el [registro de cambios](changelog.md), y se da crédito a quien reportó si lo desea.

## Alcance { #scope }

**Dentro del alcance:** todos los paquetes mantenidos bajo la organización `mage-obsidian`: `framework`, `storefront`, `theme-default` y el paquete npm `mage-obsidian`.

**Fuera del alcance:**

- Vulnerabilidades en Magento Open Source, Adobe Commerce, Mage-OS o extensiones de terceros. Repórtalas al proveedor correspondiente.
- Problemas que requieren privilegios de administrador ya existentes y no escalan por encima de los permisos previstos para ese rol.
- Hallazgos limitados a los datos de demostración de la tienda demo pública.
