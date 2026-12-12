import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { require as tsRequire } from 'tsx/cjs/api'
const { birds, flock } = tsRequire('../../src/components/profile/birds/catalog.ts', import.meta.url)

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
