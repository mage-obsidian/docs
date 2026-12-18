{% raw %}
# Motor Twig

**MageObsidian** incluye un motor de plantillas [Twig](https://twig.symfony.com/) que corre **junto** al `.phtml` nativo de Magento. Viene **incluido por defecto** con la instalación de los componentes —no tienes que activarlo. Se entrega como su propio módulo, así que puedes apagarlo sin afectar nada más.

> **Incluido por defecto, nunca obligatorio, totalmente retrocompatible.** Twig viene con la instalación pero nada te obliga —ni a ti ni a módulos/temas de terceros— a usarlo: `.phtml` sigue funcionando intacto, y adoptar Twig nunca es una migración. `.twig` y `.phtml` coexisten en el mismo tema, el fallback de temas funciona idéntico para ambos. Puedes escribir `.twig` una plantilla a la vez, solo `.phtml`, o [deshabilitar el motor por completo](#deshabilitar-twig).

---

## Por Qué Twig

Twig se posiciona con honestidad como una mejora de **experiencia de desarrollo** para el shell de plantilla del lado servidor —no como una feature de rendimiento de front. La página que llega al navegador es idéntica tanto si el shell fue un `.phtml` como un `.twig`; ambos compilan a PHP y corren en el servidor.

Lo que te aporta Twig sobre el `.phtml` crudo:

- **Auto-escaping de HTML por defecto** —la principal ganancia de seguridad. La salida se escapa salvo que la marques explícitamente como segura. El escaper `'html'` de Twig (`EscaperRuntime::setEscaper('html', …)`) delega directamente en `Magento\Framework\Escaper::escapeHtml($value, null)`, alineado con el escape de atributos de `ImageRenderer`: conserva entidades HTML ya codificadas como `&trade;` sin duplicarlas en `&amp;trade;`, y escapa `<`, `>`, `"`, `'` y cualquier `&` sin codificar.
- **Herencia de plantillas limpia** (`{% extends %}`, `{% block %}`, `{% include %}`) con la sintaxis familiar de Twig.
- **Una superficie restringida** —las plantillas expresan presentación, no PHP arbitrario.
- **Soporte de IDE de primera clase** para el lenguaje Twig.

El rendimiento de front sigue viniendo de la arquitectura de [islas Vue](vue/islands.md), que una plantilla `.twig` dirige exactamente igual que un `.phtml` (mediante el helper `render_vue`).

---

## Cómo Coexiste Con phtml

Magento despacha una plantilla a un motor **según su extensión de archivo** (`Magento\Framework\View\Element\Template::fetchView`). El motor nativo está registrado para `phtml`; este módulo registra una entrada más para `twig`:

- Un bloque cuyo `template="…​.twig"` lo renderiza Twig.
- Un bloque cuyo `template="…​.phtml"` sigue usando el motor PHP nativo.
- El mapa `engines` es un argumento de tipo array que **se fusiona entre módulos**, así que esto solo *añade* `twig` —nunca reemplaza `phtml`.

El fallback de temas no cambia: Magento resuelve una plantilla por ruta, agnóstico a su extensión, así que un tema hijo sobrescribe el `.twig` de un padre exactamente como sobrescribe un `.phtml`.

---

## Instalación

Nada que instalar. El módulo `mage-obsidian/module-modern-frontend-twig` es una dependencia de `mage-obsidian/component-modern-frontend`, así que `composer require mage-obsidian/component-modern-frontend` (la [instalación](../getting-started/installation.md) estándar) ya lo incluye. Arrastra consigo `twig/twig ^3.12`.

## Deshabilitar Twig

Twig es un módulo normal de Magento, así que deshabilitarlo es una sola línea —`.phtml` sigue funcionando exactamente igual:

```bash
bin/magento module:disable MageObsidian_ModernFrontendTwig
bin/magento setup:upgrade
```

Tras esto, la extensión `.twig` deja de estar registrada como motor. Vuélvelo a activar cuando quieras con `bin/magento module:enable MageObsidian_ModernFrontendTwig`. No hay feature flag —el estado habilitado del módulo *es* el interruptor.

---

## Una Primera Plantilla

Una plantilla `.twig` se renderiza dentro del contexto de su bloque de Magento. A diferencia de `.phtml`, no hay un `$this` implícito; el bloque se expone como la variable `block`:

```twig
{# view/frontend/templates/example.twig #}
<section class="example">
    <h1>{{ block.getTitle() }}</h1>

    {# Monta una isla Vue, exactamente como el renderVueComponent de phtml #}
    {{ render_vue('Acme_Catalog::ProductCard', { id: block.getProductId() }) }}
</section>
```

Cablealo desde el layout con cualquier bloque —para los helpers de MageObsidian (`render_vue`, `hero_icon`, …) usa un bloque que extienda `MageObsidian\ModernFrontend\Block\Template`:

```xml
<referenceContainer name="content">
    <block class="MageObsidian\ModernFrontend\Block\Template"
           name="acme.example"
           template="Acme_Catalog::example.twig"/>
</referenceContainer>
```

!!! warning "`include … only` descarta `block`"
    Las parciales incluidas con `{% include '…' with { … } only %}` no heredan `block`. Los helpers ligados al bloque lanzan un error si falta `block`, mientras que `style_rules` e `inline_style` leen `block` para detectar bloques ESI (`ttl > 0`) y pierden esa detección **en silencio** (emitiendo `<style>` en lugar de `data-mage-obsidian-style`). Pasa `block: block` (o `esi: true`) en `with`; consulta [Helpers y Filtros](../reference/twig.md#composicion-includes-embeds-y-macros).

---

## Caché

Twig compila cada plantilla a una clase PHP la primera vez que se renderiza. Esas clases son un tipo de caché real de Magento, **Twig Templates** (`twig_templates`), así que aparecen en `bin/magento cache:status` y en la grilla de Cache Management del admin junto a todos los demás:

```bash
bin/magento cache:clean twig_templates   # reconstruir las plantillas compiladas
bin/magento cache:flush                  # las incluye, como a cualquier otro tipo
bin/magento cache:disable twig_templates # compilar en cada request
```

Deshabilitar el tipo es la forma soportada de depurar una plantilla que parece trabada: no se escribe nada en disco y cada request recompila. Con esto activo la respuesta es notoriamente más lenta.

No deberías tener que limpiar esta caché después de un deploy. Las clases compiladas de Twig usan **directorios de caché generacionales** (`var/cache/twig/<signature>-<generation>/`) derivados de `BuildSignature`:

- **Sin carreras de borrado en vuelo:** cuando la caché se invalida o entra en vigor una firma nueva, MageObsidian cambia al nuevo directorio generacional sin borrar archivos PHP compilados mientras otras peticiones en curso los están ejecutando. Una tarea cron (`mage_obsidian_twig_prune_compiled_templates`, cada 15 minutos) poda las generaciones inactivas una vez superada una ventana de gracia segura (1 hora — `3600` segundos — por defecto).
- **Conjunto de paquetes y digest local de `.twig`:** `BuildSignature` combina las versiones de paquetes de Composer y los namespaces de plantillas con un digest determinista (`@local_twig`) de los archivos `.twig` locales bajo `app/design/` y `app/code/`. Desplegar o editar overrides `.twig` locales en un tema o módulo sin modificar `composer.lock` avanza automáticamente la generación incluso con `auto_reload=false` en producción, evitando el problema de `mtime` cuando Composer o un artefacto de release conserva marcas de tiempo más antiguas que la caché anterior.

En **modo developer** `{{ dump() }}` está disponible y una variable indefinida lanza un error (`strict_variables`) en lugar de renderizarse como cadena vacía. El auto-escaping de HTML siempre está activo, en todos los modos.

---

## Próximos Pasos

- [Helpers y Filtros](../reference/twig.md) — la referencia completa de funciones Twig de MageObsidian y filtros de escape.
- [Islas Vue](vue/islands.md) — cómo `render_vue` monta componentes.
{% endraw %}
