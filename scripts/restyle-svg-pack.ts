/**
 * Restyle open-source base packs into the Anuxeve 2.5D look.
 *
 * Every roster entry is resolved to one upstream drawing, in priority order:
 *   1. Microsoft Fluent (MIT) — exact id, including a separately drawn file per skin tone
 *   2. Twemoji 17 (CC-BY 4.0) — the newest roster entries and the flags
 *   3. Twemoji 14 (CC-BY 4.0) — family portraits the newer set abstracts
 *   4. OpenMoji 17 (CC-BY-SA 4.0) — last resort
 * There is no font or generic-smile fallback: an entry with no upstream drawing is an error.
 *
 * Fluent keeps its own layered shading. Only its palette is remapped: the face turns to the
 * Anuxeve gold, its pink edge light to amber, and plum facial features to #4a2a08 ink.
 * The older flat packs are rebuilt from Anuxeve gradients directly.
 *
 * Usage: bun run scripts/restyle-svg-pack.ts [--sources <dir>] [--audit]
 */
import fs from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const flags = new Map<string, string>();
const rest = process.argv.slice(2);
for (let i = 0; i < rest.length; i++) {
  if (rest[i] === '--sources') flags.set('sources', rest[++i]);
  else if (rest[i] === '--audit') flags.set('audit', '1');
  else throw new Error('Usage: restyle-svg-pack.ts [--sources <dir>] [--audit]');
}
const sources = flags.get('sources') ?? path.join(os.tmpdir(), 'anuxeve-emoji-sources');
const out = path.join(root, 'assets/raw-svg');

type Entry = { id: string; category: string; codepoints: string[] };
type Origin = 'Fluent' | 'Twemoji-17' | 'Twemoji-14' | 'OpenMoji';
let eyeCount = 0;

// ---------------------------------------------------------------------------
// Source packs
// ---------------------------------------------------------------------------

const packs = {
  fluent: { repo: 'https://github.com/microsoft/fluentui-emoji.git', tag: '', paths: ['/assets/*/metadata.json', '/assets/*/Color/*.svg', '/assets/*/*/Color/*.svg'] },
  'twemoji-17.0.3': { repo: 'https://github.com/jdecked/twemoji.git', tag: 'v17.0.3', paths: ['/assets/svg'] },
  // Older family portraits show each member. Optional: coverage continues without them.
  'twemoji-14.0.2': { repo: 'https://github.com/twitter/twemoji.git', tag: 'v14.0.2', paths: ['/assets/svg'], optional: true },
} as const;
const openRevision = '2626daf9a485dae485c32dbcd01bc51b742c3009';

