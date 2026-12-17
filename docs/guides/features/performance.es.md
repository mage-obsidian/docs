{% raw %}
# Performance y compatibilidad con la build-config nativa

**MageObsidian** sirve cada hoja de estilos y script a través de **Vite**, no de los pipelines legacy de Magento (Less/RequireJS). Eso cambia cómo se comportan los flags nativos de build y habilita una optimización opcional que conviene entender: el **critical CSS**.

Esta página cubre ambas cosas: la función opt-in de critical CSS, y cómo los flags `dev/js/*`, `dev/css/*` y `dev/template/minify_html` de Magento interactúan con un theme Obsidian.

---

## Critical CSS (opcional)

En un theme Obsidian, el único recurso que bloquea el render en el head es la hoja de Vite (`style.css`). El critical CSS inyecta el CSS above-the-fold dentro del `<head>` y difiere esa hoja, de modo que el primer pintado ya no la espera.

Viene **desactivado por defecto** y es **opt-in**.

### Reusa el flag nativo

No hay **ninguna config propia de MageObsidian**. La función reusa el interruptor de Magento, `dev/css/use_css_critical_path` (off por defecto). Al activarlo, MageObsidian inyecta el critical CSS del handle de layout actual y difiere la hoja.

### El defer es per-página, no global

El interruptor nativo también activa el `AsyncCssPlugin`, que reescribe **todos** los `<link rel="stylesheet">` de la respuesta a una carga asíncrona (`media="print"`) — de forma global. En cualquier página **sin** critical CSS inyectado, eso produce un flash de contenido sin estilos (FOUC).

MageObsidian lo evita:

- **Neutraliza el `AsyncCssPlugin` solo para themes Obsidian** (los themes legacy y el admin conservan el comportamiento nativo).
- Difiere la hoja **por página**, en el template del head, **acoplado a si existe critical CSS para el handle activo**. Una página sin critical mantiene la hoja bloqueante — nunca se difiere sin su contraparte inline, así que nunca hay FOUC.

### Generar el critical CSS

