# Interceptores JS

Los interceptores permiten que un módulo cambie el comportamiento de las funciones JavaScript de otro módulo sin editar su código fuente. Son el equivalente JavaScript de los plugins PHP de Magento: los mismos hooks `before`, `around` y `after`, ordenados por `sortOrder`.

El build sustituye el módulo objetivo por un envoltorio generado, de modo que todo el que importe el objetivo recibe la versión interceptada. El archivo objetivo en disco nunca se modifica.

<ol class="mo-flow">
  <li><code>import</code></li>
  <li>Módulo virtual <code>\0interceptor:&lt;path&gt;</code></li>
  <li><code>before</code></li>
  <li><code>around</code></li>
  <li>Función original</li>
  <li><code>after</code></li>
</ol>

## Declarar un interceptor

Una declaración tiene dos partes: una **entrada de configuración** que indica qué interceptar y un **módulo interceptor** que contiene los hooks.

### La entrada de configuración

Se declara bajo la clave `interceptors` del `module.config.ts` del módulo que incluye el interceptor (`view/frontend/web/module.config.ts`). La clave es el nombre del interceptor:

```javascript
export default {
    interceptors: {
        PromoPriceInterceptor: {
            name: "PromoPriceInterceptor",
            target: "Vendor_Catalog::js/price.js",
            interceptor: "Vendor_Promo::js/interceptors/price.js",
            sortOrder: 20,
        },
    },
};
```

| Campo | Significado |
|---|---|
| `name` | Identificador único del interceptor (opcional; por defecto toma la clave del objeto). Aparece en advertencias y errores. |
| `target` | El módulo `.js` o `.ts` a interceptar, como `Vendor_Module::path`. Obligatorio: una entrada sin él se ignora. |
| `interceptor` | El módulo `.js` o `.ts` que exporta los hooks, como `Vendor_Module::path`. Obligatorio: una entrada sin él se ignora. |
| `sortOrder` | Orden de ejecución, de menor a mayor. Por defecto `10`. |
| `active` | Ponlo en `false` para desactivar el interceptor. |

Ambas rutas usan la forma `Vendor_Module::path`, así que la herencia de temas aplica: si un tema sobrescribe el archivo objetivo o el del interceptor, el build usa la sobrescritura.

Si dos archivos `module.config.ts` declaran el mismo nombre de interceptor, sus entradas se fusionan y la posterior gana campo a campo. Así un módulo o un tema cambia el `sortOrder` de un interceptor ajeno, o lo desactiva (`active: false`).

### El módulo interceptor

El módulo interceptor exporta una función por hook. El nombre de la exportación es el tipo de hook seguido del nombre de la exportación del objetivo, con su primera letra en mayúscula:

| Exportación | Intercepta | Firma |
|---|---|---|
| `beforeFormatPrice` | `formatPrice` | `(subject, ...args)` |
| `aroundFormatPrice` | `formatPrice` | `(subject, proceed, ...args)` |
| `afterFormatPrice` | `formatPrice` | `(subject, result, ...args)` |

`subject` son las exportaciones del módulo objetivo. `this` apunta al mismo objeto, pero las funciones flecha no ven `this`, así que prefiere `subject`.

- **`before`** puede devolver un arreglo para reemplazar los argumentos que reciben los siguientes hooks y la función original. El arreglo contiene solo los argumentos, sin `subject`. Cualquier otro valor de retorno deja los argumentos intactos.
- **`around`** decide si la función original se ejecuta y cómo: llama a `proceed(...args)` para continuar la cadena, o devuelve un valor sin llamarla para cortocircuitar.
- **`after`** recibe el resultado y debe devolver el resultado que se pasa adelante, aunque no lo haya cambiado.

Para interceptar la exportación por defecto del objetivo, nombra el hook `beforeDefault`, `aroundDefault` o `afterDefault`.

Los hooks se ejecutan en este orden: todos los `before`, luego los `around` envolviendo la función original y por último todos los `after`. Dentro de cada tipo, el `sortOrder` más bajo va primero. En `around`, eso significa que el `sortOrder` más bajo es el envoltorio más externo.

## Un ejemplo completo

`Vendor_Promo` ajusta cómo `Vendor_Catalog` formatea los precios.

El objetivo, en `Vendor_Catalog`:

```javascript
export function formatPrice(amount, currency) {
    return `${currency} ${amount.toFixed(2)}`;
}
```

El interceptor, en `Vendor_Promo`, en `view/frontend/web/js/interceptors/price.js`:

```javascript
export function beforeFormatPrice(subject, amount, currency) {
    return [Math.round(amount * 100) / 100, currency];
}

export async function aroundFormatPrice(subject, proceed, amount, currency) {
    if (amount === 0) {
        return "Free";
    }
    return proceed(amount, currency);
}

export function afterFormatPrice(subject, result, amount, currency) {
    return amount > 100 ? `${result} *` : result;
}
```

