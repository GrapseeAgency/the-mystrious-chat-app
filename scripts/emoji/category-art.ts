import { flame, glossy, group, line, oval, path, rect } from './smileys';

export const skinLut: Record<string, readonly [string,string,string,string]> = {
  '1f3fb':['#fff0d8','#fadcbf','#e0b28d','#b57e46'],
  '1f3fc':['#f7e3c2','#e0bb95','#c2946a','#96683a'],
  '1f3fd':['#ebc79e','#bf8f68','#9c6a44','#75502e'],
  '1f3fe':['#e9b484','#b6784b','#824f31','#57331a'],
  '1f3ff':['#b58d74','#825a45','#573a2d','#2b1d16'],
};
const palm = 'M20 32 Q25 30 30 24 L32 10 Q35 4 40 7 Q45 10 42 21 L41 27 H51 Q58 27 57 35 L53 51 Q51 57 43 57 H26 Q19 56 17 51Z';
function thumbsUp(tone?:string) {
  const [l,m,d,r] = tone ? skinLut[tone] : ['#fff3ac','#ffcc54','#e49c2c','#b87410'];
  return glossy('skin', l,m,d,
    rect(8,32,13,25,4,'url(#skin)',r)+path(palm,'url(#skin)',r)+line('M45 33 H56 M44 39 H56 M43 45 H54 M42 51 H52',.95,r)
    +line('M32 24 L35 14 M23 35 V50',1,'#ffffff65'));
}
const fox = path('M9 29L7 5L25 19Q32 17 39 19L57 5L55 31Q59 44 32 59Q5 45 9 29Z','url(#fox)','#983d1f')
  +path('M12 12 L15 27 L21 20 M52 12 L49 27 L43 20','#eea18a')
  +path('M9 34 Q22 33 32 51 Q42 33 55 34 Q51 48 32 59 Q13 48 9 34Z','#fff0da')
  +oval(20,31,2.4,3.2,'#4a2a08')+oval(44,31,2.4,3.2,'#4a2a08')+oval(32,50,4,3,'#4a2a08');
const samples: Record<string,string> = {
  '1f525':flame(32,32,1),
  '1f98a':glossy('fox','#ffca8a','#ee813f','#ba4e24',fox),
  '1f34e':path('M32 18 Q12 6 7 28 Q4 43 19 56 Q23 59 32 55 Q41 59 45 56 Q61 44 57 28 Q52 8 32 18Z','url(#ruby)','#b83a14')
    +line('M32 21 Q31 12 37 6',2.25,'#694724')+path('M34 13 Q40 3 51 8 Q43 16 34 13Z','#8cab49','#527430')+oval(17,28,4.3,7,'#ffb99a'),
  '1f680':group('rotate(37 32 32)',path('M29 41Q24 56 32 63Q42 54 36 41Z','url(#fire)','#b83a14')
    +path('M24 33L16 43V52L26 47 M40 33L48 43V52L38 47Z','url(#ruby)','#b83a14')
    +path('M32 3 Q44 10 44 25 L39 45 H25 L20 25Q20 10 32 3Z','url(#cloud)','#7796ad')
    +path('M24 15 Q26 8 32 3 Q39 8 41 15Z','url(#ruby)','#b83a14')+oval(32,26,6,6,'url(#water)','#2e7bb8')),
  '26bd':oval(32,32,25,25,'url(#cloud)','#66737d')+path('M32 22L42 29L38 41H26L22 29Z M18 10L22 16L16 25L8 24 M46 10L42 16L48 25L56 24 M10 44L19 43L24 52L20 55 M54 44L45 43L40 52L44 55','#45424c')
    +line('M32 22V13 M42 29L48 25 M38 41L45 43 M26 41L19 43 M22 29L16 25',1.4,'#798996'),
  '1f4a1':path('M32 6 Q51 6 51 24 Q51 33 41 40 L40 48 H24 L23 40 Q13 33 13 24 Q13 6 32 6Z','url(#fire)','#b87410')
    +rect(23,46,18,11,3,'#b9c3c5','#758f99')+line('M25 50H39 M26 54H38 M27 30 L32 36 L37 30 M32 36V46',1.3,'#886128')+line('M20 19 Q22 13 28 12',2,'#fff6ab'),
  '2705':glossy('leaf','#c5f59f','#73bd51','#468637',rect(6,6,52,52,10,'url(#leaf)','#467a37')+line('M18 33L28 42 46 22',5,'#fffdf0')),
  '1f1e7-1f1e9':glossy('flag','#72a983','#266f54','#124b3d',rect(4,13,56,38,4,'url(#flag)','#174b39')+oval(29.2,32,11,11,'url(#ruby)','#a82637')),
};
export function categoryArt(id:string): string | undefined {
  if (id === '1f44d') return thumbsUp();
  const tone = /^1f44d-(1f3f[b-f])$/.exec(id)?.[1];
  if (tone) return thumbsUp(tone);
  return Object.hasOwn(samples,id) ? samples[id] : undefined;
}
