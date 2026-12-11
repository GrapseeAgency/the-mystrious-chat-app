export { EmojiPicker } from './EmojiPicker';
export { SmartEmoji } from './SmartEmoji';
export { ReactionBurstOverlay, fireReactionBurst, fireReactionBurstAtElement } from './ReactionBurstOverlay';
export { REACTION_EMOJI_IDS, canonicalEmojiId, emojiIdForReaction } from './emoji-ids';
export type { ReactionBurstHandle } from './ReactionBurstOverlay';
export { LottieAnimation } from './LottieAnimation';
export {
  MAX_ACTIVE_ANIMATIONS,
  activeAnimationCount,
  claimPoolSlot,
  poolHas,
  releasePoolSlot,
} from './animation-pool';
export type { AtlasMap, EmojiManifestEntry, MotionKind } from './types';
