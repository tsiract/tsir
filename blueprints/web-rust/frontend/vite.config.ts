import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { fileURLToPath } from 'node:url';

function page(name: string): string {
	return fileURLToPath(new URL(`./${name}`, import.meta.url));
}

export default defineConfig({
	plugins: [svelte()],
	build: {
		outDir: 'dist',
		emptyOutDir: true,
		rollupOptions: {
			input: {
				index: page('index.html'),
				login: page('login.html'),
				register: page('register.html'),
				book: page('book.html'),
				bookings: page('bookings.html'),
				staff: page('staff.html')
			}
		}
	},
	server: {
		host: '127.0.0.1',
		port: 5173,
		strictPort: true,
		proxy: {
			'/api': 'http://127.0.0.1:8080'
		}
	}
});
