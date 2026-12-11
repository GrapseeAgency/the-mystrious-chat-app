/** Shared types for the Anuxeve Unicode emoji engine. */

export interface EmojiManifestEntry {
  /** Normalized lowercase hex codepoints, `-`-joined (e.g. `1f600`, `1f469-200d-1f4bb`). */
  id: string;
  char: string;
  category: string;
  tier: number;
  kind?: 'standalone' | 'skin-tone' | 'zwj' | 'skin-tone-zwj';
  hasSkinTone?: boolean;
  isZWJ?: boolean;
  /** Back-compat alias used by zip-era manifests. */
  isZwj?: boolean;
}

export interface AtlasMap {
  cellSize: number;
  atlasDim: number;
  map: Record<string, { atlas: number; x: number; y: number; size: number }>;
}

export type MotionKind = 'static' | 'lottie' | 'rive' | 'webp' | 'webm';
