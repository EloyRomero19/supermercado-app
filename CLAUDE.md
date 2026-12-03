# ¿Qué falta? — lo que falta en casa, a un toque (PWA de listas de la compra compartidas)

PWA para gestionar listas de la compra compartidas entre varios usuarios:
1. Login con email/contraseña (JWT). Sin login con Google (quitado en V8) ni recuperación de contraseña por email (quitada en V9).
2. Buscador de productos (catálogo propio + productos de texto libre).
3. Varias listas por usuario, compartidas mediante código de invitación (roles `OWNER` / `MEMBER`).
4. Quitar de la lista lo que ya se tiene, en tiempo real (SSE). Sin carrito: la lista es solo lo que falta (V10 quitó el estado "cogido").

## Modo de trabajo (importante)
- El usuario está **aprendiendo**. Claude escribe el código y **explica el porqué** de cada pieza.
- Ritmo: una **fase completa por turno** (código + tests + verificación) sin pausas entre sub-pasos.
  Al final de la fase: resumen de lo hecho y de los conceptos importantes, y preguntar antes de la siguiente.
- Se trabaja SIEMPRE en `main`: no crear ramas. No adelantar trabajo de fases futuras sin preguntar.
- Comunicación en español.

## Stack
- **Backend** (`backend/`): Spring Boot 4.2, Java 21, Maven wrapper. Web MVC, Data JPA, Security (Resource Server para el JWT), Validation, Flyway, Lombok.
- **Frontend** (`frontend/`): React 19, Vite 8, TypeScript 6, Tailwind CSS 4, shadcn/ui (Radix), lucide-react, sonner, oxlint.
- **BD**: PostgreSQL 18 en Docker (`docker-compose.yml` en la raíz).

## Comandos
```bash
cp .env.example .env              # primera vez; rellenar secretos
docker compose up -d              # arrancar Postgres
docker compose ps                 # debe estar "healthy"
docker compose down               # parar (añadir -v borra los datos)

cd backend && ./mvnw spring-boot:run
cd backend && ./mvnw test        # necesita Docker (Testcontainers arranca su propio Postgres)
                                  # config de tests: backend/src/test/resources/config/application.yml (no usa .env)

cd frontend && npm run dev        # http://localhost:5173
cd frontend && npm run build
cd frontend && npm run lint
cd frontend && npm test          # Vitest
cd frontend && npm run build && npm run preview   # build de producción con service worker (http://localhost:4173)
cd frontend && npm run generate-pwa-assets         # regenerar iconos desde public/favicon.svg

docker compose -f docker-compose.prod.yml up -d --build   # producción (ver README); necesita DOMAIN y PUBLIC_URL
```

## Arquitectura backend
- Paquetes por funcionalidad bajo `com.miapp.backend`: `auth`, `user`, `product`, `list`, `item`, `recipe`, `realtime`, `common`.
- Capas: `Controller` → `Service` → `Repository`. La lógica y la autorización viven en el servicio.
- DTOs de entrada/salida como `record` con Bean Validation. **Nunca** se devuelven entidades JPA.
- Errores con `ProblemDetail` (RFC 9457) desde un `@RestControllerAdvice` en `common`.
- Búsqueda de productos con SQL nativo (`JdbcClient`) sobre `product.search_name` (normalizado como `ProductService.normalize`):
  primero por inicio de palabra; si no hay resultados, por similitud (`pg_trgm`, umbral 0.4 con `SET LOCAL`).
