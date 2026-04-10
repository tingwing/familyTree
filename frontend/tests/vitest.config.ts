import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./tests/setup.ts'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      exclude: [
        'node_modules/',
        'tests/',
        '**/*.config.*',
        '**/mockData',
      ],
      // Minimum coverage thresholds
      thresholds: {
        lines: 70, // Target: 70%
        functions: 70,
        branches: 70,
        statements: 70,
      },
    },
  },
});
