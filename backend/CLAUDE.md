# Instructions for Claude: Sanjeevani API

## This repo

- This folder is its **own Git repository**: `origin` = `git@github.com:DKarmakar2413/Sanjeevani.git`, branch `main`. Commit here, not in the parent workspace repo, which ignores this folder.
- Commit locally after each meaningful change. Push only when the user asks.
- Never commit `.env` or any secrets. `.env.example` is the only env file in Git. Add new variables to `.env.example`, `src/config/env.ts` and the README table together.

## Stack

Node.js 24, Express 5, TypeScript (ESM, `NodeNext`), MongoDB with Mongoose 9, Zod 4, JWT (jsonwebtoken) + bcryptjs, pino logging, Vitest + Supertest + mongodb-memory-server.

## Conventions

- **Feature modules:** each feature lives in `src/modules/<feature>/` as `routes → controller → service → model`, with `schema.ts` for Zod and `<feature>.test.ts` beside it. Mount new routers in `src/routes.ts`.
- **Controllers** validate input with `schema.parse(req.body)` and stay thin. **Services** hold the logic and never touch `req`/`res`.
- Always validate request input with Zod before it reaches a Mongoose query, to block NoSQL operator injection such as `{ "$ne": null }`.
- Errors: throw `HttpError` (`src/lib/http-error.ts`). Don't write try/catch in handlers just to send errors. Express 5 forwards async errors to `errorHandler`, which produces `{ error: { code, message, details? } }`.
- Relative imports use the `.js` extension (NodeNext ESM), e.g. `import { env } from '../config/env.js'`.
- Use `import type` for type-only imports (`verbatimModuleSyntax`).
- Never log secrets, tokens, passwords or the MongoDB URI.

## Before committing

Run `npm run check` (typecheck, lint, format check, tests). All of it must pass.
