'use client';

import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import { Clock, MagnifyingGlass, X } from '@phosphor-icons/react';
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
  /** Height of the scrolling grid. */
  height?: number;
  onSelect: (entry: EmojiManifestEntry) => void;
}

type PickerRow =
  | { type: 'header'; category: string; key: string }
  | { type: 'emojis'; items: EmojiManifestEntry[]; key: string };

/** Canonical id -> [display name, shortcode, ...keywords], built from Unicode CLDR. */
type Names = Record<string, string[]>;

const RECENT = 'Recently used';
const RECENTS_KEY = 'pulse-emoji-recents';
const RECENTS_MAX = 24;

/** Tabs follow WhatsApp's order. The bare skin-tone swatches sit with People & Body. */
const TABS: { category: string; icon: string; label: string }[] = [
  { category: 'Smileys & Emotion', icon: '1f600', label: 'Smileys' },
  { category: 'People & Body', icon: '1f44b', label: 'People' },
  { category: 'Animals & Nature', icon: '1f436', label: 'Animals' },
  { category: 'Food & Drink', icon: '1f354', label: 'Food' },
  { category: 'Activities', icon: '26bd', label: 'Activities' },
  { category: 'Travel & Places', icon: '1f697', label: 'Travel' },
  { category: 'Objects', icon: '1f4a1', label: 'Objects' },
  { category: 'Symbols', icon: '2764', label: 'Symbols' },
  { category: 'Flags', icon: '1f3c1', label: 'Flags' },
];
const sectionOf = (entry: EmojiManifestEntry) => (entry.category === 'Component' ? 'People & Body' : entry.category);

