/**
 * Generates the 7 reaction animated WebPs (hover/reaction swap targets for
 * <SmartEmoji motion="webp"> in the reaction strip) from the assembled
 * 128px standalone masters: a 12-frame scale-pulse (bounce) loop at 512px,
 * encoded as transparent Animated WebP via ffmpeg libwebp_anim.
 *
 * Prerequisites: `bun run emoji:assemble` (public/assets/webp-128/<id>.webp).
 * Output (gitignored): public/assets/motion/webp/<id>.webp
 * Usage: node scripts/generate-reaction-motion.mjs
 */
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const APP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// Must stay in sync with REACTION_EMOJI_IDS in src/components/emoji/emoji-ids.ts
const REACTIONS = {
  heart: '2764',
  fire: '1f525',
  laugh: '1f602',
  wow: '1f62e',
  sad: '1f622',
  celebrate: '1f973',
  thumbsup: '1f44d',
};
const FRAMES = 12;
const SIZE = 512;
// scale-pulse keyframes: rest -> pop -> settle (loopable)
const SCALES = [1, 1.08, 1.22, 1.3, 1.22, 1.08, 1, 1.05, 1.12, 1.06, 1.018, 1];

const standalone = path.join(APP_ROOT, 'public', 'assets', 'webp-128');
const available = JSON.parse(fs.readFileSync(path.join(APP_ROOT, 'public/assets/emoji-manifest.json'), 'utf8'));
if (available.renderer !== 'anuxeve-studio-v2') throw new Error('First assemble the authored vector pack');
const approvedIds = new Set(available.entries.map(({ id }) => id));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'anuxeve-reaction-'));
try {
  const renders = path.join(tmp, 'renders');
  for (const id of Object.values(REACTIONS)) {
    if (!approvedIds.has(id)) throw new Error(`Missing approved reaction artwork: ${id}`);
    const src = path.join(standalone, `${id}.webp`);
    const frames = path.join(renders, id);
    fs.mkdirSync(frames, { recursive: true });
    const art = await fs.promises.readFile(src);
    for (let i = 0; i < FRAMES; i++) {
      const s = Math.round(380 * SCALES[i]);
      const inner = await sharp(art).resize(s,s).png().toBuffer();
      await sharp({ create: { width: SIZE, height: SIZE, channels: 4, background: '#00000000' } })
        .composite([{ input: inner, gravity: 'centre' }])
        .png()
        .toFile(path.join(frames, `frame_${String(i + 1).padStart(4, '0')}.png`));
    }
  }
  execFileSync('bash', [path.join(APP_ROOT, 'scripts/encode-motion.sh'), renders, path.join(APP_ROOT, 'public/assets/motion'), '24'], { stdio:'inherit' });
} finally {
  fs.rmSync(tmp, { recursive:true, force:true });
}
