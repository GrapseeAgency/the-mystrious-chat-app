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

// Seconds between glances, head dip, sideways glance and tail lift in degrees.
// Artistic accents layered over the authored breathing and asymmetric blinks.
function study(
  art: typeof ordinary,
  interval: number,
  dip: number,
  turn: number,
  lift: number,
) {
  const {
    slug,
    name,
    scientificName,
    artBodyLengthM: length,
    gripRadiusM,
  } = art
  return {
    slug,
    name,
    scientificName,
    length,
    radius: gripRadiusM.nominal,
    interval,
    dip,
    turn,
    lift,
  }
}
export const flock = [
  study(ordinary, 2.4, 14, 22, 5),
  study(finch, 1.9, 9, 25, 4),
  study(iiwi, 1.7, 21, 16, 6),
  study(robin, 2.8, 23, 26, 6),
  study(hihi, 1.8, 8, 24, 17),
  study(manakin, 3.1, 5, 29, 3),
  study(warbler, 1.3, -13, 31, 8),
  study(fody, 1.6, 18, 19, 9),
  study(akia, 2.1, 26, 12, 4),
  study(hummingbird, 1.2, 4, 32, 2),
]
export const bonus = study(palila, 3.3, 13, 15, 3)
export const birds = [...flock, bonus]
export type Bird = typeof bonus
