import { hermesSystemFonts } from './src/web/font-policy';
import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
const resolve = { alias: {
  '@radix-ui/react-focus-scope': fileURLToPath(new URL('./node_modules/radix-ui/node_modules/@radix-ui/react-focus-scope/dist/index.mjs', import.meta.url)),
  '@hermes/shared/billing': fileURLToPath(new URL('./src/protocol/pr9-extra/billing-types.ts', import.meta.url)),
  '@hermes/shared/color': fileURLToPath(new URL('./src/protocol/pr9-extra/color.ts', import.meta.url)),
  '@hermes/shared/skin': fileURLToPath(new URL('./src/protocol/pr9-extra/skin.ts', import.meta.url)),
  '@hermes/shared/translucency': fileURLToPath(new URL('./src/protocol/pr9-extra/translucency.ts', import.meta.url)),
  '@hermes/shared/ansi': fileURLToPath(new URL('./src/protocol/pr9-ansi.ts', import.meta.url)),
  '@hermes/shared/i18n': fileURLToPath(new URL('./src/protocol/i18n.ts', import.meta.url)),
  '@hermes/shared': fileURLToPath(new URL('./src/protocol/pr9-full.ts', import.meta.url)),
  '@': fileURLToPath(new URL('./src/hermes', import.meta.url)),
} };
export default defineConfig({
  base: '/yield-ui/',
  resolve,
  plugins: [hermesSystemFonts(), react(), tailwindcss()],
  build: { outDir: 'dist', rollupOptions: { output: { manualChunks: { markdown: ['react-markdown', 'remark-gfm', 'rehype-highlight'] } } } },
});