Y la entrada de configuración mostrada arriba, en el `module.config.ts` de `Vendor_Promo`.

Con esto en su lugar, quien llame a `formatPrice` recibe una `Promise` que resuelve a:

| Llamada | Resultado |
|---|---|
| `await formatPrice(10.005, "USD")` | `"USD 10.01"` |
| `await formatPrice(0, "USD")` | `"Free"` |
| `await formatPrice(250, "USD")` | `"USD 250.00 *"` |

Este ejemplo se ejecutó contra el arnés de pruebas del propio motor (`generateInterceptors` y el gestor de interceptores, con la misma disposición de módulos) y produjo los tres resultados anteriores.

## Verificarlo en el build

El plugin de Vite `mage-obsidian:interceptors` genera los interceptores cuando arranca el build. Lee las exportaciones del módulo objetivo y de los módulos interceptores de forma **estática** (con `es-module-lexer`, sin ejecutar ningún archivo en Node) y reemplaza cada importación de un objetivo interceptado por un **módulo virtual** cuyo id es `\0interceptor:<ruta absoluta del objetivo>`. El módulo generado importa el archivo original con la query `?originalIntercepted`, reexporta sin cambios las exportaciones no interceptadas, importa tus módulos interceptores, registra cada hook y reexporta a través de un proxy solo los métodos interceptados.

Qué revisar cuando un interceptor falla o no se aplica:

- Reinicia el build o el servidor de desarrollo tras cambiar una declaración: los interceptores se generan una vez por tema, al iniciar el build.
- Lee la salida del build. El motor imprime `Target module not found for identifier: …` o `Interceptor module not found: …` cuando un `Vendor_Module::path` no se resuelve y omite esa entrada.
- Un hook cuyo nombre no coincide con ninguna exportación directa del objetivo **hace fallar el build** con `[mage-obsidian:interceptors] Interceptor "<name>" (…) exports "<hook>", but <target> does not export "<method>"`. Si el objetivo usa `export * from`, el error también indica que las reexportaciones en estrella no se pueden comprobar de forma estática.
- Apuntar `target` o `interceptor` a un archivo `.vue` **hace fallar el build** con `[mage-obsidian:interceptors] … Only .js and .ts modules can be intercepted` o `Interceptors must be .js or .ts modules`.
- `[mage-obsidian:interceptors] themeName option is missing` indica que el plugin se configuró sin tema y no se genera ningún interceptor.

## Límites

- **Las exportaciones se leen de forma estática, sin ejecutar el módulo.** Tanto el objetivo como el interceptor se analizan en tiempo de build con `es-module-lexer` en lugar de importarse en Node, de modo que las globales del navegador (`window`, `document`) y los imports `Vendor_Module::path` funcionan en ambos archivos. En cambio, las exportaciones añadidas o reemplazadas en tiempo de ejecución no son visibles y cualquier sintaxis que `es-module-lexer` no pueda analizar hace fallar el build.
- **No se admiten componentes `.vue`.** Solo los módulos `.js` y `.ts` pueden ser objetivo o interceptor. Apuntar a un componente de archivo único `.vue` hace fallar el build.
- **No se admiten reexportaciones `export * from` en el objetivo.** Las reexportaciones en estrella no se pueden inspeccionar de forma estática: si el objetivo solo reexporta una función mediante `export * from`, interceptarla hace fallar el build. Exporta la función desde el propio módulo objetivo.
- **Todo método interceptado devuelve una `Promise`.** El proxy generado ejecuta la cadena de hooks de forma asíncrona (`await`), así que cada función interceptada devuelve una `Promise` aunque la original sea síncrona. Quien la llame debe usar `await`. Las exportaciones no interceptadas del objetivo se reexportan sin cambios.
- **Una exportación inexistente hace fallar el build.** Si un interceptor exporta un hook (`before…`, `around…`, `after…`, incluido `…Default`) cuyo método objetivo no existe en el módulo objetivo, la generación lanza un error y detiene el build.
- **No se puede interceptar una clase ni un constructor.** El proxy envuelve la función interceptada en un envoltorio asíncrono, así que `new` falla. Mueve la función que quieres interceptar a una función exportada normal.
- **Solo las funciones exportadas ejecutan hooks.** En tiempo de ejecución, si una exportación interceptada no es una función, el proxy devuelve el valor original sin tocar y el hook no se ejecuta.
- **Todo lo que empiece por `before`, `around` o `after` se lee como un hook.** No exportes funciones auxiliares desde un módulo interceptor con esos prefijos. Las exportaciones con cualquier otro nombre se ignoran.
- **Los hooks son por función, no por punto de llamada.** Todo el que importe el objetivo recibe la versión interceptada, sin forma de excluir a un solo llamador.
