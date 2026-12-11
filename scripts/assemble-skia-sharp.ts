import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

import sharp from 'sharp';
const root = fileURLToPath(new URL('../', import.meta.url));
const input = path.join(root, 'assets');
const publicAssets = path.join(root, 'public/assets');
const atlasSize = 2048, cellSize = 64, columns = atlasSize / cellSize;
import { VECTOR_RENDERER as renderer } from '../src/components/emoji/pack';
const args = new Set(process.argv.slice(2));
const available = args.has('--available');
const preflight = args.has('--preflight');
for (const arg of args) {
  if (arg !== '--available' && arg !== '--preflight') throw new Error(`Unknown argument: ${arg}`);
}

interface Entry { id: string; char: string; category: string; codepoints: string[] }
interface Manifest { version: string; total: number; entries: Entry[] }
type Art = { entry: Entry; source: Buffer; vector: boolean; rim: string };

/** Apple's emoji carry no outline, so the rim is off. Raise this to 2 to bring the sticker rim back. */
const masterSize = 128, rimWidth = 0;
/** Transparent margin inside each master, so the rim is never clipped at the edge. */
const inset = rimWidth + 2;
/** Vector sources are rasterised at this multiple of their final size before downsampling. */
const supersample = 4;
const goldRim = '#b87410', hotRim = '#b83a14';
/** Marks of the Anuxeve face palettes in a restyled drawing; see restyle-svg-pack.ts. */
const goldFace = /stop-color="#ffe875"/i, hotFace = /stop-color="#ffce67"/i;
type Cell = { atlas: number; x: number; y: number; size: number };

