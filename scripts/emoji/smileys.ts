const ink = '#4A2A08';
const white = '#fffaf0';
export const path = (d: string, fill: string, stroke?: string, width = 1.5) =>
  `<path d="${d}" fill="${fill}" ${stroke ? `stroke="${stroke}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"` : ''}/>`;
export const line = (d: string, width = 2, color = ink) => path(d, 'none', color, width);
export const oval = (x: number, y: number, rx: number, ry: number, fill: string, stroke?: string, width = 1.4) =>
  path(`M${x-rx} ${y} A${rx} ${ry} 0 1 1 ${x+rx} ${y} A${rx} ${ry} 0 1 1 ${x-rx} ${y}Z`, fill, stroke, width);
export const rect = (x: number, y: number, w: number, h: number, r: number, fill: string, stroke = 'none') =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="1.5"/>`;
export const group = (transform: string, content: string) => `<g transform="${transform}">${content}</g>`;
export const gradient = (id: string, light: string, mid: string, dark: string) =>
  `<radialGradient id="${id}" cx="40%" cy="25%" r="74%"><stop stop-color="${light}"/><stop offset=".62" stop-color="${mid}"/><stop offset="1" stop-color="${dark}"/></radialGradient>`;
export const glossy = (id: string, light: string, mid: string, shadow: string, art: string) =>
  `<defs>${gradient(id, light, mid, shadow)}</defs>${art}`;
export const heart = (x: number, y: number, scale: number, color = 'url(#ruby)', rim = '#9d2434') =>
  group(`translate(${x} ${y}) scale(${scale})`, path('M0 11 C-5 8 -15 1 -15 -6 C-15 -14 -5 -17 0 -10 C5 -17 15 -14 15 -6 C15 1 5 8 0 11Z', color, rim, 1.1));
export const star = (x: number, y: number, r: number, fill: string, stroke?: string, points = 5) => {
  const coords = Array.from({ length: points * 2 }, (_, i) => {
    const a = Math.PI * i / points - Math.PI / 2, radius = i % 2 ? r * .45 : r;
    return `${(x + Math.cos(a) * radius).toFixed(2)} ${(y + Math.sin(a) * radius).toFixed(2)}`;
  });
  return path('M' + coords.join('L') + 'Z', fill, stroke, 1);
};
export const drop = (x: number, y: number, scale = 1, angle = 0) =>
  group(`translate(${x} ${y}) rotate(${angle}) scale(${scale})`,
    path('M0 -8 C4 -2 6 1 5 5 C4 10 -4 10 -5 5 C-6 1 -4 -2 0 -8Z', 'url(#water)', '#2e7bb8', 1)
    + line('M-2 1 Q-4 5-1 6', 1.1, '#d7f7ff'));
export const sharedDefs = gradient('ruby','#ffab9f','#ef4a54','#ab2437') + gradient('water','#effdff','#70d9f8','#269bd1')
  + gradient('hand','#fff3a8','#ffce55','#e69717') + gradient('cloud','#fff','#e8f3fb','#adc3cf')
  + gradient('fire','#fff592','#ffac27','#e63e18');
export const svg = (art: string) => `<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 64 64"><defs>${sharedDefs}</defs>${art}</svg>`;
export const cloud = (x: number, y: number, s: number) => group(`translate(${x} ${y}) scale(${s})`,
  path('M-17 4 C-21 -1 -17 -7 -12 -7 C-13 -14 -2 -18 3 -12 C9 -16 16 -11 16 -5 C24 -4 23 8 15 9 H-12 Q-17 9 -17 4Z','url(#cloud)','#8ba8bb'));
export const flame = (x: number,y: number,s: number) => group(`translate(${x} ${y}) scale(${s})`,
  path('M0-26 C4-15 15-13 14-3 Q20-7 19-13 C31 1 22 23 4 25 C-14 28-25 12-19-2 C-17-9-11-13-12-20 Q-4-16-6-8 Q2-15 0-26Z','url(#fire)','#b83a14',1.5)
  +path('M1-4 C6 3 14 8 10 16 Q3 28-6 18 Q-12 10 1-4Z','#fff09a'));

