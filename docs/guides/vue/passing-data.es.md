{% raw %}
# Pasar datos a las islas

Una isla lee datos que no escribió: las props que le pasa una plantilla, los customer-data sections, la configuración incrustada en la página, la respuesta de un endpoint JSON. Casi todos salen de la base de datos de Magento, y el adaptador de base de datos de Magento devuelve cada columna como texto, sea cual sea su tipo y diga lo que diga el docblock de la interfaz. Los tipos de TypeScript no se comprueban cuando la página corre, así que un campo declarado como `number` puede traer `"1"` sin que nada avise hasta que una comparación falla en silencio.

Esta guía fija una regla para cada lado del cable y muestra los decodificadores de `MageObsidian_ModernFrontend::js/payload`, que convierten un valor tal como lo entrega la plataforma al tipo con el que el componente lo compara.

---

## Qué sale mal

El storefront 4.3.2 corrigió un bug que bloqueaba todos los pedidos del checkout de una página en las tiendas con términos y condiciones manuales. Hicieron falta tres cosas a la vez:

- la configuración del checkout reenviaba las filas de acuerdos que armó el core, sin convertirlas;
- la base de datos entregaba el `mode` de cada acuerdo como el texto `"1"`;
- el checkout leía la lista con `as Agreement[]` y comparaba `mode === 1`.

El acuerdo manual nunca mostraba su casilla, así que el pedido salía sin él y el servidor lo rechazaba. Cada capa se veía bien por separado, y los tests unitarios pasaban porque su fixture decía `mode: 1`, un valor que la plataforma nunca envía.

---

## Los canales

| Canal | Quién lo arma | Cómo llega al código |
|---|---|---|
| Props de la isla | un ViewModel, codificado por `PropsEncoder` con `json_encode` | `defineProps<…>()`, sin comprobación en runtime |
| Customer-data sections | casi todos el core: `cart`, `customer`, `wishlist`, `compare-products`… | `customerData.section(nombre)`, un `Record<string, unknown>` |
| Configuración incrustada | ViewModels, en atributos `data-*` o en `<script type="application/json">` | `JSON.parse(…)` |
| JSON fuera del webapi | controladores como el login por ajax o las sugerencias de búsqueda, y las cookies que escribe el core | `response.json()` o el valor analizado de una cookie |

Las respuestas del webapi REST son la excepción. Magento convierte cada campo al tipo que declara su interfaz de servicio antes de enviar la respuesta, así que el tipo declarado es el real y no hay nada que decodificar.

---

## En el servidor: cada campo por separado

Un ViewModel que arma datos para una isla convierte cada campo que envía, uno por uno, y nunca reenvía un array que armó el core. Este es el arreglo de 4.3.2:

```php
'items' => array_map(
    static fn (array $agreement): array => [
        'agreementId' => (int)($agreement['agreementId'] ?? 0),
        'mode' => (int)($agreement['mode'] ?? 0),
        'content' => (string)($agreement['content'] ?? ''),
        'checkboxText' => (string)($agreement['checkboxText'] ?? ''),
        'contentHeight' => (string)($agreement['contentHeight'] ?? ''),
    ] + $agreement,
    array_values($data['agreements'] ?? [])
),
```

El `+ $agreement` del final conserva los campos que agregó otro módulo, así que un componente que sobrescribe el del storefront todavía puede leerlos.

Un payload queda exento: la configuración de cada método de pago. Pertenece al módulo del método y el storefront no conoce su forma, así que se pasa tal como llega, y el componente que la lee decodifica los campos que usa.

PHP codifica un array vacío como `[]`, y un array cuyas claves son 0, 1, 2… como un array JSON, aunque el código lo use como mapa. `map()` lee los dos.

---

## En los tests: los valores que envía la plataforma

Los fixtures traen los valores tal como los entrega la plataforma:

