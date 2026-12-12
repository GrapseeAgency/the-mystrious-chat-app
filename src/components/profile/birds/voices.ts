// Short interpretive phrases, in seconds and Hz. These scores are hand
// authored for the viewer and aren't recordings or identification data.
type Note = [
  start: number,
  duration: number,
  onset: number,
  peak: number,
  end: number,
  texture?: number,
  tremolo?: number,
]
function trill(
  start: number,
  n: number,
  step: number,
  lo: number,
  hi: number,
  fall: number,
  rasp: number,
): Note[] {
  return Array.from({ length: n }, (_, i) => {
    const d = fall * i
    return [
      start + step * i,
      step * (0.67 + 0.09 * Math.sin(i * 2)),
      lo - d,
      hi - d,
      lo * 0.89 - d,
      rasp,
      20,
    ]
  })
}
const scores: Record<string, Note[]> = {
  ordinary: [
    [0.06, 0.11, 2410, 4740, 2400, 0.3],
    [0.51, 0.13, 2350, 4520, 2200, 0.28],
    [1.28, 0.108, 2620, 4820, 2170, 0.33],
  ],
  gouldian_finch: [
    [0.05, 0.175, 3350, 3870, 3300],
    [0.41, 0.18, 3260, 3920, 3340],
    [0.72, 0.12, 3590, 3980, 3560],
    [1.35, 0.21, 3120, 3750, 3290],
  ],
  iiwi: [
    [0.06, 0.22, 1810, 3850, 1620, 0.36, 37],
    [0.38, 0.115, 1740, 2310, 1350, 0.55, 58],
    [0.58, 0.29, 1610, 3100, 1780, 0.29, 43],
    [1.22, 0.18, 2620, 4010, 1680, 0.49, 31],
  ],
  black_robin: [
    [0.065, 0.09, 3180, 3670, 2940, 0.11],
    [0.32, 0.082, 3160, 3560, 2820, 0.13],
    [0.98, 0.1, 3290, 3640, 2710, 0.16],
    [1.21, 0.085, 3160, 3710, 2890, 0.13],
  ],
  hihi: [
    ...trill(0.06, 3, 0.106, 3260, 5460, 70, 0.65),
    [0.61, 0.16, 2440, 3630, 2090, 0.25, 31],
    ...trill(1.17, 4, 0.097, 3110, 5260, 20, 0.64),
  ],
  araripe_manakin: [
    [0.06, 0.265, 1440, 2770, 2490, 0.09, 17],
    [0.37, 0.109, 2510, 2830, 1740],
    [0.97, 0.27, 1520, 2860, 2450, 0.09, 15],
    [1.31, 0.14, 2320, 2620, 1610],
  ],
  golden_cheeked_warbler: [
    [0.055, 0.19, 4300, 5060, 4110, 0.58, 77],
    [0.37, 0.18, 4230, 4830, 4020, 0.64, 79],
    ...trill(0.64, 4, 0.087, 4090, 6010, 180, 0.28),
    [1.07, 0.16, 4200, 5480, 3110, 0.38, 43],
  ],
  mauritius_fody: [
    ...trill(0.08, 4, 0.093, 2700, 4400, 77, 0.35),
    [0.66, 0.11, 2470, 4080, 3020, 0.29, 31],
    ...trill(0.94, 5, 0.081, 3100, 4790, 121, 0.36),
  ],
  akiapolaau: [
    [0.06, 0.235, 2200, 3310, 3170, 0.13, 24],
    [0.34, 0.21, 3060, 3540, 2100, 0.16, 23],
    [0.79, 0.185, 2070, 3160, 2970],
    [1.07, 0.29, 2980, 3590, 1910, 0.17, 29],
  ],
  marvelous_spatuletail: [
    ...trill(0.05, 5, 0.071, 5530, 7830, 115, 0.34),
    ...trill(0.77, 3, 0.08, 5140, 7420, -120, 0.28),
    [1.32, 0.075, 5270, 7910, 5010, 0.32],
  ],
  palila: [
    [0.07, 0.28, 1850, 2560, 1910, 0.18, 17],
    [0.68, 0.26, 1910, 2690, 1770, 0.21, 21],
    [1.24, 0.24, 1860, 2630, 1930, 0.19, 17],
  ],
}
export const sampleRate = 44100
export function phrase(slug: string) {
  const notes = scores[slug]
  const samples = new Float32Array(
    Math.ceil((Math.max(...notes.map(([t, d]) => t + d)) + 0.28) * sampleRate),
  )
  let seed = 197
  const noise = () =>
    2 * ((seed = (seed * 16807) % 2147483647) / 2147483647) - 1
  const tau = Math.PI * 2
  for (const [start, duration, a, b, c, rough = 0.07, rate = 15] of notes) {
    const offset = Math.round(start * sampleRate)
    const amp = 0.165 + 0.04 * noise()
    let phase = 0,
      jitter = 0,
      air = 0
    for (let i = 0; i < duration * sampleRate; i++) {
      const t = i / sampleRate,
        x = t / duration
      const rise = x < 0.36,
        u = rise ? x / 0.36 : (x - 0.36) / 0.64
      const pitch =
        (rise ? a : b) + u * u * (3 - 2 * u) * (rise ? b - a : c - b)
      jitter = 0.935 * jitter + 0.065 * noise()
      const pulse = Math.sin(tau * rate * t)
      phase +=
        (tau *
          pitch *
          (1 +
            (0.004 + rough * 0.083) * pulse +
            (0.024 + 0.15 * rough) * jitter)) /
        sampleRate
      const envelope =
        Math.sin(Math.PI * x) ** 0.72 *
        (1 - 0.3 * x) *
        (1 + rough * 0.62 * pulse)
      // Turbulent air, coupled upper partials and slight syrinx detuning.
      air = 0.64 * air + 0.36 * noise()
      const voice =
        Math.sin(phase) +
        (0.09 + 0.22 * rough) * Math.sin(phase * 2) +
        rough * 0.52 * Math.sin(phase * 1.037 + 0.74 * pulse)
      samples[offset + i] += amp * envelope * (voice + rough * 0.32 * air)
    }
  }
  // Two quiet, diffuse early reflections. No continuous ambience.
  for (let i = samples.length - 1; i >= 0; i--) {
    if (i >= 1897) samples[i] += 0.113 * samples[i - 1897]
    if (i >= 3863) samples[i] += 0.067 * samples[i - 3863]
  }
  function gape(seconds: number) {
    let value = 0
    for (const [start, duration] of notes) {
      const x = (seconds - start + 0.022) / (duration + 0.044)
      if (x > 0 && x < 1) value = Math.max(value, Math.sin(Math.PI * x) ** 0.7)
    }
    return value
  }
  return { samples, gape }
}