const palettes = {
  yellow: ['#fff0b3','#ffc957','#e69b2d','#B87410'],
  red: ['#ffcc81','#ff7c3a','#db451e','#B83A14'],
  hot: ['#ffd477','#ff9449','#e04a21','#B83A14'],
  cold: ['#e2f9ff','#82d6fc','#339ad7','#2E7BB8'],
  green: ['#eff7ae','#c5d765','#79a646','#64832e'],
  purple: ['#efe2ff','#bf87e6','#8251a8','#643586'],
  pale: ['#fff9df','#ffe4a4','#ddb56a','#a8772d'],
} as const;
type Tone = keyof typeof palettes;
const facePaint = '<defs>'
  + '<radialGradient id="forehead"><stop offset="0" stop-color="#fff8df" stop-opacity=".72"/><stop offset=".43" stop-color="#fff8df" stop-opacity=".48"/><stop offset=".78" stop-color="#fff8df" stop-opacity=".14"/><stop offset="1" stop-color="#fff8df" stop-opacity="0"/></radialGradient>'
  + '<linearGradient id="lower-rim" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="#9b4c13" stop-opacity="0"/><stop offset="1" stop-color="#9b4c13" stop-opacity=".17"/></linearGradient>'
  + '<linearGradient id="rim-light" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1bb" stop-opacity=".75"/><stop offset=".52" stop-color="#fff1bb" stop-opacity=".2"/><stop offset="1" stop-color="#fff1bb" stop-opacity="0"/></linearGradient>'
  + '<radialGradient id="blush"><stop offset="0" stop-color="#e96656" stop-opacity=".56"/><stop offset=".58" stop-color="#e96656" stop-opacity=".29"/><stop offset="1" stop-color="#e96656" stop-opacity="0"/></radialGradient>'
  + gradient('eye-amber','#915721','#75420d','#4a2a08')
  + gradient('star-gold','#fffddd','#ffe478','#e4a131')
  + '<linearGradient id="dark-lenses" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#81766a"/><stop offset=".48" stop-color="#433a32"/><stop offset="1" stop-color="#211a15"/></linearGradient>'
  + '</defs>';
const scaleAt = (art: string, x: number, y: number, sx: number, sy = sx) =>
  group(`translate(${x} ${y}) scale(${sx} ${sy}) translate(${-x} ${-y})`, art);
