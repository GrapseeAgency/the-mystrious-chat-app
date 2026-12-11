/**
 * Anuxeve Unicode 18 — canonical emoji manifest builder.
 *
 * Parses `assets/unicode-18-emoji.txt` (committed source, 3,972 glyphs) into
 * `assets/emoji-manifest.json` (committed generated index — regenerate with
 * `bun run emoji:manifest` / `npm run emoji:manifest`).
 *
 * IDs are normalized lowercase hex codepoints joined with `-`, dropping the
 * U+FE0F variation selector, e.g. `1f600`, `1f469-200d-1f4bb`,
 * `1f44b-1f3fb`. Every entry is classified so the assembler/UI can separate:
 *   - standalone glyphs (`kind: "standalone"`)
 *   - skin-tone variants (`kind: "skin-tone"`, modifiers 1f3fb–1f3ff)
 *   - ZWJ sequences (`kind: "zwj"`, contains 200d)
 *   - skin-tone ZWJ sequences (`kind: "skin-tone-zwj"`)
 *
 * Usage: bun run scripts/build-manifest.ts [input.txt] [output.json]
 *        (defaults resolve relative to the app root, cwd-independent)
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const APP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const INPUT_PATH = process.argv[2]
  ? path.resolve(process.argv[2])
  : path.join(APP_ROOT, 'assets', 'unicode-18-emoji.txt');
const OUTPUT_PATH = process.argv[3]
  ? path.resolve(process.argv[3])
  : path.join(APP_ROOT, 'assets', 'emoji-manifest.json');

const CATEGORIES = new Set([
  'Smileys & Emotion',
  'People & Body',
  'Component',
  'Animals & Nature',
  'Food & Drink',
  'Travel & Places',
  'Activities',
  'Objects',
  'Symbols',
  'Flags',
]);

const SKIN_TONES = new Set(['1f3fb', '1f3fc', '1f3fd', '1f3fe', '1f3ff']);
const ZWJ = '200d';
const VS16 = 0xfe0f;

export interface EmojiManifestEntry {
  /** Normalized lowercase hex codepoints, `-`-joined, FE0F dropped. */
  id: string;
  char: string;
  category: string;
  /** 1 = Smileys & Emotion hero tier, 3 = skin-tone/ZWJ composite, 2 = rest. */
  tier: 1 | 2 | 3;
  kind: 'standalone' | 'skin-tone' | 'zwj' | 'skin-tone-zwj';
  hasSkinTone: boolean;
  isZWJ: boolean;
  /** Back-compat alias for zip-era consumers (`isZwj`). */
  isZwj: boolean;
  codepoints: string[];
}

export function toCanonicalHex(emoji: string): string {
  const cps: string[] = [];
  for (const ch of emoji) {
    const cp = ch.codePointAt(0);
    if (cp === undefined || cp === VS16) continue;
    cps.push(cp.toString(16));
  }
  return cps.join('-');
}

function classify(parts: string[]): EmojiManifestEntry['kind'] {
  const skin = parts.some((p) => SKIN_TONES.has(p));
  const zwj = parts.includes(ZWJ);
  if (skin && zwj) return 'skin-tone-zwj';
  if (skin) return 'skin-tone';
  if (zwj) return 'zwj';
  return 'standalone';
}

export function buildManifest(raw: string) {
  const lines = raw.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  let currentCategory = 'Uncategorized';
  const entries: EmojiManifestEntry[] = [];
  const seen = new Set<string>();

  for (const line of lines) {
    if (CATEGORIES.has(line)) {
      currentCategory = line;
      continue;
    }
    for (const token of line.split(/\s+/)) {
      const id = toCanonicalHex(token);
      if (!id || seen.has(id)) continue;
      seen.add(id);
      const parts = id.split('-');
      const kind = classify(parts);
      const hasSkinTone = kind === 'skin-tone' || kind === 'skin-tone-zwj';
      const isZWJ = kind === 'zwj' || kind === 'skin-tone-zwj';
      entries.push({
        id,
        char: token,
        category: currentCategory,
        tier: currentCategory === 'Smileys & Emotion' ? 1 : hasSkinTone || isZWJ ? 3 : 2,
        kind,
        hasSkinTone,
        isZWJ,
        isZwj: isZWJ,
        codepoints: parts,
      });
    }
  }
  return entries;
}

function main() {
  const raw = fs.readFileSync(INPUT_PATH, 'utf8');
  const entries = buildManifest(raw);

  const counts: Record<EmojiManifestEntry['kind'], number> = {
    standalone: 0,
    'skin-tone': 0,
    zwj: 0,
    'skin-tone-zwj': 0,
  };
  const byId: Record<string, EmojiManifestEntry> = {};
  for (const e of entries) {
    counts[e.kind] += 1;
    byId[e.id] = e;
  }

  const manifest = {
    version: '18.0',
    generatedAt: new Date().toISOString(),
    source: path.relative(APP_ROOT, INPUT_PATH),
    total: entries.length,
    counts,
    entries,
    byId,
  };

  fs.mkdirSync(path.dirname(OUTPUT_PATH), { recursive: true });
  fs.writeFileSync(OUTPUT_PATH, JSON.stringify(manifest, null, 2) + '\n');
  if (!process.argv[3]) {
    const runtimeRoster = entries.map(entry => entry.char).join(' ');
    fs.writeFileSync(path.join(APP_ROOT, 'src/components/emoji/roster.json'), JSON.stringify(runtimeRoster) + '\n');
  }
  console.log(
    `Generated ${entries.length} canonical emoji entries ` +
    `(standalone=${counts.standalone} skin-tone=${counts['skin-tone']} ` +
    `zwj=${counts.zwj} skin-tone-zwj=${counts['skin-tone-zwj']}) -> ${OUTPUT_PATH}`,
  );
}

main();
