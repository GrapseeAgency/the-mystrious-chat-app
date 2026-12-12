import { accounts } from './field-guide'
import ordinary from '../../../../assets/tree-birds/avifauna/art/ordinary/art.json'
import palila from '../../../../assets/tree-birds/avifauna/art/palila/art.json'
import iiwi from '../../../../assets/tree-birds/avifauna/art/iiwi/art.json'
import robin from '../../../../assets/tree-birds/avifauna/art/black_robin/art.json'
import hihi from '../../../../assets/tree-birds/avifauna/art/hihi/art.json'
import finch from '../../../../assets/tree-birds/avifauna/art/gouldian_finch/art.json'
import manakin from '../../../../assets/tree-birds/avifauna/art/araripe_manakin/art.json'
import warbler from '../../../../assets/tree-birds/avifauna/art/golden_cheeked_warbler/art.json'
import fody from '../../../../assets/tree-birds/avifauna/art/mauritius_fody/art.json'
import hummingbird from '../../../../assets/tree-birds/avifauna/art/marvelous_spatuletail/art.json'
import akia from '../../../../assets/tree-birds/avifauna/art/akiapolaau/art.json'

// The motion is baked into each rig. Do not stack procedural joint
// rotations over the authored head, eye and tail tracks.
function study({
  slug,
  name,
  scientificName,
  artBodyLengthM: length,
  gripRadiusM,
  lods,
  ornithology,
}: typeof ordinary) {
  return {
    slug,
    name,
    scientificName,
    length,
    guide: accounts[slug],
    ornithology,
    radius: gripRadiusM.nominal,
    revision: lods.detail.sha256.slice(0, 12),
  }
}
export const flock = [
  ordinary,
  finch,
  iiwi,
  robin,
  hihi,
  manakin,
  warbler,
  fody,
  akia,
  hummingbird,
].map(study)
export const bonus = study(palila)
export const birds = [...flock, bonus]
export type Bird = typeof bonus
