import type { Request, Response } from 'express';
import { loginSchema, refreshTokenSchema, registerSchema } from './auth.schema.js';
import * as authService from './auth.service.js';

function clientMeta(req: Request): authService.ClientMeta {
  return { ip: req.ip, userAgent: req.get('user-agent') };
}

export async function register(req: Request, res: Response): Promise<void> {
  const input = registerSchema.parse(req.body);
  res.status(201).json(await authService.register(input, clientMeta(req)));
}

export async function login(req: Request, res: Response): Promise<void> {
  const input = loginSchema.parse(req.body);
  res.json(await authService.login(input, clientMeta(req)));
}

export async function refresh(req: Request, res: Response): Promise<void> {
  const { refreshToken } = refreshTokenSchema.parse(req.body);
  res.json(await authService.refresh(refreshToken, clientMeta(req)));
}

export async function logout(req: Request, res: Response): Promise<void> {
  const { refreshToken } = refreshTokenSchema.parse(req.body);
  await authService.logout(refreshToken);
  res.status(204).end();
}