const pupils = (x: number, y: number, rx: number, ry: number) => oval(x,y,rx,ry,'url(#eye-amber)')+oval(x-rx*.28,y-ry*.43,.48,.67,'#fff6d6');
const eyes = {
  open: (x: number,s: number) => pupils(x,27,2.15,3.7),
  small: (x: number,s: number) => pupils(x,28,1.65,2.5),
  tall: (x: number,s: number) => pupils(x,26,2.5,4.7),
  wide: (x: number,s: number) => oval(x,27,4.2,5.1,white,ink)+pupils(x,27,2,2.5),
  happy: (x: number,s: number) => line(`M${x-3.5} 28 q3.5 -7 7 0`,1.9),
  shut: (x: number,s: number) => path(`M${x-3.8} 26 Q${x} 29 ${x+3.8} 25.7 Q${x+4.2} 27.7 ${x+1.7} 29 Q${x-2.6} 30.4 ${x-3.8} 26Z`,ink),
  flat: (x: number,s: number) => line(`M${x-3.6} 27 h7.2`,1.9),
  tight: (x: number,s: number) => group(`translate(${x} 27) scale(${s} 1)`,line('M-3 -2 L3 0 -3 3',1.7)),
  wink: (x: number,s: number) => s < 0 ? pupils(x,27,2.2,3.9) : line(`M${x-3.3} 28 q3.2 -2.5 6.7 .2`,1.65),
  sideways: (x: number,s: number) => oval(x,27,4,3.5,white,ink,1)+pupils(x+1.55,27,1.75,2.2),
  roll: (x: number,s: number) => oval(x,27,4,5.4,white,ink,1)+pupils(x,24.9,2.15,2.3),
  heart: (x: number,s: number) => group(`rotate(${s * 12} ${x} 29)`,heart(x,29,.52)),
  star: (x: number,s: number) => group(`rotate(${s * 13} ${x} 23)`,star(x,23,10.4,'url(#star-gold)','#be7b16')),
  cross: (x: number,s: number) => line(`M${x-3} 24l6 6m0-6l-6 6`,2.1),
  spiral: (x: number,s: number) => group(`translate(${x} 27)`,line('M0 0 C2 -2 3 1 1 2 C-3 4 -5 -1 -2 -4 C3 -7 8 -2 6 3 C4 8 -4 9 -7 4',1.45)),
  uneven: (x: number,s: number) => s<0 ? oval(x,26,5,5.8,white,ink)+pupils(x-1,25.8,2.3,2.5) : pupils(x,28,1.75,3.1),
  puppy: (x: number,s: number) => oval(x,28,4.25,5.2,ink)+oval(x-1.45,26,1.5,1.6,white)+oval(x+1.5,30,.85,.85,'#fed18d'),
  squint: (x: number,s: number) => line(`M${x-4} 28 q4 -3 8 0`,1.8)+pupils(x+1,28,1.35,1.85),
  tired: (x: number,s: number) => oval(x,28,3.65,2.7,white,ink,1.1)+pupils(x,28,1.75,1.75)+line(`M${x-3} 32 q3 1.8 6 0`,.75,'#9e6851'),
  dollar: (x: number,s: number) => group(`translate(${x} 26)`,line('M3-4 C-3-7-6-1 0 0 C6 1 2 6-3 4 M0-6 V6',1.55,'#39743a')),
  none: () => '',
};
const brows = {
  none: '',
  up: line('M17 21 Q21 17 25 20 M39 20 Q44 17 48 21',1.35),
  high: line('M16 20 Q21 15 26 17 M38 17 Q43 15 48 20',1.7),
  worried: line('M16 22 Q22 23 26 18 M38 18 Q42 23 48 22',1.6),
  sad: line('M18 23 Q22 22 26 18 M38 18 Q42 22 46 23',1.85),
  angry: line('M17 20 Q23 19 27 23 M37 23 Q41 19 47 20',1.85),
  upset: line('M17 20 Q23 20 26 24 M38 24 Q42 20 47 20',1.7),
  one: line('M17 21 Q21 20 24 21 M38 20 Q43 13 47 19',1.9),
  skeptical: line('M17 21 Q22 16 26 20 M38 21 Q43 23 47 21',1.55),
  thinking: line('M17 20 Q21 17 25 19 M39 18 Q43 14 47 17',1.65),
  low: line('M17 24 H25 M39 24 H47',1.45),
};
const open = (d: string, teeth = '', tongue = '') => path(d,ink)+teeth+tongue;
const mouths = {
  smile: line('M25 36 Q32 42 39 36'),
  winkSmile: path('M25 37 Q32 40 39 35 Q37 42 32 42 Q27 42 25 37Z','#6e3d0d'),
  loveSmile: path('M20 35 Q32 38 44 35 Q42 46 32 46 Q22 46 20 35Z','#74400e',ink,.85),
  slight: line('M27 36 Q32 40 37 36',1.75),
  smirk: line('M26 38 Q35 40 42 34',2),
  flat: line('M26 37 H38',1.9),
  short: line('M29 37 H35',1.6),
  frown: line('M25 40 Q32 33 39 40'),
  deep: line('M22 42 Q32 31 42 42',2.2),
  pensive: path('M26 41 Q28 37 32 37 Q36 37 38 41 Q32 39 26 41Z','#78440e'),
  slash: line('M26 36 L38 40',2),
  wave: line('M25 38 Q28 34 32 38 Q36 42 40 38',1.85),
  tremble: line('M26 38 Q28 36 30 38 T34 38 T39 38',1.65),
  kiss: line('M33 35 Q40 32 40 36 Q40 38 37 38 Q41 39 39 42 Q36 44 33 41',1.75),
  pucker: oval(33,38,3.1,2.35,'#a75832',ink,1.15),
  o: oval(32,39,4.7,5.75,ink),
  littleO: oval(32,37,2.65,2.9,ink),
  gasp: oval(32,40,6.7,7.6,ink)+oval(32,44.5,3.75,2.1,'#ec8c82'),
  scream: oval(32,42,7.2,11,ink)+oval(32,47.7,4.25,2.6,'#e88383'),
  worryOpen: open('M25 43 Q24 35 31 35 Q38 33 40 43 Q32 41 25 43Z',path('M27 37 Q32 35 36 37 L35 39 H28Z',white)),
  grin: path('M20 34 Q32 37 44 34 Q42 48 32 49 Q22 48 20 34Z','#74400e',ink,1.1)
    +path('M21 35 Q32 38 43 35 Q42 41 32 41 Q22 41 21 35Z',white),
  joyful: open('M21 34 Q32 38 43 34 Q42 48 32 49 Q22 48 21 34Z',path('M24 36 Q32 39 40 36 L39 40 H25Z',white),oval(32,45.7,4.25,2.1,'#ed8789')),
  smallOpen: open('M25 35 Q32 38 39 35 Q38 45 32 45 Q26 45 25 35Z','',oval(32,42.5,3,1.5,'#f48888')),
  broad: open('M18 33 Q32 38 46 33 Q43 49 32 49 Q21 49 18 33Z',path('M21 35 Q32 39 43 35 L42 42 Q32 45 22 42Z',white)),
  teeth: rect(23,33.5,18,9,3,white,ink)+line('M24 38H40 M29 35V41 M35 35V41',.85,'#9e6d45'),
  tongue: line('M23 35 Q31 43 41 35',2.3)+path('M29 39 Q33 40 39 37 L38 44 Q36 50 31 46Z','#f3808b','#a4454b',1.25)+line('M35 40L34 44',.9,'#ae4752'),
  winkTongue: path('M22 35 Q32 38 42 35 Q41 45 32 46 Q24 46 22 35Z',ink)
    +path('M28 40 Q32 41 37 40 L36 49 Q35 53 31 52 Q28 51 28 47Z','url(#ruby)','#9d3c42',.9)+line('M32.5 42 L32.5 48',.75,'#a9444a'),
  lick: line('M23 36 Q30 43 39 36',2.3)+path('M37 38 C42 33 47 33 45 37 C44 42 42 45 38 42Z','#f3808b','#a4454b',1),
  nerd: line('M24 35 Q32 42 40 35',2)+rect(28.5,37,3.5,4,.7,white,ink)+rect(32,37,3.5,4,.7,white,ink),
  money: line('M23 35 Q32 41 41 35',2)+rect(29,36,7,11,2,'#9fca68','#38773c')+line('M34 39 Q30 37 31 40 Q35 42 31 44 M32.5 38 V45',.8,'#38773c'),
  zip: line('M23 38H42 M24 36v4m3-4v4m3-4v4m3-4v4m3-4v4',1.35)+rect(39,36,4.5,4.5,1,'#e5bd58',ink),
  hush: oval(31,39,3,4,ink),
  spit: oval(34,41,5.7,4.9,ink),
  none: '',
};

