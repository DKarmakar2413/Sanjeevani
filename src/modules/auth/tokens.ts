import { createHash, randomBytes } from 'node:crypto';
import jwt from 'jsonwebtoken';
import { env } from '../../config/env.js';
import { type Role, isRole } from '../users/user.model.js';

const ISSUER = 'sanjeevani-api';

/** Who is making the request, taken from a verified access token. */
export interface AuthContext {
  userId: string;
  role: Role;
}

export function signAccessToken({ userId, role }: AuthContext): string {
  return jwt.sign({ role }, env.JWT_ACCESS_SECRET, {
    algorithm: 'HS256',
    subject: userId,
    issuer: ISSUER,
    expiresIn: env.ACCESS_TOKEN_TTL_MINUTES * 60,
  });
}

/** Throws if the token is invalid, expired or malformed. */
export function verifyAccessToken(token: string): AuthContext {
  const payload = jwt.verify(token, env.JWT_ACCESS_SECRET, {
    algorithms: ['HS256'],
    issuer: ISSUER,
  });
  if (typeof payload === 'string' || typeof payload.sub !== 'string') {
    throw new Error('Malformed access token');
  }
  const role: unknown = payload.role;
  if (!isRole(role)) throw new Error('Malformed access token');
  return { userId: payload.sub, role };
}

/** Refresh tokens are opaque random strings. Only their hash is stored. */
export function generateRefreshToken(): string {
  return randomBytes(48).toString('base64url');
}

export function hashToken(token: string): string {
  return createHash('sha256').update(token).digest('hex');
}
