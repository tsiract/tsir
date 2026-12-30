export class HttpError extends Error {
	readonly status: number;
	readonly code: string;

	constructor(status: number, code: string, message: string) {
		super(message);
		this.name = 'HttpError';
		this.status = status;
		this.code = code;
	}
}

export function validationError(message: string): HttpError {
	return new HttpError(400, 'VALIDATION_ERROR', message);
}

export function unauthenticated(message = 'Authentication required'): HttpError {
	return new HttpError(401, 'UNAUTHENTICATED', message);
}

export function forbidden(message = 'You do not have permission to do this'): HttpError {
	return new HttpError(403, 'FORBIDDEN', message);
}

export function notFound(message = 'Resource not found'): HttpError {
	return new HttpError(404, 'NOT_FOUND', message);
}

export function conflict(message: string): HttpError {
	return new HttpError(409, 'CONFLICT', message);
}