- Tests: `@SpringBootTest` + `@Import(TestcontainersConfiguration.class)`; `TestUsers.registerAndGetBearer(mvc)` para peticiones autenticadas.
- Rate limiting en `ratelimit.RateLimitInterceptor` (reglas por ruta, por IP o por usuario); desactivado en tests (`app.rate-limit.enabled`).
- Producción: Caddy (`frontend/Caddyfile`) sirve la SPA, hace proxy de `/api` y pone HTTPS y la CSP.
  Alternativa Vercel: proyecto web (root `frontend`, `vercel.json` con rewrite de `/api` al proyecto API y las mismas cabeceras
  que el Caddyfile: mantenerlas iguales) + proyecto API (root `backend`, `Dockerfile.vercel`: caché AOT de Java 25 y JIT C1 para
  arrancar en ~8 s con 1 CPU; Vercel lo apaga tras 5 min sin uso) + Neon. Vercel corta peticiones a los 5 min: SSE se cierra a los 4.
  Si se añaden orígenes externos (imágenes, scripts…), hay que permitirlos en la CSP. `style-src` admite `'unsafe-inline'`
  porque sonner y Radix insertan `<style>` en tiempo de ejecución (scripts en línea siguen prohibidos).
- Copias de seguridad: servicio `backup` en `docker-compose.prod.yml` (`backup/backup.sh`: `pg_dump -Fc` al arrancar y cada 24 h,
  guarda las 14 últimas en `backups/`, ignorada por git). Restaurar con `backup/restore.sh` (lo ejecuta el contenedor `backup`).
- Usuario actual en controladores: `@CurrentUserId UUID userId` (meta-anotación de `@AuthenticationPrincipal`).
- Invitaciones: QR (qrcode.react) con el enlace `/unirse/:codigo` + botón "Compartir enlace"; desde el nombre de la lista «Casa ▾» (o la pantalla sin listas), "Unirse con un enlace" abre un modal (`lists/JoinListDialog`) donde se pega (`extractInviteCode`).
- Autorización de listas SIEMPRE con `ListAccessService.requireMember/requireOwner` (404 a no-miembros, 403 a miembros sin permiso).
- Entidades con clave asignada por nosotros (p. ej. `ListMember`) implementan `Persistable` para que `save()` haga INSERT y no merge.
- Items siempre por `(listId, itemId)` (`findByIdAndListId`) para evitar IDOR. `ListItem` usa `@Version` (409 si hay edición concurrente).
- FKs cuyo nombre no sigue la convención JPA `<campo>_id` necesitan `@JoinColumn(name = ...)` (p. ej. `added_by`).
- Tiempo real: los servicios publican `common.ListEvent` (tipos en sus constantes) con `ApplicationEventPublisher`;
  `realtime.ListEventBroadcaster` los envía por SSE con `@TransactionalEventListener(AFTER_COMMIT)`.
  Las conexiones viven en memoria (`ListSubscriptions`): con varias instancias habría que usar p. ej. LISTEN/NOTIFY.
  Todo cambio nuevo en listas/items debe publicar su evento y aplicarse en `frontend/src/lists/listEvents.ts`.

## Convenciones
- Código, identificadores y nombres de tablas en inglés; textos de UI en español.
- Esquema gestionado **solo** por Flyway (`backend/src/main/resources/db/migration/V{n}__descripcion.sql`).
  Nunca editar una migración ya aplicada: crear una nueva. JPA con `ddl-auto=validate`.
- IDs `uuid` para entidades expuestas (usuarios, listas, items); `timestamptz` para fechas.
- Endpoints REST bajo `/api`. El frontend llama a la API siempre a través de `frontend/src/api/`.
- Frontend: `src/api/` (cliente `api()` con token en memoria y refresh automático, uno por vez y con Web Locks entre pestañas),
  `src/auth/` (`AuthProvider`, `useAuth`, `RequireAuth`/`GuestOnly`), `src/pages/`, `src/components/`. React Router 8 en modo declarativo.
- PWA: el service worker NO debe interceptar `/api` (`navigateFallbackDenylist`) ni cachear la API
  (datos privados). Solo se cachea el app shell. Nuevas versiones con aviso (`UpdatePrompt`), no automáticas.
