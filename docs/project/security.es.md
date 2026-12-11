---
description: "Borrador no publicado de la política de seguridad de MageObsidian: cómo reportar una vulnerabilidad de forma privada, versiones con soporte y plazos de respuesta."
published: false
status: unpublished-draft
---

# Política de seguridad (Borrador no publicado)

!!! warning "Borrador no publicado"
    Esta política de seguridad es un **borrador no publicado**, excluido de la navegación y de la compilación del sitio. Los plazos de respuesta y divulgación marcados con `[PLAZO]` están pendientes de confirmación, y los enlaces `/security/advisories/new` requieren activar previamente el reporte privado de vulnerabilidades de GitHub en cada repositorio antes de publicar esta página.

## Cómo reportar una vulnerabilidad

**No** reportes vulnerabilidades de seguridad mediante issues públicos de GitHub, pull requests, Discussions ni Discord.

Reporta las vulnerabilidades de forma privada usando el reporte privado de GitHub (**Security → Advisories → Report a vulnerability**) en el repositorio afectado:

- **Paquetes del framework y npm `mage-obsidian`:** [`mage-obsidian/framework`]({{ config.extra.gh_framework_url }}/security/advisories/new)
- **Módulos del storefront y `theme-base`:** [`mage-obsidian/storefront`]({{ config.extra.gh_storefront_monorepo_url }}/security/advisories/new)
- **Tema por defecto (`theme-default`):** [`mage-obsidian/theme-default`]({{ config.extra.gh_theme_default_url }}/security/advisories/new)

Incluye toda la información posible para reproducir y evaluar el problema con rapidez:

- Paquete o paquetes afectados y sus versiones.
- Versión de Magento Open Source, Mage-OS o Adobe Commerce, además de las versiones de PHP y Node.js.
- Pasos concretos de reproducción o una prueba de concepto mínima.
- Impacto potencial y cualquier sugerencia de corrección.

## Versiones con soporte

Los parches de seguridad siguen la política de [Versiones y soporte](versioning.md#versiones-con-soporte):

| Línea de versiones | Soporte de seguridad |
|---|---|
| Última minor de 4.x (framework, storefront, `theme-default`) | Recibe parches de seguridad. |
| Minors anteriores de 4.x | Actualiza a la última minor de 4.x (4.x mantiene compatibilidad de contrato); solo se hace backport cuando se anuncia de forma explícita. |
| 3.x | Congelada. Solo hotfixes de emergencia para vulnerabilidades críticas, publicados desde una rama `3.x` del repositorio afectado. |
| Anteriores a 3.x | Sin soporte. |

## Plazos de respuesta y divulgación

| Etapa | Plazo objetivo |
|---|---|
| Acuse de recibo inicial del reporte | `[PLAZO]` |
| Triaje y evaluación de severidad (reproducibilidad y alcance) | `[PLAZO]` |
| Corrección y publicación del parche — severidad crítica / alta | `[PLAZO]` |
| Corrección y publicación del parche — severidad media / baja | `[PLAZO]` |
| Divulgación pública (GitHub Security Advisory y entrada en el changelog) | `[PLAZO]` |

## Divulgación coordinada

Seguimos un proceso de divulgación coordinada:

1. Confirmamos el reporte en privado y trabajamos en la corrección dentro de una rama privada del advisory.
2. Publicamos la versión corregida en Packagist o npm junto con las notas de actualización cuando hacen falta pasos manuales.
3. Una vez disponible el parche, publicamos el GitHub Security Advisory y damos crédito a quien reportó el hallazgo si desea figurar.

## Alcance

**Dentro del alcance:** todos los paquetes mantenidos bajo la organización `mage-obsidian` (`framework`, `storefront`, `theme-default` y el paquete npm `mage-obsidian`).

**Fuera del alcance:**

- Vulnerabilidades en Magento Open Source, Adobe Commerce, Mage-OS o extensiones de terceros (repórtalas al proveedor correspondiente).
- Problemas que requieren privilegios de administrador ya existentes sin escalar por encima de los permisos previstos para ese rol.
- Hallazgos limitados a los datos de demostración de la tienda demo pública.
