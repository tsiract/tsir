import { createApp } from './app';
import { createD1Store } from './db/d1';
import type { Bindings } from './types';

export default {
	async fetch(request: Request, env: Bindings): Promise<Response> {
		const store = createD1Store(env.DB);
		const configuredTtl = Number(env.SESSION_TTL_HOURS ?? '168');
		const sessionTtlHours =
			Number.isFinite(configuredTtl) && configuredTtl > 0 ? configuredTtl : 168;
		const app = createApp(store, {
			sessionTtlHours,
			onAssetRequest: (assetRequest) => env.ASSETS.fetch(assetRequest)
		});
		return app.fetch(request);
	}
} satisfies ExportedHandler<Bindings>;