- Productos escritos a mano: icono (no se pinta) y sección deducidos al leer (`product.CustomItemIcons` + `IconGuesser`): primero el catálogo,
  luego el diccionario `backend/src/main/resources/custom-item-icons.txt` (palabras en singular, sin tildes). Ampliar ahí.
- "Añadidos recientemente" («Utilizado recientemente», rejilla de fichas bajo la lista): tabla `list_recent_item` (V6), se actualiza con un upsert al añadir un producto
  (`RecentItemRepository`). En el frontend, `applyListEvent` lo actualiza con cada producto nuevo que llega por SSE.
- Navegación: las páginas con sesión cuelgan de `layout/AppLayout` (barra inferior `TabBar`: Listas, Recetas, Cuenta).
  Pestaña Listas (`/`, `HomePage`) = redirige a la lista principal (`pickListToShop`: la última abierta o la de más pendientes);
  solo muestra contenido si no hay listas. Se cambia de lista con `lists/ListSwitcher` (el nombre de la lista con «▾», dentro del `<h1>`, DropdownMenu con
  `modal={false}`), que también abre `NewListDialog`/`JoinListDialog`. `ListRoute` monta `ListPage` con `key={listId}`.
  Recetas (`pages/RecipesPage`, `RecipePage`): tablas `recipe`/`recipe_ingredient` (V7, ingredientes = productos del catálogo);
  muestra qué falta en la lista elegida (`recipes/missingIngredients`, por defecto `pickListToShop`) y lo añade con
  `POST /api/lists/{id}/items/bulk` (una transacción: todo o nada; "Deshacer" borra los nuevos y devuelve a su cantidad
  los que el backend sumó a uno ya pendiente). Nuevas recetas = nueva migración. Pantalla de lista (`pages/ListPage`): arriba el logo, el nombre de la
  lista con «▾» (`lists/ListSwitcher`) y «Compartir» (QR, miembros, renombrar, salir/borrar); debajo "Faltan N" (salta con
  `animate-bump` al cambiar), "En directo", la barra de lo que falta (aceituna, se acorta hasta cero y se quita; «Ya tienes 3 de 8»; el total es el máximo de la lista desde
  que se vació por última vez, guardado por lista en `localStorage`: `lists/shoppingProgress`) y las iniciales de los miembros. Después: lo que falta (`items/ItemList`), «Otras
  veces» (`items/RecentItems`) y, al final, las secciones (`products/SectionLinks`, cada una abre `pages/CategoryPage` en
  `/listas/:listId/seccion/:categoryId`: todos sus productos de la A a la Z, en filas). Buscador FIJO abajo, encima de la
  barra de pestañas (`components/ProductSearch`: resultados en filas que suben; con el teclado del iPhone abierto se pone encima del teclado con `lib/keyboard`, como `BottomSheet`, porque Safari ignora `interactive-widget`; el campo lleva `name="q"` y el form `role="search"` porque Safari ignora `autocomplete="off"` y llegaba a ofrecer la tarjeta bancaria). Qué se enseña y qué apunta Enter: `products/searchMatches`; un Enter pulsado mientras aún busca se apunta al llegar los resultados. SOLO se enseñan los productos cuyo nombre
  EMPIEZA por lo escrito (con la ñ como letra propia: "pan" no enseña "Pañales"), más el singular de un plural ("tomates" →
  "Tomate"); nada de "lo contiene en medio" ni de la similitud del backend: despistan. Lo escrito tal cual es UNA FILA MÁS
  al final ("Apuntar tal cual"), oculta si coincide con un producto (también en plural); si nada empieza así, es lo ÚNICO
  que sale. "+" o Enter: la coincidencia exacta, si no la primera fila que se ve.
  Lo que falta va en FILAS agrupadas por sección (`items/groupBySection`, en el orden de los pasillos de `sortItems`; sin
  sección = «Otros»): toda la fila (círculo, dibujo, nombre, nota) = "ya lo tengo", lo QUITA (optimista, con "Deshacer"; al pulsar
  se marca el círculo); SOLO el botón «···» de la derecha abre cantidad y nota en la HOJA QUE SUBE
  (`items/ItemSheet` sobre `components/BottomSheet`): la cantidad se guarda en cada toque y la nota al cerrar, se cierre
  como se cierre. `BottomSheet` (también «Compartir»): se cierra arrastrando hacia abajo desde el asa o la cabecera,
  sube por encima del teclado del iPhone (`visualViewport`), `pb-safe`, centrado sobre el contenido en escritorio y el
  foco va al panel (no al primer botón). Sin botón de quitar: se quita tocando la fila. Lo que se puede apuntar (buscador, sección) es una `components/CatalogRow`:
  «+» aceituna, o «Apuntado» si ya está (un toque lo quita). «Utilizado recientemente» = rejilla de fichas cuadradas (4 por fila en el móvil, 8 en escritorio: dibujo, nombre y «+» en la esquina), solo las 8 más recientes y el resto con «Ver todas» (ahí se elige, no se lee; y así no obliga a bajar). Los nombres NUNCA se cortan. SIN carrito ni tachado: la lista es SOLO lo que falta; quitar = `DELETE`
  del item (no hay estado "cogido": V10 borró `checked`/`checked_by`/`checked_at`; `itemCount` de `ListSummary` = lo que
  falta). Animaciones de la lista con FLIP (`lib/layoutAnimation.ts`, solo `transform`/`opacity`, sin View Transitions):
  `animateLayout(update, {highlight})` envuelve el cambio de estado (también los eventos SSE, que suelen llegar antes que
  la respuesta) y desliza lo que cambia de sitio (`data-flip="clave"`, sin anidar). APUNTAR: la fila aparece en su
  sección, el dibujo da un saltito y una franja de limón se apaga; la ficha se va. QUITAR: el círculo se marca (120 ms),
  el dibujo vuela a «Faltan N» (`flyToCounter`, `data-counter`) y el número y la barra cambian al llegar (`flying` en
  ListPage); las filas de debajo suben. Lo que viene de lejos solo desliza el último tramo (`MAX_SLIDE`) con un fundido.
  Lista vacía: «No falta nada» aparece cuando llega el último dibujo y la barra se va con `animateLayout` (sin saltos).
  Probado fluido con la CPU ×4 (build de producción).
  No hay precios, ofertas, stock ni checkout: la API no los tiene y no se inventan.
