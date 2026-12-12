'use client'

import { useEffect, useRef, useState } from 'react'
import {
  ChevronLeft,
  ChevronRight,
  Pause,
  Play,
  RotateCcw,
  Volume2,
  Square,
  ZoomIn,
  ZoomOut,
  MapPin,
  ArrowUpRight,
} from 'lucide-react'
import { birds, flock, type Bird } from './catalog'
import { phrase, sampleRate } from './voices'
import type { mount } from './scene'

function Stage({ bird }: { bird: Bird }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const controls = useRef<Awaited<ReturnType<typeof mount>>>(null)
  const sound = useRef<AudioContext | null>(null)
  const [state, status] = useState('loading')
  const [voice, setVoice] = useState<'idle' | 'playing' | 'error'>('idle')
  const [close, setClose] = useState(false)

  function stop() {
    controls.current?.listen(null)
    const ctx = sound.current
    sound.current = null
    if (ctx) void ctx.close()
    setVoice('idle')
  }

  async function listen() {
    if (sound.current) {
      stop()
      return
    }
    try {
      const ctx = new AudioContext()
      sound.current = ctx
      setVoice('playing')
      await ctx.resume()
      if (sound.current !== ctx) return
      const { samples, gape } = phrase(bird.slug)
      const buffer = ctx.createBuffer(1, samples.length, sampleRate)
      buffer.getChannelData(0).set(samples)
      const source = ctx.createBufferSource()
      source.buffer = buffer
      source.connect(ctx.destination)
      const start =
        ctx.currentTime + 0.055 + (controls.current?.secondsToPerch() ?? 0)
      source.onended = () => {
        if (sound.current === ctx) stop()
      }
      controls.current?.listen(() => gape(ctx.currentTime - start))
      source.start(start)
    } catch {
      stop()
      setVoice('error')
    }
  }

  useEffect(() => {
    const el = canvas.current!
    const controller = new AbortController()
    let visible = false,
      started = false
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
      if (!visible && sound.current) stop()
      if (!visible || started) return
      started = true
      import('./scene')
        .then(({ mount }) =>
          mount(el, bird, controller.signal, () => visible, status),
        )
        .then((player) => {
          if (!controller.signal.aborted) controls.current = player
        })
        .catch(() => {
          if (!controller.signal.aborted) status('error')
        })
    })
    observer.observe(el.parentElement!)
    document.addEventListener(
      'visibilitychange',
      () => {
        if (document.hidden && sound.current) stop()
      },
      { signal: controller.signal },
    )
    return () => {
      observer.disconnect()
      controller.abort()
      controls.current = null
      const ctx = sound.current
      sound.current = null
      if (ctx) void ctx.close()
    }
  }, [bird])
  return (
    <>
      <div
        className="relative aspect-[16/10] overflow-hidden rounded-xl bg-[#203e31] bg-cover"
        style={{
          backgroundImage:
            'linear-gradient(140deg, #0e1b1922, #08181569),url(/birds/habitats/' +
            bird.guide.habitat +
            '.webp)',
        }}
      >
        {state === 'error' && (
          <div
            role="img"
            aria-label={bird.name}
            className="absolute inset-0 bg-cover"
            style={{
              backgroundImage:
                'url(/birds/' + bird.slug + '.webp?v=' + bird.revision + ')',
            }}
          />
        )}
        <canvas
          ref={canvas}
          hidden={state === 'error'}
          className="absolute inset-0 h-full w-full"
          role="img"
          aria-label={bird.name + ' on a woodland perch'}
        />
        {state === 'loading' && (
          <span
            role="status"
            className="absolute inset-0 grid place-items-center text-sm text-white"
          >
            Loading {bird.name}…
          </span>
        )}
        {state === 'error' ? (
          <span className="absolute bottom-2 left-3 rounded-full bg-black/45 px-2 py-1 text-xs text-white">
            Still view
          </span>
        ) : (
          state !== 'loading' && (
            <div className="absolute inset-x-2 bottom-2 flex justify-between text-white">
              <button
                type="button"
                aria-label={close ? 'Full bird' : 'Close-up'}
                aria-pressed={close}
                className="grid size-11 place-items-center rounded-full bg-black/40 backdrop-blur-md"
                onClick={() => {
                  controls.current?.inspect(!close)
                  setClose(!close)
                }}
              >
                {close ? <ZoomOut size={18} /> : <ZoomIn size={18} />}
              </button>
              <div className="flex rounded-full bg-black/40 backdrop-blur-md">
                <button
                  type="button"
                  className="grid size-11 place-items-center"
                  aria-label={state === 'paused' ? 'Play' : 'Pause'}
                  onClick={() => {
                    stop()
                    controls.current?.pause()
                  }}
                >
                  {state === 'paused' ? (
                    <Play size={17} />
                  ) : (
                    <Pause size={17} />
                  )}
                </button>
                <button
                  type="button"
                  className="grid size-11 place-items-center"
                  aria-label="Replay flight"
                  onClick={() => {
                    stop()
                    setClose(false)
                    controls.current?.replay()
                  }}
                >
                  <RotateCcw size={17} />
                </button>
              </div>
            </div>
          )
        )}
      </div>
      <div className="mt-3 flex items-center gap-3">
        <button
          type="button"
          aria-label={voice === 'playing' ? 'Stop call' : 'Play simulated call'}
          className="grid size-11 shrink-0 place-items-center rounded-full bg-emerald-900 text-white dark:bg-emerald-200 dark:text-emerald-950"
          disabled={state === 'loading'}
          onClick={listen}
        >
          {voice === 'playing' ? (
            <Square size={15} fill="currentColor" />
          ) : (
            <Volume2 size={19} />
          )}
        </button>
        <div className="text-xs leading-5">
          <span className="block font-medium">{bird.guide.voice}</span>
          <span className="opacity-70" role="status">
            {voice === 'error'
              ? 'Audio unavailable'
              : voice === 'playing'
                ? 'Playing simulated call'
                : 'Simulated call'}
          </span>
        </div>
      </div>
    </>
  )
}

