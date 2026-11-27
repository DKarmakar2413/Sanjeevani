import bcrypt from 'bcryptjs';
import { env } from '../../config/env.js';
import { HttpError } from '../../lib/http-error.js';
import { type Role, User } from '../users/user.model.js';
import { type PublicUser, toPublicUser } from '../users/users.service.js';
import type { LoginInput, RegisterInput } from './auth.schema.js';
import { RefreshToken } from './refresh-token.model.js';
import { generateRefreshToken, hashToken, signAccessToken } from './tokens.js';

export interface ClientMeta {
  ip?: string | undefined;
  userAgent?: string | undefined;
}

export interface TokenPair {
  tokenType: 'Bearer';
  accessToken: string;
  /** Access token lifetime in seconds. */
  expiresIn: number;
  refreshToken: string;
}

export interface AuthResult extends TokenPair {
  user: PublicUser;
}

const DAY_MS = 24 * 60 * 60 * 1000;

const invalidCredentials = () => HttpError.unauthorized('Invalid email or password');
const invalidRefreshToken = () => HttpError.unauthorized('Invalid or expired refresh token');

// Compared against when the email is unknown, so a failed login takes about
// as long whether or not the account exists.
let dummyHash: Promise<string> | undefined;
function getDummyHash(): Promise<string> {
  dummyHash ??= bcrypt.hash('not-a-real-password', env.BCRYPT_ROUNDS);
  return dummyHash;
}

async function issueTokens(userId: string, role: Role, meta: ClientMeta): Promise<TokenPair> {
  const refreshToken = generateRefreshToken();
  await RefreshToken.create({
    user: userId,
    tokenHash: hashToken(refreshToken),
    expiresAt: new Date(Date.now() + env.REFRESH_TOKEN_TTL_DAYS * DAY_MS),
    createdByIp: meta.ip,
    userAgent: meta.userAgent?.slice(0, 512),
  });

  return {
    tokenType: 'Bearer',
    accessToken: signAccessToken({ userId, role }),
    expiresIn: env.ACCESS_TOKEN_TTL_MINUTES * 60,
    refreshToken,
  };
}

export async function register(input: RegisterInput, meta: ClientMeta): Promise<AuthResult> {
  if (await User.exists({ email: input.email })) {
    throw HttpError.conflict('An account with this email already exists');
  }

  const passwordHash = await bcrypt.hash(input.password, env.BCRYPT_ROUNDS);
  const user = await User.create({ name: input.name, email: input.email, passwordHash });
  const tokens = await issueTokens(user._id.toString(), user.role, meta);
  return { user: toPublicUser(user), ...tokens };
}

export async function login(input: LoginInput, meta: ClientMeta): Promise<AuthResult> {
  const user = await User.findOne({ email: input.email }).select('+passwordHash');
  if (!user) {
    await bcrypt.compare(input.password, await getDummyHash());
    throw invalidCredentials();
  }

  if (!(await bcrypt.compare(input.password, user.passwordHash))) {
    throw invalidCredentials();
  }

  const tokens = await issueTokens(user._id.toString(), user.role, meta);
  return { user: toPublicUser(user), ...tokens };
}

/**
 * Exchanges a refresh token for a new token pair. Each refresh token works
 * once (rotation). If an already-rotated token is presented again, it was
 * probably stolen, so every session of that user is revoked.
 */
export async function refresh(refreshToken: string, meta: ClientMeta): Promise<TokenPair> {
  const tokenHash = hashToken(refreshToken);
  const now = new Date();

  // Claim the token atomically so two concurrent refreshes cannot both succeed.
  const current = await RefreshToken.findOneAndUpdate(
    { tokenHash, revokedAt: null, expiresAt: { $gt: now } },
    { $set: { revokedAt: now, revokedReason: 'rotated' } },
  );

  if (!current) {
    const existing = await RefreshToken.findOne({ tokenHash });
    if (existing?.revokedReason === 'rotated') {
      await RefreshToken.updateMany(
        { user: existing.user, revokedAt: null },
        { $set: { revokedAt: now, revokedReason: 'reuse-detected' } },
      );
    }
    throw invalidRefreshToken();
  }

  const user = await User.findById(current.user);
  if (!user) throw invalidRefreshToken();

  return issueTokens(user._id.toString(), user.role, meta);
}

/** Revokes one refresh token. Succeeds silently if it is unknown or already revoked. */
export async function logout(refreshToken: string): Promise<void> {
  await RefreshToken.updateOne(
    { tokenHash: hashToken(refreshToken), revokedAt: null },
    { $set: { revokedAt: new Date(), revokedReason: 'logout' } },
  );
}
