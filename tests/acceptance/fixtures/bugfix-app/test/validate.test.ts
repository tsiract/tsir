import { expect, test } from 'bun:test';
import { validateEmail } from '../src/validate';

test('accepts a valid email', () => {
	expect(validateEmail('ana@example.test')).toBe(true);
});
