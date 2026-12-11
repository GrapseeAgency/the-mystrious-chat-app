'use client';

import React, { useEffect, useImperativeHandle, useRef } from 'react';

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  life: number;
  decay: number;
  color: string;
}

export interface ReactionBurstHandle {
  triggerAt: (x: number, y: number, palette?: string[]) => void;
}

const DEFAULT_PALETTE = ['#FFBE2E', '#FF6B6B', '#3186FF', '#50E389', '#FFA6D7'];

export const REACTION_BURST_EVENT = 'anuxeve:reaction-burst';

/** Fire a burst from anywhere (overlay must be mounted, e.g. root layout). */
export function fireReactionBurst(x: number, y: number, palette?: string[]): void {
  if (typeof window === 'undefined') return;
  window.dispatchEvent(new CustomEvent(REACTION_BURST_EVENT, { detail: { x, y, palette } }));
}

/** Fire a burst from an element's top-center (one synchronous rect read). */
export function fireReactionBurstAtElement(el: Element | null, palette?: string[]): void {
  if (!el || typeof window === 'undefined') return;
  const r = el.getBoundingClientRect();
  if (r.width === 0 && r.height === 0) return;
  fireReactionBurst(r.left + r.width / 2, r.top + r.height / 2, palette);
}

/**
 * Full-window `pointer-events-none` Canvas2D layer for 60 fps tap-burst
 * particles. Mount once at the app root; fire via ref:
 *   handleRef.current?.triggerAt(rect.left + rect.width / 2, rect.top, palette)
 * Respects `prefers-reduced-motion` (no-op) and caps DPR at 2.
 */
export const ReactionBurstOverlay = React.forwardRef<ReactionBurstHandle>(function ReactionBurstOverlay(_, ref) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const particlesRef = useRef<Particle[]>([]);
  const rafRef = useRef<number | null>(null);
  const burstRef = useRef<(x: number, y: number, palette?: string[]) => void>(() => {});

  // Listen for fireReactionBurst() calls from anywhere in the app.
  useEffect(() => {
    const onBurst = (e: Event) => {
      const d = (e as CustomEvent<{ x: number; y: number; palette?: string[] }>).detail;
      if (d && typeof d.x === 'number' && typeof d.y === 'number') burstRef.current(d.x, d.y, d.palette);
    };
    window.addEventListener(REACTION_BURST_EVENT, onBurst);
    return () => window.removeEventListener(REACTION_BURST_EVENT, onBurst);
  }, []);

  useEffect(() => {
    const syncSize = () => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(window.innerWidth * dpr);
      canvas.height = Math.floor(window.innerHeight * dpr);
      const ctx = canvas.getContext('2d');
      if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    syncSize();
    window.addEventListener('resize', syncSize);
    return () => {
      window.removeEventListener('resize', syncSize);
      if (rafRef.current !== null) cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
      particlesRef.current = [];
    };
  }, []);

  const burst = (x: number, y: number, palette: string[] = DEFAULT_PALETTE) => {
      if (typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      for (let i = 0; i < 28; i++) {
        const angle = (Math.PI * 2 * i) / 28 + (Math.random() - 0.5) * 0.3;
        const speed = 2.5 + Math.random() * 5.2;
        particlesRef.current.push({
          x, y,
          vx: Math.cos(angle) * speed,
          vy: Math.sin(angle) * speed - 1.8,
          size: 3 + Math.random() * 4.5,
          life: 1,
          decay: 0.018 + Math.random() * 0.015,
          color: palette[i % palette.length],
        });
      }
      if (rafRef.current === null) {
        const tick = () => {
          const canvas = canvasRef.current;
          const ctx = canvas?.getContext('2d');
          if (!canvas || !ctx) {
            rafRef.current = null;
            return;
          }
          ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
          particlesRef.current = particlesRef.current.filter((p) => p.life > 0);
          for (const p of particlesRef.current) {
            p.x += p.vx;
            p.y += p.vy;
            p.vy += 0.16;
            p.life -= p.decay;
            if (p.life <= 0) continue; // arc() throws on negative radius
            ctx.globalAlpha = Math.max(0, p.life);
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, Math.max(0.01, p.size * p.life), 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.globalAlpha = 1;
          if (particlesRef.current.length > 0) {
            rafRef.current = requestAnimationFrame(tick);
          } else {
            rafRef.current = null;
            ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);
          }
        };
        rafRef.current = requestAnimationFrame(tick);
      }
  };
  useEffect(() => {
    burstRef.current = burst;
  });
  useImperativeHandle(ref, () => ({ triggerAt: burst }));

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      style={{
        position: 'fixed', inset: 0, width: '100vw', height: '100vh',
        pointerEvents: 'none', zIndex: 9999,
      }}
    />
  );
});
