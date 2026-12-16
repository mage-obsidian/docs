{% raw %}
# Contenido CMS

**MageObsidian** trata el contenido CMS como parte de primera clase del storefront: una página puede renderizarse desde una plantilla versionada, un autor puede colocar una isla Vue dentro, y las clases de Tailwind escritas en el admin funcionan — incluso después de haber construido el tema.

---

## Una página CMS renderizada desde el tema

Una página cuyo texto pertenece al código —un aviso de privacidad, una política de envíos— debería viajar y traducirse con el tema, no vivir en una fila de base de datos que ninguna instalación reproduce.

Magento ya arma un handle de layout por página, así que el tema la marca:

```xml
<!-- <tema>/Magento_Cms/layout/cms_page_view_id_<identifier>.xml -->
<page xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xsi:noNamespaceSchemaLocation="urn:magento:framework:View/Layout/etc/page_configuration.xsd">
    <body>
        <referenceBlock name="cms_page">
            <arguments>
                <argument name="obsidian_template" xsi:type="string">Magento_Cms::privacy/policy.twig</argument>
            </arguments>
        </referenceBlock>
    </body>
</page>
```

La plantilla reemplaza el contenido guardado y **nada más cambia**: `cms_page` sigue en el layout, así que el título del documento, la meta description, las keywords, el breadcrumb y la clase `cms-<identifier>` del body siguen saliendo del registro CMS. El merchant recupera la página borrando el archivo de layout.

## Tipografía del contenido del autor

El preflight de Tailwind quita los estilos por defecto de `h2`, `ul` y `blockquote`, lo cual está bien para un storefront diseñado y mal para HTML que alguien pegó en el admin. Por eso cada página y bloque CMS se envuelve en `.cms-content`, y el tema estiliza eso.

Esas reglas van en la **capa base**:

```css
@layer base {
  .cms-content :is(h1, h2, h3) { font-family: var(--font-display); }
  .cms-content h2 { font-size: var(--text-h3); }
}
```

Tailwind declara el orden `theme, base, components, utilities`, así que un `class="text-3xl"` escrito en el CMS le gana a la regla de prosa por más específica que sea. Sin capa perdería: la clase estaría en la hoja de estilos y aun así no se aplicaría.

---

## Islas Vue desde el contenido

### Exponer una

La mayoría de los componentes no son candidatos: un formulario de producto necesita un producto en el registry, un contador de carrito pertenece al header. Así que cada módulo declara cuáles de sus propios componentes tienen sentido en contenido:

```xml
<type name="MageObsidian\ModernFrontend\Service\Cms\IslandRegistry">
    <arguments>
        <argument name="islands" xsi:type="array">
            <item name="product_carousel" xsi:type="array">
                <item name="component" xsi:type="string">Vendor_Module::catalog/ProductCarousel</item>
                <item name="label" xsi:type="string" translate="true">Carrusel de productos</item>
                <item name="description" xsi:type="string" translate="true">Una fila de productos de una categoría.</item>
                <item name="props" xsi:type="array">
                    <item name="limit" xsi:type="number">4</item>
                </item>
            </item>
        </argument>
    </arguments>
</type>
```

El array mergea entre módulos, así que cualquiera aporta el suyo sin tocar el engine. `props` son los defaults sobre los que se mergean los valores del autor.

### Colocarla

Desde el admin, **Insert Widget → Vue Island**. El desplegable de componentes es el registro intersectado con el manifest de Vite del tema: permitido **y** realmente construido, así que es imposible elegir un componente cuyo chunk daría 404.

A mano, la directiva `{{island}}`:

```
{{island "Vendor_Module::catalog/ProductCarousel" strategy="eager"}}

{{island component="Vendor_Module::catalog/ProductCarousel"}}{"limit": 8}{{/island}}
```

Los props van en el **cuerpo**, no en un parámetro: el tokenizer de directivas lee pares `key="value"`, así que las comillas del propio JSON cortarían el valor por la mitad.

