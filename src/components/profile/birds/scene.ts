import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import type { Bird } from './catalog'

function perch({ radius, length }: Bird) {
  // A level, constant-radius contact patch. Bark colour varies without displacing toes.
  const surface = document.createElement('canvas')
  surface.width = 1024
  surface.height = 128
  const ctx = surface.getContext('2d')!
  const grain = ctx.createImageData(1024, 128)
  let seed = 771
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const values = Array.from({ length: 65536 }, random)
  const fade = (x: number) => x * x * (3 - 2 * x)
  function noise(x: number, y: number) {
    const a = Math.floor(x),
      b = Math.floor(y)
    const u = fade(x - a),
      v = fade(y - b)
    const at = (i: number, j: number) =>
      values[((a + i) & 255) + 256 * ((b + j) & 255)]
    return (
      (at(0, 0) * (1 - u) + at(1, 0) * u) * (1 - v) +
      (at(0, 1) * (1 - u) + at(1, 1) * u) * v
    )
  }
  for (let y = 0; y < 128; y++)
    for (let x = 0; x < 1024; x++) {
      const v = y + 21 * noise(x / 69, y / 50) + 2 * noise(x / 9, y / 11)
      const fissure = noise(x / 12, v / 2.4)
      const bark =
        42 +
        72 * fissure +
        53 * noise(x / 45, v / 6) +
        35 * (random() - 0.5) -
        (fissure < 0.18 ? 32 : 0)
      const moss = T.MathUtils.smoothstep(
        noise(x / 21, v / 19) + 0.22 * noise(x / 3, v / 3),
        0.79,
        1.03,
      )
      grain.data.set(
        [
          bark * (1 - 0.18 * moss),
          bark * (0.72 + 0.27 * moss),
          bark * (0.5 + 0.18 * moss),
          255,
        ],
        (y * 1024 + x) * 4,
      )
    }
  ctx.putImageData(grain, 0, 0)
  const map = new T.CanvasTexture(surface)
  map.colorSpace = T.SRGBColorSpace
  const geo = new T.CylinderGeometry(radius, radius, length * 6, 40, 144)
  geo.rotateZ(-Math.PI / 2)
  const positions = geo.getAttribute('position')
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i) / length
    // Keep the straight grip area while tapering the outer wood.
    const bend = T.MathUtils.smoothstep(Math.abs(x), 0.16, 1.6)
    const r = 1 + bend * (0.22 * Math.sign(x) + 0.08 * Math.sin(13 * x))
    positions.setY(
      i,
      positions.getY(i) * r +
        length * bend * (0.028 * Math.sin(4 * x) + 0.042 * x),
    )
    positions.setZ(
      i,
      positions.getZ(i) * r + length * bend * 0.06 * Math.sin(6 * x),
    )
  }
  geo.computeVertexNormals()
  const uv = geo.getAttribute('uv')
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i), uv.getX(i))
  const twig = new T.Mesh(
    geo,
    new T.MeshStandardMaterial({
      map,
      bumpMap: map,
      bumpScale: 0.00033,
      roughness: 0.95,
    }),
  )
  twig.position.y = -radius
  twig.receiveShadow = true
  return twig
}

function dispose(root: T.Object3D) {
  root.traverse((obj) => {
    if (!(obj instanceof T.Mesh)) return
    obj.geometry.dispose()
    if (obj instanceof T.SkinnedMesh) obj.skeleton.dispose()
    for (const m of [obj.material].flat()) {
      m.map?.image?.close?.()
      m.map?.dispose()
      m.dispose()
    }
  })
}

