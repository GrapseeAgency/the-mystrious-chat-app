import { REACTION_IDS, reactionId, type ReactionId } from '@/lib/icon-ids';

/** Canonical emoji id for a glyph: lowercase hex codepoints, FE0F dropped, `-`-joined. */
export function canonicalEmojiId(char: string): string {
  const cps: string[] = [];
  for (const ch of char.trim()) {
    const cp = ch.codePointAt(0);
    if (cp === undefined || cp === 0xfe0f) continue;
    cps.push(cp.toString(16));
  }
  return cps.join('-');
}

/**
 * Wire reaction id → canonical Unicode emoji id (assets under
 * `/assets/webp-128/<id>.webp`, animated under `/assets/motion/webp/<id>.webp`).
 * Reaction wire values are icon ids (`heart`, `fire`, …); legacy unicode
 * values canonicalize directly so exact glyphs are preserved.
 */
export const REACTION_EMOJI_IDS: Record<ReactionId, string> = {
  heart: '2764', // ❤️
  fire: '1f525', // 🔥
  laugh: '1f602', // 😂
  wow: '1f62e', // 😮
  sad: '1f622', // 😢
  celebrate: '1f973', // 🥳
  thumbsup: '1f44d', // 👍
};

export function emojiIdForReaction(value: string): string {
  const v = (value ?? '').replace(/[\uFE0E\uFE0F]/g, '').trim();
  if ((REACTION_IDS as readonly string[]).includes(v)) {
    return REACTION_EMOJI_IDS[reactionId(v)];
  }
  const canonical = canonicalEmojiId(v);
  return canonical || REACTION_EMOJI_IDS[reactionId(v)];
}
