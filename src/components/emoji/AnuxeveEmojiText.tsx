'use client';

import type { ReactNode } from 'react';
import roster from './roster.json';
import { SmartEmoji } from './SmartEmoji';
import { canonicalEmojiId } from './emoji-ids';
import { motionEmojiIds } from './pack';

const segmenter = new Intl.Segmenter(undefined, { granularity: 'grapheme' });
const catalog = new Map(roster.split(' ').map(char => [char.replaceAll('\uFE0F', ''), canonicalEmojiId(char)]));
const possibleEmoji = /\p{Extended_Pictographic}|\p{Emoji_Presentation}|\u20e3/u;

export function containsPackEmoji(text: string) {
  return possibleEmoji.test(text) && Array.from(segmenter.segment(text)).some(({segment}) => catalog.has(segment.replaceAll('\uFE0F', '')));
}

export function AnuxeveEmojiText({ text, jumbo = false, composer = false }: { text: string; jumbo?: boolean; composer?: boolean }) {
  if (!possibleEmoji.test(text)) return text;
  const pieces: ReactNode[] = [];
  let start = 0;
  for (const { segment, index } of segmenter.segment(text)) {
    const id = catalog.get(segment.replaceAll('\uFE0F', ''));
    if (!id) continue;
    if (index > start) pieces.push(text.slice(start, index));
    if (composer) {
      // The invisible cluster reserves the native caret advance, including for
      // joined sequences on older platforms. The visible layer is our artwork.
      pieces.push(<span key={index} className="relative"><span className="invisible">{segment}</span><img
        src={`/assets/webp-128/${id}.webp`} alt="" draggable={false}
        className="absolute left-1/2 top-1/2 h-[1.15em] w-[1.15em] max-w-none -translate-x-1/2 -translate-y-1/2" /></span>);
    } else {
      pieces.push(<SmartEmoji key={index} id={id} alt={segment} size={jumbo ? 36 : 20}
        motion={jumbo && motionEmojiIds.has(id) ? 'webp' : 'static'} standalone={jumbo} />);
    }
    start = index + segment.length;
  }
  if (start < text.length) pieces.push(text.slice(start));
  return pieces;
}
