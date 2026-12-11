export const VECTOR_RENDERER = 'anuxeve-studio-v2';

export const MOTION_STAMP_PACK = 'Anuxeve Motion';
export const motionStampIds = {
  heart: '2764',
  flame: '1f525',
  thumbsup: '1f44d',
} as const;
export const motionEmojiIds = new Set(['2764','1f525','1f602','1f62e','1f622','1f973','1f44d']);

export function motionStampEmoji(stamp: string, pack: string): string | undefined {
  return pack === MOTION_STAMP_PACK && Object.hasOwn(motionStampIds, stamp)
    ? motionStampIds[stamp as keyof typeof motionStampIds] : undefined;
}

export const animatedStampMotion = (id: string) => id === '2764' ? 'lottie' as const : 'webp' as const;
