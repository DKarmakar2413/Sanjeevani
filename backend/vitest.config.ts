import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts', 'tests/**/*.test.ts'],
    setupFiles: ['./tests/setup.ts'],
    env: {
      NODE_ENV: 'test',
      // Placeholder only: tests/setup.ts connects to an in-memory MongoDB instead.
      MONGODB_URI: 'mongodb://127.0.0.1:27017/sanjeevani-test',
      JWT_ACCESS_SECRET: 'test-only-access-secret-at-least-32-characters-long',
      BCRYPT_ROUNDS: '4',
      LOG_LEVEL: 'silent',
    },
    // The first run downloads a MongoDB binary for mongodb-memory-server.
    hookTimeout: 180_000,
    testTimeout: 20_000,
  },
});
