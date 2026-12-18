---
title: HMR (recarga en caliente)
---
# HMR (Hot Module Replacement)

Hot Module Replacement (HMR) es una característica central de **MageObsidian** impulsada por Vite: actualiza tu frontend en el navegador en tiempo real, sin recargar la página completa. Esta página cubre las piezas específicas de HMR; para el ciclo completo del día a día (arrancar/detener el servidor, sincronizar el env, diagnóstico) consulta [Flujo de Desarrollo](../../getting-started/development.md).

Así se siente — los design tokens retematizan la página y un template `.vue` se hot-swapea mientras el componente conserva su estado (el panel de búsqueda nunca se cierra):

<video controls muted playsinline preload="none" poster="/assets/hmr-live-edit-v2.poster.png" aria-label="Edición en vivo con HMR: los tokens de diseño cambian el tema de la página y una plantilla Vue se reemplaza en caliente mientras el componente conserva su estado" style="max-width:100%;border-radius:8px" src="/assets/hmr-live-edit-v2.mp4"></video>

<details class="mo-video-note"><summary>Qué muestra el vídeo</summary>
<p>Los tokens de diseño cambian el tema de la página y después una plantilla <code>.vue</code> se reemplaza en caliente mientras el componente conserva su estado: el panel de búsqueda nunca se cierra.</p>
</details>

---

> ⚠️ **Aviso Importante**
> HMR es una característica **solo de desarrollo**. En modo **producción** HMR nunca se activa —ni siquiera si está fijado en `app/etc/env.php` o `app/etc/config.php`—, de modo que una tienda en producción nunca apunta sus assets a un dev server ni relaja su CSP.

---

## 1. Habilitar HMR

HMR se controla con `mage_obsidian/hmr/enabled` y se conmuta desde la CLI:

```bash
bin/magento mage-obsidian:frontend:hmr --enable
bin/magento mage-obsidian:frontend:hmr --show      # ver el estado efectivo
bin/magento mage-obsidian:frontend:hmr --disable   # volver a apagarlo
```

Comportamiento según el modo de despliegue de Magento:

- **Modo developer (`developer`):** el flag cuenta tanto desde `core_config_data` / el admin como desde la configuración de despliegue.
- **Modo default (`default`):** fuera de `developer`, el valor guardado en base de datos o en el admin se ignora. HMR solo cuenta cuando `system/default/mage_obsidian/hmr/enabled` está fijado en `app/etc/env.php` o `app/etc/config.php`. Ejecutar `mage-obsidian:frontend:hmr --enable` / `--disable` o `mage-obsidian:frontend:dev --up` / `--down` en modo `default` escribe `app/etc/env.php` automáticamente (y sigue actualizando `env.php` siempre que esa clave ya exista allí) y limpia las cachés `config` y `full_page`.
- **Modo producción (`production`):** HMR nunca se ejecuta, con independencia de `core_config_data`, `app/etc/env.php` o `app/etc/config.php`.

> **Tip:** `bin/magento mage-obsidian:frontend:dev --up` hace todo esto de una —modo developer, el flag de HMR, el sync del `.env`, el flush de cache y el dev server— y `--down` lo revierte. Consulta [Flujo de Desarrollo](../../getting-started/development.md).

## 2. Configurar Nginx

El navegador debe poder alcanzar el dev server de Vite para que funcione HMR. Genera el snippet de proxy derivado de tu configuración y pégalo en tu server block:

```bash
bin/magento mage-obsidian:frontend:dev --print-nginx
```

El snippet enruta el tráfico HMR de Vite (con soporte WebSocket) y los assets generados hacia el dev server, por ejemplo:

```nginx
location ~* ^/(?:@fs|@id|@vite|node_modules|__vite_ping|\.precompiled) {
    proxy_pass http://<vite-host>:<vite-port>;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
}

location ~* ^/static/frontend/.+/.+/.+/vite_generated/(.*)$ {
    proxy_pass http://<vite-host>:<vite-port>/$1;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
}
```

Coloca estas reglas **debajo** de tu rewrite de static-version existente (`location ~ ^/static/version\d*/ { ... }`). El host y el puerto vienen de tu configuración de MageObsidian —no los eliges a mano; `--print-nginx` los rellena.

## 3. Arrancar el Dev Server

```bash
bin/magento mage-obsidian:frontend:dev --start --theme=Vendor/theme
```

Esto sincroniza el `.env` de Vite desde tu config de Magento y lanza el dev server con HMR. Abre tu tienda —los cambios en un componente `.vue`, un `module.extend.css` o una fuente del tema se reflejan al instante. Deténlo con `--stop`, compruébalo con `--status`. Consulta [Flujo de Desarrollo](../../getting-started/development.md) para el conjunto completo de comandos.

## Multi-website con un tema compartido

Cuando el mismo tema se sirve en más de un website (hosts distintos), cada host debe alcanzar el dev server por su **propio** origen, o el host secundario recibe `403` en los assets de Vite y el banner "Vite dev server is not responding".

- **`VITE_SERVER_ALLOWED_HOSTS`** — lista cada host de tienda que sirve el tema (separados por coma). Vite solo responde las peticiones de assets de los hosts permitidos.
- **`MAGENTO_HOST`** — déjalo **vacío** en el caso multi-website. El host del websocket de HMR se deriva entonces del `window.location` del navegador, de modo que cada website abre una conexión `wss` **same-origin**. Fija un valor solo cuando un proxy/túnel obligue a un único host público para todo el tráfico.

## Resolución de Problemas

Ejecuta el doctor —comprueba el modo de la app, el flag de HMR, el alcance del dev server, el contrato y el env de una sola vez:

```bash
bin/magento mage-obsidian:frontend:doctor
```

Causas comunes cuando HMR "no actualiza":

- **Flag de HMR apagado, sin fijar en modo `default`, o modo `production`** — revisa `mage-obsidian:frontend:hmr --show` (o `mage-obsidian:frontend:doctor`). Fuera de `developer`, un valor guardado en el admin o en `core_config_data` se ignora salvo que `system/default/mage_obsidian/hmr/enabled` esté fijado en `app/etc/env.php` o `app/etc/config.php` (`mage-obsidian:frontend:hmr --enable` lo fija en modo `default`); `production` nunca ejecuta HMR.
- **Nginx no proxya a Vite** — regenera y vuelve a pegar el snippet con `--print-nginx`; confirma que el dev server es alcanzable (`--status` / doctor).
- **Dev server no corriendo** — `mage-obsidian:frontend:dev --status`, luego `--start --theme=…`.

---

Con HMR habilitado y el proxy en su lugar, obtienes inyección de CSS y actualización de componentes al instante —sin recargas de página, sin rebuilds manuales.