async function checkout(name: keyof typeof packs) {
  const pack = packs[name];
  const dir = path.join(sources, name);
  if (existsSync(path.join(dir, '.git'))) {
    try { execFileSync('git', ['-C', dir, 'checkout', '-q'], { stdio: 'ignore' }); return dir; } catch { /* incomplete: fetch again */ }
  }
  await fs.rm(dir, { recursive: true, force: true });
  const clone = ['clone', '--depth', '1', '--filter=blob:none', '--sparse', '--quiet'];
  if (pack.tag) clone.push('--branch', pack.tag);
  try {
    execFileSync('git', [...clone, pack.repo, dir], { stdio: 'inherit' });
    execFileSync('git', ['-C', dir, 'sparse-checkout', 'set', '--no-cone', ...pack.paths], { stdio: 'inherit' });
    const revision = execFileSync('git', ['-C', dir, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
    await fs.writeFile(path.join(sources, name + '.revision'), revision + '\n');
  } catch (error) {
    await fs.rm(dir, { recursive: true, force: true });
    if ('optional' in pack && pack.optional) { console.warn('Skipping optional pack ' + name + ': ' + (error as Error).message); return; }
    throw new Error('Could not fetch ' + name + ' from ' + pack.repo + '. Check the network connection and rerun.', { cause: error });
  }
  return dir;
}

async function svgFiles(dir: string): Promise<string[]> {
  const found: string[] = [];
  if (!existsSync(dir)) return found;
  for (const item of await fs.readdir(dir, { withFileTypes: true })) {
    const file = path.join(dir, item.name);
    if (item.isDirectory()) found.push(...await svgFiles(file));
    else if (item.name.endsWith('.svg')) found.push(file);
  }
  return found;
}

const normalized = (id: string) => id.toLowerCase().replace(/-fe0f/g, '');
const skinTones = ['1f3fb', '1f3fc', '1f3fd', '1f3fe', '1f3ff'];

/** Canonical id -> Fluent drawing. Fluent ships one file per skin tone, keyed by `unicodeSkintones`. */
async function indexFluent(dir: string) {
  const index = new Map<string, string>();
  const add = (glyph: string, file: string | undefined) => {
    if (!file) return;
    // Metadata carries either the emoji itself or Fluent's space-separated hex spelling.
    const tokens = /^\s*[\da-f]+(?: [\da-f]+)*\s*$/i.test(glyph) ? glyph.trim().toLowerCase().split(' ') : [...glyph.trim()].map(part => part.codePointAt(0)!.toString(16));
    const id = tokens.filter(part => part !== 'fe0f').join('-');
    if (!index.has(id)) index.set(id, file);
  };
  const folders = new Map<string, string>();
  for (const [tone, code] of [['Light', '1f3fb'], ['Medium-Light', '1f3fc'], ['Medium', '1f3fd'], ['Medium-Dark', '1f3fe'], ['Dark', '1f3ff']]) folders.set(tone, code);
  for (const name of await fs.readdir(path.join(dir, 'assets'))) {
    const folder = path.join(dir, 'assets', name);
    const metaFile = path.join(folder, 'metadata.json');
    if (!existsSync(metaFile)) continue;
    const meta = JSON.parse(await fs.readFile(metaFile, 'utf8')) as { glyph: string; unicodeSkintones?: string[] };
    const color = async (tone: string) => {
      const files = (await svgFiles(path.join(folder, tone))).filter(file => path.basename(path.dirname(file)) === 'Color');
      if (files.length > 1) throw new Error('Fluent ' + name + ' has ' + files.length + ' color drawings in ' + tone);
      return files[0];
    };
    const drawn = [...folders.keys()].filter(tone => existsSync(path.join(folder, tone)));
    // Emoji without skin tones keep one drawing in Color/; the others use a folder per tone.
    if (!drawn.length) { add(meta.glyph, await color('Color')); continue; }
    const spellings = ['Default', ...drawn];
    if (meta.unicodeSkintones?.length !== 6 || !existsSync(path.join(folder, 'Default'))) {
      throw new Error('Fluent ' + name + ' has ' + drawn.length + ' skin folders but lists ' + meta.unicodeSkintones?.length + ' spellings');
    }
    for (let tone = 0; tone < spellings.length; tone++) {
      // Fluent orders tones lightest first and lists the default spelling first.
      add(tone === 0 ? meta.glyph : meta.unicodeSkintones[tone], await color(spellings[tone]));
    }
  }
  return index;
}

async function indexTwemoji(dir: string | undefined) {
  return new Map((dir ? await svgFiles(dir) : []).map(file => [normalized(path.basename(file, '.svg')), file]));
}

async function openMoji(id: string) {
  const dir = path.join(sources, 'openmoji');
  const local = path.join(dir, id + '.svg');
  try { return await fs.readFile(local, 'utf8'); } catch (error) { if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error; }
  const filename = id.toUpperCase() + (id.endsWith('2640') ? '-FE0F' : '');
  const response = await fetch('https://raw.githubusercontent.com/hfg-gmuend/openmoji/' + openRevision + '/color/svg/' + filename + '.svg');
  if (!response.ok) throw new Error('Missing OpenMoji artwork for ' + id + ' (HTTP ' + response.status + ')');
  const svg = await response.text();
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(local, svg);
  return svg;
}

// ---------------------------------------------------------------------------
// Colour maths
// ---------------------------------------------------------------------------

type Hsl = [hue: number, saturation: number, lightness: number];

function hsl(color: string): Hsl {
  const [r, g, b] = [0, 2, 4].map(i => parseInt(color.slice(i, i + 2), 16) / 255);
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

// ---------------------------------------------------------------------------
// Fluent palette
// ---------------------------------------------------------------------------

const ink = '#723b04';
/** Faces Fluent draws with a red body or a heat flush keep the burnt-orange set. */
const hotFaces = new Set(['1f620', '1f621', '1f92c', '1f975']);
// Sampled from Apple's own emoji: a bright, nearly flat lemon that only darkens at the bottom edge.
const goldFace: Record<string, string> = { fff478: '#fff3a0', ffb02e: '#ffde30', f70a8d: '#db8107', f59639: '#f9a81c' };
const hotFace: Record<string, string> = { fff478: '#ffb066', ffb02e: '#ff7a1f', f70a8d: '#d9560b', f59639: '#e8601a' };
/** Fluent's pink light spilling over the face edge. */
const edgeGlow = new Set(['ff7dce', 'ff7af2', 'ff63c4', 'ff73ca']);
/** Warm cheeks stay pink. Everything else Fluent paints in this pink is an open mouth, tongue or heart. */
const blush = new Set(['ff93ba', 'ffa9bd', 'ffbce6', 'ff73a6', 'ffdacc', 'ffd5c9', 'ffe5dd', 'ffb1ad', 'ffb2ad']);

/** Gradients that end in Fluent's deep mouth maroon are open mouths, not hearts. */
const mouthInterior = /stop-color="#(?:89029c|9f0762|bb0773|80144a|750c3f|6d014d)"/i;

function fluentColor(color: string, entry: Entry, face: boolean, goldBase: boolean, mouth = false): string {
  const key = color.toLowerCase();
  if (!face) return '#' + key;
  const hot = hotFaces.has(entry.id);
  // An open mouth is brick red shading into brown, as on the reference face. Hearts stay red.
  if (edgeGlow.has(key)) return hot ? '#e8601a' : '#fdb434';
  if (goldBase) return (hot ? hotFace : goldFace)[key] ?? '#' + key;
  if (hot && key === 'f70a8d') return '#b83a14';

  if (key === '212121') return ink;
  if (blush.has(key)) return '#' + key;
  const [hue, saturation, lightness] = hsl(key);
  // Magenta and pink are Fluent's signature. Outside a blush they are mouths, tongues and
  // hearts, which turn crimson so the face stays in the warm gold-to-brown range.
  if (mouth) return fromHsl([14, .62, lightness]);
  if ((hue >= 285 || hue < 8) && saturation > 0.35 && lightness >= 0.42 && lightness <= 0.9) return fromHsl([352, Math.min(saturation, 0.72), lightness]);
  // Plum and violet linework, mouth interiors and pupils become warm brown of the same depth.
  if (hue >= 240 && hue < 345 && lightness < 0.42) return fromHsl([25, Math.max(saturation, 0.55), lightness]);
  return '#' + key;
}

/** Anchor and control points of a simple `d`, enough to measure circles. Lines only, absolute or relative. */
function pathPoints(d: string) {
  const tokens = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?/g) ?? [];
  let i = 0, command = '', x = 0, y = 0, startX = 0, startY = 0;
  const number = () => Number(tokens[i++]);
  const points: [number, number][] = [];
  const shapes = { curves: 0, lines: 0 };
  while (i < tokens.length) {
    if (/[a-zA-Z]/.test(tokens[i])) command = tokens[i++];
    if (command === 'M' || command === 'm') {
      const dx = number(), dy = number();
      x = command === 'm' ? x + dx : dx; y = command === 'm' ? y + dy : dy;
      startX = x; startY = y; points.push([x, y]);
      command = command === 'M' ? 'L' : 'l';
    } else if (command === 'C' || command === 'c') {
      const values = [0, 1, 2, 3, 4, 5].map(number);
      if (command === 'c') for (let k = 0; k < 6; k += 2) { values[k] += x; values[k + 1] += y; }
      points.push([values[0], values[1]], [values[2], values[3]], [values[4], values[5]]);
      [x, y] = [values[4], values[5]];
      shapes.curves++;
    } else if (command === 'L' || command === 'l') {
      const dx = number(), dy = number();
      x = command === 'l' ? x + dx : dx; y = command === 'l' ? y + dy : dy;
      points.push([x, y]); shapes.lines++;
    } else if (command === 'H' || command === 'h') { x = command === 'h' ? x + number() : number(); points.push([x, y]); shapes.lines++; }
    else if (command === 'V' || command === 'v') { y = command === 'v' ? y + number() : number(); points.push([x, y]); shapes.lines++; }
    else if (command === 'Z' || command === 'z') { x = startX; y = startY; command = ''; }
    else return undefined; // Anything else (arcs, rectangles) is not an eye we can measure.
  }
  const xs = points.map(point => point[0]), ys = points.map(point => point[1]);
  return { ...shapes, width: Math.max(...xs) - Math.min(...xs), height: Math.max(...ys) - Math.min(...ys), cx: (Math.max(...xs) + Math.min(...xs)) / 2, cy: (Math.max(...ys) + Math.min(...ys)) / 2 };
}

type Shape = { tag: string; attrs: string; box?: ReturnType<typeof pathPoints> };

const attribute = (attrs: string, name: string) => attrs.match(new RegExp(' ' + name + '="([^"]+)"'))?.[1];
const isWhite = (shape: Shape) => /fill="white"/i.test(shape.attrs);

function boxOf(shape: Shape) {
  if (shape.tag === 'circle' || shape.tag === 'ellipse') {
    const cx = Number(attribute(shape.attrs, 'cx') ?? 0), cy = Number(attribute(shape.attrs, 'cy') ?? 0);
    const rx = Number(attribute(shape.attrs, shape.tag === 'circle' ? 'r' : 'rx')), ry = Number(attribute(shape.attrs, shape.tag === 'circle' ? 'r' : 'ry'));
    return { curves: 0, lines: 0, width: rx * 2, height: ry * 2, cx, cy };
  }
  const d = attribute(shape.attrs, 'd');
  return d ? pathPoints(d) : undefined;
}

/**
 * Fluent draws an open eye as a soft socket shadow, a white ball and a pupil. The reference face
 * has a plain brown oval instead. Only a full, round white ball with a pupil inside counts: lids,
 * winks and cut eyes carry the expression, so they keep their shape.
 */
function brownEyes(body: string) {
  const element = /<(path|circle|ellipse)\b([^>]*)\/>/g;
  const shapes: Shape[] = [...body.matchAll(element)].map(match => ({ tag: match[1], attrs: match[2] }));
  const boxes = shapes.map(shape => boxOf(shape));
  const round = (box: { width: number; height: number; lines: number }) => !box.lines && Math.abs(box.width - box.height) <= 0.35;
  const replaced = new Map<Shape, string>();
  const removed = new Set<Shape>();
  shapes.forEach((white, i) => {
    const box = isWhite(white) && boxes[i];
    if (!box || box.curves > 8 || !round(box) || box.width < 6.5 || box.width > 10.5) return;
    const holds = (other: number, limit: number) => {
      const pupil = boxes[other];
      return pupil && other !== i && !isWhite(shapes[other]) && !pupil.lines && round(pupil) && pupil.width < box.width * .85 &&
        Math.hypot(pupil.cx - box.cx, pupil.cy - box.cy) <= box.width * limit;
    };
    const pupils = shapes.map((_, other) => other).filter(other => holds(other, .3));
    if (!pupils.length) return;
    // The soft socket shadow is a slightly larger round shape on the same spot, wherever it is painted.
    for (const other of shapes.map((_, k) => k).filter(other => holds(other, .2))) {
      if (boxes[other].width > box.width * .95) removed.add(shapes[other]);
    }
    for (const pupil of pupils) removed.add(shapes[pupil]);
    replaced.set(white, '<ellipse cx="' + box.cx + '" cy="' + box.cy + '" rx="' + (box.width * .3).toFixed(2) + '" ry="' + (box.width * .41).toFixed(2) + '" fill="' + ink + '"/>');
  });
  if (!replaced.size) return { body, eyes: 0 };
  let eyes = 0;
  const out = body.replace(element, (whole: string, tag: string, attrs: string) => {
    const shape = shapes.find(item => item.tag === tag && item.attrs === attrs && (replaced.has(item) || removed.has(item)));
    if (!shape) return whole;
    if (removed.has(shape)) return '';
    eyes++;
    return replaced.get(shape)!;
  });
  return { body: out, eyes };
}

function restyleFluent(svg: string, entry: Entry) {
  const face = entry.category === 'Smileys & Emotion';
  // Gradients are rewritten as a block so a stop can depend on the others in its ramp.
  const body = svg.slice(svg.indexOf('>', svg.indexOf('<svg')) + 1, svg.lastIndexOf('</svg>'))
    .replace(/<(radial|linear)Gradient\b[\s\S]*?<\/\1Gradient>/g, ramp => {
      const goldBase = /fff478|ffb02e|f59639/i.test(ramp);
      const mouth = mouthInterior.test(ramp);
      const toned = ramp.replace(/stop-color="#([0-9A-Fa-f]{6})"/g, (_match, color: string) => 'stop-color="' + fluentColor(color, entry, face, goldBase, mouth) + '"');
      // Fluent piles a dark vignette on the lower face. Apple only darkens the very bottom edge, so the
      // dark ends of a face ramp keep most of their transparency.
      return face ? toned.replace(/<stop ([^>]*)\/>/g, (stop: string, attrs: string) => {
        const opacity = attrs.match(/stop-opacity="([\d.]+)"/);
        const shade = /stop-color="#(?:715b32|7d6133|cd9b22|db8107|d67b05)"/i.test(attrs) || !/stop-color=/.test(attrs);
        return opacity && shade ? stop.replace(opacity[1], String(Math.round(Number(opacity[1]) * .55 * 1000) / 1000)) : stop;
      }) : toned;
    })
    .replace(/(fill|stroke)="#([0-9A-Fa-f]{6})"/g, (_match, attribute: string, color: string) => attribute + '="' + fluentColor(color, entry, face, false) + '"');
  const yellowFace = face && /stop-color="#(?:fff3a0|ffb066)"/.test(body);
  // Apple's brows and mouth lines are slender. Fluent draws them at 2 units.
  const slender = face ? body.replace(/stroke-width="([\d.]+)"/g, (whole: string, width: string) => 'stroke-width="' + (Number(width) * .72).toFixed(2) + '"') : body;
  const eyes = yellowFace ? brownEyes(slender) : { body: slender, eyes: 0 };
  if (face) eyeCount += eyes.eyes;
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" data-source="Fluent" fill="none">' + eyes.body + '</svg>\n';
}

// ---------------------------------------------------------------------------
// Flat packs (Twemoji, OpenMoji)
// ---------------------------------------------------------------------------

type Paint = [light: string, mid: string, shadow: string, rim: string];
const gold: Paint = ['#ffe875', '#ffbe2e', '#e88d0c', '#b87410'];
const hot: Paint = ['#ffce67', '#ff8333', '#e44a1d', '#b83a14'];
/** Each upstream skin base maps independently, including couples with two different tones. */
const skin: Record<string, Paint> = {
  f7dece: ['#fff1df', '#f7d9bc', '#deaf8d', '#ad785b'],
  f3d2a2: ['#ffe8ca', '#e8c197', '#cc9b70', '#9c704c'],
  d4ab88: ['#f2cfac', '#c69a74', '#a67551', '#805438'],
  af7e57: ['#dfb08a', '#ad7955', '#865534', '#65402a'],
  '7c533e': ['#b98d71', '#855c46', '#654330', '#472d21'],
};
const openSkin = ['ffdbb4', 'edb98a', 'd08b5b', 'ae5d29', '614335'];
const bases = ['f7dece', 'f3d2a2', 'd4ab88', 'af7e57', '7c533e'];

function mix(color: string, target: string, amount: number) {
  return '#' + [0, 2, 4].map(i => Math.round(parseInt(color.slice(i, i + 2), 16) * (1 - amount) + parseInt(target.slice(i, i + 2), 16) * amount).toString(16).padStart(2, '0')).join('');
}

function material(color: string, entry: Entry, open: boolean): Paint {
  const face = entry.category === 'Smileys & Emotion';
  if (['ffcc4d', 'ffdc5d', 'fcea2b'].includes(color)) return gold;
  if (face && ['da2f47', 'f4900c'].includes(color) && ['1f621', '1f92c', '1f975'].includes(entry.id)) return hot;
  if (entry.category === 'People & Body' || entry.category === 'Component') {
    if (skin[color]) return skin[color];
    if (open && entry.id.startsWith('1faf') && entry.codepoints.length === 2 && color !== '000000') {
      const tone = parseInt(entry.codepoints[1], 16) - 0x1f3fb;
      if (tone >= 0 && tone < 5 && !['ffffff'].includes(color)) return skin[bases[tone]];
    }
    if (open && openSkin.includes(color)) return skin[bases[openSkin.indexOf(color)]];
  }
  if (face && ['664500', '66471b', '662113', '292f33', '000000'].includes(color))
    return ['#78502b', ink, '#38200e', '#452b16'];
  if (color === 'ffffff') return ['#ffffff', '#fffefa', '#e8e5df', '#b9b2a6'];
  const flag = entry.category === 'Flags';
  return [mix(color, 'fff4dc', flag ? .16 : .32), '#' + color, mix(color, '29180d', flag ? .12 : .25), mix(color, '271911', .36)];
}

// Identical official flags also occur under distinct territorial codes. Show those
// flags in alternative physical presentations without changing their heraldry.
const flown = new Set(['1f1ed-1f1f2', '1f1e8-1f1f5', '1f1e9-1f1ec', '1f1ea-1f1e6', '1f1f8-1f1ef', '1f1fa-1f1f2']);

function restyleFlat(svg: string, entry: Entry, origin: Origin) {
  const open = origin === 'OpenMoji';
  const flag = entry.category === 'Flags';
  const gradients = new Map<string, string>();
  const definitions: string[] = [];
  let body = svg.slice(svg.indexOf('>', svg.indexOf('<svg')) + 1, svg.lastIndexOf('</svg>'));
  // Source packages use presentation attributes on simple vector shapes and groups.
  body = body.replace(/<(path|circle|ellipse|rect|polygon|polyline|line|g)\b[^>]*>/gi, (tag: string) => {
    const fill = tag.match(/\bfill="(#[a-f\d]{3,6})"/i);
    if (!fill) return tag.replace(/stroke="#(?:000|000000)"/gi, 'stroke="' + ink + '"');
    const raw = fill[1].slice(1).toLowerCase(), color = raw.length === 3 ? [...raw].map(c => c + c).join('') : raw;
    const paint = material(color, entry, open);
    let grad = gradients.get(color);
    if (!grad) {
      grad = 'ax' + gradients.size; gradients.set(color, grad);
      const coords = flag ? 'gradientUnits="userSpaceOnUse" cx="13" cy="7" r="36"' : 'cx="44%" cy="18%" r="85%"';
      definitions.push('<radialGradient id="' + grad + '" ' + coords + '><stop stop-color="' + paint[0] + '"/><stop offset=".61" stop-color="' + paint[1] + '"/><stop offset="1" stop-color="' + paint[2] + '"/></radialGradient>');
    }
    const disc = entry.category === 'Smileys & Emotion' && !open && (/r="18"/.test(tag) || /d="M36 18c0 9\.94/i.test(tag)) && (paint === gold || paint === hot);
    let styled = tag.replace(fill[0], 'fill="url(#' + grad + ')"');
    if (!tag.includes('stroke=') && !tag.startsWith('<g') && !flag && !open) {
      const width = disc ? 1.05 : (paint === gold ? .38 : .15);
      styled = styled.replace(/\s*\/?>$/, end => ' stroke="' + paint[3] + '" stroke-width="' + width + '" stroke-linejoin="round" paint-order="stroke fill"' + end);
    }
    if (disc && tag.endsWith('/>')) {
      styled += '<path d="M4.7 11.1C7.3 4.1 13.7 1.7 18.5 1.8c5.6.1 10.6 2.6 13.3 7.8C26 3.5 12.9 2.3 4.7 11.1Z" fill="url(#glaze)"/>';
    }
    if (entry.category === 'Smileys & Emotion' && /^<ellipse\b/.test(tag) && paint[1] === ink && tag.endsWith('/>')) {
      const attr = (name: string) => Number(tag.match(new RegExp(' ' + name + '="([^"]+)"'))?.[1]);
      if (attr('rx') >= 1.7 && attr('ry') >= 2.4 && !tag.includes('transform')) styled += '<circle cx="' + (attr('cx') - .55) + '" cy="' + (attr('cy') - 1.15) + '" r=".48" fill="#fff9e4"/>';
    }
    return styled;
  });
  if (flown.has(entry.id) || entry.id === '1f1f2-1f1eb') {
    const hanging = entry.id === '1f1f2-1f1eb';
    body = '<path d="M3 4v28" stroke="#8c7254" stroke-width="1.3" stroke-linecap="round"/><g transform="' + (hanging ? 'translate(3 2) scale(.68 .83)' : 'translate(3 -1) skewY(6) scale(.85 .82)') + '">' + body + '</g>';
  }
  const view = open ? '2 2 68 68' : '-1.7 -1.7 39.4 39.4';
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + view + '" data-source="' + origin + '" fill="' + ink + '"><defs>' + definitions.join('') + '<linearGradient id="glaze" x2="0" y2="1"><stop stop-color="#fff8cf" stop-opacity=".89"/><stop offset="1" stop-color="#fff1b9" stop-opacity=".12"/></linearGradient></defs>' + body + '</svg>\n';
}

// ---------------------------------------------------------------------------
// Audit
// ---------------------------------------------------------------------------

/** Face colours left in the pink/red family after the remap. Blush should be the only bright survivors. */
async function auditFaces(entries: Entry[], originOf: Map<string, Origin>) {
  const survivors = new Map<string, number>();
  for (const entry of entries) {
    if (entry.category !== 'Smileys & Emotion' || originOf.get(entry.id) !== 'Fluent') continue;
    const svg = await fs.readFile(path.join(out, entry.id + '.svg'), 'utf8');
    for (const [, color] of svg.matchAll(/stop-color="#([0-9a-f]{6})"/g)) {
      const [hue, saturation, lightness] = hsl(color);
      if (saturation > 0.35 && lightness > 0.42 && (hue >= 285 || hue < 15)) survivors.set(color, (survivors.get(color) ?? 0) + 1);
    }
  }
  const ranked = [...survivors].sort((a, b) => b[1] - a[1]);
  console.log('Face audit: ' + ranked.length + ' bright pink/red stops remain\n  ' + ranked.slice(0, 40).map(([color, count]) => color + ':' + count).join(' '));
}

// ---------------------------------------------------------------------------

const fluentDir = await checkout('fluent');
if (!fluentDir) throw new Error('Fluent is required');
const modern = await indexTwemoji(await checkout('twemoji-17.0.3'));
const classic = await indexTwemoji(await checkout('twemoji-14.0.2'));
const fluent = await indexFluent(fluentDir);

const manifest: { entries: Entry[] } = JSON.parse(await fs.readFile(path.join(root, 'assets/emoji-manifest.json'), 'utf8'));
const entries = manifest.entries;
const counts: Record<string, number> = {};
const originOf = new Map<string, Origin>();
await fs.rm(out, { recursive: true, force: true });
await fs.mkdir(out, { recursive: true });

for (const entry of entries) {
  const family = /^1f46[89]-200d-(?:1f46[6789]-200d-)*1f46[67]$/.test(entry.id);
  const face = entry.category === 'Smileys & Emotion';
  const fluentFile = fluent.get(entry.id);
  // Fluent has no flags, and the newer Twemoji draws every family as the same abstract silhouette,
  // so families use the older portraits where they exist.
  const preferFlat = !face && (entry.category === 'Flags' || (family && classic.has(entry.id)) || entry.id === '1f46a');
  let svg: string;
  let origin: Origin;
  if (fluentFile && !preferFlat) {
    origin = 'Fluent';
    svg = restyleFluent(await fs.readFile(fluentFile, 'utf8'), entry);
  } else {
    const source = ((family || entry.id === '1f46a') && classic.get(entry.id)) || modern.get(entry.id);
    if (source) {
      origin = source.startsWith(path.join(sources, 'twemoji-14')) ? 'Twemoji-14' : 'Twemoji-17';
      svg = restyleFlat(await fs.readFile(source, 'utf8'), entry, origin);
    } else {
      origin = 'OpenMoji';
      svg = restyleFlat(await openMoji(entry.id), entry, origin);
    }
  }
  await fs.writeFile(path.join(out, entry.id + '.svg'), svg);
  originOf.set(entry.id, origin);
  counts[origin] = (counts[origin] ?? 0) + 1;
}

const written = (await fs.readdir(out)).filter(file => file.endsWith('.svg')).length;
if (written !== entries.length) throw new Error('Wrote ' + written + ' drawings for ' + entries.length + ' roster entries');
console.log('Fluent index: ' + fluent.size + ' drawings, Twemoji 17: ' + modern.size + ', Twemoji 14: ' + classic.size);
console.log('');
console.log('Restyled ' + entries.length + ' illustrations', counts);
console.log('Brown oval eyes replacing white eyeballs: ' + eyeCount);
await fs.writeFile(path.join(root, 'assets/emoji-source-map.json'), JSON.stringify(Object.fromEntries(originOf), null, 0) + '\n');
if (flags.has('audit')) await auditFaces(entries, originOf);