const normalise = (text: string) => text.toLowerCase().replace(/[:_\-,.!']/g, ' ').split(/\s+/).filter(Boolean);

/**
 * Every query token must match some word of the emoji, best as a whole word, then a prefix, then
 * a substring. Exact names come first, then whole-word matches, shortest names first.
 */
function searchEmoji(query: string, list: EmojiManifestEntry[], names: Names): EmojiManifestEntry[] {
  const tokens = normalise(query);
  if (!tokens.length) return [];
  const phrase = tokens.join(' ');
  const ranked: [rank: number, strength: number, brevity: number, at: number, entry: EmojiManifestEntry][] = [];
  list.forEach((entry, at) => {
    const words = names[entry.id];
    if (!words) return;
    let strength = 3;
    for (const token of tokens) {
      let hit = 0;
      for (const word of words) {
        if (word === token) { hit = 3; break; }
        if (word.startsWith(token)) hit = Math.max(hit, 2);
        else if (word.includes(token)) hit = Math.max(hit, 1);
      }
      if (!hit) return;
      strength = Math.min(strength, hit);
    }
    // The name's relation to the query decides: exact, ends with it, starts with it, contains it.
    // Only then whole-word keywords, then partial matches. Ties go to shorter names ("fire"
    // before "fire engine"), then roster order.
    const name = words[0];
    // English names put the thing itself last: "red heart" is a heart, "heart decoration" is a decoration.
    const rank = name === phrase ? 0 : name.endsWith(phrase) ? 1 : name.startsWith(phrase) ? 2 : name.includes(phrase) ? 3 : strength === 3 ? 4 : 5;
    ranked.push([rank, strength, -name.split(' ').length, at, entry]);
  });
  return ranked.sort((a, b) => a[0] - b[0] || b[1] - a[1] || b[2] - a[2] || a[3] - b[3]).map(([, , , , entry]) => entry);
}

function readRecents(): string[] {
  try {
    const stored = JSON.parse(localStorage.getItem(RECENTS_KEY) ?? '[]');
    return Array.isArray(stored) ? stored.filter((id): id is string => typeof id === 'string').slice(0, RECENTS_MAX) : [];
  } catch { return []; }
}

/**
 * Virtualized emoji grid in the WhatsApp manner: search on top, a tab per category that follows
 * scrolling, recently used, then the categories. Rendering is pure CSS sprites (background-position
 * into the 2048x2048 WebP atlases), so the grid itself never animates.
 */
export function EmojiPicker({
  entries,
  atlasMap: atlasMapProp,
  atlasBaseUrl = '/assets/atlases',
  manifestUrl,
  columns = 8,
  displaySize = 36,
  showCategories = true,
  height = 360,
  onSelect,
}: EmojiPickerProps) {
  const parentRef = useRef<HTMLDivElement | null>(null);
  const [fetchedMap, setFetchedMap] = useState<AtlasMap | null>(null);
  const [fetchedEntries, setFetchedEntries] = useState<EmojiManifestEntry[] | null>(null);
  const [loadError, setLoadError] = useState(false);
  const [names, setNames] = useState<Names | null>(null);
  const [query, setQuery] = useState('');
  const [scrollTop, setScrollTop] = useState(0);
  const [recents, setRecents] = useState<string[]>(() => readRecents());

  // The name index is a few hundred KB. It loads only when the emoji tab is opened.
  useEffect(() => {
    let cancelled = false;
    import('./names.json')
      .then((module: { default: Names }) => { if (!cancelled) setNames(module.default); })
      .catch(() => { if (!cancelled) setNames({}); });
    return () => { cancelled = true; };
  }, []);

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
  // The grid follows WhatsApp's category order, whatever order the manifest lists them in.
  const list = useMemo(() => {
    const source = entries ?? fetchedEntries;
    if (!source) return source;
    const rankOf = (entry: EmojiManifestEntry) => { const at = TABS.findIndex(({ category }) => category === sectionOf(entry)); return at < 0 ? TABS.length : at; };
    return source.map((entry, at) => [rankOf(entry), at, entry] as const).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(([, , entry]) => entry);
  }, [entries, fetchedEntries]);

  const results = useMemo(() => (query.trim() && list && names ? searchEmoji(query, list, names) : []), [query, list, names]);
  const searching = query.trim().length > 0;

  const rows = useMemo<PickerRow[]>(() => {
    if (!list) return [];
    if (searching) {
      const out: PickerRow[] = [{ type: 'header', category: `${results.length} result${results.length === 1 ? '' : 's'}`, key: 'results' }];
      for (let i = 0; i < results.length; i += columns) out.push({ type: 'emojis', items: results.slice(i, i + columns), key: `hit-${i}` });
      return out;
    }
    const out: PickerRow[] = [];
    let currentCategory: string | null = null;
    let buffer: EmojiManifestEntry[] = [];
    const flush = () => {
      if (buffer.length) out.push({ type: 'emojis', items: buffer, key: `row-${out.length}` });
      buffer = [];
    };
    const recent = recents.filter((id) => atlasMap?.map[id]).map((id) => list.find((entry) => entry.id === id)).filter((entry): entry is EmojiManifestEntry => !!entry);
    if (showCategories && recent.length) {
      out.push({ type: 'header', category: RECENT, key: 'cat-recent' });
      for (let i = 0; i < recent.length; i += columns) out.push({ type: 'emojis', items: recent.slice(i, i + columns), key: `recent-${i}` });
    }
    for (const entry of list) {
      const category = sectionOf(entry);
      if (showCategories && category !== currentCategory) {
        flush();
        currentCategory = category;
        out.push({ type: 'header', category, key: `cat-${category}` });
      }
      buffer.push(entry);
      if (buffer.length >= columns) flush();
    }
    flush();
    return out;
  }, [list, columns, showCategories, searching, results, recents, atlasMap]);

  const rowVirtualizer = useVirtualizer({
    count: rows.length,
    getScrollElement: () => parentRef.current,
    estimateSize: (index) => (rows[index]?.type === 'header' ? 30 : displaySize + 10),
    overscan: 6,
  });

  const sizeOf = (row: PickerRow) => (row.type === 'header' ? 30 : displaySize + 10);

  // Rows have fixed heights, so offsets are exact. This also drives the highlighted tab: it is
  // the section of the first emoji on screen, which avoids fighting the scroll position.
  const offsetOf = (index: number) => rows.slice(0, index).reduce((total, row) => total + sizeOf(row), 0);
  const active = useMemo(() => {
    if (searching || !showCategories) return null;
    const top = scrollTop + 4;
    let offset = 0;
    let section: string | null = null;
    for (const row of rows) {
      if (offset > top) break;
      if (row.type === 'header') section = row.category;
      else if (offset + sizeOf(row) > top) return section;
      offset += sizeOf(row);
    }
    return section;
  }, [rows, scrollTop, searching, showCategories, displaySize]);

  const jumpTo = (category: string | null) => {
    const index = category ? rows.findIndex((row) => row.type === 'header' && row.category === category) : 0;
    if (index >= 0) rowVirtualizer.scrollToOffset(offsetOf(index));
  };

  const select = useCallback((entry: EmojiManifestEntry) => {
    setRecents((previous) => {
      const next = [entry.id, ...previous.filter((id) => id !== entry.id)].slice(0, RECENTS_MAX);
      try { localStorage.setItem(RECENTS_KEY, JSON.stringify(next)); } catch { /* storage is optional */ }
      return next;
    });
    onSelect(entry);
  }, [onSelect]);

  const tab = (category: string, label: string, icon: React.ReactNode, onClick: () => void) => {
    const coords = typeof icon === 'string' ? atlasMap?.map[icon] : undefined;
    const scale = atlasMap ? 20 / atlasMap.cellSize : 0;
    const selected = !searching && active === category;
    return (
      <button
        key={category}
        type="button"
        title={label}
        aria-label={label}
        aria-pressed={selected}
        onClick={onClick}
        className={`flex h-7 min-w-8 flex-1 items-center justify-center rounded-xl transition-colors ${
          selected ? 'bg-zinc-200 dark:bg-zinc-700' : 'hover:bg-zinc-100 dark:hover:bg-zinc-800'
        }`}
      >
        {icon && !coords ? icon : null}
        {coords && atlasMap ? (
          <span
            aria-hidden="true"
            style={{
              width: 20, height: 20, display: 'inline-block',
              backgroundImage: `url(${atlasBaseUrl}/atlas-${coords.atlas}.webp)`,
              backgroundSize: `${atlasMap.atlasDim * scale}px ${atlasMap.atlasDim * scale}px`,
              backgroundPosition: `-${coords.x * scale}px -${coords.y * scale}px`,
              backgroundRepeat: 'no-repeat',
            }}
          />
        ) : null}
      </button>
    );
  };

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
  const nameOf = (entry: EmojiManifestEntry) => names?.[entry.id]?.[0];

  return (
    <div>
      <label className="mb-2 flex h-9 items-center gap-2 rounded-xl bg-zinc-100 px-3 dark:bg-zinc-800">
        <MagnifyingGlass className="size-4 shrink-0 text-zinc-400" aria-hidden />
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && results[0]) { event.preventDefault(); select(results[0]); }
            if (event.key === 'Escape') setQuery('');
          }}
          placeholder="Search emoji"
          aria-label="Search emoji"
          autoComplete="off"
          spellCheck={false}
          className="h-full min-w-0 flex-1 bg-transparent text-sm text-zinc-800 outline-none placeholder:text-zinc-400 dark:text-zinc-100 [&::-webkit-search-cancel-button]:hidden"
        />
        {query ? (
          <button type="button" aria-label="Clear search" onClick={() => setQuery('')} className="text-zinc-400 hover:text-zinc-600">
            <X className="size-4" aria-hidden />
          </button>
        ) : null}
      </label>

      {showCategories ? (
        <div className="mb-2 flex h-9 items-center gap-1 rounded-2xl bg-zinc-100 p-1 dark:bg-zinc-800" role="tablist" aria-label="Emoji categories">
          {tab(RECENT, 'Recently used', <Clock className="size-4 text-zinc-500" aria-hidden />, () => jumpTo(null))}
          {TABS.map(({ category, icon, label }) =>
            tab(category, label, (list?.some((entry) => sectionOf(entry) === category) ? icon : null), () => jumpTo(category)))}
        </div>
      ) : null}

      <div
        ref={parentRef}
        data-testid="emoji-picker"
        onScroll={(event) => setScrollTop(event.currentTarget.scrollTop)}
        style={{ height, overflowY: 'auto', padding: 8, contain: 'strict' }}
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
                  const name = nameOf(entry);
                  return (
                    <button
                      key={entry.id}
                      type="button"
                      title={name ?? entry.char}
                      aria-label={name ? `${name} ${entry.char}` : entry.char}
                      onClick={() => select(entry)}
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
        {searching && !results.length && names ? (
          <p className="py-8 text-center text-sm text-zinc-400">No emoji match “{query.trim()}”</p>
        ) : null}
      </div>
    </div>
  );
}
