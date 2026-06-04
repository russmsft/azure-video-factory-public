// Minimal Playwright capture for an Azure portal walkthrough.
// Records a .webm, then hands off to a redaction post-process.
//
// Usage:
//   AZURE_PORTAL_URL="https://portal.azure.com/#@tenant/resource/..."
//   node capture.js --out ./captures/step-01.webm

import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

const outArg = process.argv.indexOf('--out');
const outPath = outArg >= 0 ? process.argv[outArg + 1] : './captures/out.webm';
const portalUrl = process.env.AZURE_PORTAL_URL;

if (!portalUrl) {
  console.error('Set AZURE_PORTAL_URL to the portal deep link to capture.');
  process.exit(1);
}

mkdirSync(dirname(outPath), { recursive: true });

const browser = await chromium.launch({ headless: false });
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  recordVideo: { dir: dirname(outPath), size: { width: 1920, height: 1080 } },
  // Reuse an existing auth state captured interactively once:
  //   npx playwright open --save-storage=auth.json https://portal.azure.com
  storageState: 'auth.json',
});

const page = await context.newPage();
await page.goto(portalUrl, { waitUntil: 'networkidle' });

// Replace with the actual walkthrough steps from plan.md.
await page.waitForTimeout(5000);

await context.close();
await browser.close();

console.log(`Captured raw video under ${dirname(outPath)}.`);
console.log('Next: run redact.py to blur subscription IDs, emails, and UPNs.');
