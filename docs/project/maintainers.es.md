---
description: "Cómo funciona por dentro el motor de build de MageObsidian: el contrato PHP a JavaScript, la resolución de herencia de temas, los interceptores JS y cómo se publica una versión. Para quienes mantienen el framework o contribuyen a él."
---

# Guía del mantenedor

Cómo funcionan por dentro el motor de build y el contrato entre PHP y JavaScript, y cómo se publica una versión. Está escrita para quienes cambian el monorepo `framework`, de modo que nada dependa de la memoria de una sola persona. Lo que necesita quien administra una tienda o crea un tema está en las [Guías](../guides/index.md) y en la [Referencia](../reference/index.md); esta página enlaza a ellas en vez de repetirlas.

Las rutas son relativas a la raíz del monorepo [`framework`]({{ config.extra.gh_framework_url }}), y `engine` es `packages/js-package-utils`, publicado en npm como `mage-obsidian`.

## Las piezas { #pieces }

| Paquete | Lenguaje | De qué es responsable |
|---|---|---|
| `module-modern-frontend` | PHP, TypeScript | Detecta los módulos y temas compatibles, genera y valida el contrato, y renderiza la parte del storefront: islas, CSP, CSS crítico, schema.org. |
| `module-modern-frontend-cli` | PHP | Los comandos `bin/magento mage-obsidian:*`, entre ellos `frontend:config` y `frontend:doctor`. |
| `module-modern-frontend-twig` | PHP | El motor Twig opcional. |
| `component-modern-frontend` | JavaScript | El harness de Vite (`vite/vite.config.js`, `package.json`), que Composer copia a la raíz de Magento. No tiene lógica propia: ensambla los plugins del motor. |
| `js-package-utils` (npm `mage-obsidian`) | TypeScript | El motor de build: lectura del contrato, herencia de temas, precompilación, plugins de Vite, interceptores JS y el runtime del navegador. |

Los cinco paquetes comparten una versión. El storefront y `theme-default` son trenes aparte; consulta [Versiones y soporte](versioning.md).

## La regla única: PHP y JavaScript nunca se llaman entre sí { #one-rule }

Comparten exactamente dos cosas, ambas descritas en [XML de compatibilidad y contrato](../reference/contract.md):

1. El `etc/mage_obsidian_compatibility.xml` que un módulo o tema incluye para participar.
2. El archivo de contrato, `app/etc/mage_obsidian_frontend_modules.json`, que PHP escribe a partir de esos archivos y que el motor lee.

Todo comportamiento que cruza la frontera pasa por el contrato. Una funcionalidad que necesita que el motor sepa algo nuevo de la tienda añade una clave al contrato; nada abre un socket, ejecuta `bin/magento` desde Node ni lee la base de datos. Por eso el build puede correr en un contenedor sin base de datos, y por eso las dos mitades se versionan por separado.

<ol class="mo-flow">
  <li><code>etc/mage_obsidian_compatibility.xml</code></li>
  <li><span class="mo-flow__via">bin/magento mage-obsidian:frontend:config --generate</span><code>app/etc/mage_obsidian_frontend_modules.json</code></li>
  <li><span class="mo-flow__via">el motor lee y valida</span><code>vite build</code> por tema</li>
  <li><span class="mo-flow__via">emite</span><code>web/generated/</code> de cada tema</li>
</ol>

## Generar el contrato { #generating }

`MageObsidian\ModernFrontend\Service\ConfigManager::generate()` es el único que escribe. En orden:

1. Lista los módulos y temas compatibles habilitados. Los módulos habilitados salen de `app/etc/config.php`, y los módulos y temas se localizan en disco con `ComponentRegistrar` y el `theme.xml` de cada tema. Nada consulta MySQL; consulta [Generación sin base de datos](../reference/contract.md#no-db-generation).
2. Construye las entradas: `src` (y `universal` cuando el XML del módulo lo indica) para cada módulo, y `src` más `parent` para cada tema. `allModules` es todo módulo de Magento habilitado, sea compatible o no.
3. Añade las constantes de `Api\Data\ConfigInterface`: las carpetas y los nombres de archivo en los que el motor debe coincidir (`components`, `js`, `module.config.ts`, `theme.config.js`, etcétera).
4. Convierte las rutas en relativas a la raíz de Magento (`Service\Contract\ContractPaths`) y valida el resultado contra `etc/mage_obsidian_frontend_contract.schema.json`.
5. Comprueba que cada `src` exista y, si no, aborta con `CONTRACT_SOURCE_MISSING`.
6. Escribe el archivo JSON y una copia `.php` (las cuatro primeras claves más `written_at`) a través de un archivo temporal y un renombrado, de modo que un lector nunca ve un archivo a medias.

La copia `.php` es la que PHP lee en tiempo de ejecución (`ConfigManager::get()`). Lleva `written_at`, que debe coincidir con la fecha de modificación del archivo; cuando no coincide, es posible que PHP tenga una copia anterior en OPcache, y `ContractFileRefresher` invalida esa entrada (cuando la API de OPcache está permitida) antes de volver a leer el archivo. En modo production, un contrato ausente es un error y nunca se regenera en silencio. `RecurringData` refresca el contrato en `setup:upgrade` y tolera un `app/etc/` de solo lectura únicamente cuando ya hay un contrato válido en disco.

`bin/magento mage-obsidian:frontend:doctor` usa `ConfigManager::detectDrift()` para comparar el archivo con lo que escribiría una generación nueva.

## Validarlo y leerlo en el motor { #reading }

El mismo contrato se comprueba dos veces, una por cada lado, porque cada lado debe poder rechazar un archivo que produjo el otro:

| Lado | Dónde | Qué rechaza |
|---|---|---|
| PHP | `ConfigManager::assertValidContract()` y `assertSourcesExist()` | Todo lo que no cumple el esquema JSON (también rechaza las claves desconocidas) y un `src` que no es un directorio. |
| Motor | `core/contractValidator.ts` y `core/configResolver.ts` | Algo que no es un objeto, un `schema_version` no soportado, una clave obligatoria ausente, un tema que es su propio ancestro (`findThemeCycles`) y un `src` que no es un directorio. |

`configResolver.ts` es el único lector. Consulta el archivo en cada acceso y lo vuelve a parsear solo cuando cambió la fecha de modificación; después convierte cada `src` en absoluto con `withAbsoluteSources` respecto de `MAGENTO_ROOT` (la variable de entorno `MAGE_OBSIDIAN_MAGENTO_ROOT`, o el directorio padre del directorio de trabajo, que es la carpeta del harness). Cada fallo es un `ConfigResolverError` con uno de cuatro códigos: `CONTRACT_READ_ERROR`, `CONTRACT_PARSE_ERROR`, `CONTRACT_INVALID` y `CONTRACT_SOURCE_MISSING`, con una pista para regenerar el archivo.

`getContractHash()` es un SHA-1 de `modules`, `themes` y `allModules`. El mapa de archivos, la configuración de módulos y de temas y el paso de precompilación lo incluyen en las claves de su caché, así que regenerar el contrato los invalida sin ninguna llamada explícita. Las cachés de interceptores se identifican solo por tema y las descarta `invalidateTheme()`.

### Cambiar el contrato { #changing-the-contract }

- **Añadir una clave:** añade la constante en `ConfigInterface`, la propiedad y la entrada `required` en el esquema JSON, la clave en `ConfigManager::generate()`, la entrada en `REQUIRED_CONTRACT_KEYS` y el campo en `FrontendContract`. Después documéntala en la [referencia](../reference/contract.md).
- **Subir `schema_version`:** cambia `ConfigInterface::SCHEMA_VERSION`, el `enum` del esquema, y `EXPECTED_SCHEMA_VERSION` y `SUPPORTED_SCHEMA_VERSIONS` en `core/contractValidator.ts`. PHP acepta exactamente la versión actual; el motor acepta una lista, de modo que un motor nuevo sigue leyendo lo que escribió un framework anterior. Un motor anterior a la subida detiene el build con el mensaje de versión incompatible, así que el registro de cambios debe decir desde qué versión del motor se lee el esquema nuevo, como se hizo con `1.2.0`.
- **El test de paridad:** `src/__tests__/service/phpContractParity.test.ts` lee `ConfigInterface.php`, `ConfigManager.php` y el esquema del paquete hermano `module-modern-frontend`, y falla cuando la versión, las claves obligatorias o las rutas compartidas se desalinean. Se omite cuando esos archivos no están junto al motor, que es el caso del paquete npm publicado y no el del monorepo.

## El ciclo de vida del build { #build }

`cli/buildThemes.ts` es el punto de entrada, publicado como el binario `mage-obsidian:build-themes`. Los scripts del harness (`pnpm build`, `pnpm build:theme`, `pnpm dev` y `pnpm dev:theme`) lo ejecutan desde el motor instalado, y un despliegue a producción ejecuta el build dentro de `setup:static-content:deploy`; consulta [Despliegue a producción](../getting-started/deploy.md).

1. Lee el contrato; cualquier `ConfigResolverError` imprime sus detalles y detiene el proceso.
2. Con `--theme all`, toma todos los temas del contrato; con un solo tema, comprueba que exista.
3. Lanza un proceso `vite build` por tema con `CURRENT_THEME` definido, con un límite de concurrencia (`MAGE_OBSIDIAN_BUILD_CONCURRENCY`; el valor por defecto depende del número de temas y de CPU). Cada tema tiene su propia caché de Vite en `node_modules/.vite/<tema>`, porque Vite se niega a ejecutar dos builds que comparten una.
4. Cuando todos los builds terminaron bien, escribe la línea base de CMS de cada tema.

`--dev-server` inicia `vite` para un tema, y `--typecheck` ejecuta `vue-tsc` sobre el `tsconfig` precompilado en vez de compilar.

El `vite.config.js` del harness es delgado a propósito. Para `CURRENT_THEME`:

1. Llama a `ensurePrecompiled()`, que vacía `.precompiled/<tema>/` y lo regenera: el mapa de todos los archivos de módulos y temas tras la herencia (`allJsVueFilesWithInheritance.json`), `precompiled.css` con los imports de CSS, `precompiled.js`, el `tsconfig` para la comprobación de tipos y, fuera de production, el `jsconfig.json` del tema. Se omite cuando el hash del contrato no cambió dentro del mismo proceso.
2. Lee la configuración fusionada del tema y convierte el mapa de archivos en las entradas de Rollup.
3. Registra los plugins del motor: `getResolverPlugins()` (interceptores, luego los resolvedores de `Vendor_Module::path`, el mapa de componentes de islas, el resolvedor de Node por defecto y la guarda que falla ante imports sin resolver), `themeSourceWatcher`, Vue, `magentoHrmRewrite`, Tailwind y `subresourceIntegrity`.
4. Escribe en `<tema>/web/generated/`, con `manifest: true`, que PHP lee para conocer los chunks y los hashes de cada isla.

El orden de los plugins resolvedores importa: `interceptorsPlugin` va primero para poder pedirle al resto de la cadena que resuelva un import (`this.resolve` con `skipSelf`) y cambiar la respuesta por un módulo virtual cuando es un destino interceptado.

## Resolución de herencia { #inheritance }

El fallback de temas de Magento se aplica a plantillas y layouts. El motor lo reimplementa para JavaScript, componentes Vue y configuración, porque Vite no conoce los módulos ni los temas. Vive en `core/moduleResolver.ts`, `core/themeChain.ts`, `core/themeResolverSync.ts` y `vite/inheritModuleResolver.ts`.

### La cadena de temas

`getThemeChain(tema)` sigue `parent` en el contrato desde el tema hasta la raíz y se detiene ante una entrada ausente o repetida, que es la segunda línea de defensa tras la comprobación de ciclos. La cadena va de la hoja a la raíz; `getThemeChainFromRoot()` la invierte.

### El mapa de archivos

`getAllJsVueFilesWithInheritance(tema)` construye un objeto que asigna una clave a un archivo absoluto, en dos capas:

1. **Módulos.** Para cada módulo del contrato, los archivos de `view/frontend/web/components` (`.vue`, `.ts`, `.js`) y de `view/frontend/web/js` (`.ts`, `.js`), sin contar los archivos `*.test.*` ni `*.spec.*`. La clave es `Vendor_Module/<carpeta>/<ruta sin extensión>`.
2. **Temas.** Para cada tema, de la raíz a la hoja, las mismas carpetas bajo `<tema>/<Vendor_Module>/web/` de cada módulo habilitado que tenga un directorio allí, más `<tema>/web/` bajo el pseudomódulo `Theme`.

Las capas se fusionan con `Object.assign`, así que gana la última. Esa es toda la regla de sobrescritura: un tema reemplaza un archivo de un módulo incluyendo la misma ruta, y un tema hijo reemplaza el de su padre. Dos archivos del mismo directorio que solo se distinguen por la extensión (`Foo.ts` y `Foo.js`) producen la misma clave y hacen fallar el build con `Duplicate file names detected`.

El resultado se guarda en caché por tema y hash del contrato, y se escribe en `.precompiled/<tema>/allJsVueFilesWithInheritance.json`, que los plugins de Vite leen de forma síncrona (`getAllJsVueFilesWithInheritanceCached`, que lo relee cuando cambia su fecha de modificación).

### Resolver `Vendor_Module::path`

`inheritModuleResolver` atiende un import que contiene `::`. Antepone `components/` salvo que la ruta ya empiece por `components/` o `js/`, quita la extensión y busca la clave en el mapa en caché. Un id que no conoce se deja para el siguiente resolvedor, y `unresolvedModuleGuard`, que corre al final, convierte lo que sobra en un error de build que nombra al importador y sugiere las claves más cercanas.

### Configuración

Dos archivos de configuración se fusionan con `mergeConfig` (`core/mergeConfig.ts`): los objetos se fusionan de forma recursiva, **los arrays se concatenan**, cualquier otro valor lo reemplaza el último y las claves `__proto__`, `constructor` y `prototype` se descartan.

- **`theme.config.js`** (`getThemeConfig`): carga la hoja y después cada ancestro hasta la raíz, fusionando de modo que gana el hijo y los arrays del ancestro van primero. Los valores por defecto (`ignoredCssFromModules`, `exposeNpmPackages`, `vue.runtimeOnly`) se aplican después de la fusión, así que un hijo que omite una clave hereda el valor del padre. `includeCssSourceFromParentThemes` es la excepción: se lee solo de la hoja, antes de la fusión. El resultado se guarda en caché con una firma de la cadena, el hash del contrato y la fecha de modificación de cada archivo de la cadena.
- **`module.config.ts`** (`getModuleConfigByThemeConfig`): para cada módulo de `allModules`, toma el primero entre `<tema>/<Vendor_Module>/web/module.config.ts` a lo largo de la cadena o el `view/frontend/web/module.config.ts` del propio módulo, y fusiona los resultados en el orden de `allModules`. Un tema, por tanto, sobrescribe el archivo completo de un módulo, no una clave suya.

`invalidateTheme()` de cada uno de estos módulos descarta las cachés de un tema, y el servidor de desarrollo lo llama cuando cambia un archivo `module.config.*` o `theme.config.*`, o cuando se añade o elimina un archivo.

## Interceptores JS { #interceptors }

El comportamiento visible para el usuario está en [Interceptores JS](../guides/modules/interceptors.md). Por dentro, un interceptor es código generado en el build, en cuatro pasos.

<ol class="mo-flow">
  <li><code>interceptors</code> en el <code>module.config.ts</code> fusionado</li>
  <li><span class="mo-flow__via">core/generateInterceptors.ts</span>Código de un módulo generado por destino</li>
  <li><span class="mo-flow__via">vite/interceptorsPlugin.ts</span>Módulo virtual <code>\0interceptor:&lt;destino&gt;</code></li>
  <li><span class="mo-flow__via">runtime/interceptorManager.ts</span>Cadena de hooks en ejecución</li>
</ol>

1. **Registro** (`registerInterceptors`). La clave `interceptors` de la configuración de módulos fusionada se lee entrada por entrada; la clave del objeto es el nombre del interceptor, salvo que la entrada defina `name`. Se ignoran las entradas sin un `target` y un `interceptor` de tipo cadena. Dos módulos que declaran la misma clave ya fueron fusionados campo a campo por `mergeConfig`, que es como un módulo o un tema cambia el `sortOrder` de un interceptor ajeno, o lo desactiva. Las entradas con `active: false` se descartan y el resto se agrupa por destino y se ordena por `sortOrder` (por defecto `10`).
2. **Generación** (`generateInterceptors`). Para cada destino, resuelve `Vendor_Module::path` a través del mapa de archivos, y por eso se aplican las sobrescrituras de tema del destino o del interceptor. Ambos archivos se leen **de forma estática** con `es-module-lexer`, más un escáner de variables y listas exportadas, y nunca se ejecutan. Para cada export de un módulo interceptor llamado `before…`, `around…` o `after…`, el export del destino al que se refiere (`beforeFormatPrice` a `formatPrice`, `…Default` al export por defecto) debe existir, o el build falla. Los destinos que son archivos `.vue` también fallan. El resultado, por destino, es el código de un módulo envoltorio.
3. **Sustitución** (`interceptorsPlugin`). En `resolveId`, con `order: "pre"`, resuelve cada import de forma normal (`this.resolve` con `skipSelf`); cuando el resultado es un destino interceptado, devuelve en su lugar el id virtual `\0interceptor:<ruta absoluta>`. El envoltorio importa el archivo real como `<ruta>?originalIntercepted`, que el plugin no vuelve a interceptar, y `load` devuelve el código generado. El archivo en disco nunca se modifica.
4. **Ejecución** (`runtime/interceptorManager.ts`). El envoltorio registra cada hook con `addInterceptor(destino::método, nombre, tipo, handler, sortOrder)` y exporta un proxy del módulo original. Una llamada ejecuta en orden todos los hooks `before`, donde un array devuelto reemplaza los argumentos; luego los hooks `around`, del `sortOrder` más alto hacia adentro para que el más bajo quede como el envoltorio más externo; luego la función original; y por último los hooks `after`. El proxy es siempre asíncrono, y por eso toda función interceptada devuelve una `Promise`.

En el servidor de desarrollo, `interceptorsPlugin` vigila los archivos `.js`, `.ts`, `.mjs` y `.cjs` añadidos, modificados y eliminados fuera de `generated`, `.precompiled` y `node_modules`. Regenera los interceptores y, cuando un destino resulta afectado, invalida sus módulos virtual, original y `?originalIntercepted` y envía una recarga completa. Los refrescos se serializan y una ráfaga de cambios se reduce a una sola ejecución en cola.

## Dónde cambiar cada cosa { #where }

| Para cambiar | Empieza en | Tests |
|---|---|---|
| Lo que PHP escribe en el contrato | `Service/ConfigManager.php`, `Api/Data/ConfigInterface.php`, el esquema | `Test/Unit/Service/ConfigManagerTest.php`; `phpContractParity.test.ts` del motor |
| Cómo el motor lo valida o lo lee | `core/contractValidator.ts`, `core/configResolver.ts` | `__tests__/service/contractValidator.test.js`, `configResolver.test.js` |
| Qué archivo gana en una cadena de temas | `core/moduleResolver.ts`, `core/themeChain.ts` | `moduleResolver.test.js`, `inheritModuleResolver.test.js` |
| Cómo se fusiona la configuración | `core/mergeConfig.ts`, `core/themeResolverSync.ts` | `core/mergeConfig.test.ts`, `themeResolverSync.test.js` |
| Generación y sustitución de interceptores | `core/generateInterceptors.ts`, `vite/interceptorsPlugin.ts` | `generateInterceptors.test.js`, `vite-plugins/interceptorsPlugin.test.js`, `interceptorsBuild.test.js` |
| Semántica de los interceptores en ejecución | `runtime/interceptorManager.ts` | `interceptorManager_magento_behavior.test.js` |
| El orden de los plugins de Vite y las reglas de archivos del servidor de desarrollo | `vite/sharedPlugins.ts` | `vite-plugins/sharedPlugins.test.js` |
| El punto de entrada de la CLI | `cli/buildThemes.ts` | `__tests__/cli/` |
| El harness de Vite | `packages/component-modern-frontend/vite/vite.config.js` | El build de fixture (`tools/fixture-build.mjs`) |

Los tests del motor viven en `packages/js-package-utils/src/__tests__`, con árboles de módulos de Magento para los escenarios en `magento_scenarios/`.

## Comprobaciones antes de hacer push { #checks }

El CI ejecuta esto en cada pull request; ejecuta lo de la parte que cambiaste.

| Parte | Comandos |
|---|---|
| PHP | `vendor/bin/phpunit`, `vendor/bin/phpstan analyse` |
| Motor, desde `packages/js-package-utils` | `pnpm test`, `pnpm run typecheck`, `pnpm run lint`, `pnpm run format:check` |
| Harness de Vite | `node tools/fixture-build.mjs` y `node --test tools/tests/fixture-build.test.mjs` |
| Monorepo | `vendor/bin/monorepo-builder validate` |

Las auditorías de dependencias y la caducidad de sus excepciones se describen en [Contribuir](contributing.md#supply-chain-audits).

## Publicar una versión { #releasing }

Una versión del framework son dos tags, y el orden importa: el harness de Vite fija el motor en `^X.Y.Z`, así que el motor debe estar en npm antes de etiquetar los paquetes de Composer que dependen de él. Ambos pasos son scripts de `bin/`, se ejecutan desde un `master` limpio igual a `origin/master`, y cada uno pide confirmación antes de hacer commit, tag y push. Ejecútalos tú, en una terminal; leen la respuesta de `/dev/tty`.

<ol class="mo-flow">
  <li><code>bin/release-engine X.Y.Z</code></li>
  <li><span class="mo-flow__via">workflow Release</span><code>mage-obsidian@X.Y.Z</code> en npm</li>
  <li><code>bin/release X.Y.Z</code></li>
  <li><span class="mo-flow__via">workflow Release</span>Espejos, Packagist, GitHub Release</li>
</ol>

1. **Preparar.** La versión es el siguiente parche o minor de la línea; el manifiesto de la línea es `release/X.Y.json`. Asegúrate de que la [tabla de compatibilidad](../getting-started/compatibility.md) se ejecutó para el candidato, porque ambos scripts se niegan a continuar sin un recibo aprobado de esa ejecución para el commit exacto, con no más de un día de antigüedad.
2. **`bin/release-engine X.Y.Z`.** Comprueba el árbol de trabajo y la rama (`bin/release-preflight`), el manifiesto de la línea y el recibo; se niega si la versión ya está en npm; sube la versión de `packages/js-package-utils/package.json`; verifica el resultado con `bin/release-guard`; y, cuando confirmas, hace el commit `chore(release): engine X.Y.Z`, crea el tag `engine-X.Y.Z` y sube el commit y el tag en un único push atómico.
3. **El workflow Release sobre `engine-X.Y.Z`.** Ejecuta la guarda y después publica `mage-obsidian` en npm desde el entorno `release`. Omite la publicación cuando esa versión ya está en npm. Espera hasta que `npm view mage-obsidian@X.Y.Z version` responda.
4. **`bin/release X.Y.Z`.** Repite el preflight y las comprobaciones, y exige además que exista el tag `engine-X.Y.Z`, que `packages/js-package-utils` no haya cambiado desde entonces y que la versión esté en npm. Después sube las restricciones entre los paquetes de Composer a `^X.Y`, fija la versión de cada paquete, fija el harness en `mage-obsidian@^X.Y.Z` y refresca su lockfile, ejecuta `bin/release-guard` una vez más y, cuando confirmas, hace el commit `chore(release): X.Y.Z`, crea el tag `X.Y.Z` y sube ambos.
5. **El workflow Release sobre `X.Y.Z`.** Ejecuta de nuevo la guarda, etiqueta cada uno de los cinco repositorios espejo (`mage-obsidian/module-modern-frontend` y los demás) para que Packagist recoja la versión, y crea el GitHub Release con notas generadas. No hagas push a `master` hasta que termine: un push dispara la sincronización de los espejos, que solo omite los commits cuyo mensaje empieza por `chore(release):`.
6. **Después de publicar.** Actualiza `docs/data/releases.yml`, el [registro de cambios](changelog.md) y las [notas de actualización](../upgrade/index.md), en inglés y en español, y ejecuta la matriz de compatibilidad para la versión publicada, de modo que la tabla coincida con lo publicado. Las comprobaciones de la documentación fallan cuando `releases.yml` indica una versión del framework distinta de la del repositorio del framework.

El storefront sigue la misma forma de dos pasos con un único `bin/release X.Y.Z` en su repositorio, después de la versión del framework que requiere, y `theme-default` se publica desde su propio repositorio.

### Si un paso falla { #release-failures }

- **El motor está en npm pero `bin/release` se detuvo.** Corrige lo que reportó y ejecútalo de nuevo; el paso del motor nunca se repite. Si `packages/js-package-utils` cambió después del tag del motor, el motor necesita una nueva versión de parche y se vuelve a empezar desde `bin/release-engine`.
- **Los espejos no se actualizaron.** Vuelve a ejecutar el job `Tag <paquete>` que falló del workflow Release. Los jobs son independientes, así que un espejo puede fallar sin bloquear a los demás.
- **Una versión defectuosa.** Una versión publicada en npm no se puede reemplazar, y un tag que Packagist ya leyó no debe moverse. Publica el siguiente parche con la corrección y anota la versión defectuosa en el [registro de cambios](changelog.md). Un problema de seguridad sigue la [política de seguridad](security.md).

## Invariantes que conviene conocer { #invariants }

- El harness importa especificadores como `mage-obsidian/core/configResolver.ts`, que el mapa `exports` del `package.json` del motor sirve desde `dist/` ya compilado; dentro del motor, `#core/*` y el resto de entradas del mapa `imports` apuntan a `src/`. Un cambio que pasa la comprobación de tipos en `src/` puede fallar igualmente en `dist/`, así que ejecuta `pnpm build` antes de etiquetar. El workflow Release lo ejecuta antes de `pnpm publish`.
- Una caché que depende de los módulos o de los temas debe incluir el hash del contrato en su clave, como hacen el mapa de archivos y las cachés de configuración. La que no lo hace sirve un build obsoleto la primera vez que una tienda habilita un módulo.
- Las listas de permitidos y de denegados de archivos del servidor de desarrollo (`getFsAllowList`, `getFsDenyList`) son una frontera de seguridad: `app/etc`, `var`, `pub/media`, las claves y los archivos `.env` deben seguir inaccesibles. Un cambio en ellas necesita un test.
