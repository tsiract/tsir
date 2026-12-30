import { validationError } from './errors';
import type { BookingRecord } from './types';

export const SLOT_START_MINUTES = 9 * 60;
export const SLOT_END_MINUTES = 17 * 60;
export const SLOT_STEP_MINUTES = 30;
export const CANCEL_WINDOW_MS = 24 * 60 * 60 * 1000;

const ISO_UTC = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export interface RegisterInput {
	name: string;
	email: string;
	password: string;
}

export interface LoginInput {
	email: string;
	password: string;
}

export interface ServiceInput {
	name: string;
	durationMinutes: number;
	priceCents: number;
}

export interface ServicePatch {
	name?: string;
	durationMinutes?: number;
	priceCents?: number;
	active?: boolean;
}

export interface BookingInput {
	serviceId: string;
	staffId: string;
	startsAt: string;
	notes: string;
}

export function toIso(date: Date): string {
	return date.toISOString().replace(/\.\d{3}Z$/, 'Z');
}

export function parseIsoUtc(value: string): Date | null {
	if (!ISO_UTC.test(value)) {
		return null;
	}
	const date = new Date(value);
	if (Number.isNaN(date.getTime())) {
		return null;
	}
	return toIso(date) === value ? date : null;
}

export function addMinutes(iso: string, minutes: number): string {
	const date = new Date(iso);
	return toIso(new Date(date.getTime() + minutes * 60_000));
}

export function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function normalizeEmail(value: string): string {
	return value.trim().toLowerCase();
}

export function isValidEmail(value: string): boolean {
	return value.length >= 3 && value.length <= 254 && EMAIL.test(value);
}

function requiredString(value: unknown, field: string, min: number, max: number): string {
	if (typeof value !== 'string') {
		throw validationError(`${field} must be a string`);
	}
	const trimmed = value.trim();
	if (trimmed.length < min || trimmed.length > max) {
		throw validationError(`${field} must be between ${min} and ${max} characters`);
	}
	return trimmed;
}

function requiredInteger(value: unknown, field: string, min: number, max: number): number {
	if (typeof value !== 'number' || !Number.isInteger(value)) {
		throw validationError(`${field} must be an integer`);
	}
	if (value < min || value > max) {
		throw validationError(`${field} must be between ${min} and ${max}`);
	}
	return value;
}

export function parseRegisterInput(body: unknown): RegisterInput {
	if (!isRecord(body)) {
		throw validationError('Body must be a JSON object');
	}
	const name = requiredString(body.name, 'name', 1, 100);
	if (typeof body.email !== 'string') {
		throw validationError('email must be a string');
	}
	const email = normalizeEmail(body.email);
	if (!isValidEmail(email)) {
		throw validationError('email must be a valid email address');
	}
	if (typeof body.password !== 'string' || body.password.length < 8 || body.password.length > 200) {
		throw validationError('password must be between 8 and 200 characters');
	}
	return { name, email, password: body.password };
}

export function parseLoginInput(body: unknown): LoginInput {
	if (!isRecord(body)) {
		throw validationError('Body must be a JSON object');
	}
	if (typeof body.email !== 'string' || typeof body.password !== 'string') {
		throw validationError('email and password are required');
	}
	const email = normalizeEmail(body.email);
	if (!isValidEmail(email) || body.password.length === 0) {
		throw validationError('email and password are required');
	}
	return { email, password: body.password };
}

export function parseServiceInput(body: unknown): ServiceInput {
	if (!isRecord(body)) {
		throw validationError('Body must be a JSON object');
	}
	const name = requiredString(body.name, 'name', 1, 100);
	const durationMinutes = requiredInteger(body.durationMinutes, 'durationMinutes', 15, 480);
	const priceCents =
		body.priceCents === undefined
			? 0
			: requiredInteger(body.priceCents, 'priceCents', 0, 10_000_000);
	return { name, durationMinutes, priceCents };
}

export function parseServicePatch(body: unknown): ServicePatch {
	if (!isRecord(body)) {
		throw validationError('Body must be a JSON object');
	}
	const patch: ServicePatch = {};
	if (body.name !== undefined) {
		patch.name = requiredString(body.name, 'name', 1, 100);
	}
	if (body.durationMinutes !== undefined) {
		patch.durationMinutes = requiredInteger(body.durationMinutes, 'durationMinutes', 15, 480);
	}
	if (body.priceCents !== undefined) {
		patch.priceCents = requiredInteger(body.priceCents, 'priceCents', 0, 10_000_000);
	}
	if (body.active !== undefined) {
		if (typeof body.active !== 'boolean') {
			throw validationError('active must be a boolean');
		}
		patch.active = body.active;
	}
	if (Object.keys(patch).length === 0) {
		throw validationError('Provide at least one field to update');
	}
	return patch;
}

