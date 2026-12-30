export interface RegistrationFields {
	name: string;
	email: string;
	password: string;
}

export function emailLooksValid(value: string): boolean {
	const trimmed = value.trim();
	return trimmed.length >= 3 && trimmed.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed);
}

export function registrationError(fields: RegistrationFields): string | null {
	if (fields.name.trim().length < 1 || fields.name.trim().length > 100) {
		return 'Enter your name (up to 100 characters).';
	}
	if (!emailLooksValid(fields.email)) {
		return 'Enter a valid email address.';
	}
	if (fields.password.length < 8 || fields.password.length > 200) {
		return 'Password must be between 8 and 200 characters.';
	}
	return null;
}

export function formatCents(cents: number): string {
	return (cents / 100).toLocaleString('en-US', {
		minimumFractionDigits: 2,
		maximumFractionDigits: 2
	});
}

export function formatDateTime(iso: string): string {
	const date = new Date(iso);
	if (Number.isNaN(date.getTime())) {
		return iso;
	}
	return date.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
}
