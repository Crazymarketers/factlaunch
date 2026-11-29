/// <reference types="vitest/config" />
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

// https://vite.dev/config/
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { storybookTest } from '@storybook/addon-vitest/vitest-plugin';
import { playwright } from '@vitest/browser-playwright';
const dirname = typeof __dirname !== 'undefined' ? __dirname : path.dirname(fileURLToPath(import.meta.url));

// More info at: https://storybook.js.org/docs/next/writing-tests/integrations/vitest-addon
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    // Local machine only. Docker sets VITE_HOST=0.0.0.0 inside the container (the host port is bound to 127.0.0.1).
    host: process.env.VITE_HOST || '127.0.0.1',
    open: true,
    headers: {
      'X-Content-Type-Options': 'nosniff',
      'X-Frame-Options': 'DENY',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
      'Permissions-Policy': 'camera=(), geolocation=()'
    },
    proxy: {
      '/api/validation': {
        target: 'http://127.0.0.1:5003',
        changeOrigin: true
      },
      '/api': {
        // Isolated classic development backend (backend/dev-classic/start.sh).
        // Production (:5001) must never receive development writes.
        target: process.env.CLASSIC_API_TARGET || 'http://127.0.0.1:5021',
        changeOrigin: true,
        secure: false
      }
    }
  },
  test: {
    projects: [{
      extends: true,
      plugins: [
      // The plugin will run tests for the stories defined in your Storybook config
      // See options at: https://storybook.js.org/docs/next/writing-tests/integrations/vitest-addon#storybooktest
      storybookTest({
        configDir: path.join(dirname, '.storybook')
      })],
      test: {
        name: 'storybook',
        browser: {
          enabled: true,
          headless: true,
          provider: playwright({}),
          instances: [{
            browser: 'chromium'
          }]
        }
      }
    }]
  }
});