export function parseServiceIds(body: unknown): string[] {
	if (!isRecord(body) || !Array.isArray(body.serviceIds)) {
		throw validationError('serviceIds must be an array of service IDs');
	}
	const ids: string[] = [];
	for (const value of body.serviceIds) {
		if (typeof value !== 'string' || value.length === 0 || value.length > 100) {
			throw validationError('Each service ID must be a non-empty string');
		}
		if (!ids.includes(value)) {
			ids.push(value);
		}
	}
	return ids;
}

export function parseBookingInput(body: unknown): BookingInput {
	if (!isRecord(body)) {
		throw validationError('Body must be a JSON object');
	}
	const serviceId = requiredString(body.serviceId, 'serviceId', 1, 100);
	const staffId = requiredString(body.staffId, 'staffId', 1, 100);
	if (typeof body.startsAt !== 'string' || parseIsoUtc(body.startsAt) === null) {
		throw validationError('startsAt must be a UTC timestamp such as 2026-12-01T10:00:00Z');
	}
	let notes = '';
	if (body.notes !== undefined) {
		if (typeof body.notes !== 'string') {
			throw validationError('notes must be a string');
		}
		notes = body.notes.trim();
		if (notes.length > 500) {
			throw validationError('notes must be 500 characters or fewer');
		}
	}
	return { serviceId, staffId, startsAt: body.startsAt, notes };
}

export function parseDateOnly(value: string): string | null {
	if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
		return null;
	}
	const date = new Date(`${value}T00:00:00Z`);
	if (Number.isNaN(date.getTime())) {
		return null;
	}
	return toIso(date).startsWith(value) ? value : null;
}

export function dayBoundsUtc(date: string): { fromIso: string; toIso: string } {
	const start = new Date(`${date}T00:00:00Z`);
	const end = new Date(start.getTime() + 24 * 60 * 60 * 1000);
	return { fromIso: toIso(start), toIso: toIso(end) };
}

export function minutesSinceMidnightUtc(date: Date): number {
	return date.getUTCHours() * 60 + date.getUTCMinutes() + date.getUTCSeconds() / 60;
}

export function isBookableStart(startsAt: string, durationMinutes: number): boolean {
	const start = parseIsoUtc(startsAt);
	if (start === null) {
		return false;
	}
	if (start.getUTCSeconds() !== 0 || start.getUTCMilliseconds() !== 0) {
		return false;
	}
	const minutes = minutesSinceMidnightUtc(start);
	if (minutes < SLOT_START_MINUTES || minutes + durationMinutes > SLOT_END_MINUTES) {
		return false;
	}
	return (minutes - SLOT_START_MINUTES) % SLOT_STEP_MINUTES === 0;
}

export interface BusyRange {
	startsAt: string;
	endsAt: string;
}

export function generateSlots(date: string, durationMinutes: number, busy: BusyRange[]): string[] {
	const slots: string[] = [];
	const dayStart = new Date(`${date}T00:00:00Z`).getTime();
	const busyRanges = busy.map((item) => ({
		start: new Date(item.startsAt).getTime(),
		end: new Date(item.endsAt).getTime()
	}));

	for (
		let offset = SLOT_START_MINUTES;
		offset + durationMinutes <= SLOT_END_MINUTES;
		offset += SLOT_STEP_MINUTES
	) {
		const slotStart = dayStart + offset * 60_000;
		const slotEnd = slotStart + durationMinutes * 60_000;
		const overlaps = busyRanges.some((range) => slotStart < range.end && slotEnd > range.start);
		if (!overlaps) {
			slots.push(toIso(new Date(slotStart)));
		}
	}
	return slots;
}

export function canCustomerCancel(booking: BookingRecord, now: Date): boolean {
	if (booking.status !== 'pending' && booking.status !== 'confirmed') {
		return false;
	}
	const start = new Date(booking.startsAt).getTime();
	return start - now.getTime() > CANCEL_WINDOW_MS;
}

export function bookingEndsAt(startsAt: string, durationMinutes: number): string {
	return addMinutes(startsAt, durationMinutes);
}
