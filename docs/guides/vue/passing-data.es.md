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

## La API de `js/payload`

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

Un texto decimal son dígitos con un signo menos opcional y una parte fraccionaria opcional. No se usa `Number()`, porque acepta lo que la base de datos nunca envía: `""` y `"  "` dan `0`, `"0x1A"` da `26` y `"1e3"` da `1000`.

El valor por defecto puede ser de otro tipo. `int(null)` da `number | null`, y dentro de `list` o de `map` los elementos `null` se descartan. `Decoded<typeof decodificador>` da el tipo que devuelve un decodificador.

`shape` y `map` arman objetos nuevos y no tocan el valor que recibieron. Una clave `__proto__` en los datos queda como una clave más y nunca cambia el prototipo del resultado.

Para usar el módulo en un test unitario, mapea `MageObsidian_ModernFrontend::js/payload` en `vitest.config.js` igual que los demás módulos del framework.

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