export function ProfileBirds() {
  const [index, select] = useState(0)
  const bird = birds[index]
  return (
    <section
      aria-label="Profile birds"
      className="mx-5 mt-5 rounded-2xl border border-current/10 p-3"
    >
      <div className="mb-2 flex items-center justify-between">
        <h3 className="text-sm font-semibold">Birdwatching</h3>
        <span className="text-xs tabular-nums opacity-70">
          {index === flock.length
            ? 'Bonus study'
            : index + 1 + ' / ' + flock.length}
        </span>
      </div>
      <div className="mb-2 flex items-center justify-between">
        <button
          type="button"
          aria-label="Previous bird"
          className="grid size-11 shrink-0 place-items-center"
          onClick={() => select((index + birds.length - 1) % birds.length)}
        >
          <ChevronLeft size={19} />
        </button>
        <label className="relative text-center">
          <span className="block text-sm font-medium" aria-live="polite">
            {bird.name}
          </span>
          <i className="text-xs opacity-70">{bird.scientificName}</i>
          <select
            aria-label="Choose bird"
            className="absolute inset-0 h-full w-full cursor-pointer opacity-0 focus-visible:opacity-100"
            value={index}
            onChange={(e) => select(Number(e.target.value))}
          >
            {birds.map((b, i) => (
              <option key={b.slug} value={i}>
                {b.name}
              </option>
            ))}
          </select>
        </label>
        <button
          type="button"
          aria-label="Next bird"
          className="grid size-11 shrink-0 place-items-center"
          onClick={() => select((index + 1) % birds.length)}
        >
          <ChevronRight size={19} />
        </button>
      </div>
      <Stage key={bird.slug} bird={bird} />
      <details className="mt-3 border-t border-current/10 text-xs leading-5">
        <summary className="cursor-pointer pt-3 pb-1 font-medium">
          Field notes
        </summary>
        <p className="my-2 flex items-center gap-2">
          <MapPin size={15} className="shrink-0" />
          {bird.guide.range}
        </p>
        <p>{bird.guide.fieldMark}</p>
        <p className="mt-2">{bird.guide.ecology}</p>
        <div className="mt-2 flex flex-wrap gap-x-4">
          <a
            className="inline-flex items-center gap-1 py-2 underline"
            href={bird.ornithology}
            target="_blank"
            rel="noreferrer"
          >
            Species account
            <ArrowUpRight size={13} />
          </a>
          <a
            className="inline-flex items-center gap-1 py-2 underline"
            href={
              'https://xeno-canto.org/explore?query=' +
              encodeURIComponent(bird.scientificName)
            }
            target="_blank"
            rel="noreferrer"
          >
            Find field recordings
            <ArrowUpRight size={13} />
          </a>
        </div>
      </details>
    </section>
  )
}
