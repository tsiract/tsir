import { describe, expect, test } from 'bun:test';
import {
	canCustomerCancel,
	generateSlots,
	isBookableStart,
	parseBookingInput,
	parseDateOnly,
	parseIsoUtc,
	parseRegisterInput,
	parseServiceInput
} from '../src/domain';
import { hashPassword, sha256Hex, verifyPassword } from '../src/password';
import type { BookingRecord } from '../src/types';

describe('domain validators', () => {
	test('parseRegisterInput trims and lowercases email', () => {
		const input = parseRegisterInput({
			name: '  Ana Cruz ',
			email: ' Ana@Example.TEST ',
			password: 'password123'
		});
		expect(input).toEqual({ name: 'Ana Cruz', email: 'ana@example.test', password: 'password123' });
	});

	test('parseRegisterInput rejects a bad email and short password', () => {
		expect(() =>
			parseRegisterInput({ name: 'Ana', email: 'ana.example.test', password: 'password123' })
		).toThrow();
		expect(() =>
			parseRegisterInput({ name: 'Ana', email: 'ana@example.test', password: 'short' })
		).toThrow();
	});

	test('parseServiceInput enforces duration and price bounds', () => {
		expect(parseServiceInput({ name: 'Cut', durationMinutes: 30 })).toEqual({
			name: 'Cut',
			durationMinutes: 30,
			priceCents: 0
		});
		expect(() => parseServiceInput({ name: 'Cut', durationMinutes: 10 })).toThrow();
		expect(() => parseServiceInput({ name: 'Cut', durationMinutes: 30, priceCents: -1 })).toThrow();
	});

	test('parseBookingInput validates notes and timestamp format', () => {
		const input = parseBookingInput({
			serviceId: 's1',
			staffId: 't1',
			startsAt: '2026-12-01T10:00:00Z',
			notes: '  hello  '
		});
		expect(input.notes).toBe('hello');
		expect(() =>
			parseBookingInput({ serviceId: 's1', staffId: 't1', startsAt: '2026-12-01T10:00:00.000Z' })
		).toThrow();
		expect(() =>
			parseBookingInput({
				serviceId: 's1',
				staffId: 't1',
				startsAt: '2026-12-01T10:00:00Z',
				notes: 'x'.repeat(501)
			})
		).toThrow();
	});

	test('parseIsoUtc accepts only canonical UTC seconds', () => {
		expect(parseIsoUtc('2026-12-01T10:00:00Z')).not.toBeNull();
		expect(parseIsoUtc('2026-12-01T10:00:00.000Z')).toBeNull();
		expect(parseIsoUtc('2026-02-30T10:00:00Z')).toBeNull();
	});

	test('parseDateOnly rejects impossible dates', () => {
		expect(parseDateOnly('2026-12-01')).toBe('2026-12-01');
		expect(parseDateOnly('2026-02-30')).toBeNull();
		expect(parseDateOnly('2026-12-1')).toBeNull();
	});
});

describe('slots and booking rules', () => {
	test('generateSlots returns 30-minute starts within 09:00-17:00 UTC', () => {
		const slots = generateSlots('2026-12-01', 60, []);
		expect(slots[0]).toBe('2026-12-01T09:00:00Z');
		expect(slots).toContain('2026-12-01T16:00:00Z');
		expect(slots).not.toContain('2026-12-01T16:30:00Z');
		expect(slots.length).toBe(15);
	});

	test('generateSlots excludes overlaps with busy bookings', () => {
		const slots = generateSlots('2026-12-01', 60, [
			{ startsAt: '2026-12-01T10:00:00Z', endsAt: '2026-12-01T11:00:00Z' }
		]);
		expect(slots).toContain('2026-12-01T09:00:00Z');
		expect(slots).not.toContain('2026-12-01T09:30:00Z');
		expect(slots).not.toContain('2026-12-01T10:00:00Z');
		expect(slots).not.toContain('2026-12-01T10:30:00Z');
		expect(slots).toContain('2026-12-01T11:00:00Z');
	});

	test('isBookableStart requires aligned working-hour slots that fit', () => {
		expect(isBookableStart('2026-12-01T09:00:00Z', 60)).toBe(true);
		expect(isBookableStart('2026-12-01T16:00:00Z', 60)).toBe(true);
		expect(isBookableStart('2026-12-01T16:30:00Z', 60)).toBe(false);
		expect(isBookableStart('2026-12-01T08:30:00Z', 30)).toBe(false);
		expect(isBookableStart('2026-12-01T10:15:00Z', 30)).toBe(false);
	});

	test('canCustomerCancel requires more than 24 hours and an active status', () => {
		const base: BookingRecord = {
			id: 'b1',
			customerId: 'c1',
			staffId: 't1',
			serviceId: 's1',
			startsAt: '2026-12-01T10:00:00Z',
			endsAt: '2026-12-01T11:00:00Z',
			status: 'pending',
			notes: '',
			createdAt: '2026-11-20T00:00:00Z',
			updatedAt: '2026-11-20T00:00:00Z'
		};
		expect(canCustomerCancel(base, new Date('2026-11-29T09:00:00Z'))).toBe(true);
		expect(canCustomerCancel(base, new Date('2026-11-30T10:00:00Z'))).toBe(false);
		expect(
			canCustomerCancel({ ...base, status: 'cancelled' }, new Date('2026-11-20T00:00:00Z'))
		).toBe(false);
	});
});

describe('password hashing', () => {
	test('hashes with PBKDF2 and verifies without storing the password', async () => {
		const hash = await hashPassword('password123');
		expect(hash.startsWith('pbkdf2$100000$')).toBe(true);
		expect(hash).not.toContain('password123');
		expect(await verifyPassword('password123', hash)).toBe(true);
		expect(await verifyPassword('wrong-password', hash)).toBe(false);
	});

	test('sha256Hex is stable', async () => {
		const digest = await sha256Hex('token');
		expect(digest).toHaveLength(64);
		expect(digest).toBe(await sha256Hex('token'));
	});
});
