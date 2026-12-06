import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { chromium } from 'playwright-core';

const root = new URL('./', import.meta.url);
const served = new Map([
  ['/', ['scene.html', 'text/html']],
  ['/studio.mjs', ['studio.mjs', 'application/javascript']],
  ...['three.module.js', 'three.core.js'].map(name =>
    ['/node_modules/three/build/' + name, ['node_modules/three/build/' + name, 'application/javascript']])
]);
const server = createServer(async (request, response) => {
  const asset = served.get(request.url);
  if (!asset) { response.writeHead(404).end(); return; }
  try {
    const content = await readFile(new URL(asset[0], root));
    response.writeHead(200, { 'Content-Type': asset[1] }).end(content);
  } catch {
    response.writeHead(500).end();
  }
});
await new Promise((resolve, reject) => {
  server.once('error', reject);
  server.listen(0, '127.0.0.1', resolve);
});
let browser;
try {
  browser = await chromium.launch({
    executablePath: process.env.WHISPERLINE_CHROMIUM || undefined,
    args: ['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader']
  });
  const page = await browser.newPage();
  page.on('pageerror', error => console.error(error));
  page.on('console', message => { if (message.type() === 'error') console.error(message.text()); });
  await page.goto('http://127.0.0.1:' + server.address().port);
  await page.locator('#still').waitFor({ state: 'attached', timeout: 20000 });
  for (const [id, name] of [['atlas', 'whisperline-nacre.webp'], ['still', 'whisperline-nacre-still.webp']]) {
    const output = fileURLToPath(new URL('../../../apps/shared/message-effects/' + name, root));
    const png = Buffer.from(await page.locator('#' + id).textContent(), 'base64');
    await new Promise((resolve, reject) => {
      const encoder = spawn('python3', ['-c',
        'from io import BytesIO; from PIL import Image; import sys; Image.open(BytesIO(sys.stdin.buffer.read())).convert("RGBA").save(sys.argv[1], lossless=True, method=6, exact=True)',
        output], { stdio: ['pipe', 'inherit', 'inherit'] });
      encoder.once('error', reject);
      encoder.once('exit', code => code === 0 ? resolve() : reject(new Error('WebP encoder exited ' + code)));
      encoder.stdin.on('error', reject);
      encoder.stdin.end(png);
    });
  }
} finally {
  try { await browser?.close(); } finally { server.close(); }
}