const palm = (d: string) => path(d,'url(#hand)','#b87410',1.15);
const hand = palm('M12 57 Q6 51 6 44 L8 36 Q10 33 12 36 L13 43 L14 32 Q16 29 18 32 L18 42 L20 34 Q23 32 24 35 L23 44 L26 40 Q29 39 30 42 L26 51 Q23 59 16 60Z');
const cover = palm('M22 45 Q19 40 22 38 L27 39 L25 33 Q25 30 28 31 L33 37 L30 29 Q30 26 33 28 L38 35 L36 29 Q37 26 39 29 L44 35 Q48 40 44 47 Q38 54 29 51Z')+line('M26 39 L30 43 M33 37 L37 42 M38 35 L41 39',.75,'#b87410');
const steam = cloud(16,46,.45)+cloud(48,46,.45);
const glasses = (round: boolean) => line('M27 27H37 M12 25H16 M48 25H52',1.7,'#362b21')+
  (round
    ? oval(21,27,7.2,6.7,'none','#362b21',2)+oval(43,27,7.2,6.7,'none','#362b21',2)
    : path('M12 23 Q21 22 30 24 Q30 35 22 35 Q13 35 12 23 M34 24 Q43 22 52 23 Q51 35 42 35 Q34 35 34 24Z','url(#dark-lenses)','#211b19',1.35));
