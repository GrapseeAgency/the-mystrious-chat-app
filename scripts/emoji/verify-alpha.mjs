import { execFileSync } from 'node:child_process';
import sharp from 'sharp';

const [file, backend = 'ffmpeg', widthArgument, heightArgument, countArgument] = process.argv.slice(2);
const width = Number(widthArgument), height = Number(heightArgument), count = Number(countArgument);
if (!file || !Number.isSafeInteger(width * height * count) || Math.min(width, height, count) < 1) {
  throw new Error('Usage: verify-alpha.mjs file webp|ffmpeg width height frames');
}
let raw;
if (backend === 'webp') {
  const { data, info } = await sharp(file, { animated: true }).raw().toBuffer({ resolveWithObject: true });
  if (info.channels !== 4 || info.width !== width || info.height !== height * count) {
    throw new Error(`Unexpected decoded WebP layout: ${JSON.stringify(info)}`);
  }
  raw = data;
} else {
  raw = execFileSync('ffmpeg', ['-v', 'error', '-i', file, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-threads', '1', 'pipe:1'], {
    maxBuffer: width * height * count * 4 + 4096,
  });
}
const stride = width * height * 4;
if (raw.length !== stride * count) throw new Error('Unexpected decoded frame count');
for (let start = 0; start < raw.length; start += stride) {
  let transparent = false, opaque = false;
  for (let i = start + 3; i < start + stride && !(transparent && opaque); i += 4) {
    transparent ||= raw[i] === 0;
    opaque ||= raw[i] === 255;
  }
  if (!transparent || !opaque) throw new Error(`Frame ${start / stride + 1} lost alpha or contains no opaque art`);
}
console.log(`Verified ${count} decoded RGBA frames: ${file}`);
