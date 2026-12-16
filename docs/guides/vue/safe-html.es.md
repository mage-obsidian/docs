{% raw %}
# Pintar HTML de forma segura

Algunos valores llegan a un componente como HTML que el componente no escribió: un precio que la plataforma ya formateó, los términos y condiciones que un comerciante escribió en el admin, un mensaje de sesión de otro módulo. El `v-html` de Vue inserta ese marcado tal como llega. **MageObsidian** le da a cada isla `v-html-safe`, que pinta el mismo valor a través de una lista fija de etiquetas y atributos.

---

## Cómo se usa

```vue
<template>
    <span class="minicart-price" v-html-safe="item.product_price"></span>
    <div class="terms" v-html-safe="agreement.content"></div>
</template>
```

La directiva se instala en cada [isla de Vue](islands.md), junto al plugin de i18n, así que no hay nada que importar ni registrar. Lo mismo vale para los componentes hijos y para los componentes de módulos de terceros.

- Cuando el valor cambia, el elemento se vuelve a pintar con el valor nuevo. Cuando se repite, el elemento no se toca.
- `null` y `undefined` dejan el elemento vacío. Cualquier otro valor que no sea texto se pinta como su representación en texto.
- El texto que nunca es HTML sigue yendo en `{{ }}`. `v-html-safe` es solo para valores que traen marcado.

Los paquetes del storefront no usan `v-html` en ningún lado, y un test de su CI falla si aparece uno.

---

## Qué conserva

| Grupo | Etiquetas |
|---|---|
| En línea | `a`, `b`, `i`, `em`, `strong`, `s`, `u`, `span`, `small`, `mark`, `abbr`, `cite`, `q`, `sup`, `sub`, `br`, `code`, `kbd`, `samp`, `var`, `wbr` |
| Bloques | `p`, `div`, `h1`–`h6`, `ul`, `ol`, `li`, `dl`, `dt`, `dd`, `blockquote`, `pre`, `hr` |
| Tablas | `table`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`, `caption`, `colgroup`, `col` |

En cualquiera de esas etiquetas se conservan estos atributos: `title`, `hidden`, `role`, `lang`, `dir`, `class`, `data-price-type` (y todos los `data-*`), además de los atributos ARIA accesibles de estado, región viva y relación: `aria-label`, `aria-labelledby`, `aria-describedby`, `aria-live`, `aria-hidden`, `aria-atomic`, `aria-current` y `aria-sort`. Algunas etiquetas conservan unos pocos más:

| Etiqueta | Atributo | Se conserva si |
|---|---|---|
| `a` | `href` | resuelve a `https:`, `http:`, `mailto:` o `tel:` |
| `a` | `target` | es `_blank`, `_self`, `_parent` o `_top` |
| `a` | `rel` | siempre, tal como se escribió |
| `blockquote`, `q` | `cite` | misma regla que `href` |
| `li` | `value` | es un número entero |
| `ol` | `start`, `reversed` | `start` es un entero, también negativo |
| `td`, `th` | `colspan`, `rowspan` | entre 1 y 1000, y entre 1 y 65534 |
| `th` | `scope`, `headers` | asociaciones accesibles de cabeceras de tabla (`col`, `row`, `colgroup`, `rowgroup` / tokens de celdas cabecera) |
| `colgroup`, `col` | `span` | entre 1 y 1000 |

### Enlaces

Un enlace se juzga por la dirección a la que resuelve en la página, no por cómo empieza su texto. `javascript:` y `data:` se rechazan se escriban como se escriban, con mayúsculas mezcladas, espacios o caracteres de control en medio. Un enlace rechazado conserva su texto y pierde su destino.

Un enlace a otro origen recibe `noopener` y `noreferrer` en su `rel`, tenga el `target` que tenga. Eso incluye las direcciones escritas para parecer relativas, como `//host/ruta` o `/\host/ruta`: resuelven a otro origen, así que se tratan como tales. Los enlaces dentro de la tienda, `mailto:` y `tel:` conservan su `rel` tal como se escribió.

---

## Qué descarta