const snow = (x:number,y:number,s:number) => group(`translate(${x} ${y}) scale(${s})`,line('M-6 0H6 M-3-5L3 5 M3-5L-3 5 M-4-2L-2 0 -4 2 M4-2L2 0 4 2',1.25,'#e9fcff'));
const stars = star(52,13,6,'#fff387','#c4821d')+star(57,39,3.7,'#ffc24e','#c4821d')+star(9,16,4,'#ffdc75','#c4821d');
const fx = {
  sweat: drop(51,18,.86,13), tear: drop(17,39,.85,-13), cryTear: drop(16,44,1.13,-9),
  joyTears: drop(14,32,.85,-45)+drop(50,32,.85,45),
  streams: path('M18 28 Q18 38 15 44 L15 55 Q21 59 24 54 L23 31Z M41 31 L40 54 Q45 59 49 55 L49 44 Q46 38 46 28Z','url(#water)','#308dce',1.1),
  blush: oval(15,36,9,6,'url(#blush)')+oval(49,36,9,6,'url(#blush)'),
  halo: oval(32,8,17,4,'none','#2E7BB8',3.5)+oval(32,7.5,17,3.4,'none','#a9ecff',1.7),
  kissHeart: heart(52,46,.56), loving: heart(11,18,.46)+heart(51,16,.37)+heart(52,47,.53),
  hug: hand+group('translate(64 0) scale(-1 1)',hand),
  handMouth: cover, openHand: group('translate(5 -4) rotate(12 32 42)',cover),
  peek: palm('M10 42 L9 28 Q8 23 12 22 L15 32 L15 22 Q15 18 18 20 L21 34 L21 23 Q23 19 26 23 L28 38 Q30 47 24 49 Q15 51 10 42Z')
    +group('translate(64 0) scale(-1 1)',palm('M10 42 L9 28 Q8 23 12 22 L15 32 L15 23 Q16 19 19 21 L23 35 Q26 35 25 39 L26 23 Q27 20 30 22 L32 39 Q31 48 24 50 Q15 51 10 42Z')),
  hush: palm('M29 47 L28 34 Q28 30 31 30 Q34 30 34 34 L34 43 Q42 41 44 47 Q45 55 36 56 Q30 54 29 47Z'),
  think: palm('M12 56 C10 52 11 47 12 43 L12 39 C12 35 17 34 19 38 L21 44 C25 42 31 40 37 40 C43 39 45 43 40 45 L32 47 C37 47 39 50 35 52 C37 54 34 57 30 58 C28 62 22 62 17 61 Q13 60 12 56Z')
    +line('M21 44 Q19 47 20 50 M32 47 L26 48 M35 52 L28 52',1.05,'#b87410'),
  salute: palm('M32 20 Q33 16 39 13 L57 6 Q61 5 62 8 Q63 12 58 14 L46 20 L51 20 Q56 20 56 24 Q55 28 48 28 Q48 34 44 34 Q39 33 39 28 L35 30 Q31 28 32 20Z')
    +line('M36 20 Q38 18 44 16 L57 10 M45 21 L41 23 M48 28 L45 27',1.05,'#b87410'),
  nose: palm('M32 29 L55 29 Q60 31 56 34 L33 36 Q28 34 32 29Z'),
  fog: oval(14,48,4.1,3.2,'url(#cloud)','#8ba8bb',1)+oval(9,56,2.6,2.1,'url(#cloud)','#8ba8bb',.85),
  exhale: path('M37 38 C45 30 49 28 58 29 C63 32 60 36 56 36 Q62 39 59 43 Q52 47 37 42Z','url(#cloud)','#8ba8bb')+line('M42 40 Q47 36 55 34 M47 42 H55',1,'#aec5d4'),
  shake: line('M3 16 Q0 24 4 31 M8 16 Q4 22 8 27 M59 34 Q64 41 60 49 M55 36 Q59 41 56 45',1.75,'#a56624'),
  sidewaysMotion: line('M11 47 Q32 58 54 47 M15 47 L10 47 L11 53 M49 46 L55 46 L54 51',1.7,'#527eac'),
  nodMotion: line('M51 15 Q63 28 53 45 M52 16 L52 10 L57 12 M54 40 L53 46 L58 44',1.7,'#527eac'),
  sleepy: drop(37,36,.75,50), drool: drop(39,45,.63,12),
  zzz: line('M47 9 H59 L48 19 H59 M42 18 H48 L42 24 H49',1.9,'#507fb3'),
  mask: path('M17 33 Q32 38 47 33 L44 48 Q32 55 20 48Z','url(#cloud)','#81a3b3')+line('M17 34 L9 30 M47 34 L55 30 M23 41 Q32 44 41 41 M24 45 Q32 48 40 45',1,'#91a8b6'),
  thermometer: group('rotate(-22 39 42)',rect(36,31,5.5,18,2,white,'#9d6949')+oval(38.8,48,5,5,'#ef5551','#9d3e35')+line('M39 40V48',2.4,'#ef5551')+line('M37 35H39 M37 38H39',.8,'#9d6949')),
  bandage: group('rotate(-15 32 15)',rect(11,10,42,10,4,'#f6f0e6','#ac927d')+rect(25,11,13,8,2,'#eadcc9')+line('M16 14H20 M44 15H48',1.2,'#b6a093')),
  vomit: path('M31 39 Q35 37 39 41 C40 50 55 44 58 53 Q63 57 56 60 Q50 63 40 59 Q32 58 31 51Z','#a5c350','#62852c')+oval(51,51,2,1.35,'#e5ef99'),
  sneeze: path('M27 36 L33 31 L43 34 L55 28 L53 43 L60 51 L44 49 L36 55 L34 45Z','url(#cloud)','#9bb2c4')+line('M35 36 L41 48 M43 41 L51 36',1.2,'#aac6d6'),
  heat: drop(54,30,.69,11)+drop(13,42,.9,-12),
  ice: snow(50,36,.73)+snow(16,35,.52)+path('M20 43L24 53L28 43 M36 43L42 55L44 42Z','url(#water)','#2e7bb8',1),
  exploding: path('M10 22 L16 14 L22 17 L27 6 L35 13 L45 6 L47 17 L55 14 L54 26 L41 23 L34 27 L25 21 L18 26Z','url(#fire)','#b83a14')+stars+cloud(32,13,.53),
  cowboy: path('M8 22 Q9 16 17 15 L20 5 Q21 2 26 5 L32 8 L41 5 Q45 3 46 9 L48 17 Q57 16 57 20 Q58 24 44 25 Q20 26 8 22Z','#a35c31','#714420')+path('M19 15 Q31 18 47 14 L48 18 Q34 22 18 18Z','#593619'),
  party: path('M38 18 L49 2 L55 24Z','url(#ruby)','#923b74')+line('M42 13 L51 11 M45 8 L49 7 M41 18 L54 16',2,'#68b6e4')+path('M39 36 Q48 38 56 36 L57 40 Q48 45 40 40Z','#d887d1','#8d418a')+star(11,14,3,'#f07fa3')+star(54,29,3,'#7acaaa')+star(6,42,3,'#79b3ea'),
  disguise: glasses(true)+oval(33,32,5,4,'#e4aa64','#946337')+path('M32 36 Q26 31 21 36 Q19 40 27 41 L32 39 Q40 43 44 38 Q44 32 36 36Z',ink),
  shades: scaleAt(glasses(false),32,26,1.16), glasses: scaleAt(glasses(true),32,26,1.14),
  monocle: oval(43,27,9,10,'none','#6f4d24',1.55)
    +`<g opacity=".22">${oval(43,27,7.35,8.35,'#fffdf0')}</g>`
    +oval(43,27,7.35,8.35,'none','#e7cd8a',1.3)+line('M49 34 Q57 39 53 49',1.2,'#a17330'),
  dotted: '<ellipse cx="32" cy="32" rx="27" ry="26" fill="none" stroke="#B87410" stroke-width="1.7" stroke-dasharray="1.4 3.1" stroke-linecap="round"/>',
  melt: path('M6 50 Q15 44 22 48 Q29 53 42 48 Q54 44 56 50 C69 53 62 58 52 59 L10 59 Q-1 56 6 50Z','url(#sphere-yellow)','#b87410'),
  crack: line('M37 7L30 15L35 21L28 31L35 35L32 43L37 47L31 57 M30 15L24 14L20 19 M35 35L43 34L46 39',2,'#925319')
    +line('M38 7L31 15L36 21L29 31L36 35L33 43L38 47L32 57',.65,'#fff3a6'),
  distortion: line('M10 20 Q12 14 18 14 M53 43 Q50 49 45 49',1.6,'#ab6b26'),
  shockHands: palm('M10 35 Q4 38 6 45 L14 56 Q20 59 23 54 L20 45 Q15 44 14 38 Q13 34 10 35Z')+group('translate(64 0) scale(-1 1)',palm('M10 35 Q4 38 6 45 L14 56 Q20 59 23 54 L20 45 Q15 44 14 38 Q13 34 10 35Z')),
  steam, yawn: group('translate(6 5) rotate(-11 32 42)',cover),
  censors: rect(18,34,28,9,2,'#542e24')+line('M21 37l4 4m0-4l-4 4 M29 40l3-4 2 4 M38 37v4m-2-2h4',1.3,white),
  horns: path('M8 14 Q3 8 7 1 Q11 7 22 10Z M42 10 Q54 7 57 1 Q61 8 56 14Z','#a064ca','#643586'),
  clown: oval(31,34,5,5,'url(#ruby)','#a32631')+oval(11,21,6,10,'#dc754d','#a43c28')+oval(53,21,6,10,'#dc754d','#a43c28')+line('M16 23L24 22 M40 22L48 23',2.4,'#468bc9'),
} as const;

