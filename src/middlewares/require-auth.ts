import type { Request, RequestHandler } from 'express';
import { HttpError } from '../lib/http-error.js';
import { type AuthContext, verifyAccessToken } from '../modules/auth/tokens.js';
import type { Role } from '../modules/users/user.model.js';

/** Requires a valid `Authorization: Bearer <access token>` header and sets `req.auth`. */
export const requireAuth: RequestHandler = (req, _res, next) => {
  const [scheme, token] = req.headers.authorization?.split(' ') ?? [];
  if (scheme !== 'Bearer' || !token) {
    next(HttpError.unauthorized());
    return;
  }

  try {
    req.auth = verifyAccessToken(token);
    next();
  } catch {
    next(HttpError.unauthorized('Invalid or expired access token'));
  }
};

/** Use after `requireAuth` to allow only the given roles. */
export function requireRole(...roles: Role[]): RequestHandler {
  return (req, _res, next) => {
    if (!req.auth) {
      next(HttpError.unauthorized());
      return;
    }
    if (!roles.includes(req.auth.role)) {
      next(HttpError.forbidden());
      return;
    }
    next();
  };
}

/** Returns the authenticated user in a handler behind `requireAuth`. */
export function getAuth(req: Request): AuthContext {
  if (!req.auth) throw HttpError.unauthorized();
  return req.auth;
}