Un componente no registrado no renderiza nada y deja el motivo en el log. `strategy` es `visible` (montar al hacer scroll) o `eager`; ver [Islas Vue](../vue/islands.md).

!!! note "Las islas necesitan el runtime del storefront"
    La directiva está disponible dondequiera que corra el filtro CMS de Magento, emails incluidos. En un email no hay bootstrap de islas, así que el marcador quedaría inerte.

---

## Contenido de Page Builder

Page Builder guarda una página como un bloque de HTML: cada elemento lleva `data-content-type`, y lo que el autor diseñó vive en elementos `<style>` escritos en la misma fila. El tema no lo parsea ni lo reescribe — renderiza lo que el autor guardó.

Alrededor tienen que pasar dos cosas.

### El diseño del autor sobrevive a la política

Page Builder escribe **dos** hojas de estilo, y no se parecen en nada. Lo que el autor diseñó va acotado a `#html-body [data-pb-style="…"]`. Lo que subió como fondo llega bajo una clase generada — la única hoja que escribe fuera de su propia convención.

Las dos son inline por construcción, así que una política que prohíbe estilos inline las descarta y la página se renderiza sin diseño, sin nada en consola que lo diga. MageObsidian entrega ambas a la plataforma para que las hashee.

La del fondo necesita un paso más. Page Builder construye su clase con `uniqid()`, así que la hoja es una cadena distinta en cada render y ningún hash sobrevive al siguiente. La clase se sustituye por una derivada de las reglas que contiene — en la hoja y en el elemento que la lleva — antes de entregar nada. Dos renders del mismo contenido producen entonces la misma clase, y el hash describe lo que el navegador recibe. `StyleBlock::GENERATED_SELECTOR` acepta los selectores válidos generados por Page Builder —incluidos `[data-element="inner"]`, `[data-appearance="…"]` y combinadores de hijo directo (`> *`)— y rechaza construcciones de inyección CSS (`@import`, `url(javascript:…)`, `expression(` o llaves desbalanceadas).

Los atributos `style="…"` en línea escritos directamente sobre elementos HTML de CMS o Page Builder los procesa `SecureInlineHtml` sin emitir jamás `'unsafe-hashes'` ni `'unsafe-inline'`: analiza el fragmento mediante DOM, normaliza las declaraciones, reemplaza `style="…"` por un atributo determinista `data-mo-style="<hash>"` y agrupa las reglas `[data-mo-style="<hash>"] { … }` en una única etiqueta `<style>` deduplicada y autorizada por un solo hash `sha256-…` en `style-src`.

Un `<style>` que un administrador escribió en un content type HTML se deja exactamente donde estaba. Ampliar la política a texto arbitrario del administrador es decisión del comerciante, no del tema.

### El comportamiento llega solo donde se pide

Casi todo lo que Page Builder renderiza es marcado terminado. Unos pocos content types son inertes sin script — un juego de pestañas muestra todos los paneles a la vez, un slider es una columna de diapositivas apiladas. Así que el comportamiento lo trae el contenido que lo pide, y una página que no pide nada no descarga nada.

Qué contenido pide qué es declarativo. Un módulo añade un tipo virtual nombrando el marcador y el comportamiento, y luego un ítem al mapa. Va en **`etc/frontend/di.xml`**:

```xml
<virtualType name="Vendor\Module\Model\PageBuilder\Detector\Map"
             type="MageObsidian\Storefront\Model\PageBuilder\Detector\MarkerDetector">
    <arguments>
        <argument name="marker" xsi:type="string">data-content-type="map"</argument>
        <argument name="module" xsi:type="string">Vendor_Module::js/map</argument>
    </arguments>
</virtualType>

<type name="MageObsidian\Storefront\Model\PageBuilder\Enhancer">
    <arguments>
        <argument name="detectors" xsi:type="array">
            <item name="map" xsi:type="object">Vendor\Module\Model\PageBuilder\Detector\Map</item>
        </argument>
    </arguments>
</type>
```

