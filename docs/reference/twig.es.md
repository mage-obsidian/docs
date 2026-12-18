---
description: "Las funciones y filtros de Twig que el motor Twig de MageObsidian ofrece a las plantillas."
---
{% raw %}
# Helpers y Filtros de Twig

Las funciones y filtros que se listan aquí forman parte de la superficie estable de 4.x (consulta [Versionado y soporte](../project/versioning.md)).

El motor Twig expone el puente phtml de MageObsidian como **funciones** Twig, y los escapers conscientes del contexto de Magento como **filtros**. Reflejan los métodos que ya usas en `.phtml`.

El bloque que renderiza se lee automáticamente del contexto de Twig, así que los renders anidados y recursivos cada uno apunta a su propio bloque —nunca le pasas `block` a estos helpers.

---

## Funciones

| Función | Mapea a | Devuelve |
|---|---|---|
| `render_vue(name, props = {}, eager = false, server_html = '', hydrate = false)`, con `eager` un `bool` o el nombre de una estrategia | `renderVueComponent()` | Un marcador de [isla Vue](../guides/vue/islands.md) (HTML seguro). |
| `__(text, ...args)` | El `__()` de Magento | Texto traducido con sustitución de argumentos `%1`/`%2` (auto-escapado). |
| `feature(name)` | `FeatureAvailabilityInterface::isAvailable()` | `true` cuando la tienda ofrece la funcionalidad; consulta [Disponibilidad de funcionalidades](#feature-availability). |
| `child_html(alias = '', use_cache = true)` | `getChildHtml()` | El HTML de un bloque hijo (seguro). |
| `hero_icon(name, set = 'solid', size = '24', class = '', inline = false)` | `getHeroIcon()` | Un `<svg>` de Heroicons (seguro). Con `inline` en `true`, las rutas del icono se incrustan en el markup en lugar de referenciarse desde el sprite, así que el icono se pinta sin una petición al sprite. Si no se puede leer el icono, recurre a la referencia al sprite. Las rutas también se incrustan automáticamente cuando los assets estáticos se sirven desde otro origen (`isStaticCrossOrigin()`). |
| `vite_url(path)` | `getViteFileUrl()` | URL de un archivo generado por Vite. |
| `component_path(name)` | `resolveComponentPath()` | URL resuelta de un componente por su nombre `Vendor::Component`. |
| `view_file_url(file_id, params = {})` | `getViewFileUrl()` | URL de un archivo de vista. |
| `json_ld(type, data = {})` | `renderJsonLd()` | Un `<script>` [JSON-LD de schema.org](../guides/features/structured-data.md) para un tipo personalizado (HTML seguro). |
| `image(src, options = {})` | `Image::render()` | Un [`<img>`/`<picture>`](../guides/features/images.md) amigable con CWV (HTML seguro). |
| `script(path)` | `ScriptTag::module()` | Una etiqueta `<script type="module" fetchpriority="low">` autorizada por CSP (con atributos SRI en páginas de pago) para un asset compilado con Vite (HTML seguro). |
| `style_rules(rules, attributes = {})` | `StyleTag::rules()` | Un `<style>` en línea autorizado por CSP construido a partir de un mapa `selector => declaraciones` (HTML seguro). Construye el CSS y lo entrega al mismo camino que `inline_style`, así que dentro de un bloque renderizado por ESI también emite el portador `data-mage-obsidian-style`. |
| `inline_style(css, attributes = {})` | `StyleTag::inline()` | Una etiqueta `<style>` en línea autorizada por CSP para CSS sin procesar (HTML seguro). Dentro de un bloque renderizado por ESI (como `primary-nav.twig`), emite un atributo `data-mage-obsidian-style` en vez de `<style>` para que la cabecera CSP de la respuesta padre siga siendo válida y el adoptador de estilos de fragmentos aplique las reglas en el cliente mediante `CSSStyleSheet`. |
| `adopt_fragment_styles()` | `StyleTag::adoptPending()` | Una etiqueta `<script>` en línea autorizada por CSP (HTML seguro) que adopta de forma síncrona, antes del primer pintado, los elementos `template[data-mage-obsidian-style]` pendientes de los bloques ESI en `document.adoptedStyleSheets`, y después los elimina. Colócala justo después de un bloque ESI como `primary_nav` en `header.twig`, para que las consultas de contenedor de ese bloque se apliquen en el primer frame. Si falta `adoptedStyleSheets`, no hace nada y las plantillas se quedan para el adoptador del cliente. |
| `inline_view_file(file_id)` | `ViewFileInliner::inline()` | Contenido de un archivo de vista estático resuelto por el fallback de temas, sin la cabecera de licencia SPDX inicial (HTML seguro). |

Twig admite argumentos nombrados, que vale la pena usar en cuanto una llamada llega a la cola de la firma de `render_vue`:

```twig
{{ render_vue('Acme_Catalog::BuyBox', props, true, server_html, hydrate = true) }}
```

Los helpers que emiten markup (`render_vue`, `child_html`, `hero_icon`, `json_ld`, `image`, `script`, `style_rules`, `inline_style`, `inline_view_file`, `adopt_fragment_styles`) están marcados como seguros, así que el auto-escaping de Twig deja su HTML intacto. Los helpers de URL devuelven cadenas planas y se auto-escapan como cualquier valor.

> **Nota:** `render_vue`, `hero_icon`, `vite_url`, `component_path` y `json_ld` requieren que el bloque que renderiza extienda `MageObsidian\ModernFrontend\Block\Template`. Si un `.twig` lo renderiza un bloque no relacionado, el helper lanza un error accionable que nombra el método ausente. `child_html` y `view_file_url` funcionan en cualquier bloque de Magento. `style_rules` e `inline_style` funcionan en cualquier bloque, pero leen `block` (o `esi`) del contexto de Twig para detectar bloques ESI (`ttl > 0`) — dentro de `{% include … only %}` sin `block`, pierden esa detección en silencio. `__`, `image`, `script`, `inline_view_file` y `adopt_fragment_styles` son independientes del bloque.

### Disponibilidad de funcionalidades { #feature-availability }

`feature(name)` pregunta a `MageObsidian\Storefront\Api\FeatureAvailabilityInterface` si la tienda actual ofrece una funcionalidad, combinando que el módulo esté activado con su configuración. Claves incluidas: `wishlist`, `compare`, `registration`, `reviews`, `newsletter`, `contact`, `login_as_customer` y `order_cancellation`. Una clave desconocida es `false` (fail-closed), y la función no recibe argumento de tienda: siempre responde para la tienda que se está renderizando. Los módulos añaden sus propias claves; consulta [Puntos de extensión](../guides/modules/extension-points.md#feature-availability).

```twig
{% if feature('reviews') %}
    {{ child_html('product.reviews') }}
{% endif %}
```

Prefiere `feature()` a comprobar una ruta de configuración en una plantilla: es la misma respuesta que usan el menú de la cuenta y los layouts.

### Helpers de formato

Una segunda extensión (`FormatExtension`) añade formato a nivel de framework, respaldado por servicios de Magento (no por el bloque, así que funcionan en cualquier `.twig`). Toda la salida es texto plano y se auto-escapa —ninguno está marcado como seguro. Cada uno tolera entrada `null`/vacía.

| Helper | Respaldado por | Uso |
|---|---|---|
| `value\|number` | `LocaleFormatter` | Agrupa un número según el locale de la tienda (`1234567` → `1,234,567`). |
| `date\|date_format(format = 'medium', part = 'date')` | `FormatExtension::storedDate()` / `TimezoneInterface` | Interpreta marcas de tiempo `Y-m-d H:i:s` guardadas en base de datos explícitamente en `UTC`, las convierte a la zona horaria configurada en la tienda activa (`TimezoneInterface::getConfigTimezone()`) y las formatea con `IntlDateFormatter` en el locale de la tienda (`ResolverInterface::getLocale()`). `format`: `short\|medium\|long\|full`; `part`: `date\|time\|datetime`. Evita desbordamientos de fecha dependientes del locale (como el salto al año 2034 en `es_CL`) y degrada con limpieza ante valores vacíos o inválidos. |
| `value\|stored_date(format = 'medium', part = 'date')` | `FormatExtension::storedDate()` | Para una marca de tiempo leída directamente de la base de datos (`Y-m-d H:i:s`, siempre en UTC) o un `DateTimeInterface`: la interpreta como UTC, la convierte a la zona horaria de la tienda y la formatea en el locale de la tienda. `format` y `part` son los de `date_format`. Devuelve una cadena vacía ante un valor vacío, `0000-00-00` o mal formado. `date_format` ya enruta esas cadenas por él; llama a `stored_date` cuando el valor siempre es una marca de tiempo guardada. |
| `html\|strip_tags` | `Filter\StripTags` | Quita el markup dejando texto plano. |
| `config(path, scope = 'store')` | `ScopeConfigInterface` | Un valor de configuración de tienda. |
| `url(route, params = {})` | `UrlInterface` | Una URL de framework para una ruta. |
| `media_url(path)` | base media de la tienda | Una URL bajo la base media de la tienda. |

El formato de comercio vive en el `PriceExtension` del módulo **storefront** (registrado en el motor vía DI — ver [Extender el motor](#extender-el-motor-twig)): `amount\|price(include_container = true)` y `amount\|currency(code = null)`, ambos `is_safe html` porque `PriceCurrency::format()` devuelve un `<span class="price">`.

### Ejemplos

```twig
{# Monta una isla Vue (hidratación perezosa por defecto) #}
{{ render_vue('Acme_Catalog::ProductCard', { id: block.getProductId(), featured: true }) }}

{# Monta una isla solo cuando el comprador interactúa con ella por primera vez #}
{{ render_vue('Acme_Shop::ShippingEstimator', props, 'interaction', shell) }}

{# Monta eager una isla por encima del pliegue (header, trigger del mini-cart) #}
{{ render_vue('Acme_Theme::MiniCart', { count: block.getItemCount() }, true) }}

{# Traduce texto — %1/%2 se sustituyen, la salida se escapa #}
<span>{{ __('Items %1 to %2 of %3', first, last, total) }}</span>

{# Renderiza un bloque hijo declarado en layout #}
{{ child_html('product.reviews') }}

{# Inserta un icono en línea #}
{{ hero_icon('shopping-cart', 'outline', '20') }}

{# Resuelve URLs #}
<link rel="stylesheet" href="{{ view_file_url('Acme_Catalog::css/extra.css') }}">
<script type="module" src="{{ vite_url('Acme_Catalog::js/widget') }}"></script>

{# Emite un tipo schema.org personalizado (@context/@type se añaden por ti) #}
{{ json_ld('FAQPage', { mainEntity: [{ '@type': 'Question', name: '¿P?', acceptedAnswer: { '@type': 'Answer', text: 'R.' } }] }) }}

{# Imagen amigable con CWV; ancho y alto detectados para assets Vendor::path #}
{{ image('Acme_Catalog::images/hero.jpg', { alt: 'Hero', fetchpriority: 'high' }) }}

{# Script de módulo autorizado por CSP, estilos en línea y archivo de vista en línea #}
{{ script('Acme_Catalog::js/widget') }}
{{ style_rules({ '.swatch-1': 'background-color: #111' }) }}
{{ inline_style(inline_view_file('Acme_Theme::critical/cms_index_index.css')) }}

{# Formato #}
<span>{{ product.getFinalPrice()|price }}</span>
<span>{{ block.getTotalCount()|number }}</span>
<time>{{ order.getCreatedAt()|date_format('long') }}</time>
<a href="{{ url('customer/account') }}">{{ config('general/store_information/name') }}</a>
```

> `render_vue` monta el componente con la estrategia `visible` (perezosa) por defecto. Para una isla por encima del pliegue (header, trigger del mini-cart), pasa `true` como tercer argumento para montarla `eager` —reflejando `$block->renderVueComponent($name, $props, true)` en `.phtml`.
>
> Desde 4.6 el tercer argumento es `bool|string`. Una cadena nombra una [estrategia](../guides/vue/islands.md#strategies): `'eager'`, `'visible'`, `'idle'`, `'interaction'` o `'section:<name>'`. Una cadena que no sea ninguna de ellas se emite tal cual y se monta como `visible`. Solo `eager` (o `true`) emite un `modulepreload` para los chunks del componente.

---

## Filtros

El escape de HTML ya es el default de Twig, así que no hay un filtro `escape_html` —basta con imprimir un valor. El entorno Twig vincula `EscaperRuntime::setEscaper('html', …)` con `Magento\Framework\Escaper::escapeHtml($value, null)` (alineado con el escape de atributos de `ImageRenderer`), de modo que las entidades ya codificadas como `&trade;` se conservan sin duplicarse en `&amp;trade;` mientras `<`, `>`, `"`, `'` y `&` sin codificar se escapan de forma segura. Los demás escapers conscientes del contexto reflejan el `$escaper->escape*` de Magento para los casos donde el escape de HTML es el contexto equivocado:

| Filtro | Mapea a | Úsalo para |
|---|---|---|
| `escape_url` | `escapeUrl()` | Un valor en un `href`/`src`. |
| `escape_html_attr` | `escapeHtmlAttr()` | Un valor en un atributo HTML. |
| `escape_js` | `escapeJs()` | Un valor inyectado en un contexto JS. |
| `escape_css` | `escapeCss()` | Un valor inyectado en un contexto CSS. |

Dos filtros adicionales envuelven marcado renderizado en servidor con las anclas de hidratación de Vue para que una isla se hidrate sobre salida de Twig sin escribir comentarios HTML a mano:

| Filtro | Mapea a | Úsalo para |
|---|---|---|
| `island_list` | `IslandMarkup::list()` | Envuelve un bucle renderizado en las anclas de fragmento de Vue (`<!--[-->…<!--]-->`), equivalente a `v-for`. |
| `island_if(condition)` | `IslandMarkup::if()` | Emite el marcado envuelto cuando `condition` es verdadero o el ancla vacía de Vue (`<!---->`) cuando es falso, equivalente a un `v-if` sin `v-else`. |

Tanto `island_list` como `island_if` declaran `pre_escape => 'html'` con `is_safe => ['html']`: las cadenas inseguras se escapan como HTML antes de envolverse, mientras que el marcado ya marcado como seguro (como un bloque `{% apply %}` con HTML renderizado) pasa intacto.

### Ejemplos

```twig
<a href="{{ block.getLink() | escape_url }}">Detalles</a>

<div data-label="{{ label | escape_html_attr }}"></div>

<script>
    const term = "{{ query | escape_js }}";
</script>

<style>
    .promo { color: {{ brandColor | escape_css }}; }
</style>

{% apply island_list %}
    {% for item in items %}
        <li>{{ item.name }}</li>
    {% endfor %}
{% endapply %}

{% apply island_if(showBadge) %}
    <span class="badge">{{ __('New') }}</span>
{% endapply %}
```

---

## Nombrar una plantilla: namespaces

Una referencia a plantilla se puede escribir como `Vendor_Module::path.twig`, o con un namespace: `@catalog/path.twig`. Ambas se resuelven por el fallback de temas de Magento, así que un tema hijo sobrescribe cualquiera de ellas igual que un `.phtml`.

Los namespaces se derivan de la lista de módulos habilitados en vez de declararse, así que no hay nada que registrar:

| Módulo | Siempre | Además, mientras ningún otro módulo lo reclame |
|---|---|---|
| `Magento_Catalog` | `@magento-catalog` | `@catalog` |
| `MageObsidian_Storefront` | `@mage-obsidian-storefront` | `@storefront` |

La forma con vendor nunca colisiona y nunca cambia, así que es la que una plantilla puede usar sin condiciones. La corta es la comodidad.

Cuando dos vendors publican el mismo nombre de módulo, el desempate lo gana el que realmente contiene plantillas — `MageObsidian_Catalog` extiende a `Magento_Catalog` con código y JS pero no envía ningún `view/*/templates`, así que `@catalog` es el del módulo core. Un empate que ninguno o ambos pueden romper se deja sin registrar en vez de decidirlo en silencio; decláralo en `di.xml` para zanjarlo:

```xml
<type name="MageObsidian\ModernFrontendTwig\Model\Template\TemplateNamespaces">
    <arguments>
        <argument name="namespaces" xsi:type="array">
            <item name="catalog" xsi:type="string">MageObsidian_Catalog</item>
        </argument>
    </arguments>
</type>
```

`bin/magento mage-obsidian:twig:namespaces` imprime la tabla resuelta y marca los nombres cortos perdidos por una colisión. Un namespace desconocido falla al cargar, sugiriendo los más parecidos.

---

## Composición: includes, embeds y macros

Todas las referencias usan la notación `Vendor_Module::path.twig`, resuelta por el fallback de temas de Magento —así que un tema hijo sobrescribe cualquier partial/macro igual que un `.phtml`. Prefiere componer plantillas antes que copiar markup.

**`{% extends %}` + `{% block %}`** — una base con regiones sobrescribibles:

```twig
{% extends 'Acme_Catalog::layout/base.twig' %}
{% block content %}
    {{ render_vue('Acme_Catalog::ProductCard', { id: block.getProductId() }) }}
{% endblock %}
```

**`@parent` — extender la plantilla que estás sobrescribiendo.** Un override de tema no puede hacer `{% extends %}` de su propio nombre: el fallback lo resuelve de vuelta al override y Twig entra en recursión. `@parent` es la copia un nivel más arriba de la cadena — la del tema padre, o la del módulo si no hay ninguno:

```twig
{# app/design/frontend/Acme/child/Magento_Theme/templates/html/header.twig #}
{% extends '@parent' %}

{% block nav %}
    {{ parent() }}
    <a href="/outlet">Outlet</a>
{% endblock %}
```

Cada copia resuelve su propio nivel, así que una cadena de tres temas funciona: el hijo extiende el del padre, el padre el de la base, y la base el del módulo. `TemplateHierarchy` analiza las plantillas con `@parent` mediante un tokenizador consciente de delimitadores que rastrea cadenas entrecomilladas, escapes con barra invertida, interpolación `#{…}`, comentarios Twig (`{# … #}`) y hashes/objetos anidados (`{{ {'a': {'b': 1}} }}`), de modo que las llaves internas nunca cierren antes de tiempo una expresión externa. En una plantilla de módulo `@parent` es un error — no hay nada por encima.

**`{% include %}` con `with`/`only`** — un partial parametrizado (`only` aísla el scope del partial):

```twig
{% include '@catalog/partials/badge.twig' with { label: 'New', tone: 'accent' } only %}
```

!!! warning "`only` también descarta `block` — y `style_rules` / `inline_style` pierden la detección de ESI en silencio"
    `render_vue`, `child_html`, `hero_icon`, `json_ld`, `vite_url`, `component_path` y `view_file_url` leen el bloque que renderiza desde el contexto. Una parcial incluida con `only` no lo hereda, así que pásalo — `with { block: block, … } only` — o el helper lanza un error diciendo exactamente esto.

    `style_rules` e `inline_style` también leen `block` (o `esi: true`) desde el contexto para detectar si la plantilla se renderiza dentro de un bloque ESI (`ttl > 0`). Dentro de `{% include … only %}` sin `block` (ni `esi: true`), **no** lanzan ningún error: pierden la detección de ESI en silencio y emiten una etiqueta `<style>` en línea en vez del portador `data-mage-obsidian-style`, lo que rompe la CSP cuando el fragmento ESI se sirve por separado. Pasa `block: block` (o `esi: true`) siempre que una parcial incluida con `only` llame a `style_rules` o `inline_style`. `image`, `script`, `inline_view_file`, `adopt_fragment_styles` y `__` no leen el bloque y funcionan dentro de cualquier parcial.

**`{% embed %}` — el equivalente de slots en Twig.** Incluye una carcasa y rellena sus bloques en el sitio de llamada. Ideal para cards/secciones cuyo armazón es compartido pero el contenido varía:

```twig
{# Acme_Catalog::components/card.twig #}
<article class="card">
    {% block media %}{% endblock %}
    <div class="card__body">{% block body %}{% endblock %}</div>
</article>

{# sitio de llamada — rellena los slots #}
{% embed 'Acme_Catalog::components/card.twig' %}
    {% block media %}{{ image(product.getImage()) }}{% endblock %}
    {% block body %}<h3>{{ product.getName() }}</h3>{% endblock %}
{% endembed %}
```

**`{% macro %}` — fragmentos reutilizables sin pasar por layout.** Importa una vez, llama muchas:

```twig
{% from 'Magento_Theme::macros/ui.twig' import nav_list %}
<nav>{{ nav_list(block.getNavigation().getItems(), 'nav-link') }}</nav>
```

---

## ViewModels en Twig

Mantén la lógica de datos fuera de la plantilla: ponla en un ViewModel (`ArgumentInterface`), regístralo como `<argument>` del bloque en el layout, y léelo desde Twig con el getter mágico del bloque.

```xml
<referenceBlock name="header-content" template="Acme_Theme::html/header.twig">
    <arguments>
        <argument name="navigation" xsi:type="object">Acme\Theme\ViewModel\Navigation</argument>
    </arguments>
</referenceBlock>
```

```twig
{# el argumento `navigation` → block.getNavigation() #}
{% for item in block.getNavigation().getItems() %}
    <a href="{{ item.url|escape_url }}">{{ item.label }}</a>
{% endfor %}
```

El mismo ViewModel puede registrarse en varios bloques (header, footer, …) para compartir una sola fuente de verdad —sin datos duplicados en las plantillas.

---

## Extender el motor Twig

El entorno Twig compartido lo construye `EnvironmentFactory`, cuyo argumento array `extensions` **se mergea entre módulos por clave de item** —como el `engines` de `TemplateEngineFactory`. Cualquier módulo añade sus filtros/funciones registrando un `Twig\Extension\ExtensionInterface` en ese array, sin tocar el motor:

```xml
<!-- Acme_Catalog/etc/di.xml — scope GLOBAL, no etc/frontend (ver nota) -->
<type name="MageObsidian\ModernFrontendTwig\Model\Template\EnvironmentFactory">
    <arguments>
        <argument name="extensions" xsi:type="array">
            <item name="acme_catalog" xsi:type="object">Acme\Catalog\Twig\CatalogExtension</item>
        </argument>
    </arguments>
</type>
```

Así es exactamente como el `PriceExtension` del storefront añade `price`/`currency`.

> **Decláralo en scope global, no en `etc/frontend/di.xml`.** Los argumentos array se mergean acumulativamente *dentro* de un scope, pero un scope de área **reemplaza** un array global en vez de mergear —lo que descartaría las extensiones del propio motor en el frontend. La extensión solo se instancia al construir el entorno (frontend), así que una declaración global es inerte en otros lados. Los nombres de filtro/función son un namespace compartido; prefija los de terceros para evitar colisiones (gana el último).

---

## Alias `child_html()` muertos { #dead-child-html }

`child_html('alias')` no renderiza nada cuando ningún layout declara un bloque o contenedor con ese nombre o alias `as`, y nada lo reporta. Desde 4.5, una comprobación estática de la CI del storefront recorre todos los archivos `.twig` de `storefront/packages/*` y `theme-default` buscando `child_html('…')` y `getChildHtml('…')`, reúne los atributos `name` y `as` declarados en el layout XML (más una lista de alias documentados del core de Magento) y falla cuando una llamada nombra un alias sin declarar. Conviene ejecutar la misma comprobación sobre tu propio tema.

---

## Próximos Pasos

- [Motor Twig](../guides/twig.md) — instalación y cómo Twig coexiste con phtml.
- [Islas Vue](../guides/vue/islands.md) — qué emite `render_vue` y cómo se hidrata.
{% endraw %}
