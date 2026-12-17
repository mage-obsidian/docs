---
description: "Cada comando bin/magento mage-obsidian con sus opciones y ejemplos."
---
# Comandos CLI

Todos los comandos se ejecutan con `bin/magento` desde la raíz de Magento. Además de las opciones listadas, aceptan las opciones globales de Symfony Console (`--help`, `--quiet`, `--verbose`, `--no-interaction`, `--ansi`).

!!! warning "Protección en modo producción (`DevelopmentOnly`)"
    Estos comandos están protegidos por `DevelopmentOnly` y rechazan ejecutarse cuando Magento está en modo `production` (terminan con código distinto de cero sin alterar el modo de despliegue): `mage-obsidian:frontend:dev`, `mage-obsidian:frontend:hmr --enable`, `mage-obsidian:generate:module`, `mage-obsidian:generate:theme`, `mage-obsidian:generate:component` y `mage-obsidian:i18n:collect`. `mage-obsidian:frontend:hmr --disable` y `--show` siguen disponibles en modo `production` para poder apagar siempre un HMR activado por accidente. Ningún comando CLI de MageObsidian cambia jamás el modo de despliegue de Magento de `production` a `developer`.

## `mage-obsidian:cms:export` { data-toc-label="cms:export" }

Exporta el contenido de las páginas y bloques CMS para que Tailwind pueda leer las clases escritas en él.

```bash
bin/magento mage-obsidian:cms:export
```

Sin opciones.

## `mage-obsidian:cms:jit` { data-toc-label="cms:jit" }

Reconstruye el delta de CSS para las clases de Tailwind descubiertas en los orígenes de contenido CMS registrados (pool `ContentSourceInterface`: páginas CMS, bloques CMS y proveedores propios). `TailwindCli` resuelve el binario standalone de Tailwind mediante `realpath` estrictamente confinado dentro del directorio raíz de Magento y nunca descarga binarios por red.

```bash
bin/magento mage-obsidian:cms:jit [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--show` | Informa el estado actual sin reconstruir. | — |
| `--pending` | Compila los deltas de CMS pendientes solo cuando la marca de `FlagManager` está activa, limpiándola al terminar con éxito y saliendo con `0` sin hacer trabajo si no hay cambios pendientes. | — |

## `mage-obsidian:frontend:config` { data-toc-label="frontend:config" }

Gestiona la configuración de los módulos y temas activos compatibles con el frontend moderno. `--generate` descubre los módulos y temas habilitados directamente desde `app/etc/config.php` y los descriptores en disco sin abrir conexión a la base de datos, y aborta con `CONTRACT_SOURCE_MISSING` si falta algún directorio `src` declarado.

```bash
bin/magento mage-obsidian:frontend:config [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--generate` | Genera o actualiza el archivo de configuración de los módulos y temas compatibles activos. | — |
| `--show` | Muestra la configuración actual de los módulos y temas compatibles. | — |
| `--modules` | Muestra solo la configuración de los módulos (requiere `--show`). | — |
| `--themes` | Muestra solo la configuración de los temas (requiere `--show`). | — |

## `mage-obsidian:frontend:critical-css` { data-toc-label="frontend:critical-css" }

Extrae el CSS crítico above-the-fold de un handle de layout en el directorio `web/critical` del tema. Desde 4.6 también se ejecuta en modo `production`, donde viven el `style.css` compilado y el HTML de producción, de modo que un despliegue puede extraerlo. Necesita el tema ya compilado.

```bash
bin/magento mage-obsidian:frontend:critical-css [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--handle=HANDLE` | Handle de layout para el que se genera el CSS crítico. | `cms_index_index` |
| `--url=URL` | URL a renderizar; repítela una vez por cada forma de página que sirve el handle (por defecto: la URL base segura de la tienda). Se puede repetir. | — |
| `--min-coverage=MIN-COVERAGE` | Falla cuando el CSS crítico cubre menos de esta proporción (0..1) de las clases con estilo. | `0` |
| `--store=STORE` | Código o id de la tienda a emular (por defecto: la vista de tienda predeterminada). | — |
| `--insecure` | Omite la verificación TLS (certificados de desarrollo autofirmados). | — |
| `--resolve=RESOLVE` | Entrada `--resolve` de curl con formato `host:port:ip` (desarrollo). | — |
| `--cookie=COOKIE` | Cabecera Cookie para handles que necesitan sesión (un checkout necesita un carrito con productos). | — |
| `--bin=BIN` | Ruta al binario node de critical-css. | — |
| `--node=NODE` | Binario de node. | `node` |

## `mage-obsidian:frontend:dev` { data-toc-label="frontend:dev" }

