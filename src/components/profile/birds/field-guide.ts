export interface Account {
  range: string
  fieldMark: string
  ecology: string
  voice: string
  habitat: 'wood' | 'cloud' | 'dry' | 'island'
}
export const accounts: Record<string, Account> = {
  ordinary: {
    range: 'Europe, western Asia and North Africa',
    fieldMark:
      'The female has a buff breast, an olive rump and two pale wing bars. Her pointed cone of a bill cracks seeds.',
    ecology:
      'Common across much of its range. It feeds on the ground and raises young on insects in woods, gardens and farmland.',
    voice: 'Sharp, separated “pink” calls',
    habitat: 'wood',
  },
  gouldian_finch: {
    range: 'Northern Australia',
    fieldMark:
      'This red-headed form has a turquoise collar, purple breast and yellow belly. Other birds in the same species have black or yellow heads.',
    ecology:
      'Local in tropical savanna. Changes in fire and grazing can break the seasonal supply of grass seed. Nesting pairs also need hollow trees.',
    voice: 'Soft, high contact whistles',
    habitat: 'dry',
  },
  iiwi: {
    range: 'Hawaiian Islands',
    fieldMark:
      'The scarlet ʻiʻiwi reaches into tubular flowers with a long, curved salmon bill. A white patch interrupts the dark wing.',
    ecology:
      'Most survive in cool upland forest. Mosquitoes carry avian malaria, and warmer conditions let them reach higher elevations.',
    voice: 'Sliding squeaks and creaks',
    habitat: 'cloud',
  },
  black_robin: {
    range: 'Chatham Islands, New Zealand',
    fieldMark:
      'A round, sooty insect hunter with a short fine bill and long legs. It watches from low branches before dropping to the forest floor.',
    ecology:
      'Introduced predators and habitat loss drove the population down to five birds in 1980. Recovery still depends on a few protected islands.',
    voice: 'Short, spaced contact notes',
    habitat: 'island',
  },
  hihi: {
    range: 'North Island and offshore islands, New Zealand',
    fieldMark:
      'A male stitchbird lifts its tail and flashes white ear tufts against a black hood. A yellow band crosses the shoulders.',
    ecology:
      'Forest clearance and introduced mammals reduced the original range to one island. Reintroduced populations rely on protected sites.',
    voice: 'Fast, sharp stitch notes',
    habitat: 'island',
  },
  araripe_manakin: {
    range: 'Chapada do Araripe, Ceará, Brazil',
    fieldMark:
      'A male carries a forward red crest and a red mantle above white flanks and black wings. Short flights take it between fruiting shrubs.',
    ecology:
      'Its forest follows springs on a small stretch of the plateau. Water diversion and clearing can dry out or remove entire breeding sites.',
    voice: 'Rising whistle with a short finish',
    habitat: 'cloud',
  },
  golden_cheeked_warbler: {
    range: 'Central Texas to southern Mexico and Central America',
    fieldMark:
      'A black line crosses the male’s yellow cheek. Watch the narrow bill and sideways head turns as it searches leaves for insects.',
    ecology:
      'It breeds only in central Texas. Females strip bark from mature Ashe junipers for nests, so fragmentation of juniper–oak woodland limits breeding habitat.',
    voice: 'Buzzy notes and a quick descending phrase',
    habitat: 'wood',
  },
  mauritius_fody: {
    range: 'Mauritius and Île aux Aigrettes',
    fieldMark:
      'In breeding plumage the male has a red hood, dark eye mask and olive wings. Its slim bill probes foliage for insects.',
    ecology:
      'Forest loss and nest predation by introduced mammals restricted this island bird. Habitat restoration and a managed island population support recovery.',
    voice: 'Light, chattering runs',
    habitat: 'island',
  },
  akiapolaau: {
    range: 'Hawaiʻi Island',
    fieldMark:
      'The short lower bill chisels bark. The longer hooked upper bill works like a probe to lift out insect larvae.',
    ecology:
      'This specialist depends on native woodland. Habitat loss and mosquito-borne avian malaria have left it in isolated forest patches.',
    voice: 'Paired, bending whistles',
    habitat: 'cloud',
  },
  marvelous_spatuletail: {
    range: 'Northern Peruvian Andes',
    fieldMark:
      'A male has just four tail feathers. Two long shafts cross behind the body and end in violet paddles that swing during display.',
    ecology:
      'It lives in a narrow band of Andean shrubland and forest edge. Clearing and burning for agriculture divide that small range.',
    voice: 'Thin, rapid high chips',
    habitat: 'cloud',
  },
  palila: {
    range: 'Mauna Kea, Hawaiʻi Island',
    fieldMark:
      'A deep curved bill opens māmane pods for the unripe seeds. Gold plumage frames a dark bill and a pale grey back.',
    ecology:
      'Restricted to a small area of dry upland woodland. Drought, fire and browsing animals reduce the māmane trees it depends on.',
    voice: 'Mellow, carrying whistles',
    habitat: 'dry',
  },
}