El marcador se compara contra la salida que Page Builder ya produjo, así que sirve cualquier literal que aparezca en ella — un atributo, una clase, un par `data-appearance` entero. Lo que necesite mirar más fino que una subcadena implementa `DetectorInterface` en vez de reutilizar `MarkerDetector`.

Cada comportamiento se emite una sola vez, hayan coincidido los detectores que hayan coincidido, en el orden en que el mapa los declara.

!!! warning "Declara en el área frontend, y mantén el mapa plano"
    Dos formas de perder el mapa entero sin ver un error.

    **El área importa.** Las entradas se mezclan por nombre de ítem sólo dentro de la misma área. Un argumento `detectors` declarado en el `etc/di.xml` global de un módulo queda *reemplazado* — no mezclado — por uno declarado en cualquier `etc/frontend/di.xml`, así que un solo contribuyente en el archivo equivocado borra pestañas, sliders y todo lo demás. Todo el mundo lo declara en `etc/frontend/di.xml`.

    **Mantenlo plano.** `detectors` es un array plano de objetos, y la configuración que cada uno necesita va en su tipo virtual. Los ítems anidados compilan vacíos — el argumento llega como array vacío, otra vez sin nada que lo delate.

### Añadir un content type propio

Page Builder permite que un módulo registre un content type propio, y lo que escriba su plantilla master se guarda literal. Ése es el único punto de extensión limpio que ofrece la plataforma, y es por donde un componente tuyo llega a la paleta del autor.

Hay dos formas, y cuál necesitas lo decide una sola pregunta: **¿este contenido depende de datos que tiene el servidor?**

| | Una isla | Una directiva de widget |
|---|---|---|
| Guarda | `<div data-mage-island data-component data-props>` | `{{widget type="…" template="…"}}` |
| Se renderiza | en el navegador, al hidratar | en el servidor, antes de enviar la página |
| Úsala cuando | el contenido es la configuración del propio autor | el contenido viene del catálogo, de un cliente, o de cualquier otra cosa que esté en la base de datos |
| Ya existen | `ObsidianMap`, `ObsidianBanner` | `obsidian_products` |

Nunca elijas la isla cuando la respuesta sean datos del servidor: el visitante no vería nada hasta que corriera JavaScript, y un rastreador no vería nada en absoluto.

#### La forma de isla, de punta a punta

**1. Escribe la conducta como un módulo plano.** Recibe un elemento raíz y lo mejora en su sitio, y no sabe nada de Vue. Ésta es la unidad testeable, y es lo que después el detector aplica sobre el content type nativo equivalente.

```ts
export function enhanceThing(root: HTMLElement, view: Window = window): boolean { … }
```

**2. Escribe el componente como una envoltura fina.** Renderiza el marcado que su conducta lee y la llama al montar. Si reimplementa algo, los dos divergen.

**3. Decláralo colocable** en el `etc/di.xml` del módulo, que es además lo que lo hace alcanzable por el widget de islas y por la directiva `{{island}}`:

```xml
<type name="MageObsidian\ModernFrontend\Service\Cms\IslandRegistry">
    <arguments>
        <argument name="islands" xsi:type="array">
            <item name="vendor_thing" xsi:type="array">
                <item name="component" xsi:type="string">Vendor_Module::pagebuilder/Thing</item>
                <item name="label" xsi:type="string" translate="true">Thing</item>
                <item name="props" xsi:type="array">
                    <item name="heading" xsi:type="string"></item>
                </item>
            </item>
        </argument>
    </arguments>
</type>
```

**4. Declara el content type** en `view/adminhtml/pagebuilder/content_type/vendor_thing.xml`. Su elemento `main` necesita los cuatro atributos que el escaparate busca, más el conversor de props que pliega los campos `prop_*` del formulario en un solo atributo JSON:

```xml
<attribute name="island" source="data-mage-island"/>
<attribute name="component" source="data-component"/>
<attribute name="strategy" source="data-strategy"/>
<attribute name="props" source="data-props" converter="MageObsidian_Storefront/js/converter/attribute/island-props"/>
```

