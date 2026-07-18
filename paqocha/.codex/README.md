# Paqocha project guide

## Architecture

- `app/backend`: FastAPI with Clean Architecture. `domain` has business rules, `application` has use cases and ports, and `infrastructure` contains SQLAlchemy, Google OAuth, JWT, and HTTP adapters.
- `app/frontend`: Next.js App Router frontend.
- Root `docker-compose.yml`: runs the complete local stack. `app/backend/docker-compose.yml` runs only database, migrations, and backend.

## Authentication contract

- Google starts at `GET /auth/google/login` and returns to `GET /auth/google/callback`.
- The callback sets the `paqocha_session` HttpOnly cookie and redirects to `${FRONTEND_URL}/dashboard`.
- `GET /auth/me` returns the authenticated user.
- `GET /users` requires an `admin` or `superadmin` session.
- `POST /auth/logout` clears the browser cookie.

The frontend never reads the JWT. Server Components forward the incoming cookie to FastAPI and browser mutations use `credentials: "include"`.

## Local commands

```bash
cp app/backend/.env.example app/backend/.env
cp app/frontend/.env.example app/frontend/.env.local
docker compose up --build
```

Open `http://localhost:3000`. Register `http://localhost:8000/auth/google/callback` in Google OAuth during local development.

Convenience Make targets:

```bash
make help
make up
make down
make test
```

## Security decisions

- Keep real credentials only in ignored `.env` files.
- `COOKIE_SECURE=false` is local-only. Set it to `true` under HTTPS.
- With separate production subdomains, configure `COOKIE_DOMAIN=.example.com` and exact `FRONTEND_URL` values.
- FastAPI remains the authorization authority; hiding frontend UI is not authorization.
