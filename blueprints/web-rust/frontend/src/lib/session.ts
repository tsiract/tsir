import type { User } from './types';

const SESSION_KEY = 'tsir.booking.session';

export interface StoredSession {
	token: string;
	user: User;
}

export function saveSession(session: StoredSession): void {
	localStorage.setItem(SESSION_KEY, JSON.stringify(session));
}

export function loadSession(): StoredSession | null {
	const raw = localStorage.getItem(SESSION_KEY);
	if (!raw) {
		return null;
	}
	try {
		const parsed: unknown = JSON.parse(raw);
		if (
			typeof parsed === 'object' &&
			parsed !== null &&
			'user' in parsed &&
			'token' in parsed &&
			typeof (parsed as StoredSession).token === 'string'
		) {
			return parsed as StoredSession;
		}
	} catch {
		// Corrupt session data is discarded.
	}
	return null;
}

export function clearSession(): void {
	localStorage.removeItem(SESSION_KEY);
}
