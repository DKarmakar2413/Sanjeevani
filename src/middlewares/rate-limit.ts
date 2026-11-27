import { rateLimit } from 'express-rate-limit';
import { env } from '../config/env.js';
import { HttpError } from '../lib/http-error.js';

/** Slows down password guessing and token abuse on the auth endpoints. */
export const authRateLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 20,
  standardHeaders: 'draft-8',
  legacyHeaders: false,
  skip: () => env.NODE_ENV === 'test',
  handler: (_req, _res, next) => {
    next(new HttpError(429, 'Too many requests, please try again later', 'RATE_LIMITED'));
  },
});
