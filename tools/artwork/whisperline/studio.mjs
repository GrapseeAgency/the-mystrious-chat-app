import { Color, Mesh, OrthographicCamera, PlaneGeometry, Scene, ShaderMaterial, WebGLRenderer } from 'three';

const width = 180, height = 36, columns = 8, frames = 32;
const renderer = new WebGLRenderer({ alpha: true, antialias: false, preserveDrawingBuffer: true });
renderer.setSize(width, height);
renderer.setClearColor(0, 0);
const scene = new Scene();
const camera = new OrthographicCamera(-1, 1, 1, -1, 0, 2);
camera.position.z = 1;

const plate = new ShaderMaterial({
  transparent: true,
  uniforms: {
    time: { value: 0 },
    iron: { value: new Color().setRGB(.30, .40, .50) },
    pearl: { value: new Color().setRGB(.76, .80, .91) },
    gold: { value: new Color().setRGB(.92, .79, .62) },
    lagoon: { value: new Color().setRGB(.44, .79, .78) }
  },
  vertexShader: `
    varying vec2 uvAt;
    void main() {
      uvAt = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
    }
  `,
  fragmentShader: `
    varying vec2 uvAt;
    uniform float time;
    uniform vec3 iron, pearl, gold, lagoon;
    float trace(float d, float r) { return 1. - smoothstep(max(r - .5, 0.), r + .5, d); }
    float gaussian(float x) { return exp(-x*x); }
    float diamond(vec2 p, vec2 size) {
      return abs(p.x)/size.x + abs(p.y)/size.y;
    }
    vec4 ink(vec4 a, vec3 colour, float b) {
      b = clamp(b, 0., 1.);
      float coverage = a.a + (1. - a.a) * b;
      return vec4((a.rgb * a.a * (1. - b) + colour * b) / max(coverage, .001), coverage);
    }
    void main() {
      vec2 p = uvAt * vec2(180.,36.) - vec2(90.,18.);
      float x = p.x;
      float t = clamp(time,0.,1.);
      float sweep = mix(-101.,101.,smoothstep(.02,.91,t));
      float reveal = smoothstep(x-10.,x+4.,sweep);
      float travelling = smoothstep(.01,.10,t)*(1.-smoothstep(.77,.97,t));
      float glint = gaussian((x-sweep)/10.) * travelling;
      float taper = 1. - smoothstep(46.,77.,abs(x));
      float tilt = .034*x + 1.5*sin(x*.045);
      vec4 art = vec4(0.);
      for (int i = 0; i < 9; ++i) {
        float j = float(i)-4.;
        float n = j/4.;
        float rib = tilt + j*(1.05+1.28*gaussian((x+9.)/34.))
          + 1.52*n*sin(x*.10 + j*.48) + n*n*2.1*sin(x*.057);
        float edge = .93 - abs(n)*.44;
        float period = .5+.5*sin(.054*x + n*2.8 + .55*sin(x*.11));
        vec3 shell = mix(iron, mix(lagoon, gold, period), .54);
        shell = mix(shell, pearl, .26+.18*cos(n*3.1));
        float grain = .92+.08*cos(x*2.57+j*1.69);
        art = ink(art,shell,trace(abs(p.y-rib),.44)*taper*edge*reveal*grain*.76);
        art = ink(art,mix(shell,pearl,.65),trace(abs(p.y-rib),.63)*taper*glint*edge*.74);
      }
      // Three engraved registration marks; the facets are cut inwards instead of radiating.
      for (int j = 0; j < 3; ++j) {
        float centre = -60. + 60.*float(j);
        vec2 k = p - vec2(centre, .034*centre + 1.5*sin(centre*.045));
        float cut = diamond(k, vec2(3.9,2.45));
        float edge = trace(abs(cut-1.)*2.25,.46);
        float stepIn = smoothstep(centre-9.,centre+3.,sweep);
        art = ink(art,gold,edge*stepIn*.71);
        art = ink(art,pearl,(1.-smoothstep(.08,.50,cut))*stepIn*.73);
      }
      gl_FragColor = art;
    }
  `
});
scene.add(new Mesh(new PlaneGeometry(2, 2), plate));

const atlas = document.createElement('canvas');
atlas.width = width * columns;
atlas.height = height * Math.ceil(frames / columns);
const context = atlas.getContext('2d');
for (let index = 0; index < frames; index++) {
  plate.uniforms.time.value = index / (frames - 1);
  renderer.render(scene, camera);
  context.drawImage(renderer.domElement, (index % columns) * width, Math.floor(index / columns) * height);
}

for (const [id, value] of [
  ['atlas', atlas.toDataURL('image/png')],
  ['still', renderer.domElement.toDataURL('image/png')]
]) {
  const data = document.createElement('pre');
  data.id = id;
  data.textContent = value.slice(value.indexOf(',') + 1);
  document.body.append(data);
}
