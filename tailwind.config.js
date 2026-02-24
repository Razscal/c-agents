import typography from '@tailwindcss/typography';
import containerQueries from '@tailwindcss/container-queries';

/** @type {import('tailwindcss').Config} */
export default {
	darkMode: 'class',
	content: ['./src/**/*.{html,js,svelte,ts}'],
	theme: {
		extend: {
			colors: {
				cmc: {
					50: '#e6f2ff',
					100: '#cce5ff',
					200: '#99cbff',
					300: '#66b0ff',
					400: '#3396ff',
					500: '#0078D4',
					600: '#0060a8',
					700: '#00487d',
					800: '#003052',
					900: '#001826'
				},
				gray: {
					50: 'var(--color-gray-50, #f9f9f9)',
					100: 'var(--color-gray-100, #ececec)',
					200: 'var(--color-gray-200, #e3e3e3)',
					300: 'var(--color-gray-300, #cdcdcd)',
					400: 'var(--color-gray-400, #b4b4b4)',
					500: 'var(--color-gray-500, #9b9b9b)',
					600: 'var(--color-gray-600, #676767)',
					700: 'var(--color-gray-700, #4e4e4e)',
					800: 'var(--color-gray-800, #333)',
					850: 'var(--color-gray-850, #262626)',
					900: 'var(--color-gray-900, #171717)',
					950: 'var(--color-gray-950, #0d0d0d)'
				},
				vscode: {
					blue: '#007acc',
					'blue-light': '#0098ff',
					'blue-dark': '#005a9e',
					'blue-hover': '#0060a0',
					'activity-bar': '#333333',
					'activity-bar-light': '#ececec',
					sideBar: '#252526',
					'sideBar-light': '#f3f3f3',
					titleBar: '#3c3c3c',
					'titleBar-light': '#e8e8e8',
					statusBar: '#007acc',
					'statusBar-light': '#cccccc',
					tab: '#2d2d2d',
					'tab-active': '#1e1e1e',
					'tab-light': '#ffffff',
					'tab-active-light': '#f3f3f3'
				}
			},
			typography: {
				DEFAULT: {
					css: {
						pre: false,
						code: false,
						'pre code': false,
						'code::before': false,
						'code::after': false
					}
				}
			},
			padding: {
				'safe-bottom': 'env(safe-area-inset-bottom)'
			},
			transitionProperty: {
				width: 'width'
			}
		}
	},
	plugins: [typography, containerQueries]
};
