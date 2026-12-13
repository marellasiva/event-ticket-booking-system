import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

const cssPath = path.resolve(process.cwd(), 'src/index.css');

describe('responsive layout safeguards', () => {
  it('prevents document-level horizontal overflow while allowing table scrolling', () => {
    const css = fs.readFileSync(cssPath, 'utf8');

    expect(css).toMatch(/body\s*\{[^}]*overflow-x:\s*hidden/);
    expect(css).toMatch(/\.table-scroll\s*\{[^}]*max-width:\s*100%[^}]*overflow-x:\s*auto/);
  });
});