- ids y cantidades como texto: `"7"`, `"2.0000"`;
- indicadores como `"0"` y `"1"`.

El test espera entonces el valor convertido. Un fixture que ya trae el valor convertido, como `mode: 1`, prueba el código contra datos que nunca recibe. Lo mismo vale para el test PHP de un ViewModel: aliméntalo con textos y comprueba con `assertSame` los tipos que devuelve.

---

## En TypeScript: decodificar una vez, donde entra

Decodifica cada payload una sola vez, en el composable o el componente que lo lee, con un decodificador declarado a su lado. No lo afirmes con `as Tipo`. El tipo de TypeScript sale del decodificador, así que los dos no pueden separarse.

```ts
import { computed } from 'vue';
import { useCustomerData } from 'MageObsidian_ModernFrontend::js/customer-data';
import { list, shape, text, type Decoded } from 'MageObsidian_ModernFrontend::js/payload';

const compareItem = shape({ id: text(''), name: text(''), product_url: text(''), remove_url: text('') });
const compareSection = shape({ items: list(compareItem), listUrl: text('') });

export type CompareItem = NonNullable<Decoded<typeof compareItem>>;

const customerData = useCustomerData();
const section = computed(() => compareSection(customerData.section('compare-products')));
const items = computed(() => section.value?.items ?? []);
```

El decodificador corre dentro del mismo `computed` que lee el section, así que solo vuelve a correr cuando el section cambia. La configuración incrustada funciona igual:

```ts
const agreement = shape({ agreementId: int(0), mode: int(0), checkboxText: text(''), content: text('') });

const agreements = list(agreement)(config.agreements?.items);
```

`list(agreement)` descarta un elemento que no es un objeto, así que una fila rota nunca pinta un acuerdo vacío.

- **Los ids son texto**, salvo que el código haga aritmética con ellos. Los sections envían los ids como texto y las props como números, y `text('')` convierte `"7"` y `7` en la misma clave.
- **Los valores por defecto son explícitos.** Cada fábrica recibe el valor que se usa cuando el campo falta o no encaja. Conserva el que el componente ya muestra cuando falta el dato.
- **Los campos que no declaras se conservan.** Un tema que sobrescribe un componente y necesita un campo que agregó otro módulo decodifica el valor otra vez con una forma que lo declara. Un valor decodificado se decodifica en sí mismo:

```ts
const region = shape({ region: text('') })(agreement)?.region ?? '';
```

---

## La API de `js/payload` { #payload-api }

Cada fábrica devuelve un decodificador, una función que recibe cualquier valor y nunca lanza.

| Fábrica | Acepta | Si no |
|---|---|---|
| `int(def)` | un entero; un texto decimal cuyo valor es entero, como `"7"` o `"2.0000"` | `def` |
| `num(def)` | un número finito; un texto decimal como `"19.9900"` | `def` |
| `bool(def)` | `true`, `1`, `"1"`, `"true"` como activo; `false`, `0`, `"0"`, `"false"`, `""` como inactivo | `def` |
| `text(def)` | un texto; un número finito, convertido a texto | `def` |
| `list(item)` | un array: decodifica cada elemento y descarta los que quedan en `null` | `[]` |
| `map(item)` | un objeto o un array: decodifica cada valor y descarta los que quedan en `null` | `{}` |
| `shape(campos)` | un objeto que no es un array: una copia con cada campo declarado decodificado, y los demás campos conservados | `null` |
| `strictShape(campos)` | un objeto que no es un array: un objeto plano nuevo que contiene **solo** los campos declarados y decodificados (las claves no declaradas se descartan) | `null` |

Un texto decimal son dígitos con un signo menos opcional y una parte fraccionaria opcional. No se usa `Number()`, porque acepta lo que la base de datos nunca envía: `""` y `"  "` dan `0`, `"0x1A"` da `26` y `"1e3"` da `1000`.