type Recipe = readonly [Tone, keyof typeof eyes, keyof typeof brows, keyof typeof mouths, ...(keyof typeof fx)[]];
const recipes: Record<string, Recipe> = {
  '1f600':['yellow','open','none','grin'], '1f603':['yellow','tall','none','broad'], '1f604':['yellow','happy','none','grin'],
  '1f601':['yellow','happy','none','teeth'], '1f606':['yellow','tight','none','joyful'], '1f605':['yellow','happy','up','grin','sweat'],
  '1f923':['yellow','tight','none','broad','joyTears'], '1f602':['yellow','happy','none','joyful','joyTears'],
  '1f642':['yellow','open','none','slight'], '1f643':['yellow','open','up','slight'], '1fae0':['yellow','small','none','slight','melt'],
  '1faeb':['pale','small','worried','slash','crack'], '1f609':['yellow','wink','up','winkSmile'], '1f60a':['yellow','happy','up','smile','blush'],
  '1f607':['yellow','happy','none','slight','halo'], '1f970':['yellow','shut','none','smile','blush','loving'],
  '1f60d':['yellow','heart','none','loveSmile'], '1f929':['yellow','star','none','broad'],
  '1f618':['yellow','wink','none','kiss','kissHeart'], '1f617':['yellow','open','none','kiss'],
  '263a':['yellow','shut','up','slight','blush'], '1f61a':['yellow','shut','none','kiss','blush'], '1f619':['yellow','happy','none','pucker'],
  '1f972':['yellow','open','up','smile','tear'], '1f60b':['yellow','happy','none','lick'],
  '1f61b':['yellow','open','up','tongue'], '1f61c':['yellow','wink','up','winkTongue'], '1f92a':['yellow','uneven','one','tongue'],
  '1f61d':['yellow','tight','none','tongue'], '1f911':['yellow','dollar','none','money'],
  '1f917':['yellow','happy','none','grin','hug'], '1f92d':['yellow','happy','none','smile','handMouth'],
  '1fae2':['yellow','wide','high','littleO','openHand'], '1fae3':['yellow','uneven','worried','short','blush','peek'],
  '1f92b':['yellow','open','up','hush','hush'], '1f914':['yellow','open','thinking','short','think'],
  '1fae1':['yellow','open','up','flat','salute'], '1f910':['yellow','open','none','zip'],
  '1f928':['yellow','squint','one','flat'], '1f610':['yellow','open','none','flat'], '1f611':['yellow','flat','none','flat'],
  '1f636':['yellow','small','none','none'], '1fae5':['pale','small','none','short','dotted'],
  '1f636-200d-1f32b':['pale','open','worried','pensive','fog'], '1f60f':['yellow','squint','up','smirk'],
  '1f612':['yellow','sideways','low','deep'], '1f644':['yellow','roll','up','short'],
  '1f62c':['yellow','small','high','teeth'], '1f62e-200d-1f4a8':['pale','shut','up','o','exhale'],
  '1f925':['yellow','sideways','up','tremble','nose'], '1fae8':['pale','wide','high','wave','shake'],
  '1f642-200d-2194':['yellow','shut','none','frown','sidewaysMotion'], '1f642-200d-2195':['yellow','happy','none','slight','nodMotion'],
  '1f60c':['yellow','shut','up','smile'], '1f614':['yellow','shut','sad','pensive'], '1f62a':['pale','shut','sad','littleO','sleepy'],
  '1f924':['yellow','shut','none','smallOpen','drool'], '1f634':['yellow','shut','none','o','zzz'],
  '1fae9':['pale','tired','worried','wave'], '1f637':['yellow','open','worried','none','mask'],
  '1f912':['hot','shut','sad','frown','thermometer'], '1f915':['pale','open','sad','slash','bandage'],
  '1f922':['green','squint','worried','tremble','handMouth'], '1f92e':['green','tight','worried','spit','vomit'],
  '1f927':['yellow','tight','worried','none','sneeze'],
  '1f975':['hot','open','worried','worryOpen','heat'], '1f976':['cold','small','worried','teeth','ice'],
  '1f974':['yellow','uneven','skeptical','wave'], '1f635':['yellow','cross','none','gasp'],
  '1f635-200d-1f4ab':['pale','spiral','none','o'], '1f92f':['pale','wide','none','scream','exploding'],
  '1f920':['yellow','happy','none','broad','cowboy'], '1f973':['yellow','happy','up','pucker','blush','party'],
  '1f978':['yellow','open','none','none','disguise'], '1f60e':['yellow','none','none','smile','shades'],
  '1f913':['yellow','open','none','nerd','glasses'], '1f9d0':['yellow','open','one','flat','monocle'],
  '1f615':['yellow','open','skeptical','tremble'], '1fae4':['yellow','open','none','slash'],
  '1f61f':['yellow','wide','worried','frown'], '1f641':['yellow','open','none','frown'],
  '2639':['pale','open','sad','deep'], '1f62e':['yellow','open','up','o'], '1f62f':['pale','small','high','littleO'],
  '1f632':['yellow','wide','high','gasp'], '1f633':['yellow','wide','high','short','blush'],
  '1faea':['yellow','uneven','skeptical','wave','distortion'], '1f97a':['yellow','puppy','sad','frown'],
  '1f979':['yellow','puppy','worried','tremble','tear'], '1f626':['yellow','open','none','worryOpen'],
  '1f627':['yellow','open','worried','worryOpen'], '1f628':['cold','wide','worried','worryOpen'],
  '1f630':['cold','open','worried','smallOpen','sweat'], '1f625':['yellow','shut','sad','frown','sweat'],
  '1f622':['yellow','open','sad','pensive','cryTear'], '1f62d':['yellow','tight','sad','gasp','streams'],
  '1f631':['pale','wide','high','scream','shockHands'], '1f616':['yellow','tight','worried','wave'],
  '1f623':['yellow','tight','sad','tremble'], '1f61e':['yellow','shut','sad','frown'],
  '1f613':['yellow','shut','worried','slash','sweat'], '1f629':['yellow','shut','sad','worryOpen'],
  '1f62b':['yellow','tight','sad','worryOpen'], '1f971':['yellow','shut','worried','scream','yawn'],
  '1f624':['yellow','open','upset','pensive','steam'], '1f621':['red','open','angry','pensive'],
  '1f620':['hot','open','upset','pensive'], '1f92c':['red','open','angry','none','censors'],
  '1f608':['purple','open','angry','smirk','horns'], '1f47f':['purple','squint','angry','deep','horns'],
  '1f921':['pale','open','high','broad','clown'],
};

