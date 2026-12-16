---
description: "Qué cambia al instalar MageObsidian en Adobe Commerce 2.4.9: claves de Composer, paquetes que no aplican y problemas conocidos."
---
# Adobe Commerce

{{ verified('adobe-commerce') }}

**{{ config.extra.components_name }}** se instala y funciona sobre **Adobe Commerce 2.4.9** con
los mismos paquetes que en Magento Open Source. Esta página cubre lo que cambia: las claves de
Composer, los paquetes que no aplican y los problemas que te puedes encontrar en el camino.

## Qué significa "compatible" aquí

Los paquetes publicados se instalaron sobre Adobe Commerce 2.4.9 (PHP 8.5, modo `default`) y se
recorrió la tienda completa en un navegador: home, búsqueda, categoría, ficha de producto,
carrito, un checkout de invitado hasta confirmar el pedido, registro, la cuenta del cliente,
cierre de sesión e inicio de sesión. No apareció ningún error de consola, de red ni en los logs
del servidor, y el pedido quedó registrado con los totales correctos.

Desde el 2026-10-13, la suite de verificación de extremo a extremo completa también corre sobre
Adobe Commerce 2.4.9, la misma que corre sobre Magento Open Source y Mage-OS: 659 pruebas
aprobadas, y cada fallo tiene una causa conocida. Dos vienen de cómo está montado ese entorno y
están registrados como tales; uno es el bug de MSI que se describe en
[Solución de problemas](#solucion-de-problemas).

Lo que eso **no** cubre:

- **Las funciones de storefront exclusivas de Commerce** (gift cards, store credit, puntos de
  recompensa, gift registry, pedido por SKU, invitaciones y el resto) todavía no tienen
  storefront de MageObsidian. Ejecuta `bin/magento mage-obsidian:frontend:doctor` para consultar la
  **matriz de cobertura de módulos** (`native-obsidian`, `covered`, `adopted` y `uncovered`) de tu
  tienda. Los paquetes core no incluyen ninguna clase EE de Adobe Commerce; los tipos de producto
  de Commerce (como `giftcard`) se integran en el JSON-LD de producto registrando una entrada
  `PriceRangeProviderInterface` en `di.xml`.
- **Adobe Commerce Cloud (sin verificar en infraestructura Cloud real).** La generación del
  contrato sin base de datos, la tolerancia a `app/etc/` de solo lectura en `RecurringData`, el
  aislamiento de `web/generated/` en temas hijos y la verificación profunda del manifiesto con
  `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` están implementados y cubiertos por pruebas automatizadas
  ([Build sin base de datos](#build-sin-base-de-datos)), **pero esta guía todavía no se ha
  verificado de extremo a extremo en infraestructura real de Adobe Commerce Cloud** —en concreto
  la transferencia de artefactos de `ece-tools` entre build y deploy, la disponibilidad de Node.js
  y pnpm en el `PATH` de la imagen de build y los límites de memoria del contenedor de build. Consulta la
  [receta verificada](#verified-recipe) para saber qué se ejecutó y qué no, y
  [revierte un despliegue fallido](#rollback) si algo sale mal.
- **Pasarelas de pago.** Solo se probó Check / Money order.

## Requisitos

- **Adobe Commerce 2.4.7 o posterior.** El paquete core requiere Magento 2.4.7.
- **PHP 8.3 o posterior.** Todos los módulos Magento de MageObsidian declaran `"php": ">=8.3"`.
- **Node.js 22.13 o posterior** y **pnpm 11**, la versión que fija el harness de Vite.
- **Claves de `repo.magento.com` con acceso a Commerce**, en el `auth.json` del proyecto.
  MageObsidian viene de Packagist y no necesita claves.

## Instalación

```bash
composer require mage-obsidian/component-modern-frontend mage-obsidian/theme-default
bin/magento setup:upgrade
bin/magento mage-obsidian:frontend:config --generate
pnpm --prefix vite install --frozen-lockfile
```

Asigna el tema en **Content → Design → Configuration** (**MageObsidian — Default
(Obsidian)**) y después construye y publica los assets:

```bash
bin/magento setup:static-content:deploy -f en_US
bin/magento cache:flush
```

`setup:static-content:deploy` corre el build de Vite de cada tema MageObsidian y comprueba que
su salida se haya publicado. Un tema sin build se informa en un aviso; define
`MAGE_OBSIDIAN_STRICT_DEPLOY=1` para que ese aviso haga fallar el deploy.

En modo production, corre `bin/magento setup:di:compile` antes del deploy estático, como en
cualquier tienda Magento.

## Desarrollo

El HMR viene **apagado por defecto**, así que una instalación nueva sirve los assets
construidos. Para trabajar con el dev server de Vite, sigue [Desarrollo](development.md):

```bash
bin/magento mage-obsidian:frontend:dev --up
```

## Build sin base de datos

!!! warning "Estado en Adobe Commerce Cloud real"
    Aunque la generación del contrato sin base de datos (`ConfigManager::generate()`), la
    tolerancia a `app/etc/` de solo lectura durante `setup:upgrade` (`RecurringData`) y la
    verificación fail-fast del manifiesto (`ViteOutputVerifier`) están cubiertas por pruebas
    automatizadas, el flujo con `ece-tools` y `.magento.app.yaml` de abajo permanece **sin
    verificar en un entorno real de Adobe Commerce Cloud**. Comprueba la disponibilidad de
    Node.js/pnpm, la transferencia de archivos entre build y deploy y la memoria del contenedor en
    una rama de integración antes de pasar a producción.

Adobe Commerce Cloud, y cualquier pipeline que arma un artefacto y lo copia al servidor, ejecuta
`setup:static-content:deploy` en una fase sin base de datos y en otra ruta raíz. MageObsidian lo
soporta:

- Incluye en git `app/etc/config.php` con todos los módulos y con las secciones `scopes` y
  `themes`: `bin/magento app:config:dump scopes themes`.
- La fase de build necesita Node.js 22.13 o posterior y pnpm, y el harness de Vite instalado con
  `pnpm --prefix vite install --frozen-lockfile`.
- `ConfigManager::generate()` (`mage-obsidian:frontend:config --generate` y
  `setup:static-content:deploy`) descubre los módulos y temas habilitados directamente desde
  `app/etc/config.php` y los descriptores en disco (`ComponentRegistrar`, `theme.xml` y
  `etc/mage_obsidian_compatibility.xml`) sin consultas a MySQL, fallando de inmediato con
  `CONTRACT_SOURCE_MISSING` si falta alguna ruta `src` declarada. Las rutas dentro de la raíz de
  Magento se escriben relativas a ella, por lo que el árbol construido se puede mover.
- Durante la fase de deploy (`setup:upgrade`), si `app/etc/` está montado en modo de solo lectura y
  ya existe un contrato válido pregenerado en disco, `RecurringData` registra una advertencia y
  continúa; si no existe un contrato válido, lanza una excepción para bloquear un despliegue
  incompleto.
- Cada tema hijo compila y despliega sus propios assets en `web/generated/` sin heredar los bundles
  `web/generated/` del tema padre.

| Variable | Uso |
|---|---|
| `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` | Omite lanzar Vite durante `setup:static-content:deploy` cuando un paso previo de build ya compiló `web/generated/`, y ejecuta **incondicionalmente** `ViteOutputVerifier` (comprobación profunda del grafo de entradas, imports, imports dinámicos, CSS y assets del manifiesto) para fallar de inmediato si falta alguna salida. |
| `MAGE_OBSIDIAN_STRICT_DEPLOY=1` | Hace fallar las ejecuciones estándar de `setup:static-content:deploy` cuando `ViteOutputVerifier` detecta un build faltante o una discrepancia de hash SRI en vez de registrar solo un aviso. |
| `MAGE_OBSIDIAN_BUILD_CONCURRENCY=<n>` | Temas construidos en paralelo (entero positivo `>= 1`; los valores inválidos emiten una advertencia y usan uno menos que la cantidad de CPU). Bájalo si el contenedor de build tiene memoria limitada. |

**Contenido CMS.** Sin base de datos el build no puede leer el contenido CMS, así que los temas se
construyen con una baseline de clases vacía y las clases escritas en contenido CMS se compilan en
el delta de CMS:

1. Instala el CLI standalone de Tailwind en `bin/tailwindcss` (estrictamente dentro de la raíz de
   Magento: `TailwindCli` resuelve el binario con `realpath` y rechaza cualquier ruta que salga de
   la raíz de Magento, y PHP nunca descarga binarios por red) en la misma versión del harness de
   Vite (`frontend:doctor` avisa si la versión del binario de Tailwind se desvía de
   `@tailwindcss/oxide`):

    ```bash
    V=$(node -p "require('./vite/node_modules/tailwindcss/package.json').version")
    curl -sL -o bin/tailwindcss "https://github.com/tailwindlabs/tailwindcss/releases/download/v$V/tailwindcss-linux-x64"
    chmod +x bin/tailwindcss
    ```

2. Ejecuta `bin/magento mage-obsidian:cms:jit` en la primera fase con base de datos, antes de que
   la tienda reciba tráfico (`post_deploy` en Cloud, o después de `setup:upgrade` en un pipeline
   propio). Las ediciones posteriores de CMS en el admin marcan un flag pendiente mediante
   `FlagManager` y se compilan de forma asíncrona por cron (o bajo demanda con
   `bin/magento mage-obsidian:cms:jit --pending`).

La fila **CMS baseline** de `bin/magento mage-obsidian:frontend:doctor` informa la baseline de cada
tema.

**Critical CSS.** `mage-obsidian:frontend:critical-css` escribe en
`<tema>/web/critical/<handle>.css`, en las fuentes del tema. Genéralo en desarrollo y commitéalo
con el tema; el deploy lo publica como cualquier otro archivo estático.

Un `.magento.app.yaml` como este lo junta todo. Todavía no se probó en un proyecto Cloud real:

```yaml
hooks:
    build: |
        set -e
        composer install
        pnpm --prefix vite install --frozen-lockfile
        V=$(node -p "require('./vite/node_modules/tailwindcss/package.json').version")
        curl -sL -o bin/tailwindcss "https://github.com/tailwindlabs/tailwindcss/releases/download/v$V/tailwindcss-linux-x64"
        chmod +x bin/tailwindcss
        php ./vendor/bin/ece-tools run scenario/build/generate.xml
        php ./vendor/bin/ece-tools run scenario/build/transfer.xml
    deploy: |
        php ./vendor/bin/ece-tools run scenario/deploy.xml
    post_deploy: |
        php ./vendor/bin/ece-tools run scenario/post-deploy.xml
        php bin/magento mage-obsidian:cms:jit
```

## Configura `.magento.env.yaml` { #magento-env-yaml }

`ece-tools` lee `.magento.env.yaml` desde la raíz del proyecto. Sus variables de contenido estático deciden **cuándo** corre `setup:static-content:deploy`, y el build de Vite de MageObsidian corre dentro de ese comando (`DeployViteContentPlugin`, antes de que Magento despliegue los archivos). Por eso las mismas variables deciden cuándo corre Vite. Vite escribe en `vite/` y en el `web/generated/` de cada tema, y en Cloud solo la fase de build puede escribir en el árbol de código; la fase de deploy es de solo lectura.

| Variable | Etapa | Por defecto | Con MageObsidian |
|---|---|---|---|
| `SCD_ON_BUILD` | ninguna: es un modo, no una clave | | Nombre con el que se designa generar el contenido estático en la fase de build, el caso que `ece-tools` valida como `ScdOnBuild`. Se cumple cuando `SCD_ON_DEMAND` y `stage.build.SKIP_SCD` están apagados y `app/etc/config.php` está versionado con sus módulos, scopes y temas. **Recomendado**: Vite corre una sola vez, en la fase que puede escribir. `ece-tools` no define ninguna clave llamada `SCD_ON_BUILD` (comprobado en la versión 2002.2.12 y en la referencia de variables de Adobe), así que no hay nada que configurar; el error «not writable» de MageObsidian se refiere a este modo. |
| `SCD_ON_DEMAND` | `global` | `false` | Omite el contenido estático en **ambas** fases, build y deploy, y genera los archivos cuando un visitante los pide. `setup:static-content:deploy` nunca corre, así que el build de Vite tampoco y falta `web/generated/`: cada isla y cada hoja de estilos responde 404. No lo uses con un tema de MageObsidian. A lo sumo sirve de respaldo para archivos estáticos que no son de Vite, y solo si un paso de build anterior compiló todos los temas de MageObsidian; en este modo nada verifica esa salida. |
| `SKIP_SCD` | `global`, `build`, `deploy` | `false` | `stage.build.SKIP_SCD: true` quita SCD, y con él el build de Vite, de la fase de build. `stage.deploy.SKIP_SCD: true` es la opción segura cuando la fase de build ya generó los archivos: el deploy nunca intenta construir Vite en un árbol de solo lectura. Combínalo con `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` solo si un paso anterior ya construyó Vite. |
| `SCD_MATRIX` | `global`, `build`, `deploy` | `{}` | Lista cada tema con los idiomas a desplegar. `ece-tools` ejecuta primero un comando SCD para todos los temas que **no** están en la matriz, con los idiomas por defecto, y después un comando por cada tema listado (`--theme <tema> <idiomas>`). Un tema con valor vacío (`"Magento/luma": []`) queda fuera. Cada comando SCD que incluye un tema de MageObsidian ejecuta el build de Vite para él, así que lista el tema de MageObsidian con los idiomas que sirves y deja fuera los temas que no usas, como Luma. |

Un punto de partida para una tienda que construye todo en la fase de build:

```yaml
stage:
  global:
    SCD_ON_DEMAND: false
  build:
    SKIP_SCD: false
    SCD_MATRIX:
      MageObsidian/default:
        language:
          - en_US
      Magento/luma: []
  deploy:
    SKIP_SCD: true
```

Usa el código del tema tal como lo muestra **Content → Design → Themes** y añade cada idioma que sirva la tienda. No excluyas `Magento/backend` si el proyecto usa el admin.

Las dos variables de MageObsidian de [la tabla anterior](#build-sin-base-de-datos) son variables de entorno, no claves de `ece-tools`. Defínelas donde puedan leerlas los hooks de build y de deploy, por ejemplo en `.magento.app.yaml`:

```yaml
variables:
    env:
        MAGE_OBSIDIAN_STRICT_DEPLOY: "1"
```

| Configuración | Variables | Resultado |
|---|---|---|
| **Recomendada.** SCD en la fase de build | `stage.build.SKIP_SCD: false`, `stage.deploy.SKIP_SCD: true`, `MAGE_OBSIDIAN_STRICT_DEPLOY=1` | Vite corre dentro del SCD del build; una salida ausente o dañada hace fallar el deploy en lugar de registrar una advertencia. |
| Vite construido en un paso anterior | Las mismas, más `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` | SCD no lanza Vite y verifica cada manifiesto, chunk y asset de cada tema de MageObsidian habilitado; falla de inmediato si falta alguno. `MAGE_OBSIDIAN_STRICT_DEPLOY=1` queda implícito. |
| SCD omitido en la fase de build | `stage.build.SKIP_SCD: true` o `SCD_ON_DEMAND: true` | No es compatible con un tema de MageObsidian, salvo que un paso anterior lo haya compilado. |

Baja `MAGE_OBSIDIAN_BUILD_CONCURRENCY` si el contenedor de build se queda sin memoria; `MAGE_OBSIDIAN_VITE_BUILD_TIMEOUT` (segundos, `1800` por defecto, `0` para no limitar) acota un build atascado. Consulta [Variables de entorno](../reference/env.md).

## Receta verificada en { #verified-recipe }

Cada fila es una ejecución que ocurrió, con su fecha, su entorno y lo que cubrió. Nada de lo que aparece aquí viene de un proyecto Adobe Commerce Cloud real.

| Fecha | Entorno / versión | Alcance | Resultado |
|---|---|---|---|
| 2026-10-06 | Adobe Commerce 2.4.9, PHP 8.5, modo `default` (no es Cloud) | Tienda recorrida de punta a punta con los paquetes 4.x publicados: inicio, búsqueda, categoría, producto, carrito, checkout como invitado hasta un pedido colocado, cuenta | ✅ Pasa |
| 2026-10-13 | Adobe Commerce 2.4.9 (no es Cloud) | Suite completa de extremo a extremo | ✅ 659 pruebas aprobadas; cada fallo tiene una causa conocida |
| Sin ejecutar | Simulación local de la fase de build de Cloud | Generación del contrato sin base de datos y build de Vite con la base detenida | ⏳ Sin ejecutar |
| Sin ejecutar | Proyecto Adobe Commerce Cloud con `ece-tools` | Build, transferencia, deploy y `post_deploy` con la receta de esta página | ⏳ Sin ejecutar |

!!! warning "Sin verificar en Adobe Commerce Cloud real"
    La receta de `.magento.env.yaml` y `.magento.app.yaml` de esta página **no** se ha ejecutado en un entorno Adobe Commerce Cloud real, y la simulación local sin base de datos no se ha ejecutado. Lo que sí está cubierto es el código que la respalda: la generación del contrato sin base de datos, la tolerancia a un `app/etc/` de solo lectura y el verificador de salida de Vite se prueban en las suites de los paquetes. Ejecuta la receta primero en una rama de integración. Cuando corra en Cloud, se añadirá aquí una fila con fecha, las versiones exactas de Cloud y de `ece-tools` y el resultado antes de quitar este aviso.

## Revierte un despliegue fallido { #rollback }

Hazlo en el entorno que falló, en este orden. Nunca fuerces un push para deshacer un despliegue; añade un commit.

1. **Identifica la fase que falló.** `magento-cloud activity:list -e <entorno>` muestra las últimas actividades y `magento-cloud log -e <entorno> deploy` muestra el log del deploy (usa `build` o `post_deploy` para las otras). Un **build** fallido nunca reemplazó el release en ejecución, así que la tienda sigue sirviendo el anterior: corrige la causa, haz push y salta al paso 6.
2. **Crea un snapshot** antes de tocar nada más, para poder restaurar los datos: `magento-cloud snapshot:create -e <entorno>`. Un deploy fallido pudo haber ejecutado ya `setup:upgrade`.
3. **Revierte el cambio que introdujo el fallo** y súbelo: `git revert <commit>` del commit que actualizó MageObsidian o cambió `.magento.env.yaml`, `composer.lock`, `vite/package.json` o `vite/pnpm-lock.yaml`, y después `git push`. Revertir `composer.lock` y los lockfiles juntos devuelve los paquetes y el harness de Vite a las versiones anteriores. Cloud construye y despliega el árbol revertido.
4. **Restaura la asignación del tema** si cambió. En **Content → Design → Configuration**, asigna de nuevo el tema anterior a los scopes afectados, o revierte el commit que cambió `app/etc/config.php`. Un `web/generated/` ausente se ve como `404` en `…/vite_generated/…`; el build revertido lo genera de nuevo.
5. **Restaura los datos solo si el deploy los cambió** y la tienda sigue rota después de revertir: `magento-cloud snapshot:restore <id-del-snapshot> -e <entorno>`. Un valor de configuración que cambió la actualización, como `withdraw_incompletable_methods`, no necesita restauración: defínelo de nuevo con `config:set`.
6. **Limpia las cachés y valida.** Ejecuta `bin/magento cache:flush` (y purga la CDN del entorno). Después comprueba el inicio, una categoría, un producto, el carrito y el checkout; `bin/magento mage-obsidian:frontend:doctor` no debe mostrar ningún fallo nuevo; `var/log/exception.log` no debe crecer; ningún asset debe responder `404` bajo `…/vite_generated/…`; y si la página se carga desde un servidor de desarrollo, aplica `bin/magento mage-obsidian:frontend:hmr --disable`.

Si el mismo fallo se repite, conserva el estado revertido, reproduce el build en local con `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` sin definir y `MAGE_OBSIDIAN_STRICT_DEPLOY=1` definido, y corrígelo en una rama de integración antes de volver a fusionar.

## Paquetes que no aplican

La instalación estándar de arriba solo trae lo que necesita el tema. Hay dos paquetes de la
organización MageObsidian que no forman parte de ella y no deben ir en una tienda Adobe Commerce:

- **`mage-obsidian/module-inventory-stock-visualizer`** adapta un panel del fork de MSI
  `jeanmarcos/inventory`. Adobe Commerce no trae el módulo del que depende, así que Composer lo
  rechaza. Es lo esperado.
- **`mage-obsidian/module-showcase`** es el panel de funcionalidades de la tienda de demo.

## Solución de problemas

**Todos los assets dan 404 bajo `…/vite_generated/…` y ninguna isla monta.** El HMR está
encendido sin un dev server corriendo. Las versiones del core anteriores a 2.20.0 traían el HMR
encendido. Apágalo:

```bash
bin/magento mage-obsidian:frontend:hmr --disable
```

**`There are no commands defined in the "mage-obsidian" namespace`.** Busca en
`var/log/exception.log` la línea `Failed to load core Magento commands`. Magento descarta todos
los comandos de módulos cuando uno no se puede construir, y eso pasa cuando `generated/code`
tiene un interceptor de un constructor anterior. Regenera el código con
`bin/magento setup:di:compile`, o borra `generated/code` y corre `bin/magento cache:clean config`.

**`Cannot build Vite assets: "…" is not writable`.** El build de Vite escribe en `vite/` y en el
`web/generated/` de cada tema. Corre el deploy estático en una fase que pueda escribir en el árbol
de código; en Cloud, esa es la fase de build.

**`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY` después de actualizar `component-modern-frontend`.**
Las versiones anteriores a 2.6.0 ubicaban el store de pnpm en otro lugar, y pnpm se niega a
reconstruir `vite/node_modules` sin terminal. Borra `vite/node_modules` una vez y vuelve a
instalar.

**`ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION`.** pnpm rechaza un paquete publicado hace menos de un
día. Espera, o exceptúa esa única versión durante la instalación:

```bash
pnpm_config_minimum_release_age_exclude='["mage-obsidian@3.1.0"]' pnpm --prefix vite install --frozen-lockfile
```

**Un invitado es enviado a iniciar sesión en vez de llegar al checkout.** El carrito tiene un
producto descargable y `catalog/downloadable/disable_guest_checkout` está activo, que es el
valor por defecto de Magento. Es el comportamiento nativo; pon esa opción en **No** para que los
invitados puedan comprar productos descargables.

**Los productos relacionados, de up-sell y de cross-sell dejan de estar a la venta después de un
pedido o de guardar stock.** `magento/module-inventory-grouped-product-indexer` 1.2.7, la versión
que resuelve Adobe Commerce 2.4.9, lee cada enlace entre productos como si fuera un hijo de un
producto agrupado. Cada reindexado parcial del inventario borra entonces los productos enlazados
del índice de stock, y desaparecen del carrito, del checkout y de los correos del pedido. Es un
bug de la plataforma, no de MageObsidian; lo corrige el parche ACP2E-4741 de Adobe. Vuelve a
aplicar el parche después de cada `composer install`.
