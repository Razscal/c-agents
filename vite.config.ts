import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

import { viteStaticCopy } from 'vite-plugin-static-copy';

export default defineConfig({
	plugins: [
		sveltekit(),
		viteStaticCopy({
			targets: [
				{
					src: 'node_modules/onnxruntime-web/dist/*.jsep.*',

					dest: 'wasm'
				}
			]
		})
	],
	define: {
		APP_VERSION: JSON.stringify(process.env.npm_package_version),
		APP_BUILD_HASH: JSON.stringify(process.env.APP_BUILD_HASH || 'dev-build')
	},
	server: {
		proxy: {
			'/api/v1/models/model/profile/image': {
				target: 'http://localhost:8080',
				changeOrigin: true,
				rewrite: (path) =>
					path.replace(
						'/api/v1/models/model/profile/image',
						'/api/v1/models/model/gemini-profile-image'
					)
			},
			'/static': {
				target: 'http://localhost:8080',
				changeOrigin: true
			},
			'/openai/v1/chat/completions': {
				target: 'http://localhost:4000',
				changeOrigin: true
			},
			'/openai/v1/models': {
				target: 'http://localhost:4000',
				changeOrigin: true
			},
			'/openai': {
				target: 'http://localhost:8080',
				changeOrigin: true
			},
			'/api': {
				target: 'http://localhost:8080',
				changeOrigin: true
			},
			'/ollama': {
				target: 'http://localhost:8080',
				changeOrigin: true
			},
			'/ws': {
				target: 'ws://localhost:8080',
				ws: true
			},
			'/ws/socket.io': {
				target: 'ws://localhost:8080',
				ws: true
			}
		}
	},
	build: {
		sourcemap: true
	},
	worker: {
		format: 'es'
	},
	esbuild: {
		pure: process.env.ENV === 'dev' ? [] : ['console.log', 'console.debug', 'console.error']
	}
});
