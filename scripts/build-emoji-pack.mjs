/**
 * Build the native emoji pack that the Android and iOS apps bundle: `apps/shared/emoji-pack/`.
 *
 * A phone cannot sprite CSS, so the same artwork is cut into square sheets the native pickers and
 * text renderers crop from. Run `bun run emoji:assemble` first - this only re-packs what it made:
 *   emoji-pack.json     catalog: every emoji with its sheet, cell, category and WhatsApp tab order
 *   emoji-pack-a0.webp… 16×16 cells of 96 px (1536²) per sheet
 *   emoji-names.json    CLDR names and keywords for search (same file as the web picker)
 *
 * Never commit the output: the repository is public and the sheets contain Apple's emoji artwork.
 *
 * Usage: bun run scripts/build-emoji-pack.mjs [outputDir=apps/shared/emoji-pack]
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const root = fileURLToPath(new URL('../', import.meta.url));
const outputDir = process.argv[2] ?? path.join(root, 'apps/shared/emoji-pack');

const CELL = 96;
const COLUMNS = 16;
const PER_SHEET = COLUMNS * COLUMNS;
/** The same tabs, in the same order, as the web picker. */
const TABS = [
  { category: 'Smileys & Emotion', label: 'Smileys', icon: '1f600' },
  { category: 'People & Body', label: 'People', icon: '1f44b' },
  { category: 'Animals & Nature', label: 'Animals', icon: '1f436' },
  { category: 'Food & Drink', label: 'Food', icon: '1f354' },
  { category: 'Activities', label: 'Activities', icon: '26bd' },
  { category: 'Travel & Places', label: 'Travel', icon: '1f697' },
  { category: 'Objects', label: 'Objects', icon: '1f4a1' },
  { category: 'Symbols', label: 'Symbols', icon: '2764' },
  { category: 'Flags', label: 'Flags', icon: '1f3f1' },
];
const sectionOf = (entry) => (entry.category === 'Component' ? 'People & Body' : entry.category);

const { entries } = JSON.parse(await fs.readFile(path.join(root, 'public/assets/emoji-manifest.json'), 'utf8'));
const rankOf = (entry) => TABS.findIndex(({ category }) => category === sectionOf(entry));
// One stable order for the sheets: the picker's, so neighbours on screen share a sheet.
const ordered = entries.map((entry, at) => ({ entry, at })).sort((a, b) => rankOf(a.entry) - rankOf(b.entry) || a.at - b.at).map(({ entry }) => entry);

const rows = [];
const missing = [];
let sheet = [];
let sheetIndex = 0;
const flush = async () => {
  if (!sheet.length) return;
  const composites = await Promise.all(sheet.map(async ({ entry, at }) => {
    const file = path.join(root, 'public/assets/webp-128', `${entry.id}.webp`);
    const input = await fs.readFile(file).catch(() => null);
    if (!input) missing.push(entry.id);
    return { input: input && await sharp(input).resize(CELL, CELL, { fit: 'contain' }).png().toBuffer(), left: (at % COLUMNS) * CELL, top: Math.floor(at / COLUMNS) * CELL };
  }));
  await sharp({ create: { width: COLUMNS * CELL, height: COLUMNS * CELL, channels: 4, background: { r: 0, g: 0, b: 0, alpha: 0 } } })
    .composite(composites.filter(({ input }) => input))
    .webp({ quality: 90, alphaQuality: 100 })
    .toFile(path.join(outputDir, `emoji-pack-a${sheetIndex}.webp`));
  sheetIndex++;
  sheet = [];
};

await fs.mkdir(outputDir, { recursive: true });
for (let at = 0; at < ordered.length; at++) {
  const entry = ordered[at];
  const local = at % PER_SHEET;
  rows.push([entry.id, entry.char, Math.max(0, rankOf(entry)), sheetIndex, local % COLUMNS, Math.floor(local / COLUMNS)]);
  sheet.push({ entry, at: local });
  if (sheet.length === PER_SHEET) await flush();
}
await flush();

const catalog = { cell: CELL, columns: COLUMNS, sheets: sheetIndex, tabs: TABS.map(({ category, label, icon }) => [category, label, icon]), entries: rows };
await fs.writeFile(path.join(outputDir, 'emoji-pack.json'), JSON.stringify(catalog));
await fs.copyFile(path.join(root, 'src/components/emoji/names.json'), path.join(outputDir, 'emoji-names.json'));

let bytes = 0;
for (const name of await fs.readdir(outputDir)) bytes += (await fs.stat(path.join(outputDir, name))).size;
console.log(`Packed ${rows.length} emoji into ${sheetIndex} sheets (${(bytes / 1048576).toFixed(1)} MB) at ${path.relative(root, outputDir)}` + (missing.length ? `\nMissing artwork for ${missing.length}: ${missing.join(' ')}` : ''));