- Diseño ("la despensa", opción A: filas): Tailwind 4 + shadcn/ui. Tokens (colores OKLCH con contraste AA comprobado,
  radios, fuentes, sombras, animaciones) SOLO en `src/index.css`; los componentes usan clases (`bg-primary`, `bg-muted`,
  `bg-highlight`, `text-muted-foreground`…), nunca colores sueltos. UN solo tema, claro (sin `data-theme`: las clases
  `dark:` de shadcn no se aplican) y sin selector de tema. Paleta: blanco de fondo; tinta `#1d1b1c` = contenido y contorno
  de los dibujos; aceituna `#4a5a26` (`primary`) = lo que se toca (botones, "+", el círculo, lo seleccionado; su tono claro
  `secondary` para "Apuntado" y la pestaña activa); limón `#f2d23c` (`highlight`) = lo que cuenta y el "Deshacer" de los
  avisos; garbanzo `#efeae2` (`muted`) = campos, fondo de cada dibujo, bloques suaves; tomate `#c8372d` (`destructive`) =
  borrar/errores; gris cálido (`muted-foreground`) = lo secundario. Los avisos (sonner) van en tinta con letra blanca, ABAJO encima del buscador y la barra de pestañas (`--toast-bottom`;
  el buscador publica su alto en `--search-bar-height`): arriba, en la app instalada, salían como un fogonazo bajo la barra de estado.
  Una sola fuente: Atkinson Hyperlegible Next (escala 13/15/17/20/28/44 px; pesos 400/600/700 y 800 solo para títulos
  y "Faltan N"). Títulos de sección en negrita pequeña con su número en gris, sin mayúsculas ni subrayados.
  Radios: paneles, campos y dibujos 10px, paneles que suben 20px, botones en píldora (`rounded-full`). Sombra
  (`shadow-float`) solo en lo que flota. Listas con filetes (`divide-y`) mejor que tarjetas; todo alineado a la izquierda.
  Logo (`public/favicon.svg`, de ahí salen los iconos PWA): círculo limón con la marca de "ya lo tengo" sobre aceituna.
  CERO emojis en la interfaz: los `icon`/`emoji` que manda la API no se pintan. Cada producto lleva un DIBUJO a color
  (`components/ProductDrawing`: el dibujo sobre un cuadrado garbanzo, con la cantidad en una insignia de tinta): SVG en
  `public/dibujos`, todos con el mismo estilo de ilustración PINTADA, no de pegatina ni de icono (sin contorno negro: borde
  fino del mismo tono más oscuro; degradado de luz desde arriba a la izquierda, radial en lo redondo y lineal en lo plano;
  grano de papel muy suave y sombra de apoyo debajo; texturas recortadas dentro de su forma con `inside()`: agujeros del
  queso, grasa, picado…), generados por `frontend/scripts/dibujos/generar.py` (envases a partir de plantillas: botella, bote,
  lata, bolsa, brick…). Qué dibujo toca lo decide `products/drawings.ts` por palabras del nombre (reglas de lo concreto a
  lo general, plurales en español; sirve para lo escrito a mano); si no encaja, el de su sección; si no, una bolsa
  (también el dibujo de una lista: `LIST_DRAWING_URL`). Producto nuevo en el catálogo = regla nueva (y dibujo si hace
  falta): el test `drawings.test.ts` exige dibujo propio para todo el catálogo. Recetas: sus ingredientes principales
  dibujados (`recipes/RecipeArt`, lista en `drawings.ts`).
  Movimiento: solo el que responde a una acción (los productos que viajan o se recolocan, el contador que salta
  con `animate-bump`, números con `animate-pop-in`, paneles que se abren) y UNA demostración en la entrada
  (`components/ListDemo`). Nada de animaciones de entrada por sección ni en bucle. Las de CSS las anula el bloque
  `prefers-reduced-motion` de index.css; las de JS comprueban `prefersReducedMotion()`.
  Entrada (login/registro, `components/AuthLayout`): qué es la app + la demostración antes del formulario.
  Navegación: `TabBar` es barra inferior en el móvil y menú lateral (`--rail-width`) desde `lg`.
  Componentes shadcn en `src/components/ui/` (generados por la CLI y retocados: botones en píldora, `bg-overlay`, `shadow-float`;
  tras `npx shadcn add`, revisar que importen `cn` de `@/lib/utils` y no instalen el paquete npm `cn`). Avisos con `toast` de
  sonner; confirmaciones con `useConfirm`.
  Velos de modales, paneles y buscador abierto: `bg-scrim` (index.css), un degradado que NO oscurece la parte de arriba.
  En la app instalada la barra de estado del móvil no se oscurece con la página (en el iPhone no sigue a `theme-color`):
  un velo entero dejaba una franja blanca arriba y un corte al cerrar. Velo nuevo = `bg-scrim`, nunca `bg-overlay`.
  PWA: iconos y pantallas de inicio del iPhone (una por tamaño, sin variante clara/oscura) con `npm run generate-pwa-assets`
  (`pwa-assets.config.ts`); si cambian los nombres, actualizar los `<link rel="apple-touch-startup-image">` de `index.html`.