export async function mount(
  canvas: HTMLCanvasElement,
  bird: Bird,
  signal: AbortSignal,
  visible: () => boolean,
  status: (s: string) => void,
) {
  if (signal.aborted) return null
  const response = await fetch(
    '/bird-models/' + bird.slug + '?v=' + bird.revision,
    { signal },
  )
  if (!response.ok) throw Error('Missing model')
  const model = await new GLTFLoader().parseAsync(
    await response.arrayBuffer(),
    '',
  )
  const scene = new T.Scene()
  scene.add(model.scene)
  if (signal.aborted) {
    dispose(scene)
    return null
  }
  const mixer = new T.AnimationMixer(model.scene)
  const clips = ['arrive', 'perch_idle', 'depart'].map((name) => {
    const clip = T.AnimationClip.findByName(model.animations, name)
    if (!clip) {
      dispose(scene)
      throw new Error('Missing bird animation ' + name)
    }
    return mixer.clipAction(clip)
  })
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  let frame = 0
  let renderer: T.WebGLRenderer | undefined
  function cleanup() {
    cancelAnimationFrame(frame)
    mixer.stopAllAction()
    mixer.uncacheRoot(model.scene)
    dispose(scene)
    renderer?.dispose()
    // Each species owns a different canvas. Release inactive GL contexts
    // immediately when paging through the entire field guide.
    renderer?.forceContextLoss()
  }
  signal.addEventListener('abort', cleanup, { once: true })
  const view = (renderer = new T.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
  }))
  view.shadowMap.enabled = true
  view.shadowMap.type = T.PCFSoftShadowMap
  const L = bird.length
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.001, L * 14)
  camera.position.set(-5, 0.68, -2.15).multiplyScalar(L)
  const focus = new T.Vector3(
    0,
    L * (bird.slug === 'marvelous_spatuletail' ? 0.105 : 0.22),
    bird.slug === 'marvelous_spatuletail' ? L * 0.24 : L * 0.06,
  )
  camera.position.add(focus)
  camera.lookAt(focus)
  const sun = new T.DirectionalLight(0xffedcd, 2.65)
  sun.position.set(-2, 4, -1).multiplyScalar(L)
  sun.castShadow = true
  Object.assign(sun.shadow.camera, {
    left: -L,
    right: L,
    top: L,
    bottom: -L,
    near: 0.001,
    far: L * 9,
  })
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias = 0.0003
  sun.shadow.mapSize.set(1024, 1024)
  signal.addEventListener('abort', () => sun.shadow.dispose(), { once: true })
  const rim = new T.DirectionalLight(0xfff0cb, 2)
  rim.position.set(2, 2, 3)
  scene.add(
    perch(bird),
    sun,
    rim,
    new T.HemisphereLight(0xf3faff, 0xffddbc, 1.25),
  )
  const vocalMeshes: T.Mesh[] = []
  model.scene.traverse((obj) => {
    if (obj instanceof T.Mesh) {
      if (obj.morphTargetDictionary?.call !== undefined) vocalMeshes.push(obj)
      const material = obj.material
      if (material instanceof T.MeshStandardMaterial && material.map) {
        material.map.anisotropy = Math.min(
          8,
          view.capabilities.getMaxAnisotropy(),
        )
        material.bumpMap = material.map
        material.bumpScale = 0.000047
        obj.receiveShadow = true
      }
      obj.castShadow = true
      obj.frustumCulled = false
    }
  })
  const [enter, idle, leave] = clips
  const landing = enter.getClip().duration
  const cycle = idle.getClip().duration
  const flight = leave.getClip().duration
  let current: T.AnimationAction | undefined
  let elapsed = motion.matches ? landing : 0
  let paused = motion.matches
  let last = 0
  let close = false
  let zoom = 0
  let voice: (() => number) | null = null
  const portrait = new T.Vector3(
    0,
    L * (bird.slug === 'marvelous_spatuletail' ? 0.17 : 0.34),
    -L * (bird.slug === 'marvelous_spatuletail' ? 0.085 : 0.105),
  )
  const target = new T.Vector3()
  let dirty = true
  function pose() {
    // A replay launches first, then approaches from the far side.
    const action = elapsed < 0 ? leave : elapsed < landing ? enter : idle
    if (current !== action) {
      current?.stop()
      current = action.reset().setLoop(T.LoopOnce, 1).play()
    }
    current.time =
      action === leave
        ? flight + elapsed
        : action === enter
          ? elapsed
          : (elapsed - landing) % cycle
    mixer.update(0)
    const call =
      action === idle && !paused && !motion.matches && voice ? voice() : 0
    for (const mesh of vocalMeshes)
      mesh.morphTargetInfluences![mesh.morphTargetDictionary!.call] = call
    // Pull back during flared wings and follow the approach slightly.
    // The root and toe contact remain entirely in GLB space.
    const air =
      action === enter
        ? 1 - T.MathUtils.smoothstep(current.time, 0.64, landing)
        : action === leave
          ? T.MathUtils.smoothstep(current.time, 0.06, 0.68)
          : 0
    const scale = bird.slug === 'marvelous_spatuletail' ? 0.426 : 0.505
    const lens = zoom * (1 - air)
    const tight = bird.slug === 'marvelous_spatuletail' ? 0.171 : 0.295
    camera.zoom = 0.56 / (T.MathUtils.lerp(scale, tight, lens) + air * 0.33)
    target.copy(focus).lerp(portrait, lens)
    camera.updateProjectionMatrix()
    camera.position
      .set(-5 + air * 1.35, 0.68 + air * 0.5, -2.15 - air * 1.85)
      .multiplyScalar(L)
      .add(target)
    camera.lookAt(target)
    camera.position.y += air * 0.17 * L
    camera.position.z += air * L * (action === enter ? 0.19 : -0.19)
    view.render(scene, camera)
  }
  function tick(now: number) {
    frame = 0
    if (!visible() || document.hidden) {
      last = 0
      return
    }
    const dt = last ? Math.min((now - last) / 1000, 0.06) : 0
    last = now
    if (!paused) {
      // Keep authored contact timing. On subsequent perching cycles vary
      // the length of the rests without speeding up the blinks or head turns.
      const restTime = elapsed - landing
      let rate = 1
      if (restTime >= cycle) {
        const phase = (restTime % cycle) / cycle
        const rest = Math.max(
          Math.exp(-(((phase - 0.055) / 0.036) ** 2)),
          Math.exp(-(((phase - 0.59) / 0.035) ** 2)),
        )
        rate -=
          rest * (0.48 + 0.31 * Math.sin(2.4 * Math.floor(restTime / cycle)))
      }
      elapsed += dt * rate
    }

    const goal = close ? 1 : 0
    zoom =
      motion.matches || paused ? goal : T.MathUtils.damp(zoom, goal, 10, dt)
    if (Math.abs(goal - zoom) < 0.001) zoom = goal
    if (dirty || !paused) pose()
    dirty = false
    if (!paused) frame = requestAnimationFrame(tick)
  }
  function wake() {
    dirty = true
    if (!frame) frame = requestAnimationFrame(tick)
  }
  function size() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    if (!w || !h) return
    view.setPixelRatio(Math.min(2, devicePixelRatio))
    view.setSize(w, h, false)
    camera.top = L * 0.56
    camera.bottom = -camera.top
    camera.right = (camera.top * w) / h
    camera.left = -camera.right
    camera.updateProjectionMatrix()
    wake()
  }
  const resize = new ResizeObserver(size)
  resize.observe(canvas)
  const observer = new IntersectionObserver(wake)
  observer.observe(canvas)
  signal.addEventListener(
    'abort',
    () => {
      resize.disconnect()
      observer.disconnect()
    },
    { once: true },
  )
  document.addEventListener('visibilitychange', wake, { signal })
  motion.addEventListener(
    'change',
    () => {
      elapsed = landing
      setPaused(motion.matches)
    },
    { signal },
  )
  canvas.addEventListener(
    'webglcontextlost',
    () => {
      paused = true
      status('error')
    },
    { signal },
  )
  function setPaused(value: boolean) {
    paused = value
    last = 0
    status(value ? 'paused' : 'playing')
    wake()
  }
  size()
  setPaused(paused)
  return {
    // Web Audio schedules the first note against this same landing time.
    secondsToPerch: () => (paused ? 0 : Math.max(0, landing - elapsed)),
    listen: (sample: (() => number) | null) => {
      voice = sample
      wake()
    },
    inspect: (enabled: boolean) => {
      close = enabled
      wake()
    },
    pause: () => setPaused(!paused),
    replay: () => {
      close = false
      elapsed = elapsed >= landing ? -flight : 0
      setPaused(false)
    },
  }
}
