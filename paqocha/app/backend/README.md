# Paqocha backend

Servicio de autenticación y usuarios de Paqocha. Usa FastAPI, SQLAlchemy 2.0,
Alembic, PostgreSQL, Google OAuth y JWT almacenado en una cookie `HttpOnly`.

El código se organiza con Clean Architecture:

- `src/auth/domain`: entidades, value objects y reglas de negocio puras.
- `src/auth/application`: casos de uso, DTOs, puertos y errores de aplicación.
- `src/auth/infrastructure`: HTTP/FastAPI, Google SSO, JWT y persistencia SQLAlchemy.

La dependencia siempre apunta hacia dentro: infraestructura implementa puertos de
aplicación; dominio no conoce FastAPI, SQLAlchemy, JWT ni Google.

## Flujo de autenticación

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Frontend as Next.js
    participant Backend as FastAPI
    participant Google
    participant Database as PostgreSQL

    User->>Frontend: Abre /login y pulsa «Continue with Google»
    Frontend-->>Browser: Enlace a GET /auth/google/login
    Browser->>Backend: GET /auth/google/login
    Backend-->>Browser: Set-Cookie sso_state (HttpOnly) + redirección a Google
    Browser->>Google: Solicitud OAuth con state
    User->>Google: Inicia sesión y concede permiso
    Google-->>Browser: Redirección a /auth/google/callback?code=...&state=...
    Browser->>Backend: Callback OAuth + cookie sso_state
    Backend->>Backend: Valida state e identidad Google (email_verified)
    Backend->>Database: Busca identidad externa (provider=google, subject)

    alt Usuario existente
        Database-->>Backend: Usuario existente
    else Usuario nuevo
        Backend->>Database: Crea usuario y vincula identidad Google
        alt Email coincide con SUPERADMIN_EMAIL
            Backend->>Database: Asigna rol superadmin
        else Otro email
            Backend->>Database: Asigna rol user
        end
    end

    Backend->>Backend: Firma JWT de sesión
    Backend-->>Browser: 303 a /dashboard + Set-Cookie paqocha_session (HttpOnly)
    Browser->>Frontend: GET /dashboard con la cookie de sesión
    Frontend->>Backend: GET /auth/me, reenvía la cookie desde el servidor
    Backend-->>Frontend: Usuario autenticado
    Frontend-->>User: Dashboard protegido
```

El JWT nunca se devuelve en JSON ni se guarda en `localStorage`. La cookie tiene
`HttpOnly`, `SameSite=Lax` y `Secure` se controla con `COOKIE_SECURE`. En
desarrollo, frontend y backend usan `localhost` en puertos distintos; las cookies
no están separadas por puerto. En producción se debe usar HTTPS y
`COOKIE_SECURE=true`.

> El cierre de sesión actual elimina la cookie del navegador. Como el JWT es
> stateless, no revoca un token ya emitido hasta que expire. Para aplicaciones con
> requisitos de seguridad mayores, añade refresh tokens o sesiones revocables en
> base de datos.

## Roles

| Rol | Capacidades actuales |
| --- | --- |
| `user` | Iniciar sesión y consultar su propia sesión. |
| `admin` | Lo anterior y consultar `GET /users`. |
| `superadmin` | Lo mismo que `admin`; es el rol inicial del email configurado. |

`SUPERADMIN_EMAIL` no crea una cuenta al arrancar. La primera vez que ese correo
inicia sesión correctamente con Google, se crea con rol `superadmin`. Los cambios
de rol se hacen mediante el caso de uso de aplicación, no desde el proveedor OAuth.

## Endpoints

| Método | Ruta | Autorización | Descripción |
| --- | --- | --- | --- |
| `GET` | `/health` | Pública | Estado del servicio. |
| `GET` | `/auth/google/login` | Pública | Inicia el redireccionamiento OAuth. |
| `GET` | `/auth/google/callback` | Google + `state` | Completa OAuth y crea la cookie de sesión. |
| `GET` | `/auth/me` | Sesión | Devuelve el usuario actual. |
| `POST` | `/auth/logout` | Pública | Elimina la cookie de sesión. |
| `GET` | `/users` | `admin` o `superadmin` | Lista usuarios para la vista de prueba. |

FastAPI expone documentación interactiva en `http://localhost:8000/docs` cuando
el servicio está en ejecución.

## Configuración

```bash
cp .env.example .env
```

Completa al menos estas variables:

| Variable | Propósito |
| --- | --- |
| `SUPERADMIN_EMAIL` | Cuenta que recibirá `superadmin` en su primer login. |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Credenciales OAuth de Google. |
| `GOOGLE_REDIRECT_URI` | Debe coincidir exactamente con la URL autorizada en Google. En local: `http://localhost:8000/auth/google/callback`. |
| `JWT_SECRET_KEY` | Secreto aleatorio de al menos 32 caracteres. Nunca se versiona. |
| `FRONTEND_URL` | Origen permitido por CORS y destino tras el callback. En local: `http://localhost:3000`. |
| `COOKIE_SECURE` | `false` en HTTP local; `true` obligatoriamente con HTTPS. |
| `COOKIE_DOMAIN` | Vacío en `localhost`; por ejemplo `.example.com` si frontend y API usan subdominios. |
| `DATABASE_URL` | URL de PostgreSQL. Docker la sobrescribe para usar el hostname `db`. |

Configura en Google Cloud la URI de redirección exacta de `GOOGLE_REDIRECT_URI`.
Para el flujo completo local también configura los orígenes/redirects permitidos
por tu cliente OAuth según corresponda.

## Ejecutar

### Stack completo (recomendado)

Desde la raíz del repositorio:

```bash
docker compose up --build
```

Esto inicia PostgreSQL, ejecuta `alembic upgrade head`, inicia FastAPI en el
puerto 8000 y Next.js en el 3000. El compose raíz conecta internamente Next con
el backend mediante `BACKEND_URL=http://backend:8000`, mientras que el navegador
usa `http://localhost:8000`.

### Solo backend

Desde este directorio:

```bash
docker compose up --build
```

El backend estará en `http://localhost:8000` y PostgreSQL se publica por defecto
en el puerto `5433` del host.

### Desarrollo local sin Docker

Requiere PostgreSQL disponible y una `DATABASE_URL` válida:

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn main:app --app-dir src --reload
```

## Tests

```bash
uv run --frozen pytest
```

Las pruebas cubren reglas del dominio, casos de uso, configuración y adaptadores
de infraestructura. El callback real de Google requiere credenciales OAuth y se
valida manualmente en un entorno configurado.

## Operación y siguientes pasos

- Mantén `FRONTEND_URL` como un origen exacto; no uses `*` con cookies.
- Usa secretos distintos por entorno y rota `JWT_SECRET_KEY` ante una exposición.
- Agrega paginación antes de convertir `/users` en una pantalla administrativa
  real.
- Añade rate limiting, auditoría de cambios de rol y sesiones revocables antes de
  usar el template para información sensible.
