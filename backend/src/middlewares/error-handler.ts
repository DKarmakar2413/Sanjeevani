import type { ErrorRequestHandler, RequestHandler, Response } from 'express';
import mongoose from 'mongoose';
import { ZodError } from 'zod';
import { env } from '../config/env.js';
import { HttpError } from '../lib/http-error.js';

interface ErrorBody {
  code: string;
  message: string;
  details?: unknown;
}

function sendError(res: Response, status: number, body: ErrorBody): void {
  res.status(status).json({ error: body });
}

/** Errors raised by Express's body parser (bad JSON, body too large, ...). */
function isClientHttpError(
  err: unknown,
): err is { status: number; message: string; type?: string } {
  if (typeof err !== 'object' || err === null) return false;
  const { status, expose } = err as { status?: unknown; expose?: unknown };
  return typeof status === 'number' && status >= 400 && status < 500 && expose === true;
}

function isDuplicateKeyError(err: unknown): boolean {
  return typeof err === 'object' && err !== null && (err as { code?: unknown }).code === 11000;
}

export const notFound: RequestHandler = (req, _res, next) => {
  next(HttpError.notFound(`Route not found: ${req.method} ${req.path}`));
};

export const errorHandler: ErrorRequestHandler = (err, req, res, next) => {
  if (res.headersSent) {
    next(err);
    return;
  }

  if (err instanceof HttpError) {
    sendError(res, err.status, {
      code: err.code,
      message: err.message,
      ...(err.details !== undefined && { details: err.details }),
    });
    return;
  }

  if (err instanceof ZodError) {
    sendError(res, 400, {
      code: 'VALIDATION_ERROR',
      message: 'Request validation failed',
      details: err.issues.map((issue) => ({
        path: issue.path.map(String).join('.'),
        message: issue.message,
      })),
    });
    return;
  }

  if (err instanceof mongoose.Error.CastError) {
    sendError(res, 400, { code: 'INVALID_ID', message: `Invalid value for ${err.path}` });
    return;
  }

  if (isDuplicateKeyError(err)) {
    sendError(res, 409, {
      code: 'CONFLICT',
      message: 'A record with these details already exists',
    });
    return;
  }

  if (isClientHttpError(err)) {
    const code = err.type === 'entity.parse.failed' ? 'INVALID_JSON' : 'BAD_REQUEST';
    sendError(res, err.status, { code, message: err.message });
    return;
  }

  req.log.error({ err }, 'Unhandled error');
  sendError(res, 500, {
    code: 'INTERNAL_ERROR',
    message:
      env.NODE_ENV === 'production' || !(err instanceof Error)
        ? 'Internal server error'
        : err.message,
  });
};