export const smileyFaceIds = Object.keys(recipes);
export function smileyFace(id: string): string | undefined {
  const recipe = Object.hasOwn(recipes,id) ? recipes[id] : undefined;
  if (!recipe) return;
  const [tone, eyesKind, brow, mouth, ...layers] = recipe;
  const [light, mid, shadow, rim] = palettes[tone];
  const inCloud = layers.includes('fog');
  const sphere = inCloud
    ? path('M13 40 C5 40 3 31 9 27 C4 21 9 15 15 15 C14 8 21 4 27 9 C31 3 39 4 43 10 C49 7 56 13 54 20 C62 22 63 31 56 35 C57 42 49 47 43 43 C39 50 29 50 25 44 C20 47 14 45 13 40Z','url(#cloud)','#819cab',1.2)
    : id === '1fae5'
    ? oval(32,32,27,26,`url(#sphere-${tone})`)+ '<rect width="64" height="64" fill="#fff" opacity=".28" clip-path="url(#crop)"/>'
    : oval(32,32,27,26,`url(#sphere-${tone})`,rim,1.5);
  const lighting = inCloud ? '' : '<g clip-path="url(#crop)">'
    + oval(32,32,27,26,'url(#lower-rim)')
    + oval(30,15,25,10,'url(#forehead)')
    + oval(32,32,25.6,24.6,'none','url(#rim-light)',1.15) + '</g>';
  const eyePair = eyesKind === 'heart' || eyesKind === 'star'
    ? eyes[eyesKind](18,-1) + eyes[eyesKind](46,1)
    : scaleAt(eyes[eyesKind](22.5,-1),22.5,27,1.34,1.4) + scaleAt(eyes[eyesKind](41.5,1),41.5,27,1.34,1.4);
  const face = sphere + lighting + (layers.includes('blush') ? fx.blush : '')
    + scaleAt(brows[brow],32,20,1.06,1.22) + eyePair + scaleAt(mouths[mouth],32,36,1.4,1.16)
    + layers.filter(layer => layer !== 'blush').map(layer => fx[layer]).join('');
  const transforms: Record<string,string> = {
    '1faea':'translate(3 7) rotate(-12 32 32) scale(.91 .82)',
    '1f643':'rotate(180 32 32)', '1f923':'translate(3 1) rotate(-23 32 32) scale(.93)',
    '1f607':'translate(2 4) scale(.94)', '1f636-200d-1f32b':'translate(2 1) scale(.94)',
    '1f62e-200d-1f4a8':'translate(-1 7) scale(.79)', '1fae1':'translate(0 4) scale(.94)',
    '1f92f':'translate(3 2) scale(.91)', '1f920':'translate(2 1) scale(.94)',
    '1f973':'translate(2 1) scale(.95)', '1f608':'translate(3 3) scale(.91)', '1f47f':'translate(2 3) scale(.93)',
  };
  return `<defs>${gradient('sphere-'+tone,light,mid,shadow)}<clipPath id="crop"><ellipse cx="32" cy="32" rx="27" ry="26"/></clipPath></defs>${facePaint}`
    + (transforms[id] ? group(transforms[id],face) : face);
}
