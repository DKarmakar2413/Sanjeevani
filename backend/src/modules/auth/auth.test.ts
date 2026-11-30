import request from 'supertest';
import { describe, expect, it } from 'vitest';
import { createApp } from '../../app.js';
import type { AuthResult, TokenPair } from './auth.service.js';

const app = createApp();

const newUser = {
  name: 'Asha Rao',
  email: 'Asha.Rao@Example.com',
  password: 'correct-horse-battery',
};

async function register(): Promise<AuthResult> {
  const res = await request(app).post('/api/v1/auth/register').send(newUser);
  expect(res.status).toBe(201);
  return res.body as AuthResult;
}

function refresh(refreshToken: string) {
  return request(app).post('/api/v1/auth/refresh').send({ refreshToken });
}

describe('POST /api/v1/auth/register', () => {
  it('creates a user, normalises the email and returns a token pair', async () => {
    const body = await register();

    expect(body.user).toMatchObject({
      name: 'Asha Rao',
      email: 'asha.rao@example.com',
      role: 'user',
    });
    expect(body.user).not.toHaveProperty('passwordHash');
    expect(body.tokenType).toBe('Bearer');
    expect(body.accessToken).toEqual(expect.any(String));
    expect(body.refreshToken).toEqual(expect.any(String));
  });

  it('rejects a second account with the same email', async () => {
    await register();
    const res = await request(app)
      .post('/api/v1/auth/register')
      .send({ ...newUser, email: 'asha.rao@example.com' });

    expect(res.status).toBe(409);
    expect(res.body.error.code).toBe('CONFLICT');
  });

  it('rejects invalid input with field-level details', async () => {
    const res = await request(app)
      .post('/api/v1/auth/register')
      .send({ name: '', email: 'not-an-email', password: 'short' });

    expect(res.status).toBe(400);
    expect(res.body.error.code).toBe('VALIDATION_ERROR');
    const paths = (res.body.error.details as { path: string }[]).map((d) => d.path);
    expect(paths).toEqual(expect.arrayContaining(['name', 'email', 'password']));
  });
});

describe('POST /api/v1/auth/login', () => {
  it('logs in with the right password', async () => {
    await register();
    const res = await request(app)
      .post('/api/v1/auth/login')
      .send({ email: newUser.email, password: newUser.password });

    expect(res.status).toBe(200);
    expect(res.body.user.email).toBe('asha.rao@example.com');
  });

  it('gives the same error for a wrong password and an unknown email', async () => {
    await register();
    const wrongPassword = await request(app)
      .post('/api/v1/auth/login')
      .send({ email: newUser.email, password: 'wrong-password' });
    const unknownEmail = await request(app)
      .post('/api/v1/auth/login')
      .send({ email: 'nobody@example.com', password: 'whatever-password' });

    expect(wrongPassword.status).toBe(401);
    expect(unknownEmail.status).toBe(401);
    expect(wrongPassword.body).toEqual(unknownEmail.body);
  });
});

describe('GET /api/v1/users/me', () => {
  it('requires an access token', async () => {
    const res = await request(app).get('/api/v1/users/me');
    expect(res.status).toBe(401);
  });

  it('rejects a forged access token', async () => {
    const res = await request(app)
      .get('/api/v1/users/me')
      .set('Authorization', 'Bearer not.a.real-token');
    expect(res.status).toBe(401);
  });

  it('returns the current user', async () => {
    const { accessToken } = await register();
    const res = await request(app)
      .get('/api/v1/users/me')
      .set('Authorization', `Bearer ${accessToken}`);

    expect(res.status).toBe(200);
    expect(res.body.user.email).toBe('asha.rao@example.com');
  });
});

describe('refresh token rotation', () => {
  it('issues a new pair and refuses the old refresh token', async () => {
    const first = await register();

    const rotated = await refresh(first.refreshToken);
    expect(rotated.status).toBe(200);
    const second = rotated.body as TokenPair;
    expect(second.refreshToken).not.toBe(first.refreshToken);

    expect((await refresh(first.refreshToken)).status).toBe(401);
  });

  it('revokes every session when a rotated token is reused', async () => {
    const first = await register();
    const second = (await refresh(first.refreshToken)).body as TokenPair;

    // Someone replays the old token: treat it as stolen.
    expect((await refresh(first.refreshToken)).status).toBe(401);

    // The legitimate newer token is now revoked too.
    expect((await refresh(second.refreshToken)).status).toBe(401);
  });

  it('logout revokes the refresh token', async () => {
    const { refreshToken } = await register();

    const res = await request(app).post('/api/v1/auth/logout').send({ refreshToken });
    expect(res.status).toBe(204);

    expect((await refresh(refreshToken)).status).toBe(401);
  });
});
