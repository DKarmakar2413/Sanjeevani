/**
 * An error with an HTTP status. Throw it anywhere in a request and the
 * error handler turns it into `{ error: { code, message, details? } }`.
 */
export class HttpError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details?: unknown;

  constructor(status: number, message: string, code: string, details?: unknown) {
    super(message);
    this.name = 'HttpError';
    this.status = status;
    this.code = code;
    this.details = details;
  }

  static badRequest(message = 'Bad request', details?: unknown): HttpError {
    return new HttpError(400, message, 'BAD_REQUEST', details);
  }

  static unauthorized(message = 'Authentication required'): HttpError {
    return new HttpError(401, message, 'UNAUTHORIZED');
  }

  static forbidden(message = 'You do not have permission to do this'): HttpError {
    return new HttpError(403, message, 'FORBIDDEN');
  }

  static notFound(message = 'Not found'): HttpError {
    return new HttpError(404, message, 'NOT_FOUND');
  }

  static conflict(message = 'Conflict'): HttpError {
    return new HttpError(409, message, 'CONFLICT');
  }
}