**5. Escribe el formulario.** Cada campo visible se llama `prop_<nombre>` y se convierte en una prop. Tres campos ocultos llevan el marcador en sí — `island`, `strategy` y `component`, cuyo valor por defecto es la ruta en la que la construcción emite el componente:

```
/generated/Vendor_Module/components/pagebuilder/Thing.js
```

Al autor nunca se le ofrece un campo para eso. Y aunque alguien editara el marcado guardado a mano, el navegador resuelve ese nombre contra lo que produjo la construcción y no monta nada que no esté ahí — ver [Islas Vue](../vue/islands.md).

**6. Reserva la caja.** Añade un campo `min_height` y mapéalo a `<style name="min_height" source="min_height"/>`. La isla no lleva estado renderizado en servidor, así que sin esto la página se mueve al hidratar.

**7. Añade un `master.html`** de una sola línea — los atributos y nada más — y un `preview.html` que muestre lo que el autor configuró, enlazado directamente a esos atributos. Nada de lógica de negocio en Knockout: la mitad del editor es la parte que este proyecto no controla, y cuanto menos código nuestro corra ahí, menos puede romper una actualización del editor.

!!! warning "La ruta del formulario y la que emite la construcción son una sola cosa en dos archivos"
    Nada las reconcilia en tiempo de ejecución: renombra el componente y el marcador seguirá nombrando una ruta que ya no existe, y la isla dejará de montar en silencio. Fíjalo con un test que compare el valor por defecto del formulario con `ViteResolver::getComponentFile()` del nombre registrado — `ContentTypeIslandTest`, en `module-storefront`, hace exactamente eso.

#### La forma de directiva

Cuando el contenido es del servidor, la plantilla master guarda una directiva en vez del marcador. Hereda del mass converter de la propia plataforma y cambia sólo lo que necesites — `obsidian_products` no sobrescribe más que la plantilla que la directiva nombra — y decláralo bajo `<converters>` en la apariencia. Nada analiza el contenido guardado después: la directiva la expande el mismo filtro por el que ya pasa todo el contenido autorado.

---

## Widgets desde el admin

Todo widget que el core ofrece a un editor para el catálogo, los informes y las ventas se renderiza con el marcado propio del tema, sin RequireJS ni Knockout. Una instancia de widget guarda la plantilla con la que se colocó, así que el cambio a la plantilla del tema ocurre al renderizar y una instancia que ya está en una página sigue funcionando. Un comerciante que eligió una plantilla propia la conserva.

| Widget | Qué renderiza |
|---|---|
| Lista de productos | La tarjeta del listado, con muestras cuando la tienda las muestra. |
| Productos nuevos | La tarjeta del listado en una cuadrícula; la plantilla de lista se renderiza como la cuadrícula, y las tres plantillas de barra lateral como una lista compacta de nombres, imágenes o ambos. |
| Vistos recientemente, comparados recientemente | Una sección que permanece oculta hasta que el comprador tiene historial. Los ids viven en el almacenamiento local del navegador; las tarjetas llegan con una sola petición a `/mageobsidian-catalog/recent/cards`, que renderiza la misma tarjeta sin estilos en línea y sin cabeceras `Cache-Control: public, max-age` sin variar sobre HTML con precios. |
| Pedidos y devoluciones | La misma isla de la página de consulta de invitado, visible solo para un visitante que no ha iniciado sesión. |
| Enlace a página CMS, bloque CMS, enlace a categoría, enlace a producto | Las plantillas de servidor del propio core, que no llevan script. |

Las listas de vistos y comparados siguen `catalog/recently_products/*`:

- **Alcance.** Los ids se guardan bajo la tienda, el grupo de tiendas o el sitio web que indica el alcance, y una lista solo ofrece lo visto bajo el actual.
- **Vigencia.** Un producto más antiguo que la vigencia configurada para esa lista queda fuera.
- **Sincronización.** Con la sincronización activada, cada producto visto o comparado también se envía a `catalog/product/frontend_action_synchronize`, y la lista suma lo que recuerdan las secciones `recently_viewed_product` y `recently_compared_product`, de modo que el comprador conserva el historial en otro navegador.
- **Cantidad.** El widget pide al endpoint como máximo las tarjetas de su ajuste *Número de productos a mostrar*.

El producto que se está viendo nunca aparece en su propia lista de vistos. Un producto se registra como comparado cuando se añade a la comparación, y sigue en la lista después de quitarlo.

### Dónde puede colocarlos un editor

`content.aside` y `content.bottom` los declara `theme-base` dentro de `content`, con los nombres y las etiquetas que les da el core, así que un widget colocado en cualquiera de los dos aparece en toda página que tenga un área de contenido principal. Las barras laterales usan `sidebar.additional`, que declaran también los layouts de dos columnas además del de tres: bajo los filtros de una categoría o de una búsqueda van la lista de comparación, la lista de deseos (cuando `wishlist/general/show_in_sidebar` está activo) y los artículos del último pedido de un cliente con sesión. Cada una es una isla que lee su sección de customer data y se hidrata cuando se desplaza a la vista, y ninguna dibuja una caja vacía.

---

## Tailwind escrito en el CMS

El scanner de Tailwind lee archivos. El contenido CMS vive en una base de datos, así que una clase escrita en el admin es invisible para el build. MageObsidian lo cierra en dos pasos.

### En el build

```bash
bin/magento mage-obsidian:cms:export
```

Vuelca cada página y bloque a `var/mage-obsidian/cms/`, y el engine emite un `@source` para ese directorio. Córrelo **antes de construir el tema** y el build cubre exacto todas las clases que el contenido ya usa, sin ninguna lista que curar.

El export deja además la lista de clases que vio, que el build copia a su propia salida como `cms-candidates.json`. Ese es el baseline de lo que viene después.

Un tema se puede excluir en `theme.config.js`:

```js
export default {
    scanCmsContent: false,
};
```

### Después del build

Un autor que escribe una clase nueva al día siguiente no puede esperar un deploy. Así que el storefront compila la diferencia:

```
delta = clases(contenido CMS actual) − clases(baseline del build)
```

Es **derivado, nunca acumulativo**. No hay archivo que crezca ni reset que recordar: después de un build la diferencia da vacía sola y la hoja de estilos desaparece de la página.

El delta lo compila el binario standalone de Tailwind — un solo archivo, sin Node:

```bash
curl -sLO https://github.com/tailwindlabs/tailwindcss/releases/latest/download/tailwindcss-linux-x64
chmod +x tailwindcss-linux-x64
mv tailwindcss-linux-x64 bin/tailwindcss
```

Usa `-musl` en Alpine y `-arm64` en ARM. Se puede configurar otra ruta en `mage_obsidian/cms/tailwind_bin`. `TailwindCli::getBinaryPath()` resuelve el binario mediante `realpath` y exige que resida **estrictamente dentro del directorio raíz de Magento**: los enlaces simbólicos o rutas con `..` que salgan de la raíz se rechazan, y PHP nunca descarga binarios por red. `bin/magento mage-obsidian:frontend:doctor` compara la versión del binario con la versión instalada de `@tailwindcss/oxide` en `vite/` y avisa si difieren.

Como es el compilador de verdad, los valores arbitrarios funcionan: `p-[13px]` y `text-[17px]` compilan igual que `p-4`.

### Compilación asíncrona del delta y orígenes de contenido extensibles

Guardar en el admin nunca queda bloqueado esperando a Tailwind CLI:

- **Marca pendiente en `FlagManager` al guardar:** cuando un autor guarda una página o bloque CMS, `Observer\Cms\RegenerateDelta` registra un flag pendiente mediante `FlagManager` de Magento y retorna de inmediato sin lanzar un subproceso síncrono durante la petición HTTP del admin.
- **Cron por minuto y CLI `--pending`:** una tarea cron por minuto (`* * * * *`) comprueba el flag pendiente, compila el delta a partir de todos los orígenes registrados y limpia el flag solo cuando la compilación termina con éxito. Los operadores y hooks de despliegue pueden drenar deltas pendientes de forma explícita con `bin/magento mage-obsidian:cms:jit --pending` (que termina con `0` sin hacer trabajo si no hay nada pendiente), forzar una reconstrucción completa con `bin/magento mage-obsidian:cms:jit` o consultar el estado sin reconstruir mediante `--show`.
- **Pool extensible `ContentSourceInterface`:** `mage-obsidian:cms:jit` recolecta fragmentos HTML desde un pool configurable por DI de proveedores `MageObsidian\ModernFrontend\Service\Cms\ContentSourceInterface` (páginas CMS y bloques CMS por defecto). Los módulos de terceros añaden sus propias entidades registrando una implementación en el pool DI de `ContentSourceInterface`.
- **Extracción endurecida en `ClassCandidates`:** `ClassCandidates` descarta automáticamente tokens que contengan `\` o `::` (referencias a clases PHP) así como las clases estructurales maestras de Page Builder (`pagebuilder-*` y tokens auxiliares de `data-content-type`) para que selectores ajenos nunca contaminen la hoja CSS generada del CMS.

!!! warning "Sin el binario"
    No se rompe nada: guardar funciona, el storefront sirve lo que produjo el build, y las clases escritas desde entonces simplemente no se aplican. `mage-obsidian:frontend:doctor` lo reporta, avisa ante desviaciones de versión frente a `@tailwindcss/oxide` y nombra las clases que no pudo generar.

### Excluir contenido

El contenido pegado de otro lado —un embed de terceros— trae cientos de nombres de clase ajenos que ensuciarían tanto el build como el delta. Activa **Exclude from the CSS scan** en la página o el bloque y los dos lo omiten. El estilado que necesite tiene que venir con él.

---

## Cómo se sirve

El delta es una hoja de estilos bajo `pub/media`, pero se sirve por un controlador en una **URL fija**:

```
/mage-obsidian/cms/css
```

La config estándar de nginx de Magento manda `expires +1y` para cualquier `.css` bajo `/media/`, así que una URL estable ahí no se podría invalidar en un año — y una versionada pondría un `href` cambiante en el head de todas las páginas, invalidando la FPC entera cada vez que un autor escribe una clase nueva.

Aquí el href no cambia nunca y el trabajo lo hace el **ETag**: `Controller\Cms\Css` marca la respuesta como `NotCacheable` ante Full Page Cache / Varnish de Magento (evitando corrupción de `X-Magento-Vary` o cacheo cruzado de CSS entre tiendas), mientras los clientes revalidan de forma condicional con `ETag` y reciben los bytes nuevos apenas cambia el delta, dejando intactas las páginas HTML cacheadas. El `<link>` se emite solo mientras hay delta, así que la transición vacío↔no-vacío es lo único que cambia el HTML de una página.

---

## Notas Clave

- Las reglas generadas se envuelven en `@layer utilities`, uniéndose a la capa que la hoja construida ya declara: una clase compilada al vuelo se comporta exactamente como una que salió del build.
- Un delta por tema. La misma clase compila a CSS distinto contra tokens distintos.
- Sólo se ven las clases escritas en un atributo `class`. Una armada por JavaScript en runtime es invisible para cualquier scanner, aquí y en el build.
- El contenido del merchant **no** se pasa por Twig — sería ejecución arbitraria desde el admin. Las plantillas entran por `{{block ... template="....twig"}}` o por el argumento de layout de arriba.

---

## Próximos Pasos

- [Islas Vue](../vue/islands.md) — cómo se montan los componentes que se colocan aquí.
- [Build de Vite](vite-build.md) — dónde encaja el `@source` del contenido exportado en el pipeline.
{% endraw %}