async function sourceFor(entry: Entry): Promise<Art | undefined> {
  for (const extension of ['png','svg']) {
    const file = path.join(input, 'raw-' + extension, entry.id + '.' + extension);
    let source: Buffer;
    try {
      source = await fs.readFile(file);
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === 'ENOENT') continue;
      throw error;
    }
    const vector = extension === 'svg';
    let rim = 'auto';
    if (vector) {
      const markup = source.toString();
      rim = hotFace.test(markup) ? hotRim : goldFace.test(markup) ? goldRim : 'auto';
      const withoutLocal = markup.replace(/url\(#[\w.-]+\)/gi, '');
      if (!/^\s*<svg\b/.test(markup) || /<!|<\s*(?:[\w-]+:)?(?:text|tspan|image|script|foreignObject|style|iframe|animate\w*|set|a)\b|\son\w+\s*=|(?:href\s*=|url\(|@import)/i.test(withoutLocal)) {
        throw new Error(entry.id + ': expected self-contained artwork without fonts or linked images');
      }
    } else if ((await sharp(source).metadata()).format !== 'png') {
      throw new Error(entry.id + ': invalid PNG override');
    }
    return { entry, source, vector, rim };
  }
}

type Hsl = [hue: number, saturation: number, lightness: number];

function hsl([red, green, blue]: number[]): Hsl {
  const [r, g, b] = [red / 255, green / 255, blue / 255];
  const max = Math.max(r, g, b), min = Math.min(r, g, b), lightness = (max + min) / 2, delta = max - min;
  let hue = 0;
  if (delta) {
    if (max === r) hue = ((g - b) / delta) % 6;
    else if (max === g) hue = (b - r) / delta + 2;
    else hue = (r - g) / delta + 4;
    hue *= 60;
    if (hue < 0) hue += 360;
  }
  return [hue, delta ? delta / (1 - Math.abs(2 * lightness - 1)) : 0, lightness];
}

function fromHsl([hue, saturation, lightness]: Hsl) {
  const chroma = (1 - Math.abs(2 * lightness - 1)) * saturation;
  const secondary = chroma * (1 - Math.abs((hue / 60) % 2 - 1));
  const match = lightness - chroma / 2;
  const [r, g, b] = hue < 60 ? [chroma, secondary, 0] : hue < 120 ? [secondary, chroma, 0] : hue < 180 ? [0, chroma, secondary]
    : hue < 240 ? [0, secondary, chroma] : hue < 300 ? [secondary, 0, chroma] : [chroma, 0, secondary];
  return '#' + [r, g, b].map(value => Math.round((value + match) * 255).toString(16).padStart(2, '0')).join('');
}

/** A deeper shade of the drawing's own dominant colour, for emoji that are not gold faces. */
function shadeRim(pixels: Buffer) {
  let red = 0, green = 0, blue = 0, weight = 0;
  for (let p = 0; p < pixels.length; p += 4) {
    if (pixels[p + 3] !== 255) continue;
    red += pixels[p]; green += pixels[p + 1]; blue += pixels[p + 2]; weight++;
  }
  if (!weight) return '#4a2a08';
  const [hue, saturation, lightness] = hsl([red / weight, green / weight, blue / weight]);
  return fromHsl([hue, Math.min(1, saturation * 1.15 + .1), lightness * .45]);
}

/** Flat disc used to grow the silhouette outward by `rimWidth` pixels. */
const rimSpan = 2 * rimWidth + 1;
const rimKernel = Array.from({ length: rimSpan ** 2 }, (_, i) =>
  Math.hypot(i % rimSpan - rimWidth, Math.floor(i / rimSpan) - rimWidth) <= rimWidth ? 1 : 0);

const blank = () => ({ create: { width: masterSize, height: masterSize, channels: 4 as const, background: '#00000000' } });

/** Rasterise one roster entry to a `masterSize` RGBA master. */
async function draw(item: Art): Promise<Buffer> {
  if (!item.vector) return sharp(item.source).resize(masterSize, masterSize, { fit: 'contain', background: '#0000' }).ensureAlpha().raw().toBuffer();
  const box = item.source.toString().match(/viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"/);
  if (!box) throw new Error(item.entry.id + ': expected a viewBox');
  const density = 72 * supersample * masterSize / Math.min(Number(box[1]), Number(box[2]));
  const inner = masterSize - 2 * inset;
  const fitted = await sharp(item.source, { density }).resize(inner, inner, { fit: 'contain', background: '#0000' }).png().toBuffer();
  // Upstream canvases leave uneven padding. Trim to the drawing so every emoji fills its cell alike.
  const art = await sharp(fitted).trim().ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width, height } = art.info;
  if (width > inner || height > inner) throw new Error(item.entry.id + ': drawing exceeds its cell after trimming');
  const left = Math.round((masterSize - width) / 2), top = Math.round((masterSize - height) / 2);
  const placed = await sharp(blank()).composite([{ input: art.data, raw: { width, height, channels: 4 }, left, top }]).raw().toBuffer();
  if (!rimWidth) return placed;
  const alpha = await sharp(placed, { raw: { width: masterSize, height: masterSize, channels: 4 } }).extractChannel(3)
    .convolve({ width: rimSpan, height: rimSpan, kernel: rimKernel }).threshold(1).raw().toBuffer();
  const rim = item.rim === 'auto' ? shadeRim(placed) : item.rim;
  const rimLayer = await sharp({ create: { width: masterSize, height: masterSize, channels: 3, background: rim } })
    .joinChannel(alpha, { raw: { width: masterSize, height: masterSize, channels: 1 } }).raw().toBuffer();
  return sharp(blank()).composite([
    { input: rimLayer, raw: { width: masterSize, height: masterSize, channels: 4 } },
    { input: placed, raw: { width: masterSize, height: masterSize, channels: 4 } },
  ]).raw().toBuffer();
}

async function approval(manifest: Manifest) {
  const art: Art[] = [];
  const ids = new Set<string>();
  for (const entry of manifest.entries) {
    if (!/^[a-f0-9]+(?:-[a-f0-9]+)*$/.test(entry.id) || ids.has(entry.id)) throw new Error('Invalid or duplicate id: ' + entry.id);
    ids.add(entry.id);
    const item = await sourceFor(entry);
    if (item) art.push(item);
    else if (!available) throw new Error('Missing exact artwork: ' + entry.id);
  }
  console.log(art.length + '/' + manifest.total + ' exact sources, including ' + art.filter(item => !item.vector).length + ' PNG overrides');
  return art;
}

async function publish(stage: string) {
  await fs.mkdir(publicAssets, { recursive: true });
  const retired = path.join(stage, 'previous');
  await fs.mkdir(retired);
  const names = ['webp-128', 'atlases', 'emoji-manifest.json'];
  const installed: string[] = [], backedUp: string[] = [];
  try {
    for (const name of names) {
      await fs.rename(path.join(publicAssets, name), path.join(retired, name)).then(
        () => { backedUp.push(name); },
        (error: NodeJS.ErrnoException) => { if (error.code !== 'ENOENT') throw error; },
      );
      await fs.rename(path.join(stage, name), path.join(publicAssets, name));
      installed.push(name);
    }
  } catch (error) {
    for (const name of installed.reverse()) await fs.rename(path.join(publicAssets, name), path.join(stage, name));
    for (const name of backedUp.reverse()) await fs.rename(path.join(retired, name), path.join(publicAssets, name));
    throw error;
  }
}

async function main() {
  const manifest: Manifest = JSON.parse(await fs.readFile(path.join(input, 'emoji-manifest.json'), 'utf8'));
  if (manifest.entries.length !== 3972 || manifest.total !== 3972 ||
      manifest.entries.filter(e => e.category === 'Smileys & Emotion').length !== 172) {
    throw new Error('Expected the pinned 3,972-entry roster with 172 Smileys & Emotion entries.');
  }
  const art = await approval(manifest);
  const ledgerFile = path.join(input, 'apple-emoji.json');
  const ledger: { ids: string[] } = { ids: [] };
  try { Object.assign(ledger, JSON.parse(await fs.readFile(ledgerFile, 'utf8'))); }
  catch (error) { if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error; }
  if (preflight) return;
  const stage = await fs.mkdtemp(path.join(root, '.emoji-stage-'));
  try {
    await fs.mkdir(path.join(stage, 'webp-128'));
    await fs.mkdir(path.join(stage, 'atlases'));
    const hashes = new Map<string, string>();
    // Apple draws some emoji identically: shared flag designs, a person already facing right and its
    // "facing right" variant, the family silhouettes. Only artwork exported from Apple's own font may
    // repeat. The same pixels from any other source are a fallback and still fail the build.
    const apple = new Set(ledger.ids);
    const duplicates: string[] = [], shared: string[] = [];
    const map: Record<string, Cell> = {};
    const cellsPerAtlas = columns ** 2;
    for (let start = 0; start < art.length; start += cellsPerAtlas) {
      const atlas = start / cellsPerAtlas;
      const slice = art.slice(start, start + cellsPerAtlas);
      const composites: { input: Buffer; left: number; top: number }[] = [];
      const parallel = Math.min(os.availableParallelism(), 4);
      for (let i = 0; i < slice.length; i += parallel) {
        const batch = await Promise.all(slice.slice(i, i + parallel).map(async (item, offset) => {
          const index = i + offset, { id } = item.entry;
          const data = await draw(item);
          const master = () => sharp(data, {raw:{width:128,height:128,channels:4}});
          let transparent = false, visible = false;
          for (let p = 3; p < data.length; p += 4) {
            transparent ||= data[p] === 0;
            visible ||= data[p] === 255;
            if (transparent && visible) break;
          }
          // Upstream artwork must sit on transparency. A raster override may legitimately fill its
          // canvas, as the solid flags and map tiles do.
          if (!visible || (item.vector && !transparent)) throw new Error(`${id}: expected transparent background and opaque artwork`);
          const hash = createHash('sha256').update(data).digest('hex');
          if (!hashes.has(hash)) hashes.set(hash, id);
          else (apple.has(id) && apple.has(hashes.get(hash)!) ? shared : duplicates).push(hashes.get(hash) + ' = ' + id);
          const left = index % columns * cellSize, top = Math.floor(index / columns) * cellSize;
          map[id] = { atlas, x: left, y: top, size: cellSize };
          const [thumb, cell] = await Promise.all([
            master().webp({ quality:90, alphaQuality:100 }).toBuffer(),
            master().resize(cellSize,cellSize).png().toBuffer(),
          ]);
          await fs.writeFile(path.join(stage, 'webp-128', id + '.webp'), thumb);
          return { input: cell, left, top };
        }));
        composites.push(...batch);
      }
      await sharp({ create: { width: atlasSize, height: atlasSize, channels: 4, background: '#00000000' } })
        .composite(composites).webp({ quality: 90, alphaQuality: 100 })
        .toFile(path.join(stage, 'atlases', `atlas-${atlas}.webp`));
    }
    if (duplicates.length) throw new Error(duplicates.length + ' identical drawings:\n  ' + duplicates.join('\n  '));
    console.log(shared.length + ' pairs Apple draws identically (shared artwork kept).');
    await fs.writeFile(path.join(stage,'atlases','atlas-map.json'), JSON.stringify({ renderer, cellSize, atlasDim:atlasSize,map }));
    await fs.writeFile(path.join(stage,'emoji-manifest.json'), JSON.stringify({
      renderer, version:manifest.version, total:art.length, rosterTotal:manifest.total, entries:art.map(item=>item.entry),
    }));
    await publish(stage);
    console.log(`Rendered ${art.length} transparent images (${shared.length} pairs share artwork). Runtime manifest indexes only those files.`);
  } finally {
    await fs.rm(stage, { recursive:true, force:true });
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