El critical CSS se extrae de la **página renderizada real** (para que refleje el markup above-the-fold de verdad) con [Beasties](https://github.com/danielroe/beasties), mediante un comando de consola:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle cms_index_index
```

El comando renderiza la URL, extrae el subconjunto crítico, reescribe el `url(...)` de los `@font-face` a una URL estática absoluta (root-relative) para que las fuentes self-hosted resuelvan al inyectarse en `<head>`, y escribe `<tema>/web/critical/<handle>.css` (desplegado junto con los assets estáticos del tema). Ten en cuenta que `mage-obsidian:frontend:critical-css` está protegido por `DevelopmentOnly` y rechaza ejecutarse cuando Magento está en modo `production`: extrae el critical CSS en un entorno de desarrollo o staging e incluye los archivos generados en el repositorio del tema, o ejecútalo antes de pasar el modo de despliegue a `production`.

| Opción | Default | Para qué |
|---|---|---|
| `--handle` | `cms_index_index` | Handle de layout del critical CSS. |
| `--url` | base URL segura del store | La página a renderizar. |
| `--store` | store view por defecto | Store a emular. |
| `--insecure` | off | Omite la verificación TLS (certificados self-signed de dev). |
| `--resolve` | — | Una entrada `host:port:ip` de curl, para entornos locales detrás de un host propio. |
| `--node` / `--bin` | `node` / bin incluido | Sobrescribe el binario de Node o el script extractor. |

### Qué páginas cubrir — depende de tu tráfico

El critical CSS se genera **por layout handle** — un archivo por handle, y solo las páginas cuyo handle tiene archivo generado reciben el tratamiento inline. No es un switch global; piénsalo como una optimización por página de entrada:

- El beneficio se concentra en la **primera página de la visita, con cache frío**. A partir de la segunda página, `style.css` ya está en el cache del browser y la petición bloqueante cuesta casi nada.
- Si tus visitantes entran mayormente por la home, el default `cms_index_index` cubre el grueso de la ganancia.
- Si la búsqueda orgánica o los anuncios aterrizan a los visitantes **directo en productos y categorías**, esas también son primeras páginas — genera sus handles también:

```bash
bin/magento mage-obsidian:frontend:critical-css --handle catalog_product_view --url https://store.example/un-producto.html
bin/magento mage-obsidian:frontend:critical-css --handle catalog_category_view --url https://store.example/una-categoria.html
```

Un caveat de granularidad: el critical CSS de un handle se extrae de **una página representativa** y se aplica a todas las páginas que comparten ese handle (todas las páginas de producto comparten `catalog_product_view`). La estructura above-the-fold normalmente es idéntica entre ellas; lo que una página específica necesite más allá del extracto simplemente llega con la hoja diferida — la corrección está garantizada, la optimización es parcial.

Cualquier handle sin archivo generado degrada a la hoja bloqueante.

El extractor conserva las reglas de estado `:root[data-*]`, como el selector de apariencia, el tema oscuro y las reglas de prepintado de autenticación y de contadores. Beasties las elimina del HTML estático, así que sin ellas el primer pintado de una página ignoraría su estado.

### Regenerar en cada deploy

`web/generated/critical/` es **output de build, no source distribuido**: un `composer update` del tema — o cualquier deploy que lo reemplace — borra los archivos generados. Incorpora la generación a tu pipeline de deploy como su **último paso**, con el sitio ya sirviendo el release nuevo (caches flusheadas, PHP-FPM reiniciado):

```text
setup:static-content:deploy  →  cache:flush + restart FPM  →  critical-css (por handle)  →  cache:clean full_page
```

Generar antes extrae el CSS del release *anterior* — o falla directamente contra un sitio a medio deployar. El `cache:clean full_page` final importa porque las páginas cacheadas antes de que existiera el archivo se renderizaron con el stub de fallback.

`mage-obsidian:frontend:doctor` avisa con **Critical CSS freshness** cuando un archivo de `web/critical/` es más antiguo que el `web/generated/css/style.css` del tema, que es lo que deja una compilación que omitió este paso. Consulta la [referencia de la CLI](../../reference/cli.es.md#mage-obsidianfrontenddoctor).

### Infraestructura read-only (Adobe Commerce Cloud)

El archivo generado se escribe dentro del directorio del tema activo, que es **read-only en runtime** en Adobe Commerce Cloud y deployments inmutables similares — mientras que la generación necesita el sitio vivo, que solo existe después de la fase de build. En esas plataformas, deja `dev/css/use_css_critical_path` apagado por ahora: las páginas siguen correctas con la hoja bloqueante. Está en consideración una ubicación de storage escribible en runtime (para que la generación pueda correr en un hook `post_deploy`).

### Activarlo

```bash
bin/magento config:set dev/css/use_css_critical_path 1
bin/magento mage-obsidian:frontend:critical-css --handle cms_index_index
bin/magento cache:flush
```

El flag tiene scope por store view. Si el archivo generado falta o no se puede leer, el head cae a un stub mínimo de `[v-cloak]` y la hoja bloqueante normal — la página siempre es correcta.

### Cuándo no usarlo

El critical CSS es un trade-off: inyecta CSS en cada página cacheada (más HTML) para eliminar una petición bloqueante. Si un proyecto no lo quiere, **deja `dev/css/use_css_critical_path` apagado** — la hoja sigue bloqueante, que detrás de Varnish con gzip/brotli y HTTP/2 ya carga en decenas de milisegundos. No hay que cambiar nada más.

---

## Flags nativos de build

### Merge y minify de JS/CSS — inertes (con `web/generated/` excluido)

`dev/js/merge_files`, `dev/js/minify_files`, `dev/css/merge_css_files`, `dev/css/minify_files` **no tienen efecto** sobre las etiquetas de assets de un tema Obsidian. Esos flags actúan sobre la `AssetCollection` de Magento; MageObsidian emite su CSS y JS directo desde la salida de Vite (el importmap, el `<link>`, el `<script type="module">`), que nunca entra en esa colección. Además, `MageObsidian_ModernFrontend` registra `web/generated/` en `dev/js/minify_exclude` para que `setup:static-content:deploy` nunca vuelva a minificar los bundles de Vite cuando `dev/js/minify_files` está activo para temas legacy.

### Minificación de HTML — desactivada globalmente para temas Obsidian

`dev/template/minify_html` se **desactiva para los temas Obsidian** mediante `MinifyHtmlThemePlugin` registrado en `etc/di.xml` **global** (el admin y los temas legacy siguen minificando, mientras las plantillas Obsidian/Twig quedan protegidas en peticiones del storefront, `crontab`, consumidores de colas y correos transaccionales). Por dos razones:

- En producción, sin `force_html_minification` ni SCD-on-demand, Magento devuelve la ruta a un template `.min` pre-generado **sin crearlo**; ese archivo nunca existe para el pipeline Vite/Twig (y corrompería la resolución `@parent` en áreas de segundo plano si no tuviera alcance global), por lo que el include fallaría con HTTP 500.
- El minificador por regex puede corromper el JSON inline que emite el runtime — `data-props` de las islas, `SiteConfig` v2, el importmap, el JSON-LD — un riesgo sin ganancia real (Varnish + gzip/brotli ya colapsan el whitespace; el delta post-compresión es ~1–3 %).

Puedes dejar el flag activo globalmente; ni el storefront ni los correos en cola de Obsidian se ven afectados.

---

## Eficiencia de red y DOM en runtime { #runtime-network-dom-efficiency }

- **Cero peticiones `customer/section/load` en frío:** cuando un visitante no tiene cookie `private_content_version` (y ningún módulo declara `requiredSections`), tanto el prefetch del `<head>` como `hydrate()` omiten por completo `GET customer/section/load`. En el servidor, un plugin `afterCheck` sobre `SessionStartChecker` asegura que cualquier `GET`/`HEAD customer/section/load` sin cookies retorne sin abrir una sesión PHP; consulta [Estado compartido](../vue/state.md).
- **Intercambio de fragmentos sin reflow y adopción de estilos por CSSOM:** las actualizaciones dinámicas de HTML (fragmentos de filtros/paginación y bloques ESI) pasan por `swapRegion(target, source)` y `createFragmentStyleAdopter()`, analizando el marcado en un documento inerte, adoptando payloads `[data-mage-obsidian-style]` mediante `CSSStyleSheet` (`document.adoptedStyleSheets`) y montando marcadores nuevos de forma idempotente con `mountIslands(target)`; consulta [Islas Vue](../vue/islands.md#dynamic-fragments).
- **Los intercambios de listado muestran progreso y mueven las tarjetas:** un cambio de filtro, orden o paginación en un listado activa la barra de progreso superior hasta que la petición termina, y los cambios solapados la mantienen hasta que termina el último. Las tarjetas que permanecen en la página se deslizan a su nuevo lugar con una animación FLIP de Web Animations que no bloquea, y las nuevas aparecen con un fundido. El intercambio nunca espera a estas animaciones y, con `prefers-reduced-motion`, las tarjetas se cambian sin movimiento.
- **Primer pintado de la cabecera:** la cabecera nativa adopta sus estilos de navegación antes del primer pintado, pinta sus contadores desde los valores de prepintado y, donde el navegador lo admite, retiene el primer render hasta su ancla de fin. Consulta [Primer pintado](../themes/components.es.md#header-first-paint).
- **Se eliminan las etiquetas de script de módulo repetidas:** desde 4.6.2 la respuesta HTML ya ensamblada quita las etiquetas `<script type="module" src="...">` externas y vacías que se repiten. Los scripts en línea, el contenido de `<template>` y los fragmentos ESI no cambian.
- **Slot `head.critical` previo al importmap:** `theme-base` renderiza `$block->getChildHtml('head.critical')` estrictamente antes de `<script type="importmap">` para que agentes tempranos de RUM/APM (como New Relic Browser) se inicialicen sin retrasar la resolución de módulos.

## Varnish y el back/forward cache

El VCL que genera Magento termina toda respuesta no estática con

```vcl
set resp.http.Cache-Control = "no-store, no-cache, must-revalidate, max-age=0";
```

sin importar lo que haya mandado la aplicación. `no-store` es justo la directiva
que Chrome lee como «esta página no se puede guardar», así que detrás de Varnish
el **back/forward cache queda apagado para toda la tienda**: cada «atrás» es un
documento nuevo en vez de la página que el visitante dejó, con su posición de
scroll incluida.

Sin eso no se rompe nada. Una tienda Obsidian monta sus islas sobre el marcado
que el servidor ya envió, así que la página llega terminada venga del
back/forward cache, de Varnish o de PHP — la suite end-to-end comprueba
exactamente eso y pasa con el VCL estándar. Lo que cuesta la cabecera es el
«atrás» *instantáneo*, no un «atrás» correcto.

Volver a activarlo es un cambio en el VCL, que pertenece a quien opera el borde y
no a este paquete. Son dos líneas:

```vcl
sub vcl_deliver {
    # Not letting browser to cache non-static files.
    if (resp.http.Cache-Control !~ "private" && req.url !~ "^/(pub/)?(media|static)/") {
        set resp.http.Pragma = "no-cache";
        set resp.http.Expires = "-1";
        if (obj.uncacheable) {
            set resp.http.Cache-Control = "no-store, no-cache, must-revalidate, max-age=0";
        } else {
            set resp.http.Cache-Control = "no-cache, must-revalidate, max-age=0";
        }
    }
```

`obj.uncacheable` ya se consulta unas líneas más arriba en la propia plantilla de
Magento, así que esto no introduce ningún concepto nuevo. Una página que Varnish
cacheó es por definición idéntica para todo el mundo, de modo que no contiene
nada que `no-store` proteja; el carrito, el checkout, la cuenta y
`customer/section/load` siguen con `no-store` porque son no cacheables y entran
por la primera rama. El navegador continúa revalidando antes de reutilizar nada:
`no-cache` prohíbe servirlo sin preguntar.

Después de cambiarlo hay que regenerar y recargar:

```bash
bin/magento varnish:vcl:generate --backend-host=<host> --backend-port=<port> --export-version=7 --output-file=/etc/varnish/default.vcl
```

### El bypass de `/checkout`

Esa misma plantilla se niega a cachear nada bajo `/checkout`:

```vcl
if (req.url ~ "/customer" || req.url ~ "/checkout") {
    return (pass);
}
```

El checkout de MageObsidian es una **cáscara cacheable** cuya mitad privada llega
por customer-data, así que esta línea tira ese diseño en silencio: la página la
rehace PHP en cada visita. Quitando `|| req.url ~ "/checkout"` se recupera. El
carrito y la página de éxito no se cachean en ningún caso: responden `no-store`
por sí mismos y Varnish los pasa por eso, que es la comprobación que de verdad
protege al comprador.

---

## Capacidades de caché de borde y límites de petición { #edge-cache-and-boundaries }

### `EdgeCacheCapabilitiesInterface` neutral respecto al proveedor

Los paquetes core consultan las capacidades de caché de borde exclusivamente a través de `MageObsidian\ModernFrontend\Api\EdgeCacheCapabilitiesInterface`, cuyos seis métodos booleanos responden si hay una caché de borde configurada (`isEdgeCacheConfigured()`) y activa (`isEdgeCacheActive()`), si la caché integrada está configurada (`isBuiltinCacheConfigured()`), si el borde gestiona `Vary` (`handlesVaryAtEdge()`), y si admite ESI (`supportsEsi()`) y la purga por etiquetas (`supportsTagPurge()`). El core incluye las implementaciones para caché integrada y Varnish con **cero nombres de clase o constantes de Fastly en el core**; las tiendas que usan Fastly u otro CDN conectan un adaptador que implemente `EdgeCacheCapabilitiesInterface`.

### Seguridad de caché en endpoints y Speculation Rules

- **Fragmentos JSON de búsqueda (`module-search`):** emiten cabeceras `Vary` explícitas alineadas con la diferenciación por tienda, moneda, grupo de cliente (`X-Magento-Vary`) y cabecera de fragmento para que ni el navegador ni el CDN mezclen respuestas entre vistas de tienda o segmentos.
- **Tarjetas de vistos y comparados recientemente (`/mageobsidian-catalog/recent/cards`):** omite `Cache-Control: public, max-age` sin variar en el navegador sobre HTML que contiene precios dependientes de grupo de cliente y moneda.
- **Hoja delta de CMS (`/mage-obsidian/cms/css`):** marcada como `NotCacheable` ante Full Page Cache / Varnish (evitando corrupción de `X-Magento-Vary` y CSS cruzado entre tiendas) mientras los navegadores revalidan condicionalmente mediante `ETag`.
- **Selectores ESI (`CurrencySwitcher`, `StoreSwitcher`, `switcher.ts`):** calculan `uenc` en el cliente a partir de `window.location.href` en lugar de incrustar el `uenc` de una petición en el HTML compartido del ESI.
- **Exclusiones fijas en Speculation Rules:** `SpeculationRules` aplica siempre exclusiones fijas no sobrescribibles para rutas que mutan estado o sesión (`directory/currency/switch`, `stores/store/switch`, `customer/account/logout`, `customer/account/logoutSuccess` y `checkout/*`), impidiendo que un prefetch o prerender especulativo cambie la moneda/tienda o cierre la sesión del comprador con independencia de la configuración del admin.
- **Staging, etiquetas de caché, dimensiones y límites de petición:**
  - `MenuTree` respeta `BlockCacheGuard` para que las vistas previas de Content Staging y estados no cacheables nunca se guarden en la caché de bloques de navegación.
  - Las respuestas del Web App Manifest incluyen etiquetas de identidad de caché de Magento, y `PageBuilder\ImageDimensions` cachea las dimensiones inspeccionadas de imágenes en la caché de Magento.
  - `etc/webrestrictions.xml` cubre los endpoints de MageObsidian bajo restricciones de sitio web; `RequireJsonContentType` se ejecuta estrictamente después de `StoreProcessor` en `etc/graphql/di.xml` para resolver cabeceras HTTP `Store` antes de validar `Content-Type` (`HTTP 415`); el filtrado del shell del storefront pasa de forma uniforme por `passesPath`; y el HTML legado `extra_actions` de Luma se elimina de la sección `cart`.

---

## Presupuestos de consultas del catálogo { #catalog-query-budgets }

!!! info "Novedad en 4.5"
    Cuatro rutas del catálogo que antes crecían con el tamaño de los datos ahora tienen un costo fijo.

- **Sección de wishlist.** `WishlistSection` ya no hidrata todos los ítems de la lista de deseos. Ejecuta una consulta ligera (`wishlist_item_id`, `product_id`) sobre `wishlist_item` unida al producto, limitada a los IDs de tienda compartidos de la lista y a los productos visibles en catálogo o búsqueda. La sección privada lleva `ids` (los IDs de producto), `itemIds` (un mapa `product_id => wishlist_item_id`), `saved` (se mantiene por compatibilidad) y un `count` que coincide con el conjunto filtrado. El costo no depende de cuántos ítems tenga la lista.
- **Reseñas de producto.** `ProductReviews` pagina en la colección (`setPageSize` y `setCurPage`) y carga los votos solo de las reseñas de la página actual. El promedio y el total salen del resumen agregado de reseñas de Magento, no de iterar todas las reseñas. Los enlaces de página son `<a href>` simples con `?review_page=N`, así que la paginación funciona sin JavaScript.
- **Landing de categoría.** `CategoryLanding::getItems()` ejecuta como máximo **dos consultas**, sin importar cuántas subcategorías haya: las subcategorías activas incluidas en el menú, ordenadas por posición, y una consulta agregada sobre los productos visibles y vendibles del website actual que devuelve el conteo de productos y una imagen representativa por subcategoría. El resultado se cachea por tienda, categoría y grupo de clientes, con las etiquetas `Category::CACHE_TAG_<id>` y `Product::CACHE_TAG_<id>` del producto representativo, así que un cambio en el catálogo lo invalida.
- **Fragmentos de búsqueda.** `MageObsidian\Search\Api\Fragment\SectionGateInterface` decide si se puede construir una sección de un fragmento:

```php
interface SectionGateInterface
{
    public function isAllowed(string $sectionName, RequestInterface $request): bool;
}
```

Las compuertas se inyectan como un pool en `SectionPool` y en `Renderer`. La compuerta de la sección de listado la deniega cuando la categoría actual tiene `display_mode = PAGE` (`Category::DM_PAGE`), así que el fragmento JSON de una categoría con bloque estático no devuelve listado y no ejecuta ninguna consulta de colección de productos. Un módulo que necesite la misma regla para su propia sección registra una compuerta en ese pool.

{% endraw %}

---

## Especulación por superficie { #speculation-surface }

!!! info "Novedad en 4.6"
    Las reglas de especulación ya no son una sola regla para toda la página. Una página de categoría o de búsqueda puede preparar antes sus primeras tarjetas de producto, y una tienda puede optar por renderizar la ficha de producto en segundo plano.

La carga especulativa (`mage_obsidian/speculation/*`, consulta las [rutas de configuración](../../reference/config-paths.md#speculative-loading)) sigue emitiendo una regla base, con tu modo y tu eagerness, para cada enlace interno. En una página de listado (una categoría o un resultado de búsqueda) puede añadir reglas para las tarjetas de producto, y todas comparten las mismas exclusiones: tus rutas, extensiones y selectores excluidos y las exclusiones fijas de las rutas que cambian estado. Las reglas de tarjetas además omiten cualquier enlace con fragmento `#`.

| Ajuste | Ruta | Por defecto | Efecto en una página de listado |
|---|---|---|---|
| Listing Cards Loaded Early | `mage_obsidian/speculation/listing_eager_cards` | `2` | Las primeras N tarjetas de producto, de `0` (desactivado) a `4`, se **precargan (prefetch)** en cuanto el navegador lo permite, sin esperar a un hover. |
| Prerender Products From Listings | `mage_obsidian/speculation/product_prerender` | `0` | Una ficha de producto se **prerenderiza** con eagerness `moderate`, es decir, cuando el visitante está a punto de abrirla. Se ignora si el modo base ya es `prerender`. |

Ambos ajustes necesitan que la carga especulativa esté activada, y ninguno cambia una página que no sea un listado.

**Lo que cuesta.** Un prefetch descarga un documento que probablemente es cacheable. Un prerender ejecuta la página: un `customer/section/load` no cacheable, sus scripts y las imágenes de su viewport, para una página que el visitante quizá nunca abra. Por eso `product_prerender` viene desactivado; actívalo en una tienda con la caché de página completa caliente, vigila la carga del origen y baja `listing_eager_cards` si los prefetch adicionales no compensan.

**Qué hace la página mientras se prepara.** Una página prerenderizada espera a su activación antes de iniciar el trabajo que solo tiene sentido para una página que se está viendo: los marcadores DOM de analítica (`view_item_list`, `select_item`) y los beacons de reporte que cuentan una vista de producto se retienen hasta que el visitante llega de verdad. Las métricas de visitantes reales informan una visita así con `navigation: "prerender"`; consulta [Métricas de visitantes reales](analytics.md#web-vitals).

### Una página preparada que quedó obsoleta

Una página con prefetch o prerender se construyó para el contexto del visitante en ese momento. Si el contexto cambia antes de abrirla, por ejemplo la moneda o la vista de tienda, la copia preparada mostraría el anterior.

Cuando una respuesta fija un contexto nuevo (la cookie `X-Magento-Vary` difiere de la que llevaba la petición) y la respuesta no es cacheable públicamente, el storefront añade `Clear-Site-Data: "prefetchCache", "prerenderCache"`. El navegador descarta entonces lo que tenía preparado y la siguiente navegación pide una página nueva. Se aplica solo en tiendas con la carga especulativa activada y un tema MageObsidian, y nunca en una respuesta pública y cacheable, de modo que no interfiere con Varnish ni con la caché de página completa integrada.

---

## Vue solo cuando hace falta { #vue-on-demand }

!!! info "Novedad en 4.6"
    Varias piezas que antes montaban una isla Vue en cada página ahora se renderizan como HTML simple y cargan Vue solo cuando el visitante las usa.

Se combinan tres cambios, y cada uno puede adoptarse por separado:

1. **Las islas esperan un motivo para montarse.** Además de `eager` y `visible`, una isla puede ser `idle`, esperar una `interaction` o esperar a que una sección de cliente tenga contenido (`section:<name>`). El runtime de Vue lo carga la primera isla que realmente se monta. Consulta las [estrategias de isla](../vue/islands.md#strategies).
2. **Los datos privados no necesitan Vue.** Los contadores y los nombres leen las secciones de cliente mediante un almacén neutro, así que la cabecera puede mostrar el número de artículos del carrito sin Pinia. Consulta [Leer secciones sin Vue](../vue/state.md#without-vue).
3. **La cabecera no necesita Vue.** Con `header_mode` en `native`, la navegación, el menú de cuenta, el menú móvil y los contadores son HTML, popovers y dos scripts pequeños; el minicarrito es un `<dialog>` cuyas líneas rellena una isla montada en la primera interacción; el panel de búsqueda y el contenedor de toasts también se cargan con la interacción o con el primer aviso. Consulta [La cabecera nativa](../themes/components.md#native-header).

En el listado de productos, las tres islas laterales (comparar, deseos y últimos artículos pedidos) se montan solo cuando su sección tiene contenido, y el estimador de envío del carrito se monta con la interacción, con su resumen ya en el HTML.

El resultado práctico es que una página cuyas islas están todas diferidas no descarga Vue ni Pinia hasta que el visitante usa alguna. Una página que aún tiene una isla `eager` o `visible`, como una caja de compra, carga Vue para ella como antes. Cuánto se ahorra depende del tema, de las islas propias de la tienda y de la red, así que mide tus páginas con las métricas de visitantes reales descritas arriba o con Lighthouse en lugar de dar por supuesta una cifra. Las mediciones de la versión 4.6.0 están en el [changelog](../../project/changelog.md#4-6-0).

!!! tip "Mantén tus propias islas fuera de la ruta crítica"
    Si añades una isla a una página, asígnale la estrategia más barata que siga siendo correcta y renderiza un markup del servidor que ya funcione. Consulta el costo de cada estrategia en las [estrategias de isla](../vue/islands.md#strategies).
