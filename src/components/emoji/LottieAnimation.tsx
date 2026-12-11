'use client';

import { useEffect, useRef } from 'react';
import lottie from 'lottie-web';

/**
 * Minimal React 19 wrapper around `lottie-web` (the `lottie-react` package
 * peers only React ≤18, so it cannot be used with this app's React 19).
 * Loads parsed animationData, destroys the animation on unmount.
 */
interface LottieAnimationProps {
  animationData: object;
  size?: number;
  loop?: boolean;
  autoplay?: boolean;
}

export function LottieAnimation({ animationData, size = 48, loop = true, autoplay = true }: LottieAnimationProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current || !animationData) return;
    const anim = lottie.loadAnimation({
      container: containerRef.current,
      renderer: 'svg',
      loop,
      autoplay,
      animationData: animationData as never,
    });
    return () => {
      anim.destroy();
    };
  }, [animationData, loop, autoplay]);

  return <div ref={containerRef} style={{ width: size, height: size }} aria-hidden="true" />;
}