El valor por defecto puede ser de otro tipo. `int(null)` da `number | null`, y dentro de `list` o de `map` los elementos `null` se descartan. `Decoded<typeof decodificador>` da el tipo que devuelve un decodificador.

Usa `shape(campos)` para objetos extensibles de ViewModels o sections donde un tema hijo puede volver a decodificar campos adicionales aportados por otro módulo. Usa `strictShape(campos)` para contratos cerrados del runtime (como `SiteConfig`) o payloads no confiables del cliente o del DOM donde cualquier clave no declarada debe descartarse en la frontera. `shape`, `strictShape` y `map` arman objetos nuevos sin modificar el valor recibido; una clave `__proto__` nunca altera `Object.prototype`.

Para usar el módulo en un test unitario, mapea `MageObsidian_ModernFrontend::js/payload` en `vitest.config.js` igual que los demás módulos del framework.

---

## Contexto de tienda: `store()` y `resetStore()` { #store-context-store-and-resetstore }

En lugar de leer variables globales `window.*` o analizar `#mage-obsidian-site-config` a mano, importa `store()` desde `mage-obsidian/runtime/store.ts`:

```ts
import { store } from 'mage-obsidian/runtime/store.ts';

const context = store();
const baseUrl = context?.baseUrl ?? '/';
const locale = context?.locale ?? 'en_US';
const currencyPattern = context?.currency.pattern ?? '%s';
```

