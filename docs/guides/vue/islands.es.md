# Islas Vue

En **{{ config.extra.components_name }}**, cada componente Vue renderizado desde una plantilla `.phtml` (o `.twig`) se monta como una **isla**: una app Vue autocontenida adosada a un único marcador en la página, hidratada de forma independiente del resto del documento.

El método puente de `.phtml` [`renderVueComponent`](../modules/phtml.md#2-renderizacion-de-componentes-vue) no emite un script de montaje en línea. Emite un marcador que un único bootstrap de página descubre y monta — por defecto solo cuando el marcador entra en el viewport.

Así se ve en una página de producto real sobre una conexión limitada: el HTML renderizado en el servidor pinta primero —legible antes de que se ejecute un solo byte de Vue— y luego las islas se hidratan a medida que llegan sus chunks:

<video controls muted playsinline preload="none" poster="/assets/islands-hydration.poster.png" aria-label="Una página de producto con la conexión limitada: el HTML renderizado en el servidor se pinta primero y luego las islas Vue se hidratan a medida que llegan sus chunks" style="max-width:100%;border-radius:8px" src="/assets/islands-hydration.mp4"></video>

<details class="mo-video-note"><summary>Qué muestra el vídeo</summary>
<p>Una página de producto con la conexión limitada: el HTML renderizado en el servidor se pinta primero y se lee antes de que se ejecute Vue; después las islas se hidratan a medida que llegan sus chunks.</p>
</details>

---

!!! stable "Estable desde 4.0"
    Las islas Vue son estables desde la 4.0. Consulta [Versiones y soporte](../../project/versioning.md) para saber qué cubre la garantía de la 4.x.

## Por Qué Islas

- **Un bootstrap por página, no uno por componente.** El runtime de Vue y el plugin de i18n se importan **una vez** y los comparten todas las islas, en lugar de que cada llamada a `renderVueComponent` los reimporte.
- **Costo cero cuando no se monta ninguna isla.** El bootstrap revisa primero si hay marcadores; si no los hay, retorna antes de importar Vue o el diccionario. Desde 4.6 el runtime de Vue lo carga la primera isla que realmente se monta, así que una página cuyas islas esperan todas una interacción o unos datos no envía Vue hasta que eso ocurre.
- **Lazy por defecto.** Los componentes por debajo del pliegue no se hidratan —ni siquiera se descarga su módulo— hasta que entran en el viewport. Los componentes que el comprador quizá nunca toque pueden esperar [una interacción o unos datos](#strategies).
- **Se preserva el aislamiento.** Cada isla sigue siendo su propia app Vue, así que un componente que falla o se re-renderiza nunca afecta a otro.

---

## Los Dos Modos

Una isla puede **poseer** su markup o **adoptar** el markup que renderizó el servidor. Esa elección decide si el componente aparece de la nada o si simplemente ya está desde el primer pintado.

| Modo | Quién posee el markup | Úsalo para |
|---|---|---|
| **mount** (por defecto) | el componente | UI que no existe sin JS: modales, drawers, toasts, autocomplete. Manténla lazy, o fuera del flujo del documento. |
| **hydrate** | la plantilla, adoptado por el componente | todo lo que esté por encima del pliegue y en el flujo: buy boxes, navegación, formularios. |

### mount

El marcador está vacío (o lleva un placeholder) y Vue renderiza el componente dentro, reemplazando lo que hubiera:

```php
<?= $block->renderVueComponent('Vendor_Module::Toast', $props, true) ?>
```

Es lo correcto cuando el componente no tiene un estado significativo del lado del servidor: un host de toasts no tiene nada que mostrar hasta que ocurre algo. Es incorrecto para cualquier cosa que ocupe espacio en la página: el contenedor está vacío cuando el documento pinta y crece cuando llega el chunk, empujando hacia abajo todo lo que está debajo.

### hydrate

La plantilla renderiza el estado inicial del componente y Vue se adosa a ese DOM en lugar de recrearlo:

```php
<?= $block->renderVueComponent('Vendor_Module::BuyBox', $props, true, $serverHtml, true) ?>
```

Nada se mueve, porque nada se inserta: el markup ya estaba en pantalla, y sigue siendo legible si el chunk tarda o no llega nunca.

Eso no es lo mismo que decir que la página *funciona* sin JavaScript. Depende del markup: el add-to-cart de la tarjeta de producto es un `<form>` real que postea a `checkout/cart/add`, así que funciona igual; el form de la isla del configurable no tiene action y sus swatches son botones, por eso sigue enviando un `<noscript>`. La hidratación preserva lo que el servidor renderizó — no lo vuelve funcional.

La hidratación es **opt-in** mediante ese quinto argumento, y a propósito. Vue adopta el markup del servidor solo si coincide con lo que el componente renderizaría; un markup que apenas lo aproxima no coincide y se re-renderiza, que es exactamente el reflow que este mecanismo existe para evitar. Pasar markup sin `$hydrate` lo mantiene como placeholder que Vue limpia al montar — seguro, y no peor que un contenedor vacío.

---

## Escribir el Markup del Servidor

El estado inicial debe coincidir con lo que renderiza el componente. Lo que cuenta es la estructura: **la secuencia de elementos, los anclajes de fragmento y el texto**. Las clases, los estilos y los atributos se comparan semánticamente, así que el orden de las clases y el formato del style son libres.

### Generarlo

La salida SSR de Vue marca un `v-for` con `<!--[-->` / `<!--]-->` y un `v-if` falso con `<!---->`, porque un fragmento no posee ningún elemento propio y la hidratación necesita saber dónde empieza y termina. Nadie debería transcribir eso a mano, así que el engine renderiza el componente por ti:

```bash
mage-obsidian:island-ssr --component path/to/BuyBox.vue --state ./state.mjs
```

- `--state` es un `.mjs` (o `.json`) con los valores que lee la plantilla. Un `.mjs` puede llevar los métodos que la plantilla invoca y un mapa `components` para componentes hijos; ejecútalo desde el harness de Vite para que sus imports resuelvan.
- `--props` pasa las props de la isla como JSON.

Solo se usa el `<template>` del componente —su `<script setup>` nunca se ejecuta—, así que no hace falta bundler ni navegador. Nada de esto llega a una tienda.

### Los anclajes

Pega el markup generado, reemplaza los valores por variables de plantilla y expresa los anclajes con los helpers en lugar de escribir comentarios HTML a mano:

{% raw %}
```twig
{% apply island_list %}
    {% for option in group.options %}<button …>{{ option.label }}</button>{% endfor %}
{% endapply %}

{% apply island_if(oldPrice) %}<span class="regular">{{ oldPrice }}</span>{% endapply %}
```
{% endraw %}

| Helper | Refleja | Emite |
|---|---|---|
| `island_list` | `v-for` | `<!--[-->` … `<!--]-->` |
| `island_if(cond)` | `v-if` sin `v-else` | el markup, o `<!---->` |

Un `v-if`/`v-else` no necesita helper: Vue renderiza la rama tomada sin ningún anclaje, así que un {% raw %}`{% if %}`{% endraw %} normal coincide. En `.phtml`, los equivalentes son `$block->islandList()` y `$block->islandIf()`.

De la indentación se encarga el framework: `renderVueComponent` elimina el whitespace entre etiquetas, que el compilador de Vue no espera y que de otro modo haría fallar la hidratación en todas las islas.

---

## Cómo Funciona

<ol class="mo-flow">
  <li>Twig <code>render_vue</code></li>
  <li>Marcador <code>data-mage-island</code></li>
  <li>Bootstrap de página</li>
  <li>Montaje o hidratación</li>
</ol>

### 1. El marcador (lado servidor)

```html
<div data-mage-island
     data-component="/static/.../generated/Vendor_Module/components/NavBar.js"
     data-props="{&quot;title&quot;:&quot;Welcome&quot;}"
     data-strategy="visible"
     data-hydrate>…markup del servidor…</div>
```

| Atributo | Significado |
|---|---|
| `data-mage-island` | Marca el elemento para que el bootstrap pueda descubrirlo. |
| `data-component` | URL del módulo compilado del componente a importar. |
| `data-props` | JSON seguro para atributos con las props. El navegador decodifica las entidades antes de `JSON.parse`. |
| `data-strategy` | `visible` (lazy), `eager`, `idle`, `interaction` o `section:<name>`; consulta las [estrategias de isla](#strategies). |
| `data-hydrate` | Presente cuando el contenido es el estado inicial del componente, no un placeholder. |

Las props las codifica el servicio `PropsEncoder`: hace `json_encode` y escapa como entidades `<`, `>`, `&`, `"` y `'` para que el valor no pueda salirse del atributo. Un valor no codificable (UTF-8 mal formado, un recurso, `NAN`/`INF`) lanza una excepción en lugar de emitir un marcador roto.

### 2. El bootstrap de página (lado navegador)

Un único script de módulo se inyecta una vez por página, justo antes de `</body>`, mediante el bloque `IslandsRuntime`. Al cargar:

1. Consulta el documento por `[data-mage-island]`. **Si no hay ninguno, se detiene ahí** — Vue nunca se importa.
2. Si los hay, entrega los marcadores al runtime de hidratación del framework, aportando el comportamiento concreto del navegador: import dinámico del componente, creación de la app, cableado de i18n y de `v-html-safe`, un `IntersectionObserver` para la estrategia `visible`, un callback de inactividad para `idle`, los listeners de eventos de `interaction` y un observador de secciones para `section:<name>`.
3. Cuando una isla está a punto de montarse, `loadIslandRuntime()` importa una sola vez el runtime de Vue, el plugin de i18n y la [directiva de HTML seguro](safe-html.md), en paralelo con el chunk del propio componente. Todas las islas posteriores los reutilizan.

Las apps se crean con `createSSRApp`, así que un marcador con `data-hydrate` se adopta y uno sin él se limpia y se monta. Vue elige el camino a partir del propio contenedor, por eso nada de esto necesita un flag.

Los especificadores de componentes normalizan automáticamente el sufijo `(\.min)?\.js` para que las URLs terminadas en `.js` y `.min.js` resuelvan a la misma clave de componente. En modo desarrollo, si una isla individual falla al montar (clave de componente desconocida, fallo de `import()` dinámico o excepción en `setup`), `islands.ts` emite un `console.warn` con el nombre del componente y el motivo del fallo, y continúa montando las demás islas hermanas de la página.

### 3. Estrategias de hidratación { #strategies }

La estrategia viene del argumento `$eager` de `renderVueComponent()` y del tercer argumento de `render_vue`. Un booleano sigue funcionando: `true` es `eager` y `false` es `visible`. Desde 4.6 una cadena nombra una estrategia:

| Estrategia | La isla se monta… | Úsala para |
|---|---|---|
| `eager` | de inmediato, al cargar la página. Sus chunks se precargan. | Componentes por encima del pliegue que necesitan Vue para ser correctos, con markup del servidor para hidratar. |
| `visible` (por defecto) | la primera vez que el marcador entra en el viewport. | Componentes por debajo del pliegue. |
| `idle` | cuando el navegador está inactivo (`requestIdleCallback`, o un breve temporizador donde no existe). | Algo que debe estar listo pronto pero no forma parte del primer pintado. |
| `interaction` | con el primer puntero, tecla, foco o entrada del comprador dentro del marcador, que se repite una vez que la isla está activa. | Un control de uso poco frecuente: un buscador, un panel lateral, un estimador. |
| `section:<name>` | cuando el marcador es visible **y** la sección de cliente `<name>` tiene contenido. | Un bloque que solo existe para algunos compradores: una barra lateral de deseos o de comparar, los últimos artículos pedidos. |

{% raw %}
```twig
{{ render_vue('Acme_Shop::cart/ShippingEstimator', props, 'interaction', estimatorShell) }}
{{ render_vue('Acme_Shop::wishlist/Sidebar', props, 'section:wishlist') }}
```
{% endraw %}

Una cadena que no sea ninguna de estas se renderiza tal cual y, en tiempo de ejecución, se trata como `visible`; en desarrollo el motor avisa con el nombre no reconocido. El nombre de `section:` puede contener letras, dígitos, `_` y `-`.

#### `interaction`

La isla queda como la renderizó el servidor, y la página ofrece al comprador los mismos controles de antes. La primera vez que el puntero entra, un toque comienza o el foco aterriza en cualquier punto del marcador, el motor **descarga por adelantado** el componente y el runtime de Vue, de modo que la mayor parte de la descarga haya terminado cuando el comprador se decide. Un `click`, un `keydown`, un `input` o un foco sobre un campo de texto es la **activación**: la isla se monta y luego el motor deja las cosas como estaban.

- Un campo de texto conserva su valor, su cursor y su selección, y recupera el foco.
- Un clic sobre un botón simple o sobre un `<summary>` se repite una vez en la isla ya montada, o en su equivalente si el DOM fue reemplazado.
- Un clic sobre un enlace, un botón de envío o una etiqueta se deja al navegador, que ya hace lo correcto.

Para que no se pierda nada mientras Vue carga, el markup del servidor debe poder usarse por sí solo: un auténtico `<form method="get">` en un buscador, o un `<details><summary>` que se abre de forma nativa. La isla lo complementa, no lo rescata.

#### `section:<name>`

La isla no hace nada hasta que la sección de cliente `<name>` tiene contenido: una lista `items` no vacía, o un `count`, `counter` o `summary_count` positivo. Después espera a que el marcador sea visible y se monta. Un comprador sin artículos en su lista de deseos no descarga nada para la barra lateral de deseos. El observador de secciones usa el [almacén neutro de secciones](state.md#without-vue), así que no necesita Vue para decidir.

#### Montar desde código

Un script que abre una isla por su cuenta, como un contenedor que atiende un clic y luego rellena un panel, importa `mountIslandNow` y `prefetchIsland` de `MageObsidian_ModernFrontend::js/island-runtime`. `mountIslandNow(element)` monta una sola vez, devuelve la misma promesa a las llamadas posteriores y la rechaza si la isla no llegó a montarse. `prefetchIsland(element)` inicia las descargas sin montar.

#### Lo que cuesta cada estrategia

Solo `eager` emite un `modulepreload` para los chunks del componente. `visible`, `idle`, `interaction` y `section:<name>` no emiten ninguno, de modo que el navegador dedica sus primeros segundos a la página y no a código que el comprador quizá nunca ejecute. Usa `eager` con moderación y elige la estrategia más barata que siga siendo correcta.

La hidratación es **idempotente**: el primer montaje reclama el elemento, así que una segunda llamada del observer para el mismo marcador no hace nada.

### 4. Eventos de ciclo de vida

Cada isla se anuncia en el [bus de eventos](events.md), así que cualquier cosa que necesite reaccionar a la hidratación — analítica, un widget de terceros, una medición — lo hace sin parchear el bootstrap.

| Evento | Payload |
|---|---|
| `island_mount_before` | `{ component, strategy, element }` |
| `island_mount_after` | `+ durationMs` |
| `island_mount_failed` | `+ error` |
| `page_ready` *(sticky)* | `{ url, islands }` — cuántos marcadores encontró el bootstrap |

`durationMs` mide el import y el montaje juntos, lo que lo convierte en un perfilador que no necesita flag de build ni extensión:

```js
events.observe('island_mount_after', ({ component, durationMs }) => {
    if (durationMs > 50) console.warn(component, durationMs);
});
```

Una página sin marcadores igual despacha `page_ready` con `islands: 0`, antes del retorno temprano que mantiene a Vue fuera de la página. Y como es sticky, un snippet que se registre *después* de que corrió el bootstrap lo recibe igual — el caso habitual de un tag manager diferido.

---

## Cómo Verificarlo

### El detector de drift

El markup del servidor reformula lo que renderiza el `<template>` del componente, y nada impide que los dos diverjan — peor: una clase que sólo existe del lado cliente Vue la reporta y luego la descarta, así que falla de forma invisible. Para eso está el chequeo en runtime.

Una hidratación que coincidió no toca el DOM: Vue compara `class` como conjunto y `style` como mapa, y una diferencia ahí sólo se loguea. Todo lo que no puede adoptar pasa por `handleMismatch`, que remueve el nodo del servidor y parchea el correcto. Entonces que el markup haya cambiado **es** el mismatch, exactamente, sin fixtures que mantener. En una build de desarrollo el bootstrap fotografía cada objetivo de hidratación, monta, compara y reporta el primer byte que difiere:

```
[MageObsidian] Island "MageObsidian_Catalog::catalog/ProductForm" hydrated with a mismatch — Vue replaced the server markup.
server: <button class="pdp__swatch pdp__swatch--text">
client: <button class="pdp__swatch">
                       ^ first difference at offset 412
```

Un subárbol marcado con el `data-allow-mismatch` de Vue se recorta de ambos lados, así que un valor que el servidor no puede predecir queda exceptuado en vez de reportado en cada carga.

La misma pasada reporta una **isla eager que cambió de tamaño al montar**, que es el salto que todo este mecanismo existe para evitar. El tamaño es la prueba honesta: un contenedor vacío que no ocupa espacio —un drawer, un host de toasts— no mueve nada y no es un defecto.

Ambos son sólo de desarrollo. Están condicionados a `__MAGE_OBSIDIAN_DEV__`, que la config de Vite define a partir de `NODE_ENV` — **no** a `import.meta.env.DEV`, que es falso en cualquier `vite build` porque Vite siempre construye en modo producción.

### Desde la línea de comandos

**`bin/magento mage-obsidian:frontend:doctor`** reporta las islas eager que todavía reemplazan su contenedor, tanto en plantillas de módulos como en overrides del tema.

### No uses CLS como criterio

Un buy box que aparece 200 ms después de que la página pinta puede puntuar 0.02 —cómodamente "bueno"— mientras muestra una página visiblemente rota, porque la métrica pesa la fracción del viewport que se movió. Mide lo que importa: si alguna isla cambia de tamaño después del primer pintado.

---

## Fragmentos Dinámicos y Estilos ESI { #dynamic-fragments }

Cuando una funcionalidad descarga HTML renderizado en servidor después de la carga inicial (filtros AJAX, fragmentos de drawers o refrescos parciales), nunca asignes cadenas crudas a `innerHTML`. Usa las primitivas del ciclo de vida de fragmentos del runtime (`mage-obsidian/runtime/islands.ts` y `MageObsidian_ModernFrontend::js/islands`):

- **`mountIslands(region: ParentNode = document)`:** descubre y monta los marcadores `[data-mage-island]` dentro de `region`. Los elementos montados se registran de forma idempotente (mediante `WeakSet` / marca de montaje), de modo que invocar `mountIslands` varias veces sobre el mismo subárbol DOM omite las islas ya montadas sin duplicar instancias de Vue ni listeners.
- **`swapRegion(target: Element, source: string | DocumentFragment)`:** actualiza un contenedor de forma segura y atómica:
  1. Analiza cadenas HTML dentro de un **documento inerte** (`document.implementation.createHTMLDocument('')`), garantizando que ningún script se ejecute y ningún subrecurso se descargue durante el parseo.
  2. Elimina todos los elementos `<script>` y atributos manejadores `on*`.
  3. Extrae los payloads `[data-mage-obsidian-style]` y los adopta con **`createFragmentStyleAdopter()`** mediante `CSSStyleSheet` / `document.adoptedStyleSheets` indexados por hash de contenido (deduplicados y compatibles con CSP estricta).
  4. Reemplaza los hijos de `target` de forma atómica e invoca `mountIslands(target)`.
- **Estilos en línea en ESI (`StyleTag::inline()`):** cuando `inline_style()` de Twig se renderiza dentro de un bloque ESI (como `primary-nav.twig`), emite atributos `data-mage-obsidian-style` en lugar de etiquetas `<style>` en línea para que la cabecera CSP de la página padre siga siendo válida y `createFragmentStyleAdopter()` aplique los estilos mediante CSSOM.

---

## Lógica Compartida en el Engine

La lógica de descubrimiento/hidratación vive en el engine de build JS (`mage-obsidian/runtime/islands.ts`) y está completamente inyectada por dependencias —sin referencias directas al DOM, a un bundler ni a Vue—, así que se testea unitariamente en Node. El cableado concreto (el `import` dinámico real, `createSSRApp`, `app.use(i18n)` y el observer) vive en el `web/js/islands.ts` del módulo.

---

## Notas Clave

- Una página sin islas no carga Vue — tenlo en cuenta al decidir entre una isla y el [patrón Vue inline](../modules/phtml.md).
- Usa `visible` por defecto; reserva `eager` para componentes por encima del pliegue, e hidrátalos. Para un control que el comprador quizá nunca use, `interaction` es todavía más barata, siempre que su markup del servidor funcione sin la isla.
- Las props deben ser codificables como JSON. Pasa datos planos (escalares, arrays, mapas), no objetos con recursos o cadenas no UTF-8.
- El diccionario de i18n es el `js-translation.json` nativo por locale de Magento, así que las islas comparten las mismas traducciones que el resto de la tienda.
- Un valor que el servidor no puede predecir (un id generado, un número formateado por locale) se puede exceptuar con `data-allow-mismatch` de Vue en lugar de perseguirlo.
- **Los iconos deben salir de la misma fuente en ambos lados.** `hero_icon()` emite `<svg><use href>`; un componente que importa `@heroicons/vue` emite un `<path>` en línea. Nunca pueden coincidir, así que un componente que hidrata usa el componente `Icon` del engine, que emite el mismo `<use>` cuando `base_static_url` comparte el origen de la página. Cuando `base_static_url` apunta a un host de CDN cross-origin (donde los navegadores bloquean `<use href>` entre orígenes), tanto `ViteResolver` (servidor) como `Icon.vue` (cliente) detectan la diferencia de origen y pasan de forma simétrica a resolución same-origin o SVG en línea para que los iconos se vean sin discrepancias de hidratación. Pasa también las clases al cuarto argumento de `hero_icon` — una clase que solo el cliente pondría se reporta y se descarta, así que nunca llegaría a aplicarse.

---

## Próximos Pasos

- Una isla también se puede colocar desde contenido CMS — por un merchant con un widget, o a mano con la directiva `{% raw %}{{island}}{% endraw %}`. Consulta [Contenido CMS](../features/cms.md).
- Consulta [Uso de JavaScript y Componentes Vue en Plantillas `.phtml`](../modules/phtml.md) para la referencia completa de `renderVueComponent`.
- La misma isla se puede montar desde una plantilla `.twig` mediante el helper `render_vue` — consulta el [Motor Twig](../twig.md).
