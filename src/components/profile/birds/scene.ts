import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import type { Bird } from './catalog'

function perch({ radius, length }: Bird) {
  // A level, constant-radius contact patch. Bark colour varies without displacing toes.
  const surface = document.createElement('canvas')
  surface.width = 1024
  surface.height = 128
  const ctx = surface.getContext('2d')!
  ctx.fillStyle = '#846046'
  ctx.fillRect(0, 0, 1024, 128)
  let seed = 771
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 8500; i++) {
    ctx.fillStyle = ['#321e1870', '#debe8850', '#50413090', '#ffdeaa55'][i % 4]
    ctx.fillRect(random() * 1024, random() * 128, random() * 33, random() * 4)
  }
  const map = new T.CanvasTexture(surface)
  map.colorSpace = T.SRGBColorSpace
  const geo = new T.CylinderGeometry(radius, radius, length * 6, 40)
  geo.rotateZ(-Math.PI / 2)
  const uv = geo.getAttribute('uv')
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i), uv.getX(i))
  const twig = new T.Mesh(
    geo,
    new T.MeshStandardMaterial({ map, bumpMap: map, bumpScale: 0.00015 }),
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
  const response = await fetch('/bird-models/' + bird.slug, { signal })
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
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  let frame = 0
  let renderer: T.WebGLRenderer | undefined
  function cleanup() {
    cancelAnimationFrame(frame)
    mixer.stopAllAction()
    mixer.uncacheRoot(model.scene)
    dispose(scene)
    renderer?.dispose()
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
  camera.position.set(-5, 1.1, -2.8).multiplyScalar(L)
  const focus = new T.Vector3(
    0,
    L * 0.2,
    bird.slug === 'marvelous_spatuletail' ? L * 0.22 : L * 0.04,
  )
  camera.position.add(focus)
  camera.lookAt(focus)
  const sun = new T.DirectionalLight(0xffedcd, 2.35)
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
    new T.HemisphereLight(0xf3faff, 0xffddbc, 1.6),
  )
  model.scene.traverse((obj) => {
    if (obj instanceof T.Mesh) {
      obj.castShadow = true
      obj.frustumCulled = false
    }
  })
  const head = model.scene.getObjectByName('Head')!
  const tail = model.scene.getObjectByName('Tail')!
  const clips = ['arrive', 'perch_idle', 'depart'].map((name) =>
    mixer.clipAction(T.AnimationClip.findByName(model.animations, name)),
  )
  const [enter, idle, leave] = clips
  const landing = enter.getClip().duration
  const cycle = idle.getClip().duration
  const flight = leave.getClip().duration
  const baseHead = head.quaternion.clone(),
    baseTail = tail.quaternion.clone()
  let current: T.AnimationAction | undefined
  let elapsed = motion.matches ? landing : 0
  let paused = motion.matches
  let last = 0
  let dirty = true
  function pose() {
    // A replay launches first, then approaches from the far side.
    const action = elapsed < 0 ? leave : elapsed < landing ? enter : idle
    head.quaternion.copy(baseHead)
    tail.quaternion.copy(baseTail)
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
    baseHead.copy(head.quaternion)
    baseTail.copy(tail.quaternion)
    if (action === idle) {
      const t = current.time
      const phase =
        t / bird.interval + Math.floor((elapsed - landing) / cycle) * 0.37
      const pulse =
        Math.sin(Math.PI * (phase % 1)) ** 6 *
        T.MathUtils.smoothstep(t, 0, 0.35) *
        (1 -
          T.MathUtils.smoothstep(
            t,
            idle.getClip().duration - 0.45,
            idle.getClip().duration,
          ))
      const side = Math.floor(phase) % 2 ? 1 : -1
      head.rotateY(T.MathUtils.degToRad(side * pulse * bird.turn))
      head.rotateX(
        T.MathUtils.degToRad(-pulse * bird.dip * (side === 1 ? 1 : 0.35)),
      )
      tail.rotateX(T.MathUtils.degToRad(-pulse * bird.lift))
    }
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
    if (!paused) elapsed += dt

    if (dirty || !paused || elapsed === landing) pose()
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
    pause: () => setPaused(!paused),
    replay: () => {
      elapsed = elapsed >= landing ? -flight : 0
      setPaused(false)
    },
  }
}