- En desarrollo, Vite hace proxy de `/api` a `http://localhost:8080` (mismo origen, sin CORS).
- Vista previa al compartir (Open Graph): plugin `sharePreview` en `vite.config.ts` rellena `<!-- open-graph -->` de index.html y
  al compilar crea `dist/unirse.html` (texto "Te han invitado…"), que sirven para `/unirse/*` el rewrite de `vercel.json` y el
  `@invite` del Caddyfile. Imagen `public/og-image.jpg` (1200×630). og:image necesita URL absoluta: `PUBLIC_URL` (build arg en
  Docker) o `VERCEL_PROJECT_PRODUCTION_URL` (la pone Vercel). WhatsApp guarda en caché las vistas previas.

## Reglas de seguridad
- Secretos solo en variables de entorno (`.env`, ignorado por git). `.env.example` documenta las variables.
- Contraseñas con BCrypt (8–72 bytes). Login con mensaje genérico de error.
- Access token JWT (HS256, 15 min) **solo en memoria** en el frontend; nunca en `localStorage`.
- Refresh token opaco en cookie `HttpOnly; Secure; SameSite=Strict; Path=/api/auth`, guardado en BD como SHA-256, con rotación y revocación de familia si se reutiliza.
- Cuentas antiguas de Google tienen `password_hash` NULL: no pueden entrar (el login las trata como contraseña incorrecta).
- Borrar cuenta: `DELETE /api/me` con `{password}` (`auth/AccountService`; 403 si no coincide, nunca 401, que el frontend toma por
  sesión caducada). Sale de todas sus listas con `ListService.leaveAll` (mismas reglas que salir: hereda el miembro más antiguo, sin
  nadie se borra, eventos SSE incluidos) y borra el usuario con SQL directo (`deleteUserById`); la BD hace el resto (CASCADE / SET NULL).
  Si se añade una tabla que cuelgue de `app_user`, decidir su `ON DELETE`.
  Frontend: pantalla propia `/cuenta/borrar` (`pages/DeleteAccountPage`, fuera de AppLayout), no un modal: en el móvil el teclado
  dejaba el modal sin poder desplazarse. Muestra qué pasa con cada lista (`account/deletionImpact`, mismas reglas que el backend).
  Los `DialogContent` (cambio sobre shadcn) van arriba en el móvil y centrados desde `sm`, para que el teclado no los corte;
  con `max-h` + `overflow-y-auto` se desplazan por dentro si aun así no caben. Botones del pie en `grid grid-cols-2` en el móvil.
