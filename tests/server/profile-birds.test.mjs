import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { require as tsRequire } from 'tsx/cjs/api'
const { birds, flock } = tsRequire(
  '../../src/components/profile/birds/catalog.ts',
  import.meta.url,
)

test('ten profile birds including the chaffinch and a separate bonus', () => {
  assert.equal(flock.length, 10)
  assert.equal(flock[0].slug, 'ordinary')
  assert.equal(new Set(birds.map((b) => b.slug)).size, 11)
})

for (const bird of birds)
  test(bird.name + ' has a complete rig, clips and still', async () => {
    const dir = 'assets/tree-birds/avifauna/art/' + bird.slug
    const bytes = await readFile(dir + '/detail.glb')
    const art = JSON.parse(await readFile(dir + '/art.json', 'utf8'))
    assert.equal(
      createHash('sha256').update(bytes).digest('hex'),
      art.lods.detail.sha256,
    )
    const gltf = JSON.parse(
      bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)),
    )
    for (const name of [
      'Head',
      'Tail',
      'Foot.L',
      'Foot.R',
      'Wing.L',
      'Wing.R',
    ]) {
      assert.ok(
        gltf.nodes.some((node) => node.name === name),
        name,
      )
    }
    for (const name of ['arrive', 'perch_idle', 'depart']) {
      const clip = gltf.animations.find((a) => a.name === name)
      assert.ok(clip.channels.some((c) => c.target.path === 'weights'))
      assert.ok(clip.channels.some((c) => c.target.path === 'rotation'))
    }
    const still = await readFile('public/birds/' + bird.slug + '.webp')
    assert.equal(still.toString('ascii', 8, 12), 'WEBP')
  })

const { phrase, sampleRate } = tsRequire(
  '../../src/components/profile/birds/voices.ts',
  import.meta.url,
)
test('every bird has its own finite, bounded call with an aligned bill envelope', () => {
  const voices = new Set()
  for (const { slug } of birds) {
    const { samples, gape } = phrase(slug)
    assert.equal(gape(0), 0)
    assert.equal(gape(samples.length / sampleRate), 0)
    let peak = 0,
      active = 0
    for (let i = 0; i < samples.length; i++) {
      const amplitude = Math.abs(samples[i])
      peak = Math.max(peak, amplitude)
      if (amplitude > 0.1 && gape(i / sampleRate) > 0.3) active++
    }
    assert.ok(Number.isFinite(peak) && peak > 0.12 && peak < 0.9, slug)
    assert.ok(active > 500, slug)
    voices.add(createHash('sha256').update(samples).digest('hex'))
  }
  assert.equal(voices.size, birds.length)
})

for (const bird of birds)
  test(
    bird.name + ' has field notes and vocal motion on both meshes',
    async () => {
      const dir = 'assets/tree-birds/avifauna/art/' + bird.slug
      assert.match(bird.ornithology, /^https:\/\//)
      for (const field of ['range', 'fieldMark', 'ecology', 'voice'])
        assert.ok(bird.guide[field].length > 10)
      const bg = await readFile(
        'public/birds/habitats/' + bird.guide.habitat + '.webp',
      )
      assert.equal(bg.toString('ascii', 8, 12), 'WEBP')
      for (const level of ['detail', 'canopy']) {
        const bytes = await readFile(dir + '/' + level + '.glb')
        const gltf = JSON.parse(
          bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)),
        )
        const mesh = gltf.meshes[0]
        const call = mesh.extras.targetNames.indexOf('call')
        assert.ok(call >= 0)
        for (const material of ['Pencilled plumage', 'Keratin and feet']) {
          const primitive = mesh.primitives.find(
            (p) => gltf.materials[p.material].name === material,
          )
          const delta = gltf.accessors[primitive.targets[call].POSITION]
          assert.ok(delta.min[1] < -0.00025)
        }
        for (const clip of gltf.animations) {
          const weights = clip.channels.find((c) => c.target.path === 'weights')
          const track = clip.samplers[weights.sampler]
          assert.equal(
            gltf.accessors[track.output].count,
            gltf.accessors[track.input].count * mesh.extras.targetNames.length,
          )
        }
      }
    },
  )
