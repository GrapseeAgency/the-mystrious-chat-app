'use client';

import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import { VECTOR_RENDERER } from './pack';
import type { AtlasMap, EmojiManifestEntry } from './types';

export type { AtlasMap, EmojiManifestEntry };

interface EmojiPickerProps {
  /** Manifest entries to show. Caller passes `assets/emoji-manifest.json` entries (imported or fetched). */
  entries?: EmojiManifestEntry[];
  /** Atlas map; fetched from `<atlasBaseUrl>/atlas-map.json` when omitted. */
  atlasMap?: AtlasMap;
  atlasBaseUrl?: string;
  /** Manifest URL fetched when `entries` is omitted (default: sibling of the atlases dir). */
  manifestUrl?: string;
  columns?: number;
  displaySize?: number;
  showCategories?: boolean;
  onSelect: (entry: EmojiManifestEntry) => void;
}

type PickerRow =
  | { type: 'header'; category: string; key: string }
  | { type: 'emojis'; items: EmojiManifestEntry[]; key: string };

/**
 * Virtualized 60 fps emoji grid. Rendering is pure CSS sprites
 * (background-position into the 2048x2048 WebP atlases) — zero
 * Lottie/WebM/Rive inside the scroll grid.
 */
export function EmojiPicker({
  entries,
  atlasMap: atlasMapProp,
  atlasBaseUrl = '/assets/atlases',
  manifestUrl,
  columns = 8,
  displaySize = 36,
  showCategories = true,
  onSelect,
}: EmojiPickerProps) {
  const parentRef = useRef<HTMLDivElement | null>(null);
  const [fetchedMap, setFetchedMap] = useState<AtlasMap | null>(null);
  const [fetchedEntries, setFetchedEntries] = useState<EmojiManifestEntry[] | null>(null);
  const [loadError, setLoadError] = useState(false);

  const effectiveManifestUrl = manifestUrl ?? `${atlasBaseUrl.replace(/\/atlases$/, '')}/emoji-manifest.json`;
  useEffect(() => {
    if (entries) return;
    let cancelled = false;
    fetch(effectiveManifestUrl)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`emoji-manifest ${r.status}`))))
      .then((json) => {
        if (json.renderer !== VECTOR_RENDERER || !Array.isArray(json.entries)) throw new Error('Unverified emoji artwork');
        if (!cancelled) setFetchedEntries(json.entries);
      })
      .catch(() => {
        if (!cancelled) setLoadError(true);
      });
    return () => {
      cancelled = true;
    };
  }, [entries, effectiveManifestUrl]);

  useEffect(() => {
    if (atlasMapProp) return;
    let cancelled = false;
    fetch(`${atlasBaseUrl}/atlas-map.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`atlas-map ${r.status}`))))
      .then((json) => {
        if (json.renderer !== VECTOR_RENDERER) throw new Error('Unverified sprite atlas');
        if (!cancelled) setFetchedMap(json as AtlasMap);
      })
      .catch(() => {
        if (!cancelled) setLoadError(true);
      });
    return () => {
      cancelled = true;
    };
  }, [atlasMapProp, atlasBaseUrl]);

  const atlasMap = atlasMapProp ?? fetchedMap;

  const rows = useMemo<PickerRow[]>(() => {
    const list = entries ?? fetchedEntries;
    if (!list) return [];
    const out: PickerRow[] = [];
    let currentCategory: string | null = null;
    let buffer: EmojiManifestEntry[] = [];
    const flush = () => {
      if (buffer.length) out.push({ type: 'emojis', items: buffer, key: `row-${out.length}` });
      buffer = [];
    };
    for (const entry of list) {
      if (showCategories && entry.category !== currentCategory) {
        flush();
        currentCategory = entry.category;
        out.push({ type: 'header', category: entry.category, key: `cat-${entry.category}` });
      }
      buffer.push(entry);
      if (buffer.length >= columns) flush();
    }
    flush();
    return out;
  }, [entries, fetchedEntries, columns, showCategories]);

  const rowVirtualizer = useVirtualizer({
    count: rows.length,
    getScrollElement: () => parentRef.current,
    estimateSize: (index) => (rows[index]?.type === 'header' ? 30 : displaySize + 10),
    overscan: 6,
  });

  if (!entries && !fetchedEntries) {
    return (
      <div style={{ padding: 16, fontSize: 13 }}>
        {loadError ? 'Failed to load emoji manifest.' : 'Loading emoji…'}
      </div>
    );
  }
  if (!atlasMap) {
    return (
      <div style={{ padding: 16, fontSize: 13 }}>
        {loadError ? 'Failed to load emoji atlas map.' : 'Loading emoji…'}
      </div>
    );
  }

  const scale = displaySize / atlasMap.cellSize;
  const scaledAtlasSize = atlasMap.atlasDim * scale;

  return (
    <div
      ref={parentRef}
      data-testid="emoji-picker"
      style={{ height: 360, overflowY: 'auto', padding: 8, contain: 'strict' }}
    >
      <div style={{ height: rowVirtualizer.getTotalSize(), width: '100%', position: 'relative' }}>
        {rowVirtualizer.getVirtualItems().map((vRow) => {
          const row = rows[vRow.index];
          if (!row) return null;
          if (row.type === 'header') {
            return (
              <div
                key={row.key}
                style={{
                  position: 'absolute', top: 0, left: 0, width: '100%', height: vRow.size,
                  transform: `translateY(${vRow.start}px)`,
                  display: 'flex', alignItems: 'center',
                  fontSize: 12, fontWeight: 600, letterSpacing: 0.4, textTransform: 'uppercase', opacity: 0.65,
                }}
              >
                {row.category}
              </div>
            );
          }
          return (
            <div
              key={row.key}
              style={{
                position: 'absolute', top: 0, left: 0, width: '100%', height: vRow.size,
                transform: `translateY(${vRow.start}px)`,
                display: 'grid', gridTemplateColumns: `repeat(${columns}, 1fr)`, gap: 4,
              }}
            >
              {row.items.map((entry) => {
                const coords = atlasMap.map[entry.id];
                if (!coords) return null;
                return (
                  <button
                    key={entry.id}
                    type="button"
                    title={`Emoji ${entry.id}`}
                    aria-label={entry.char}
                    onClick={() => onSelect(entry)}
                    style={{
                      width: displaySize + 6, height: displaySize + 6,
                      border: 'none', borderRadius: 8, background: 'transparent',
                      cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
                      padding: 0, margin: '0 auto',
                    }}
                  >
                    <span
                      aria-hidden="true"
                      style={{
                        width: displaySize, height: displaySize, display: 'inline-block',
                        backgroundImage: `url(${atlasBaseUrl}/atlas-${coords.atlas}.webp)`,
                        backgroundSize: `${scaledAtlasSize}px ${scaledAtlasSize}px`,
                        backgroundPosition: `-${coords.x * scale}px -${coords.y * scale}px`,
                        backgroundRepeat: 'no-repeat',
                      }}
                    />
                  </button>
                );
              })}
            </div>
          );
        })}
      </div>
    </div>
  );
}
