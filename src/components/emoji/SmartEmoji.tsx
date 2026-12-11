'use client';

import React, { useEffect, useId, useState, useSyncExternalStore } from 'react';
import { useReducedMotion } from 'framer-motion';
import { useRive } from '@rive-app/react-canvas';
import { LottieAnimation } from './LottieAnimation';
import {
  claimPoolSlot,
  getPoolVersion,
  poolHas,
  releasePoolSlot,
  subscribeToPool,
} from './animation-pool';
import type { MotionKind } from './types';

export type { MotionKind };

interface SmartEmojiProps {
  /** Canonical emoji id (normalized lowercase hex, `-`-joined). */
  id: string;
  alt: string;
  size?: number;
  /** Animation backend to swap to; `'static'` (default) never animates. */
  motion?: MotionKind;
  /** Animate immediately (standalone sent emoji / reaction). */
  standalone?: boolean;
  /** Animate while a reaction burst is active on this emoji. */
  reactionActive?: boolean;
  assetBaseUrl?: string;
  /** Rendered when the WebP/WebM asset is missing (404) — e.g. the caller's original vector glyph. */
  fallback?: React.ReactNode;
  onBurst?: (rect: DOMRect, id: string) => void;
}

function RiveEmoji({ src, size }: { src: string; size: number }) {
  const { RiveComponent } = useRive({ src, autoplay: true });
  return <RiveComponent style={{ width: size, height: size }} />;
}

/**
 * Static WebP by default; swaps to Lottie (lottie-web), Rive, Animated WebP
 * or WebM on hover / reaction / standalone send, gated by the shared LRU
 * animation pool (max 12 active ids — see `animation-pool.ts`).
 *
 * Asset layout under `assetBaseUrl` (default `/assets`):
 *   webp-128/<id>.webp · motion/webp/<id>.webp · motion/webm/<id>.webm
 *   lottie/<id>.json   · rive/<id>.riv
 *
 * Electron note: Rive compiles WASM at runtime — a Content Security Policy
 * must include `script-src 'self' 'wasm-unsafe-eval'` (plus your `app://`
 * origin in img-src/media-src/connect-src) or Rive will silently fail.
 * See docs/emoji-pipeline.md. There is no Electron shell in this repo yet.
 */
export function SmartEmoji({
  id,
  alt,
  size = 48,
  motion = 'static',
  standalone = false,
  reactionActive = false,
  assetBaseUrl = '/assets',
  fallback,
  onBurst,
}: SmartEmojiProps) {
  const [hovered, setHovered] = useState(false);
  const [lottieAsset, setLottieAsset] = useState<{ src: string; data: object } | null>(null);
  const [failedSource, setFailedSource] = useState<string | null>(null);
  const instance = useId();
  const slot = `${instance}:${id}`;
  const reducedMotion = useReducedMotion();

  useSyncExternalStore(subscribeToPool, getPoolVersion, () => 0);
  const wantsAnimate = !reducedMotion && motion !== 'static' && (standalone || reactionActive || hovered);

  useEffect(() => {
    if (!wantsAnimate) return;
    claimPoolSlot(slot);
    return () => releasePoolSlot(slot);
  }, [wantsAnimate, slot]);

  const granted = wantsAnimate && poolHas(slot);
  const lottieSource = `${assetBaseUrl}/lottie/${id}.json`;

  useEffect(() => {
    if (!granted || motion !== 'lottie') return;
    const request = new AbortController();
    void fetch(lottieSource, { signal: request.signal })
      .then(r => r.ok ? r.json() : null)
      .then(data => {
        if (!request.signal.aborted && data && typeof data === 'object') setLottieAsset({ src: lottieSource, data });
      })
      .catch(() => {});
    return () => request.abort();
  }, [granted, motion, lottieSource]);

  const handleClick = (e: React.MouseEvent<HTMLSpanElement>) => {
    if (onBurst) onBurst(e.currentTarget.getBoundingClientRect(), id);
  };

  const still = `${assetBaseUrl}/webp-128/${id}.webp`;
  const webp = `${assetBaseUrl}/motion/webp/${id}.webp`;
  const webm = `${assetBaseUrl}/motion/webm/${id}.webm`;
  const fallbackNode = fallback ?? <span aria-hidden style={{ width: '70%', height: '70%', border: '1px solid currentColor', borderRadius: '24%', opacity: .55 }} />;
  const img = (src: string) =>
    failedSource === still ? fallbackNode : (
      <img
        src={src}
        alt=""
        width={size}
        height={size}
        loading="lazy"
        draggable={false}
        onError={() => setFailedSource(src)}
      />
    );

  return (
    <span
      role="img"
      aria-label={alt}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      onClick={handleClick}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: size,
        height: size,
        cursor: onBurst ? 'pointer' : 'default',
        verticalAlign: 'middle',
        flexShrink: 0,
      }}
    >
      {granted && motion === 'lottie' && lottieAsset?.src === lottieSource ? (
        <LottieAnimation animationData={lottieAsset.data} size={size} />
      ) : granted && motion === 'rive' ? (
        <RiveEmoji src={`${assetBaseUrl}/rive/${id}.riv`} size={size} />
      ) : granted && motion === 'webm' && failedSource !== webm ? (
          <video
            src={webm}
            autoPlay
            loop
            muted
            playsInline
            onError={() => setFailedSource(webm)}
            style={{ width: size, height: size, pointerEvents: 'none' }}
          />
      ) : granted && motion === 'webp' && failedSource !== webp ? (
        img(webp)
      ) : (
        img(still)
      )}
    </span>
  );
}
