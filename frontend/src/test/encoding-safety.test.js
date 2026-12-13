import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

const sourceFiles = [
  'src/pages/DashboardPage.jsx',
  'src/pages/BookingsPage.jsx',
  'src/pages/AdminEventsPage.jsx',
];

describe('frontend text encoding', () => {
  it('contains no mojibake sequences in user-facing source text', () => {
    for (const relativePath of sourceFiles) {
      const text = fs.readFileSync(path.resolve(process.cwd(), relativePath), 'utf8');
      expect(text).not.toMatch(/Â|â€¦|â€™|â€“/);
    }
  });
});
