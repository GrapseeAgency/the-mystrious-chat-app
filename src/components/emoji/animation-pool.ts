/**
 * LRU pool for live animated emojis (shared by every <SmartEmoji />).
 *
 * Only the most recent MAX_ACTIVE_ANIMATIONS claims play. Older claims
 * remain queued while their components still want to animate.
 */
export const MAX_ACTIVE_ANIMATIONS = 12;

const counts = new Map<string, number>();
let active = new Set<string>();
const listeners = new Set<() => void>();
let version = 0;

function notify() {
  const next = new Set([...counts.keys()].slice(-MAX_ACTIVE_ANIMATIONS));
  if (next.size === active.size && [...next].every(key => active.has(key))) return;
  active = next;
  version += 1;
  listeners.forEach((fn) => fn());
}

export function subscribeToPool(fn: () => void): () => void {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function getPoolVersion(): number {
  return version;
}

export function poolHas(id: string): boolean {
  return active.has(id);
}

export function activeAnimationCount(): number {
  return active.size;
}

/** Claim (or refresh) a slot for `id`. The newest claim gets a slot. */
export function claimPoolSlot(id: string): boolean {
  const count = counts.get(id) ?? 0;
  counts.delete(id);
  counts.set(id, count + 1);
  notify();
  return active.has(id);
}

/** Release one claim for `id` (component unmount / hover-out / static swap). */
export function releasePoolSlot(id: string): void {
  const existing = counts.get(id);
  if (existing === undefined) return;
  if (existing <= 1) {
    counts.delete(id);
  } else {
    counts.set(id, existing - 1);
  }
  notify();
}
