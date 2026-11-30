# Sanjeevani API

The backend for Sanjeevani: a REST API built with **Node.js 24, Express 5, TypeScript and MongoDB (Mongoose)**, with JWT authentication.

## Quick start

You need **Node.js 24+** and a **MongoDB** database. Any one of these gives you a database:

- Docker: `docker compose up -d` starts MongoDB 8 on `localhost:27017`.
- [MongoDB Community Server](https://www.mongodb.com/try/download/community) installed locally.
- A free [MongoDB Atlas](https://www.mongodb.com/atlas) cluster. Put its connection string in `MONGODB_URI`.

```bash
npm install
cp .env.example .env    # then set MONGODB_URI and JWT_ACCESS_SECRET
npm run dev             # http://localhost:4000/api/v1/health
```

The tests do **not** need a database. They start a throwaway in-memory MongoDB.

## Scripts

| Command                           | What it does                                                |
| --------------------------------- | ----------------------------------------------------------- |
| `npm run dev`                     | Start with auto-reload (tsx), reading `.env`                |
| `npm run build`                   | Compile TypeScript to `dist/`                               |
| `npm start`                       | Run the compiled server from `dist/`                        |
| `npm test`                        | Run the tests once (Vitest + Supertest)                     |
| `npm run test:watch`              | Re-run tests on change                                      |
| `npm run typecheck`               | Type-check without emitting                                 |
| `npm run lint` / `lint:fix`       | ESLint (type-aware)                                         |
| `npm run format` / `format:check` | Prettier                                                    |
| `npm run check`                   | Typecheck, lint, format check and tests: run before pushing |

## Project structure

Code is grouped by **feature**. Each module under `src/modules/` holds its own routes, controller, service, schema, model and tests.

```
src/
├── server.ts              Entry point: connects to MongoDB, starts HTTP, shuts down cleanly
├── app.ts                 Builds the Express app (middleware, routes, errors); used by tests
├── routes.ts              Mounts every module router under /api/v1
├── config/env.ts          Reads and validates environment variables (Zod)
├── lib/                   Shared helpers: logger (pino), db, HttpError
├── middlewares/           Error handler, requireAuth / requireRole, rate limiter
├── types/express.d.ts     Adds req.auth to Express's Request type
└── modules/
    ├── health/            GET /health
    ├── auth/              Register, login, refresh, logout; JWT and refresh tokens
    └── users/             User model, GET /users/me
tests/setup.ts             Starts an in-memory MongoDB for each test file
```

Inside a module, each layer has one job:

- **routes** maps URLs and middleware to controller functions.
- **controller** parses the request with a Zod schema, calls the service, and sends the response.
- **service** holds the business logic and database calls. It knows nothing about HTTP.
- **schema** holds Zod schemas for request bodies, plus the types inferred from them.
- **model** holds the Mongoose schema and model.

## API

All routes are under `/api/v1`.

| Method | Path             | Auth   | Body                        | Response                                                        |
| ------ | ---------------- | ------ | --------------------------- | --------------------------------------------------------------- |
| GET    | `/health`        | none   |                             | `200 { status, db, uptime }`, or `503` if the database is down  |
| POST   | `/auth/register` | none   | `{ name, email, password }` | `201 { user, tokenType, accessToken, expiresIn, refreshToken }` |
| POST   | `/auth/login`    | none   | `{ email, password }`       | `200`, same shape as register                                   |
| POST   | `/auth/refresh`  | none   | `{ refreshToken }`          | `200 { tokenType, accessToken, expiresIn, refreshToken }`       |
| POST   | `/auth/logout`   | none   | `{ refreshToken }`          | `204`                                                           |
| GET    | `/users/me`      | Bearer |                             | `200 { user }`                                                  |

### How authentication works

- **Access token:** a JWT (HS256) that expires after 15 minutes. Send it as `Authorization: Bearer <token>`.
- **Refresh token:** an opaque random string that lasts 30 days. The database stores only its SHA-256 hash. Each refresh token works **once**: `/auth/refresh` returns a new pair and retires the old token.
- **Reuse detection:** if a retired refresh token is used again, it has probably been stolen, so all of that user's sessions are revoked and they must log in again.
- **Passwords:** hashed with bcrypt (12 rounds). A failed login returns the same error and takes about the same time whether or not the email exists.
- **Rate limit:** register, login and refresh allow 20 requests per 15 minutes per IP.
- **Roles:** users have a `role` (`user` or `admin`). Protect a route with `requireAuth, requireRole('admin')`.

### Errors

Every error has the same shape:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [{ "path": "email", "message": "Enter a valid email address" }]
  }
}
```

Codes: `VALIDATION_ERROR`, `INVALID_JSON`, `BAD_REQUEST`, `INVALID_ID` (400) · `UNAUTHORIZED` (401) · `FORBIDDEN` (403) · `NOT_FOUND` (404) · `CONFLICT` (409) · `RATE_LIMITED` (429) · `INTERNAL_ERROR` (500).

In handlers, throw `HttpError.notFound()`, `HttpError.conflict(...)` and so on, or let a Zod `.parse()` throw. The error handler formats both. Express 5 passes errors thrown in async handlers to the error handler automatically, so you don't need try/catch.

## Environment variables

See [.env.example](.env.example). The app validates these at startup and refuses to start if any are invalid.

| Variable                   | Default                 | Notes                                                          |
| -------------------------- | ----------------------- | -------------------------------------------------------------- |
| `NODE_ENV`                 | `development`           | `development`, `test` or `production`                          |
| `PORT`                     | `4000`                  |                                                                |
| `MONGODB_URI`              | (required)              |                                                                |
| `JWT_ACCESS_SECRET`        | (required)              | At least 32 characters                                         |
| `ACCESS_TOKEN_TTL_MINUTES` | `15`                    |                                                                |
| `REFRESH_TOKEN_TTL_DAYS`   | `30`                    |                                                                |
| `BCRYPT_ROUNDS`            | `12`                    | Tests use 4 for speed                                          |
| `CORS_ORIGINS`             | `http://localhost:3000` | Comma-separated, or `*`                                        |
| `TRUST_PROXY`              | `0`                     | Number of proxies in front of the app (for correct client IPs) |
| `LOG_LEVEL`                | `info`                  | pino level, or `silent`                                        |

## Adding a feature module

1. Create `src/modules/<feature>/` with `<feature>.model.ts`, `.schema.ts`, `.service.ts`, `.controller.ts` and `.routes.ts`. Copy the `users` or `auth` module as a starting point.
2. Mount the router in `src/routes.ts`, for example `apiRouter.use('/appointments', appointmentsRouter)`.
3. Add `<feature>.test.ts` beside it. Use `createApp()` with Supertest. The in-memory database is wiped after every test.

## Docker

```bash
docker compose up -d                       # MongoDB only (for npm run dev)
docker compose --profile full up --build   # MongoDB and the API
docker build -t sanjeevani-api .           # production image
```

## CI

`.github/workflows/ci.yml` runs typecheck, lint, format check, tests and build on every push to `main` and on every pull request.
