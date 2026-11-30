<div align="center">

<img src="frontend/public/og-image.jpg" alt="¿Qué falta? · Lo que falta en casa, a un toque" width="760">

# ¿Qué falta?

**The shopping list you share with your household, in real time.**

<sub>*¿Qué falta?* is Spanish for *"What's missing?"*. The app and its screenshots are in Spanish; app texts are quoted as they appear, with a translation.</sub>

[![Try it live](https://img.shields.io/badge/Try_it_live-supermercado--app--seven.vercel.app-0a7e3a?style=for-the-badge&logo=vercel&logoColor=white)](https://supermercado-app-seven.vercel.app)

[![CI](https://github.com/EloyRomero19/supermercado-app/actions/workflows/ci.yml/badge.svg)](https://github.com/EloyRomero19/supermercado-app/actions/workflows/ci.yml) ![Java 21](https://img.shields.io/badge/Java-21-ED8B00?logo=openjdk&logoColor=white) ![Spring Boot 4.2](https://img.shields.io/badge/Spring_Boot-4.2-6DB33F?logo=springboot&logoColor=white) ![React 19](https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6?logo=typescript&logoColor=white) ![PostgreSQL 18](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white) ![PWA](https://img.shields.io/badge/PWA-installable-5A0FC8?logo=pwa&logoColor=white)

[Screenshots](#screenshots) · [Features](#features) · [Under the hood](#under-the-hood) · [Tech stack](#tech-stack) · [Run it locally](#run-it-locally) · [Deployment](#deployment)

</div>

---

Create a list, share it with your family or flatmates through a **QR code or a link**, and everyone jots
down what's running out at home. At the supermarket the list is sorted by aisle: tick the circle next to
whatever you pick up and it **disappears from everyone's phone at once**. And if you don't know what to
cook, the recipe book tells you which ingredients you're missing and adds them all to the list in one go.

Every product has its own **hand-crafted illustration** (265 of them, drawn in code), there are **294
products** across 13 supermarket sections, and anything that isn't in the catalog can be typed in as is.
It runs in any browser, is designed mobile-first and can be installed on the home screen like an app.

## Screenshots

<table>
  <tr>
    <td align="center"><img src="docs/capturas/2-lista.webp" width="160" alt="The list, grouped by aisle"><br><sub><b>What's missing, by aisle</b></sub></td>
    <td align="center"><img src="docs/capturas/3-buscar.webp" width="160" alt="Search results rising from the search bar"><br><sub><b>Search as you type</b></sub></td>
    <td align="center"><img src="docs/capturas/4-recientes.webp" width="160" alt="Recently used products and the store sections"><br><sub><b>Re-add with one tap</b></sub></td>
    <td align="center"><img src="docs/capturas/5-cantidad.webp" width="160" alt="Quantity and note of a product"><br><sub><b>Quantity and notes</b></sub></td>
    <td align="center"><img src="docs/capturas/8-seccion.webp" width="160" alt="A supermarket section from A to Z"><br><sub><b>Browse a section</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/capturas/6-mis-listas.webp" width="160" alt="List switcher"><br><sub><b>Several lists</b></sub></td>
    <td align="center"><img src="docs/capturas/7-compartir.webp" width="160" alt="Sharing a list with a QR code or a link"><br><sub><b>Share with a QR or link</b></sub></td>
    <td align="center"><img src="docs/capturas/9-recetas.webp" width="160" alt="Recipe book"><br><sub><b>Recipe book</b></sub></td>
    <td align="center"><img src="docs/capturas/10-receta.webp" width="160" alt="Recipe showing the missing ingredients"><br><sub><b>What you need to cook it</b></sub></td>
    <td align="center"><img src="docs/capturas/1-login.webp" width="160" alt="Sign-in screen with a live demo"><br><sub><b>Sign in</b></sub></td>
  </tr>
</table>

## Features

| Feature | What it does |
|---|---|
| 🛒 **Shared lists** | Several lists (home, the beach flat, a birthday party…), each with an owner and members. The app opens the one you're using; switch from the list name at the top («Casa ▾»), where you can also create a new one or join with a link. |
| ⚡ **Real time** | Whatever someone adds, edits or picks up shows up instantly on everyone else's phone, with an «En directo» (*live*) indicator and a short «Cambiado por otra persona» (*changed by someone else*) notice. |
| 🔗 **Invites** | Through a QR code or a link, which arrives on WhatsApp or Telegram with a rich preview card. The owner can renew the code, rename the list or remove members. |
| ✅ **Only what's missing** | The list is just what you need, grouped by supermarket aisle. Tick the circle when you have something and it leaves the list, with «Deshacer» (*undo*). No cart to empty afterwards. |
| ✏️ **Quantity and notes** | Tap a product to change how many you need or add a note («Maduros, para ensalada», *ripe, for salad*). It also shows who added it. |
| 🔎 **Search** | A search bar always within thumb's reach. It shows the products whose name starts with what you type (accents and plurals don't matter: «tomates» finds «Tomate») and offers to jot down anything else «tal cual» (*as typed*), guessing its section and drawing. |
| 🔁 **Recently used** | «Utilizado recientemente» (*recently used*): a grid with your latest products under the list, re-added with one tap. |
| 🗂️ **Browse by section** | Every section of the store opens its products from A to Z, for when you'd rather look than type. |
| 🍳 **Recipes** | 15 classic Spanish dishes. Each one marks which ingredients are missing from the list you choose and jots them all down at once, with undo. |
| 🎨 **Hand-crafted illustrations** | 265 painted illustrations with one consistent look: no emoji, no icon pack. Fruit shows its skin, cheese its holes, packaging its cap and label. |
| 📱 **Installable** | Add it to the home screen; it opens instantly thanks to the *service worker* cache, with an offline notice and update prompts. |
| 🔐 **Your account, your data** | Email and password. You can delete your account from the app, which first shows what will happen to each of your lists. |

## Under the hood

- **Real time with Server-Sent Events.** Every change publishes an event that is only sent once the
  database transaction has committed, so nobody ever receives a change that wasn't saved. If the
  connection drops, the client reconnects on its own and reloads whatever it missed.
- **Secure sessions without `localStorage`.** The *access token* (JWT, 15 min) lives in memory only. It's
  renewed with a *refresh token* in an `HttpOnly` cookie that rotates on every use; if an old one is
  reused (a sign of theft), the whole session is revoked. Renewal is coordinated across browser tabs.
- **Search** in PostgreSQL with `pg_trgm` and `unaccent` over a normalized name: word-prefix matching
  first and, if that finds nothing, trigram similarity. The web app then keeps only what starts with
  what was typed, so results never feel random.
- **Authorization on every operation.** Non-members of a list get a *404*, so they can't even tell it
  exists. Rate limiting on sign-in, sign-up and invites.
- **Cold start cut from 40 s to 8 s.** On Vercel the API scales to zero and boots on a single CPU. The
  production image uses Java 25's AOT cache, "trained" while the image is built, plus JVM settings tuned
  for one CPU.
- **Link previews.** Open Graph tags generated at build time, with a dedicated variant for invite links
  («Te han invitado a una lista de la compra», *you've been invited to a shopping list*).
- **Illustrations as code.** The 265 drawings are SVGs generated by a Python script
  ([`generar.py`](frontend/scripts/dibujos/generar.py)), so they all share one hand: light from the top
  left (a gradient with bounced light on the shadow side), a soft cast shadow, paper grain, and textures
  clipped inside each shape (citrus pores, strawberry seeds, marbled meat). Packaging comes from about 20
  templates (bottle, jar, can, carton, bag…) with screw caps, printed labels and reflections. Textures use
  seeded randomness, so every run produces exactly the same files.
- **Which drawing goes with which product** is decided by word rules
  ([`drawings.ts`](frontend/src/products/drawings.ts)), from the most specific to the most general
  («queso de cabra» before «queso»), with Spanish plurals. That's why hand-typed items get a sensible
  drawing too, and a test checks that every catalog product has its own.
- **A small design system.** Colors are OKLCH tokens with verified AA contrast, and each one has a single
  meaning: olive is what you tap, lemon is what counts, chickpea is soft backgrounds, tomato is delete. One
  typeface (Atkinson Hyperlegible Next), chosen to be readable at a glance in a supermarket aisle.
- **Motion only when it means something.** Products travel between «Utilizado recientemente» and the list
  with the View Transitions API and the counter bumps when it changes; all of it respects
  `prefers-reduced-motion`.
- **Properly tested:** 103 backend integration tests against a real PostgreSQL (Testcontainers) and 330
  frontend tests, run by GitHub Actions on every *push*.

## Tech stack

A *monorepo* with two applications: the **backend** (the API, in Java) and the **frontend** (the web
app, in TypeScript), plus everything needed to deploy them.

```mermaid
flowchart LR
  U["📱 Browser<br/>React + service worker"] -- "HTTPS" --> W["Static web app<br/>Vercel · or Caddy"]
  W -- "/api" --> B["Spring Boot<br/>REST API + SSE"]
  B -- "JPA / SQL" --> D[("PostgreSQL<br/>Neon")]
  B -.->|"real-time events"| U
```

The web app and the API share the same domain (the web app forwards `/api`), so there's no CORS and the
session cookie can be `SameSite=Strict`.

| Layer | Technologies |
|---|---|
| **Languages** | Java 21 (~3,000 lines + 1,750 of tests) · TypeScript (~6,000 + 700 of tests) · Python (~1,500, the illustrations) · SQL · CSS (Tailwind) |
| **Backend** | Spring Boot 4.2 · Spring Web MVC · Spring Security (JWT, BCrypt) · Spring Data JPA / Hibernate · JdbcClient · Bean Validation · Flyway · SSE · Lombok · Maven |
| **Database** | PostgreSQL 18 · `pg_trgm` + `unaccent` · Neon in production |
| **Frontend** | React 19 · Vite 8 · React Router 8 · Tailwind CSS 4 · shadcn/ui + Radix UI · lucide-react · sonner · fetch-event-source · qrcode.react · vite-plugin-pwa (Workbox) |
| **Infrastructure** | Vercel (static web app + API container) · Docker and Docker Compose · Caddy (automatic HTTPS) · GitHub Actions |
| **Illustrations** | A Python script that generates SVG (gradients, clip paths, filters) |
| **Quality** | JUnit 5 + Testcontainers · Vitest · oxlint · strict TypeScript |

<details>
<summary><b>What each technology does in the project</b></summary>

### Backend

| Technology | Purpose |
|---|---|
| **Spring Boot 4.2** | The API framework. Code is organized by feature (`auth`, `list`, `item`, `recipe`…) and in layers: *Controller* → *Service* → *Repository*. |
| **Spring Web MVC** | REST *endpoints* under `/api` (JSON). Errors follow the *Problem Details* standard (RFC 9457). |
| **Spring Security** | Validates the JWT on every request (*OAuth2 Resource Server*). Passwords hashed with **BCrypt**. |
| **Spring Data JPA / Hibernate** | Reading and writing users, lists and items without hand-written SQL. Optimistic locking (`@Version`) so two simultaneous edits don't overwrite each other. |
| **JdbcClient** | Plain SQL where it fits better: search and recipes. |
| **Bean Validation** | Checks incoming data before it reaches the business logic. |
| **Server-Sent Events** | Real time: the server pushes every change over a connection the browser keeps open. |
| **Flyway** | Versions the schema and the catalog: each change is a `V{n}__description.sql` file applied automatically at startup (V11 added 74 products). |
| **Spring Boot Actuator** | `/actuator/health`, to know when the API is ready. |

### Frontend

| Technology | Purpose |
|---|---|
| **React 19** | Component-based UI. |
| **Vite 8** | Instant dev server and optimized production build. Proxies `/api` to the backend during development. |
| **React Router 8** | Client-side navigation between screens. |
| **Tailwind CSS 4** | Utility-class styling. Colors are OKLCH CSS variables with verified AA contrast (a single light theme: olive, lemon, chickpea and tomato). |
| **View Transitions API** | Products travel between «Utilizado recientemente» and the list when they're added or removed. |
| **shadcn/ui + Radix UI** | Accessible components (sheets, dialogs, menus) with focus, keyboard and screen-reader support built in. |
| **fetch-event-source** | SSE client that sends the *token* in a header and reconnects automatically. |
| **vite-plugin-pwa** | Manifest, icons, iPhone splash screens and the *service worker* (caches the app, never API data). |

### Infrastructure

| Technology | Purpose |
|---|---|
| **Vercel** | Production: the web app as a static site and the API as a container (`backend/Dockerfile.vercel`). |
| **Neon** | Managed PostgreSQL in Frankfurt, next to the API. |
| **Docker Compose + Caddy** | Self-hosting alternative: database, API, daily backups and a web server with automatic HTTPS. |
| **GitHub Actions** | On every *push*: tests, *lint* and *build* for backend and frontend. |

</details>

<details>
<summary><b>Security</b></summary>

- Passwords hashed with BCrypt (8–72 bytes); generic error message on sign-in, with the same response
  time whether or not the account exists.
- *Access token* in memory only; *refresh token* in an `HttpOnly; Secure; SameSite=Strict` cookie,
  stored as a SHA-256 hash, rotated on every use and revoking the whole session if reused.
- Per-list authorization in the service layer; items are always looked up by `(list, item)`.
- Deleting the account requires the password, even with an active session.
- Rate limiting on sign-in, sign-up and session renewal (per IP), and on joining lists and deleting the
  account (per user).
- Security headers in production: strict CSP (own scripts only), HSTS, `nosniff`…

</details>

<details>
<summary><b>Project structure</b></summary>

```
├── backend/                Spring Boot (Java)
│   └── src/main/
│       ├── java/com/miapp/backend/
│       │   ├── auth/       sign-up, sign-in, JWT, refresh token, account deletion
│       │   ├── user/       users
│       │   ├── list/       lists, members, invites
│       │   ├── item/       items in each list
│       │   ├── product/    catalog and search
│       │   ├── recipe/     recipe book
│       │   ├── realtime/   real time (SSE)
│       │   ├── ratelimit/  rate limiting
│       │   └── common/     errors and events
│       └── resources/db/migration/   schema, catalog and recipes (Flyway)
├── frontend/               React + TypeScript
│   └── src/
│       ├── api/            API client (token, renewal)
│       ├── auth/           session and protected routes
│       ├── pages/          screens
│       ├── components/     reusable components (and shadcn's ui/)
│       ├── items/          list rows, grouping by aisle, recently used
│       ├── lists/          list switcher, invites, real time
│       ├── products/       search and catalog sections
│       ├── recipes/        recipe logic
│       ├── account/        account deletion
│       └── pwa/            install and updates
│   ├── public/dibujos/     the 265 product illustrations (generated SVG)
│   └── scripts/dibujos/    generar.py, the script that draws them
├── docs/capturas/          README screenshots
├── backup/                 backups (self-hosting)
├── docker-compose.yml      PostgreSQL for development
└── docker-compose.prod.yml self-hosted production
```

</details>

## Run it locally

You need Docker, Java 21 and Node 24.

```bash
cp .env.example .env          # set POSTGRES_PASSWORD and JWT_SECRET (openssl rand -base64 48)
docker compose up -d          # PostgreSQL

cd backend && ./mvnw spring-boot:run       # API at http://localhost:8080
cd frontend && npm install && npm run dev  # web app at http://localhost:5173
```

Tests and quality checks:

```bash
cd backend && ./mvnw test      # integration tests (needs Docker: Testcontainers)
cd frontend && npm test        # Vitest
cd frontend && npm run lint    # oxlint
cd frontend && npm run build   # type-checks and builds the production web app
```

To redraw the product illustrations after changing the script:

```bash
cd frontend && python3 -I scripts/dibujos/generar.py   # rewrites public/dibujos/*.svg
```

Conventions and architecture decisions are documented (in Spanish) in [CLAUDE.md](CLAUDE.md).

## Deployment

The live version runs on **Vercel** with the database on **Neon**. It's also ready to self-host with
Docker Compose.

<details>
<summary><b>On Vercel + Neon (the live version)</b></summary>

Two Vercel projects connected to this repository and a Neon PostgreSQL database:

| Project | *Root Directory* | What it deploys |
|---|---|---|
| Web | `frontend` | The static web app. `frontend/vercel.json` forwards `/api` to the API, serves the invite link preview and sets the security headers. |
| API | `backend` | The container from `backend/Dockerfile.vercel`. |

API project variables: `PORT=8080`, `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_USER`,
`POSTGRES_PASSWORD`, `POSTGRES_PARAMS=?sslmode=require` (Neon requires an encrypted connection),
`JWT_SECRET` and `FRONTEND_URL` (the web app's public URL).

- **Region**: put the API in the same region as the database (*Settings → Functions → Function Region*);
  here, Frankfurt (`fra1`).
- **Cold start**: Vercel stops the API after 5 minutes without traffic; the next request waits about
  8–10 s and the web app shows «Despertando el servidor…» (*waking up the server*).
- **Real time**: Vercel cuts requests at 5 minutes, so the SSE connection renews itself every 4.
- **Backups**: handled by Neon (limited on the free plan).

</details>

<details>
<summary><b>Self-hosted with Docker Compose</b></summary>

PostgreSQL, the API, backups and Caddy, which serves the web app, proxies the API and obtains and
renews the HTTPS certificate automatically (Let's Encrypt).

1. **Server and domain**: a VPS with Docker and **at least 2 GB of RAM**, a DNS **A** record pointing to
   its IP and ports **80** and **443** open.
2. **Configuration**: clone the repository and create `.env` from `.env.example`:

   ```bash
   POSTGRES_PASSWORD=...          # a new one, different from development
   JWT_SECRET=...                 # a new one: openssl rand -base64 48
   DOMAIN=yourdomain.com
   PUBLIC_URL=https://yourdomain.com
   ```

3. **Start**:

   ```bash
   docker compose -f docker-compose.prod.yml up -d --build
   docker compose -f docker-compose.prod.yml ps        # all four services "running"/"healthy"
   ```

   To update: `git pull` and the same `up -d --build`.

**Automatic backups.** The `backup` service dumps the database at startup and every 24 h, keeping the
14 most recent in `backups/` (configurable with `BACKUP_INTERVAL_HOURS` and `BACKUP_KEEP`). To also keep
copies off the server:

```bash
ssh root@yourdomain.com 'cat "$(ls -1 /path/to/project/backups/*.dump | sort | tail -1)"' > quefalta-$(date +%F).dump
```

**Restoring** a backup (asks for confirmation and runs in a single transaction: if it fails, nothing
changes):

```bash
sudo ./backup/restore.sh backups/quefalta-20261014-040000.dump
```

</details>

---

<div align="center">
<sub>Built by <a href="https://github.com/EloyRomero19">Eloy Romero</a> · Java, Spring Boot, React and PostgreSQL</sub>
</div>