- En `.env`, una variable vacía (`VAR=`) anula el valor por defecto `${VAR:def}`: comentar las que no se usen.
- Toda operación sobre una lista comprueba pertenencia en el servicio (`requireMember` / `requireOwner`).
  A un no-miembro se le responde **404**. Los items se buscan siempre por `(listId, itemId)`.
- SSE autenticado con `Authorization: Bearer` (cliente `@microsoft/fetch-event-source`).

## Plan por fases
Plan completo (esquema de BD, endpoints, seguridad): `~/.claude/plans/estoy-creando-una-pwa-delightful-hejlsberg.md`

- [x] 0. Infraestructura: docker-compose, `.env.example`, este archivo
- [x] 1. Base backend: configuración (`.env` importado), Flyway V1 (usuarios y tokens), Testcontainers, proxy Vite
- [x] 2. Auth email/contraseña + JWT (añadir `spring-boot-starter-security-oauth2-resource-server`), errores `ProblemDetail`
- [x] 3. Frontend base: router, `AuthContext`, cliente API, login/registro
- [x] 4. Login con Google (eliminado después: solo email/contraseña)
- [x] 5. Catálogo y buscador (`pg_trgm` + `unaccent`)
- [x] 6. Listas, miembros e invitaciones
- [x] 7. Items de la lista
- [x] 8. Tiempo real con SSE
- [x] 9. PWA (`vite-plugin-pwa`)
- [x] 10. Endurecimiento (rate limiting) y despliegue (Docker + Caddy)
