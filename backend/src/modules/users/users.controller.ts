import type { Request, Response } from 'express';
import { HttpError } from '../../lib/http-error.js';
import { getAuth } from '../../middlewares/require-auth.js';
import { getUserById, toPublicUser } from './users.service.js';

export async function getMe(req: Request, res: Response): Promise<void> {
  const user = await getUserById(getAuth(req).userId);
  if (!user) throw HttpError.notFound('User not found');
  res.json({ user: toPublicUser(user) });
}
