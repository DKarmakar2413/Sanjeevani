import type { AuthContext } from '../modules/auth/tokens.js';

declare global {
  namespace Express {
    interface Request {
      /** Set by the `requireAuth` middleware. */
      auth?: AuthContext;
    }
  }
}

export {};