- **Una etiqueta fuera de la lista** pierde la etiqueta y conserva su texto en el mismo lugar: `<font>Oferta</font>` se pinta como `Oferta`.
- **El contenido que no es texto legible** se va con su etiqueta: `script`, `style`, `template`, `iframe`, `frame`, `frameset`, `object`, `embed`, `noscript`, `link`, `meta`, `title` y cualquier cosa fuera del espacio de nombres HTML, como SVG y MathML. Los comentarios también se descartan.
- **Las imágenes no están soportadas.** `img` y `picture` se descartan y nunca se descargan.
- **Cualquier otro atributo** se descarta, y `id`, `name` y `style` siempre: los dos primeros pueden pisar globales de los que depende la página, y los estilos en línea pueden reacomodarla. Los manejadores de eventos como `onclick` nunca sobreviven.

El contenido del comerciante que usaba imágenes, estilos en línea o ids los pierde, y hay que ajustarlo a la lista.

---

## Perfiles de Sanitización Extensibles { #custom-profiles }

Cuando un módulo necesita etiquetas o atributos opt-in adicionales para una superficie específica sin relajar la política global por defecto, registra un perfil con nombre mediante `registerSafeHtmlProfile(name, policyExtension)` desde `MageObsidian_ModernFrontend::js/safe-html`:

```ts
import { registerSafeHtmlProfile } from 'MageObsidian_ModernFrontend::js/safe-html';

registerSafeHtmlProfile('catalog-specs', {
    extraAttributes: {
        abbr: ['data-unit'],
    },
});
```

```vue
<template>
    <div v-html-safe:catalog-specs="product.specTableHtml"></div>
</template>
```

Los perfiles con nombre se aplican **únicamente** en los puntos de uso que indican el argumento del perfil (`v-html-safe:<perfil>`), manteniendo intacta la línea base de `v-html-safe`. Todos los perfiles siguen aplicando el parseo en documento inerte y rechazan `<script>`, manejadores `on*` y esquemas de URL inseguros (`javascript:`, `data:`).

---

## Cómo funciona

El valor se analiza con `DOMParser` en un documento sin contexto de navegación: mientras se lee, no se ejecuta ni se descarga nada. Después, la directiva recorre ese árbol y construye nodos nuevos en la página, uno por uno, copiando solo lo que la lista permite, y los inserta con `replaceChildren`.

Nunca asigna `innerHTML` ni vuelve a convertir el resultado en texto. Un sanitizador que limpia el marcado, lo serializa y deja que el navegador lo vuelva a analizar abre la puerta a que el segundo análisis no coincida con el primero. Construir los nodos directamente elimina ese paso.

---

## En los tests

Los componentes que usan la directiva la necesitan registrada cuando se montan en un test unitario:

```ts
import { mount } from "@vue/test-utils";
import safeHtml from "MageObsidian_ModernFrontend::js/safe-html";

mount(MiniCart, { global: { plugins: [safeHtml] } });
```

Mapea `MageObsidian_ModernFrontend::js/safe-html` en `vitest.config.js` igual que los demás módulos del framework. El módulo también exporta `sanitizeHtml(valor)`, que devuelve el `DocumentFragment` que la directiva insertaría.

---

## Notas clave

- **No está en el marcado del servidor.** La directiva pinta al montarse, así que el HTML que renderiza no forma parte del estado inicial que el servidor genera para una isla. En una isla que se hidrata, pon `data-allow-mismatch` en el elemento para que el detector de deriva lo ignore.
- **Sobrescribir un componente.** Un tema que sobrescribe un componente del storefront debe mantener `v-html-safe` donde el original lo usa. El CI del storefront solo cubre sus propios paquetes.
- **Los estilos en línea igual llegan al reporte de CSP.** Chromium reporta una violación de `style-src` contra la política de la página mientras analiza un valor que trae un atributo `style`, aunque el documento analizado es inerte y el estilo se descarta. El error de consola es el analizador leyendo el atributo, no el estilo aplicándose.
- **`class` se copia tal como viene.** Solo puede reutilizar clases que el build ya produjo, pero alcanzan para mover o tapar partes de la página, así que el valor igual tiene que venir de una fuente confiable.

---

## Próximos pasos

- [Islas de Vue](islands.md): el runtime que instala la directiva.
- [Componentes Vue](components.md): cómo escribir componentes.
{% endraw %}