Gestiona el flujo de desarrollo de MageObsidian (`--up`/`--down` de un solo paso, `.env` de Vite, servidor de desarrollo). Restringido por `DevelopmentOnly` (rechaza ejecutarse en modo `production` y nunca cambia `production` a `developer`).

```bash
bin/magento mage-obsidian:frontend:dev [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--up` | Un solo paso: modo developer + HMR activado + sincroniza `.env` + flush + inicia el servidor de desarrollo (comprueba primero si ya corre). | — |
| `--down` | Un solo paso: detiene el servidor de desarrollo + desactiva HMR + flush + reconstruye los assets en disco. | — |
| `--no-start` | Con `--up`: solo fija el estado, no inicia el servidor de desarrollo (lo ejecuta el entorno). | — |
| `--production` | Con `--down`: además cambia Magento a modo production (`di:compile` + static deploy). | — |
| `--sync-env` | Escribe el `.env` del harness de Vite (`vite/.env`) a partir de la configuración actual de Magento. | — |
| `--show` | Imprime las variables de entorno derivadas de la configuración de Magento sin escribir ningún archivo. | — |
| `--start` | Inicia el servidor de desarrollo local de Vite. Elige un tema de forma interactiva si se omite `--theme`. | — |
| `--stop` | Detiene el servidor de desarrollo local de Vite iniciado con `--start`. | — |
| `--status` | Informa si el proceso del servidor de desarrollo local está en ejecución y es accesible. | — |
| `--print-nginx` | Imprime el fragmento de proxy de nginx (derivado de la configuración) para pegarlo en tu bloque server. | — |
| `--theme=THEME` | Tema a servir o compilar (por ejemplo `Vendor/theme`). Se pregunta cuando se omite en una terminal. | — |
| `--watch` | Con `--start`: ejecuta el servidor de desarrollo con HMR. | Predeterminado con `--start` |
| `--no-watch` | Con `--start`: compila el tema una vez en disco en lugar de ejecutar el servidor de desarrollo. | — |

## `mage-obsidian:frontend:doctor` { data-toc-label="frontend:doctor" }

Diagnostica el entorno de MageObsidian: estado de HMR, accesibilidad del servidor de desarrollo de Vite, desviación del contrato, baseline de CMS, confinamiento del binario de Tailwind CLI y desviación de versión frente a `@tailwindcss/oxide` (avisa ante diferencias de versión sin descargar binarios), y la **matriz de cobertura de módulos del storefront** (`native-obsidian`, `covered` mediante `<covers>`, `adopted` mediante `<adopts>` y `uncovered`).

```bash
bin/magento mage-obsidian:frontend:doctor
```

Sin opciones. Informa estas filas:

| Fila | Advierte cuando |
|---|---|
| `Page cache vary` | La clave de la caché de página completa integrada ignora `X-Magento-Vary`, así que los visitantes pueden recibir la página en caché de otra variante. |
| `Island hydration` | Islas ansiosas reemplazan su contenedor al montarse y desplazan la página. |
| `JS engine` | La versión de `mage-obsidian` que exige `vite/package.json` no es la instalada en `vite/node_modules`. |
| `Config files` | Un archivo de configuración de módulo o de tema tiene una extensión que el motor no carga, así que se ignora; renómbralo a `module.config.ts` o `theme.config.js`. |

Desde 4.5 informa además:

