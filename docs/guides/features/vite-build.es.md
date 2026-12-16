# Generación de Archivos Estáticos

**MageObsidian** utiliza Vite para procesar y empaquetar los recursos del frontend (CSS, JavaScript, componentes Vue). Esta página cubre cómo generar esos recursos a disco —para inspección local sin HMR, para CI y para el despliegue a producción.

---

## Build de un Tema a Disco (sin HMR)

Para construir un único tema una vez a disco —los mismos artefactos que recibiría un navegador, pero escritos en `web/generated` en lugar de servidos por el dev server— usa el comando de dev con `--no-watch`:

```bash
bin/magento mage-obsidian:frontend:dev --start --no-watch --theme=Vendor/theme
```

Es el inverso de `--start` (HMR): sin daemon, sin watch —corre un build y termina. Útil para inspeccionar la salida real o reproducir un build de CI en local.

> Salir del ciclo de dev con `bin/magento mage-obsidian:frontend:dev --down` ejecuta este mismo build por ti (HMR off + rebuild a disco). Usa `--no-watch` directo cuando solo quieras un build puntual sin tocar HMR. Ten en cuenta que `mage-obsidian:frontend:dev` está protegido por `DevelopmentOnly` y rechaza ejecutarse cuando Magento está en modo `production`; en imágenes de build de CI o producción, invoca `mage-obsidian:build-themes` directamente o ejecuta `bin/magento setup:static-content:deploy`.

### El bin del engine por debajo

`frontend:dev` envuelve el bin propio del engine de build, que también puedes ejecutar directamente desde el harness `vite/` (es lo que usa CI):

```bash
# desde el directorio vite/ del componente
mage-obsidian:build-themes                  # construir todos los temas compatibles
mage-obsidian:build-themes --theme Vendor/theme   # construir uno
```

`frontend:dev` es el punto de entrada del lado Magento (primero deriva el `.env` de Vite desde tu config); `build-themes` es el comando de bajo nivel del engine. Ambos producen la misma salida.

### Validación del build, concurrencia y límites en desarrollo

- **Validación de rutas del contrato (`CONTRACT_SOURCE_MISSING`):** tanto `mage-obsidian:frontend:config --generate` (que se ejecuta sin base de datos a partir de `app/etc/config.php` y los descriptores en disco) como `build-themes` comprueban que cada ruta `src` de módulos y temas del contrato exista en disco, abortando de inmediato con `CONTRACT_SOURCE_MISSING` si un directorio se movió o eliminó.
- **Concurrencia validada (`MAGE_OBSIDIAN_BUILD_CONCURRENCY`):** `build-themes` valida `MAGE_OBSIDIAN_BUILD_CONCURRENCY` estrictamente como un entero positivo (`>= 1`). Los valores no enteros, cero, negativos o no finitos emiten un diagnóstico `console.warn` con el valor inválido y vuelven a la concurrencia por defecto (núcleos de CPU menos 1, limitada al total de temas). Cada tema resuelve un directorio de caché de Vite aislado y anclado a `vite.config.js` (`import.meta.dirname`), con independencia del directorio de trabajo actual.
- **Confinamiento del sistema de archivos en el dev server (`server.fs.allow`):** en modo desarrollo, `getFsAllowList()` resuelve las rutas con `fs.realpathSync` y expone únicamente el directorio `view/frontend/web` de cada módulo (junto con `web/` del tema y los archivos runtime del motor), sin exponer jamás la raíz del módulo donde residen archivos PHP o XML.
- **Aislamiento en temas hijos y `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1`:** cada tema hijo genera y despliega su propio bundle `web/generated/` sin heredar archivos `web/generated/` del tema padre. Cuando `MAGE_OBSIDIAN_SKIP_VITE_BUILD=1` está definida durante `setup:static-content:deploy`, `ViteOutputVerifier` recorre cada entrada, `imports`, `dynamicImports`, `css` y `assets` del `.vite/manifest.json` de cada tema y falla de inmediato si falta cualquier archivo alcanzable.
- **Exclusión de minificación JS de Magento:** `web/generated/` se registra en `dev/js/minify_exclude` para que activar `dev/js/minify_files` nunca vuelva a minificar la salida de Vite.

!!! tip "Ejecuta primero el export del CMS"
    ```bash
    bin/magento mage-obsidian:cms:export
    ```
    Tailwind escanea archivos y el contenido CMS vive en una base de datos. El export lo vuelca para
    que el build cubra las clases escritas en páginas y bloques; sin él, esas clases caen al delta de
    runtime. Ver [Contenido CMS](cms.md).

---

## Despliegue a Producción

Los builds de producción corren dentro del deploy de contenido estático de Magento. Consulta [Despliegue a producción](../../getting-started/deploy.md).

---

## Beneficios

- **Salida optimizada** — assets minificados, con tree-shaking y hash, listos para producción.
- **Integración nativa** — los builds de producción ocurren dentro de `setup:static-content:deploy`; sin paso extra en tu pipeline de deploy.
- **Coexistencia** — los temas legacy siguen usando el deploy estático nativo de Magento; solo los temas modernos usan Vite.

---

Consulta [Flujo de Desarrollo](../../getting-started/development.md) para el dev server con HMR y el conjunto completo de comandos, y [HMR](hmr.md) para la recarga en vivo durante el desarrollo.
