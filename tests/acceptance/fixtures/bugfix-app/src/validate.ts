export function validateEmail(value: string): boolean {
	// Bug: only checks for a dot, so "ana.example.test" passes.
	return value.includes('.');
}
