import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  // Generated files include unapproved and historical versions. Only the
  // QA Agent's explicitly selected, authorized staged files may run here.
  testIgnore: process.env.QA_AGENT_STAGED_RUN === '1' ? [] : ['**/generated/**/*.spec.ts', '**/qa-agent-run-*.spec.ts'],
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', { open: 'never' }],
    ['json', { outputFile: 'test-results/results.json' }],
    ['list']
  ],
  use: {
    baseURL: process.env.TEST_BASE_URL || 'https://localhost:3000',
    trace: process.env.QA_AGENT_STAGED_RUN === '1' ? 'retain-on-failure' : 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
  ],
});
