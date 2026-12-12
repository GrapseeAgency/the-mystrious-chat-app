'use client'
import { useEffect, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react'
import { birds, flock, type Bird } from './catalog'

function Stage({ bird }: { bird: Bird }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const controls = useRef<{ pause: () => void; replay: () => void } | null>(
    null,
  )
  const [state, status] = useState('loading')

  useEffect(() => {
    const el = canvas.current!
    const controller = new AbortController()
    let started = false
    let visible = false
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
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
    observer.observe(el)
    return () => {
      observer.disconnect()
      controller.abort()
      controls.current = null
    }
  }, [bird])
  return (
    <div
      className="relative aspect-[16/10] overflow-hidden rounded-xl bg-[#142e2b]"
      style={{
        backgroundImage:
          'radial-gradient(circle at 8% 28%, #fffac73d 0 4%, transparent 6%),radial-gradient(circle at 18% 12%, #fffbd84d 0 6%, transparent 9%),radial-gradient(circle at 84% 29%, #c6edba26 0 7%,transparent 10%),radial-gradient(circle at 93% 15%,#e5ffc729 0 5%,transparent 8%),radial-gradient(ellipse at 20% 0%, #b2ba86, transparent 55%), radial-gradient(ellipse at 90% 50%, #547861, transparent 60%),linear-gradient(135deg,#385942,#102324)',
      }}
    >
      {state === 'error' && (
        <div
          role="img"
          aria-label={bird.name}
          className="absolute inset-0 bg-cover"
          style={{ backgroundImage: 'url(/birds/' + bird.slug + '.webp)' }}
        />
      )}
      <canvas
        hidden={state === 'error'}
        ref={canvas}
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
          <div className="absolute bottom-2 right-2 flex rounded-full bg-black/45 text-white">
            <button
              className="grid size-11 place-items-center"
              aria-label={state === 'paused' ? 'Play' : 'Pause'}
              onClick={() => controls.current?.pause()}
            >
              {state === 'paused' ? <Play size={17} /> : <Pause size={17} />}
            </button>
            <button
              className="grid size-11 place-items-center"
              aria-label="Replay flight"
              onClick={() => controls.current?.replay()}
            >
              <RotateCcw size={17} />
            </button>
          </div>
        )
      )}
    </div>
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
      <Stage key={bird.slug} bird={bird} />
      <div className="mt-2 flex items-center justify-between">
        <button
          aria-label="Previous bird"
          className="grid size-11 shrink-0 place-items-center"
          onClick={() => select((index + birds.length - 1) % birds.length)}
        >
          <ChevronLeft size={19} />
        </button>
        <label className="relative text-center">
          <span className="block text-sm font-medium">{bird.name}</span>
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
          aria-label="Next bird"
          className="grid size-11 shrink-0 place-items-center"
          onClick={() => select((index + 1) % birds.length)}
        >
          <ChevronRight size={19} />
        </button>
      </div>
    </section>
  )
}