- **Cero globales en `window.*` y cero hashes CSP.** `store()` lee `<script id="mage-obsidian-site-config" type="application/json">` directamente del DOM una sola vez, lo valida con `strictShape()` y memoiza el resultado en el ámbito del módulo sin leer ni escribir propiedades en `window.*`.
- **Metadatos completos de formato de moneda.** Bajo [`SiteConfig` v2](../../reference/contract.md#siteconfig-v2), `context.currency` entrega `{ code, precision, decimalSymbol, groupSymbol, groupLength, pattern }` generados en el servidor desde `Magento\Framework\Locale\FormatInterface::getPriceFormat()`, junto con `baseUrl`, `storeCode`, `locale`, `websiteId`, `storeId`, `cookie` y `noCookiesUrl`.
- **Retrocompatibilidad `v1` → `v2`.** Si durante un despliegue escalonado una página todavía incluye un payload `version: 1` (donde `currency` es un código de moneda en texto y `baseUrl`, `storeCode` y `locale` no existen), `store()` normaliza `currency` a `{ code, precision: 2, decimalSymbol: ".", groupSymbol: ",", groupLength: 3, pattern: "%s" }` y asigna `""` a `baseUrl`, `storeCode` y `locale` sin lanzar errores.
- **Reinicio en tests (`resetStore()`).** Como `store()` memoiza el bloque leído del DOM, invoca `resetStore()` cada vez que un caso de Vitest reemplace `#mage-obsidian-site-config`:

```ts
import { afterEach, expect, it } from 'vitest';
import { resetStore, store } from 'mage-obsidian/runtime/store.ts';

afterEach(() => {
    resetStore();
    document.head.innerHTML = '';
});

it('reads the v2 store context from the DOM', () => {
    document.head.innerHTML = `<script id="mage-obsidian-site-config" type="application/json">${JSON.stringify({
        version: 2,
        cookie: { domain: '', path: '/', lifetime: 3600, secure: true, sameSite: 'lax' },
        websiteId: 1,
        storeId: 2,
        storeCode: 'es',
        baseUrl: 'https://store.example/es/',
        locale: 'es_ES',
        currency: {
            code: 'EUR',
            precision: 2,
            decimalSymbol: ',',
            groupSymbol: '.',
            groupLength: 3,
            pattern: '%s €',
        },
        noCookiesUrl: 'https://store.example/es/cookie/index/noCookies/',
    })}</script>`;

    expect(store()?.currency.code).toBe('EUR');
    expect(store()?.storeCode).toBe('es');
});
```

---

## Formatear dinero: `formatCurrency` { #formatting-money }

!!! info "Novedad en 4.5"
    `formatCurrency()` reproduce el algoritmo de precios de Magento y lee el formato de `store().currency`.

El servidor formatea con `MoneyFormatter`; el navegador debe imprimir el mismo texto, porque un precio que cambia cuando se hidrata una isla es un error visible. `currency.ts` exporta el `PriceFormat` que ofrece `store().currency`, el resultado completo de `FormatInterface::getPriceFormat()`:

```ts
export interface PriceFormat {
    pattern: string;
    precision: number;
    requiredPrecision: number;
    decimalSymbol: string;
    groupSymbol: string;
    groupLength: number;
    integerRequired: boolean;
}
```

```ts
import { formatCurrency } from 'MageObsidian_Storefront::js/currency';
import { store } from 'mage-obsidian/runtime/store.ts';

formatCurrency(1234.5);
formatCurrency(store()?.currency, -42.5);
formatCurrency('$%s', 12.5);
```

`formatCurrency(formatOrAmount, maybeAmount?)` sigue `Magento_Catalog/js/price-utils.js`: coloca el signo menos como lo hace el patrón, redondea a `precision` y `requiredPrecision`, agrupa los dígitos según `groupLength` con `groupSymbol`, usa `decimalSymbol` y sustituye el resultado en el `%s` de `pattern`. Con un número solo, o con un objeto `PriceFormat`, usa el formato de la tienda. La llamada antigua con patrón de texto, `formatCurrency('$%s', 12.5)`, sigue funcionando.

### La misma salida en PHP y en JavaScript

Ambas implementaciones se prueban contra un único archivo de fixtures JSON, compartido por `MoneyFormatterParityTest` (PHPUnit) y `currency.test.ts` (Vitest). Cubre `USD/en_US`, `EUR/de_DE`, `CLP/es_CL`, `JPY/ja_JP` y `BRL/pt_BR` con `0`, `12.5`, `1234.56`, `1234567.89`, `-42.5` y los bordes de redondeo `12.005` y `999.995`, y las dos suites comprueban cadenas idénticas byte a byte. Si añades una moneda o un locale a tu tienda, añade sus filas al fixture antes de confiar en un precio en pantalla.

---

## Qué comprueba el CI del storefront

Un test del CI del storefront falla cuando el resultado de `JSON.parse(…)`, de `response.json()` o de `customerData.section(…)` se afirma con `as Tipo` en lugar de pasar por un decodificador, y lista cada caso con su archivo y su línea. Ignora `as const`, `as unknown` y las afirmaciones sobre tipos del DOM.

Lo que no ve:

- **Una afirmación sobre una variable.** `const raw = JSON.parse(value);` seguido más adelante de `raw as Config` se le escapa. Ese caso lo cubre la revisión de código.
- **El código fuera del storefront.** El control cubre los paquetes propios del storefront. Un tema o un módulo de terceros sigue esta guía por su cuenta.
- **PHP.** La regla del servidor no tiene un control automático; la aplica la revisión de código.

---

## Notas clave

- **Las props no se decodifican en TypeScript.** Los ViewModels del storefront las convierten en el origen. Un módulo que renderiza una isla con props armadas a partir de datos del core aplica la regla del servidor.
- **Sobrescribir un componente.** Los campos decodificados tienen el tipo con el que comparan los componentes del propio storefront. Un componente copiado del storefront sigue funcionando; uno que comparaba el valor crudo, como `is_saleable === "1"`, tiene que comparar el decodificado.

---

## Próximos pasos

- [Islas de Vue](islands.md) — cómo llegan las props a una isla.
- [Estado compartido](state.md) — el puente de customer-data.
- [Pintar HTML de forma segura](safe-html.md) — la otra mitad de leer valores que un componente no escribió.
{% endraw %}
