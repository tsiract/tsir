type ViewTransitionDocument = Document & {
	startViewTransition?: (callback: () => void) => unknown;
};

export function withViewTransition(update: () => void): void {
	const doc = document as ViewTransitionDocument;
	const reduceMotion =
		typeof window.matchMedia === 'function' &&
		window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	if (!reduceMotion && typeof doc.startViewTransition === 'function') {
		doc.startViewTransition(update);
	} else {
		update();
	}
}