| Fila | Advierte cuando |
|---|---|
| `Checkout payment withdrawal` | `checkout/mage_obsidian/withdraw_incompletable_methods` vale `0`, de modo que los métodos de pago que el storefront no puede completar siguen seleccionables. La corrección que imprime es `bin/magento config:set checkout/mage_obsidian/withdraw_incompletable_methods 1`; consulta [Métodos de pago](../guides/modules/payments.md#withdraw-incompletable). |

Desde 4.6, también informa de:

| Fila | Advierte cuando |
|---|---|
| `Header mode` | `mage_obsidian/storefront/header_mode` vale `islands` en al menos un alcance: allí está activa la cabecera de islas Vue de 4.5. Enumera los alcances e imprime `bin/magento config:set mage_obsidian/storefront/header_mode native` seguido de `bin/magento cache:clean`. No informa de nada mientras todas las vistas de tienda estén en `native`. |
| `Header overrides` | Un tema sobrescribe un componente Vue que la cabecera nativa ya no monta (`PrimaryNav`, `MobileMenu`, `NavAccordion`, `Switcher`, `CartCount`, `WishlistCount`, `CompareCount`, `AccountMenu` o `MiniCart`) mientras una vista de tienda está en `native`, de modo que el override no tiene efecto. Enumera los archivos. Conserva la personalización fijando el modo en `islands`, o llévala a las plantillas Twig de la cabecera. Solo se informa cuando existe el archivo de contrato. |
| `Typecheck config` | Un tema versiona su propio `tsconfig.typecheck.json` en su raíz (`app/design/frontend/<Vendor>/<Theme>/`). El motor genera ese archivo en cada compilación bajo `.precompiled/<theme>/`, así que la copia versionada queda obsoleta sin avisar. Enumera los archivos; elimínalos y conserva cualquier opción de compilador propia en el `tsconfig.json` del tema. Solo se informa cuando existe el archivo de contrato. |
| `Critical CSS freshness` | Un archivo `web/critical/*.css` de un tema es más antiguo que el `web/generated/css/style.css` de ese tema, así que describe la compilación anterior. Enumera los archivos. Vuelve a ejecutar `bin/magento mage-obsidian:frontend:critical-css --handle <handle>` para cada handle después de cada compilación del tema. Solo se informa cuando existe el archivo de contrato. |

Consulta [La cabecera nativa](../guides/themes/components.md#native-header) y [De 4.5 a 4.6](../upgrade/4-5-to-4-6.md#header).

## `mage-obsidian:frontend:hmr` { data-toc-label="frontend:hmr" }

Gestiona la configuración de Hot Module Replacement (HMR) para los módulos y temas compatibles con el frontend moderno.

```bash
bin/magento mage-obsidian:frontend:hmr [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--show` | Muestra el estado actual de HMR. | — |
| `--enable` | Activa HMR. Restringido por `DevelopmentOnly` (rechaza ejecutarse en modo `production`). | — |
| `--disable` | Desactiva HMR (permitido en todos los modos de despliegue, incluido `production`). | — |

## `mage-obsidian:generate:component` { data-toc-label="generate:component" }

Genera un componente Vue integrado con el frontend de MageObsidian.

```bash
bin/magento mage-obsidian:generate:component [options] [--] <name>
```

| Argumento | Descripción |
|---|---|
| `name` | Nombre del componente o ruta bajo `components/` (por ejemplo `Button` o `elements/Button`). |

| Opción | Descripción | Por defecto |
|---|---|---|
| `--module=MODULE` | Módulo de destino (`Vendor_Module`). | — |
| `--theme=THEME` | Tema de destino (`Vendor/theme`). | — |
| `--wire` | Genera además un stub phtml que renderiza el componente. | — |
| `-f, --force` | Sobrescribe los archivos si ya existen. | — |

## `mage-obsidian:generate:module` { data-toc-label="generate:module" }

Genera un módulo nuevo en `app/code` ya preparado para el frontend de MageObsidian.

```bash
bin/magento mage-obsidian:generate:module [options] [--] <name>
```

| Argumento | Descripción |
|---|---|
| `name` | Nombre del módulo con formato `Vendor_Module`. |

| Opción | Descripción | Por defecto |
|---|---|---|
| `-f, --force` | Sobrescribe los archivos si ya existen. | — |

## `mage-obsidian:generate:theme` { data-toc-label="generate:theme" }

Genera un tema de frontend nuevo en `app/design` ya preparado para MageObsidian.

```bash
bin/magento mage-obsidian:generate:theme [options] [--] <path>
```

| Argumento | Descripción |
|---|---|
| `path` | Código del tema con formato `Vendor/theme` (por ejemplo `Acme/aurora`). |

| Opción | Descripción | Por defecto |
|---|---|---|
| `--parent=PARENT` | Tema padre (por ejemplo `Magento/blank`). | — |
| `--title=TITLE` | Título legible del tema. | — |
| `-f, --force` | Sobrescribe los archivos si ya existen. | — |

## `mage-obsidian:i18n:collect` { data-toc-label="i18n:collect" }

Recopila las frases traducibles de archivos `.php` (llamadas literales a `__()` tokenizadas con `PhpToken::tokenize()` sin evaluar código), `.vue`, `.ts`, `.js` y `.twig`, fusionándolas de forma idempotente en el diccionario CSV i18n de cada componente.

```bash
bin/magento mage-obsidian:i18n:collect [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `--locale=LOCALE` | Locale del diccionario CSV a escribir (por ejemplo `en_US`). | `en_US` |

## `mage-obsidian:twig:namespaces` { data-toc-label="twig:namespaces" }

Muestra los namespaces de plantillas Twig (`@alias/path.twig`) y sus módulos.

```bash
bin/magento mage-obsidian:twig:namespaces [options]
```

| Opción | Descripción | Por defecto |
|---|---|---|
| `-f, --filter=FILTER` | Muestra solo los alias o módulos que contengan esta cadena. | — |
