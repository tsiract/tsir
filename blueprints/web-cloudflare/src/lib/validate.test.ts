import { describe, expect, test } from 'bun:test';
import { emailLooksValid, formatCents, registrationError } from './validate';

describe('frontend validation helpers', () => {
	test('emailLooksValid accepts real shapes and rejects missing parts', () => {
		expect(emailLooksValid('ana@example.test')).toBe(true);
		expect(emailLooksValid('ana.example.test')).toBe(false);
		expect(emailLooksValid('ana@')).toBe(false);
	});

	test('registrationError reports the first problem', () => {
		expect(
			registrationError({ name: '', email: 'ana@example.test', password: 'password123' })
		).toContain('name');
		expect(registrationError({ name: 'Ana', email: 'bad', password: 'password123' })).toContain(
			'email'
		);
		expect(
			registrationError({ name: 'Ana', email: 'ana@example.test', password: 'short' })
		).toContain('Password');
		expect(
			registrationError({ name: 'Ana', email: 'ana@example.test', password: 'password123' })
		).toBeNull();
	});

	test('formatCents shows two decimals', () => {
		expect(formatCents(35000)).toBe('350.00');
		expect(formatCents(5)).toBe('0.05');
	});
});
