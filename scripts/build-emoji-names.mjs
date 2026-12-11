/**
 * Build the emoji search index from Unicode CLDR: `src/components/emoji/names.json`.
 *
 * For every roster emoji this records the English display name ("grinning face") and the CLDR
 * search keywords ("face | grin"). The picker searches both and shows the name as a tooltip.
 *
 * Source data: Unicode CLDR, common/annotations/en.xml and common/annotationsDerived/en.xml.
 * Download and extract them first, e.g.
 *   gh release download release-49 -R unicode-org/cldr -p "cldr-common-49.zip"
 *   unzip cldr-common-49.zip "common/annotations/en.xml" "common/annotationsDerived/en.xml" -d cldr
 *
 * Usage: bun run scripts/build-emoji-names.mjs <CLDR dir> [output.json]
 * CLDR data is used under the Unicode License (https://www.unicode.org/license.txt).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const [source, outputArg] = process.argv.slice(2);
if (!source) throw new Error('Usage: build-emoji-names.mjs <CLDR dir> [output.json]');
const output = outputArg ?? path.join(root, 'src/components/emoji/names.json');

const canonical = (text) => [...text].map(c => c.codePointAt(0).toString(16)).filter(cp => cp !== 'fe0f').join('-');

const names = new Map(), keywords = new Map();
for (const file of ['annotations/en.xml', 'annotationsDerived/en.xml']) {
  const xml = fs.readFileSync(path.join(source, 'common', file), 'utf8');
  for (const [, cp, type, text] of xml.matchAll(/<annotation cp="([^"]+)"(?: type="([^"]+)")?>([^<]*)<\/annotation>/g)) {
    const id = canonical(cp.replaceAll('&amp;', '&').replaceAll('&quot;', '"').replaceAll('&lt;', '<').replaceAll('&gt;', '>'));
    if (type === 'tts') names.set(id, text.trim());
    else if (!type) keywords.set(id, text.split('|').map(k => k.trim()).filter(Boolean));
  }
}

const { entries } = JSON.parse(fs.readFileSync(path.join(root, 'assets/emoji-manifest.json'), 'utf8'));
const index = {};
const unnamed = [];
for (const entry of entries) {
  const name = names.get(entry.id);
  if (!name) { unnamed.push(entry.id); continue; }
  // The short-code form ("grinning_face") is what people type from other apps.
  const plain = name.replaceAll(/[’']/g, '').toLowerCase();
  // Words, the short code, and the name typed without spaces ("thumbsup").
  const words = [...new Set([plain, plain.replaceAll(' ', ''), name.replaceAll(/[ ’'-]/g, '_'), ...(keywords.get(entry.id) ?? []).map(k => k.toLowerCase())])];
  index[entry.id] = words;
}
fs.writeFileSync(output, JSON.stringify(index) + '\n');
console.log(`Named ${Object.keys(index).length}/${entries.length} emoji; ${unnamed.length} have no CLDR name` + (unnamed.length ? ':\n  ' + unnamed.join(' ') : ''));
