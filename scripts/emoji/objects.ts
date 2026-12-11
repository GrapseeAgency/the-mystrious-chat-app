import { cloud, drop, flame, glossy, gradient, group, heart, line, oval, path, rect, star } from './smileys';

const ink = '#4A2A08', ivory = '#fff8e8';
const brown = (art: string) => glossy('bark','#f1bc80','#b77b4e','#794322',art);
const gold = (art: string) => glossy('gold','#fff2a3','#ffc752','#ed971d',art);
const skull = oval(32,27,20,20,'url(#bone)','#846d63')+rect(20,39,24,16,4,'url(#bone)','#846d63')
  +oval(23,28,5,6,ink)+oval(41,28,5,6,ink)+path('M32 34 L29 40 H35Z',ink)+line('M26 46V54 M32 46V54 M38 46V54',1.45,'#846d63');
const bone = rect(-17,-2.5,34,5,2,'url(#bone)','#846d63')+oval(-17,-2,4,4,'url(#bone)','#846d63')
  +oval(17,2,4,4,'url(#bone)','#846d63');
const smile = line('M25 37 Q32 44 39 37'), ovalEyes = (fill=ink) => oval(22,27,2.7,4.2,fill)+oval(42,27,2.7,4.2,fill);
const brows = line('M17 21 L26 24 M38 24 L47 21',2.45);
const tongue = oval(32,44,5,2,'#ec7c83');
const catShell = path('M8 30 L6 8 Q8 5 11 7 L23 18 Q32 14 41 18 L54 7 Q57 5 58 8 L56 31 C61 49 48 58 32 58 C16 58 3 49 8 30Z','url(#gold)','#a76815')
  +path('M10 13L12 26L19 20 M54 13L52 26L45 20','#f49d85')
  +line('M10 37L18 40 M9 44L17 45 M54 37L46 40 M55 44L47 45',1,'#94571d')
  +path('M28 35 Q32 33 36 35 L32 39Z','#9f5032');
const catMouths: Record<string,string> = {
  '1f63a': ovalEyes()+path('M23 40 Q32 45 41 40 Q39 51 32 51 Q25 51 23 40Z',ink)+oval(32,47,4,2,'#f38a84'),
  '1f638': line('M17 29 Q22 20 27 29 M37 29 Q42 20 47 29')+rect(22,40,20,9,4,ivory,ink)+line('M28 41V48 M35 41V48',.8),
  '1f639': line('M17 29 Q22 20 27 29 M37 29 Q42 20 47 29')+path('M23 40 Q32 46 41 40 Q40 52 32 52 Q24 52 23 40Z',ink)+drop(14,36,.65,-40)+drop(50,36,.65,40)+tongue,
  '1f63b': heart(22,27,.30)+heart(42,27,.30)+path('M24 40 Q32 44 40 40 Q38 52 32 51 Q26 51 24 40Z',ink)+oval(32,47,4,2,'#ed8486'),
  '1f63c': line('M17 27 Q22 24 27 27 M37 28L47 25 M24 44Q37 45 42 40',2.3)+oval(24,28,1.7,2.2,ink)+oval(44,27,1.7,2.2,ink),
  '1f63d': line('M18 25 Q22 30 26 25 M38 25 Q42 30 46 25 M32 40 Q39 36 39 41 Q39 43 36 43 Q40 43 38 47 Q35 49 32 46',1.8)+oval(18,39,3,2,'#fc9c78')+oval(46,39,3,2,'#fc9c78'),
  '1f640': oval(22,28,4.5,5,ivory,ink)+oval(42,28,4.5,5,ivory,ink)+oval(22,28,2,2.8,ink)+oval(42,28,2,2.8,ink)+oval(32,45,5,7,ink)
    +oval(16,48,4,6,'#ffc653','#a76815')+oval(48,48,4,6,'#ffc653','#a76815'),
  '1f63f': ovalEyes()+line('M24 47 Q32 38 40 47 M17 23 L26 20 M38 20 L47 23')+drop(20,37,.76),
  '1f63e': brows+ovalEyes()+line('M24 47 Q32 38 40 47',2.2),
};
const monkey = oval(10,31,7,9,'url(#bark)','#6a3a24')+oval(54,31,7,9,'url(#bark)','#6a3a24')+oval(32,31,23,24,'url(#bark)','#6a3a24')
  +path('M14 37 C10 26 18 15 25 16 Q30 16 32 20 Q39 13 45 18 Q54 25 49 37 Q49 51 32 53 Q15 51 14 37Z','#eac298','#986244')
  +ovalEyes()+smile+oval(31,34,3,1.8,'#9b6745');
const paws = (x:number,y:number,rotate=0) => group(`translate(${x} ${y}) rotate(${rotate})`,
  path('M-8 8 C-11 5-10-4-8-6 Q-6-8-5-5 L-5-9 Q-3-12-1-9 L0-5 L1-10 Q3-12 5-9 L5-4 L7-6 Q10-5 10-2 Q11 8 6 11 Q-1 15-8 8Z','#b78359','#6a3a24')
  +line('M-5-5V0 M0-5V0 M5-4V1',.95,'#795138'));
const letter = rect(7,22,50,34,5,'url(#bone)','#987357')+line('M8 25L32 43 56 25 M8 52L23 38 M56 52L41 38',1.6,'#b79072');
const heartColors = {
  '2764':['#ffb59f','#ef454b','#ae2134','#932834'],
  '1fa77':['#ffe6ee','#f693bd','#d9598b','#aa3869'],
  '1f9e1':['#ffe6a1','#f68b3c','#d65620','#a84b20'],
  '1f49b':['#fff5b0','#ffce49','#e5911d','#b87410'],
  '1f49a':['#e0f7b4','#8bc846','#508f32','#3f702a'],
  '1f499':['#d0edff','#48a8e7','#206bb9','#20578c'],
  '1fa75':['#ecfbff','#8bdafa','#44a2c6','#2e7bb8'],
  '1f49c':['#f9dbff','#b17de1','#7943ad','#633682'],
  '1f90e':['#eec098','#b17347','#7a4229','#5a321f'],
  '1f5a4':['#aba1a0','#585055','#2e292f','#242125'],
  '1fa76':['#f0eeee','#b5adb3','#7d747e','#655d67'],
  '1f90d':['#fff','#efe9e5','#cbc0bb','#a49488'],
} as const;
const coloredHeart = (id:keyof typeof heartColors,x=32,y=34,s=1.63) => {
  const [l,m,d,r]=heartColors[id];
  return `<defs>${gradient('heart-'+id,l,m,d)}</defs>`+heart(x,y,s,`url(#heart-${id})`,r);
};
const sparkles = star(15,13,7,'#fff19a','#c18b2b',4)+star(52,23,5,'#fff3ad','#c18b2b',4)+star(45,47,6,'#ffdd79','#c18b2b',4);
const puff = cloud(20,39,.83)+line('M26 38 Q43 23 59 25 M33 42 Q49 34 58 35 M37 47Q54 43 61 45',3,'#97b5c8');
const tail = path('M17 49L12 60L31 51Z','url(#cloud)','#7799b2');
const balloon = (fill='url(#cloud)') => tail+rect(5,8,54,44,14,fill,'#7799b2');
const dots = [22,32,42].map(x=>oval(x,31,2.6,2.6,'#567382')).join('');
const digits = line('M7 28L13 22 V39 M20 25Q26 18 31 25V34Q26 43 20 35Z M37 25Q42 18 48 25V34Q42 43 37 35Z M7 46Q29 47 54 41 M13 51Q31 52 48 47',2.85,'#bc2c32');
const objects: Record<string,string> = {
  '1f480': glossy('bone','#fff','#eee7da','#b9a79d',skull),
  '2620': glossy('bone','#fff','#eee7da','#b9a79d',group('translate(32 47) rotate(29)',bone)+group('translate(32 47) rotate(-29)',bone)+group('translate(7 0) scale(.78)',skull)),
  '1f4a9': brown(path('M13 39 Q5 37 10 29 Q15 22 22 22 Q17 18 26 13 Q34 10 31 4 Q48 9 45 18 Q53 21 53 29 Q61 30 56 39 Q63 43 58 51 Q55 57 32 58 Q6 59 5 50 Q4 42 13 39Z','url(#bark)','#724025')+oval(22,36,5,6,ivory)+oval(42,36,5,6,ivory)+oval(22,36,2.4,3,ink)+oval(42,36,2.4,3,ink)+path('M22 46Q32 51 42 46Q39 55 32 54Q25 54 22 46Z',ivory)),
  '1f479': path('M10 21 L13 4 L23 13 L41 13 L51 4 L54 21 Q63 42 47 55 Q31 65 15 53 Q3 46 10 21Z','url(#ruby)','#b83a14')+brows+ovalEyes()+oval(32,32,6,5,'#f48464','#ab402b')+path('M17 44 Q32 39 47 44 L42 53 H22 Z',ink)+path('M19 44L25 44 23 51Z M39 44H45L41 51Z',ivory)+line('M16 21Q19 15 23 17 M48 21Q45 15 41 17',2.3,'#fff0cc'),
  '1f47a': path('M31 9 Q16 7 12 18 Q5 26 12 43 Q18 57 32 57 Q50 57 53 43 Q59 25 51 16 Q45 8 31 9Z','url(#ruby)','#b83a14')+path('M14 24 Q15 10 31 11 Q45 9 51 24 L41 18 L31 20 L22 17 Z','#292024')+brows+ovalEyes()+path('M30 30 Q34 24 39 28 L55 33 Q63 40 55 42 L33 40Z','#ff8c68','#a83a25')+line('M21 46 Q32 43 42 48',2.1),
  '1f47b': path('M13 29 Q13 7 31 6 Q53 5 53 29 L59 38 Q64 46 54 47 L50 43 Q49 58 40 56 Q35 61 30 56 Q22 62 17 52 Q11 54 11 46 Q3 49 3 42 Q3 39 13 29 Z','url(#cloud)','#8f9eb3')+oval(22,27,3,4.5,ink)+oval(42,27,3,4.5,ink)+path('M23 36 Q32 44 41 36 Q40 50 31 49 Q25 49 23 36 Z',ink)+oval(33,46,4,3,'#ec8fac'),
  '1f47d': path('M32 5 Q56 5 57 24 Q58 41 40 55 Q32 62 24 55 Q6 41 7 24 Q8 5 32 5Z','#b5db76','#568448')+group('rotate(29 20 29)',oval(20,29,5.3,10,ink)+oval(18,26,1.35,2.7,ivory))+group('rotate(-29 44 29)',oval(44,29,5.3,10,ink)+oval(42,26,1.35,2.7,ivory))+line('M27 46 Q32 49 37 46',1.5),
  '1f47e': path('M10 15H17V9H24V16H40V9H47V15H54V24H60V45H54V34H49V49H40V43H24V49H15V34H10V45H4V24H10Z','#ae7bd9','#5e3d90')+rect(17,24,9,7,0,ivory)+rect(38,24,9,7,0,ivory)+rect(26,34,12,5,0,'#614184'),
  '1f916': rect(9,16,46,42,8,'url(#cloud)','#648797')+rect(17,39,30,10,3,'#668a9f')+oval(21,31,4,4,'#65cfe9','#456b7b')+oval(43,31,4,4,'#65cfe9','#456b7b')+line('M32 16V8 M5 28V43 M59 28V43 M22 43V46 M29 43V46 M36 43V46 M43 43V46',2,'#53778a')+oval(32,6,4.5,4.5,'url(#ruby)','#aa3541'),
  ...Object.fromEntries(Object.entries(catMouths).map(([id, marks])=>[id,gold(catShell+marks)])),
  '1f648': brown(monkey+paws(21,27,-15)+paws(43,27,15)),
  '1f649': brown(monkey+paws(9,36,-20)+paws(55,36,20)),
  '1f64a': brown(monkey+paws(25,42,-32)+paws(39,42,32)),
  '1f48c': glossy('bone','#fff','#f5ecdd','#dbc8b1',letter+heart(32,21,.65)),
  '1f498': coloredHeart('1fa77')+line('M10 51 L53 13',2.8,'#ce9b52')+path('M48 12 L58 8 L57 20Z','#fff0b0','#a87426')+path('M6 48 L13 45 L19 43 L15 50 L15 55 L10 56Z','#dc6c86','#a23551'),
  '1f49d': coloredHeart('1fa77')+path('M25 11H33L42 47L35 52Z','#ffd65b','#ad782b')+line('M10 27Q31 36 56 23',4,'#f5b747')+path('M31 28 C7 32 6 13 17 16 Q26 18 31 28 C37 10 54 12 50 21 Q47 28 31 28Z','#efb935','#aa7527'),
  '1f496': coloredHeart('1fa77')+sparkles,
  '1f497': coloredHeart('1fa77',32,35,1.84)+heart(32,34,1.27,'url(#ruby)','#ad3060')+heart(32,33,.72,'#ff9cb5','#c34d79'),
  '1f493': coloredHeart('1fa77',32,34,1.46)+line('M7 28Q2 35 8 43 M57 26Q63 34 58 44 M11 26Q8 32 11 36 M53 25Q56 31 53 37',1.75,'#de628d'),
  '1f49e': coloredHeart('1fa77',21,24,.80)+heart(46,43,.89)+line('M9 40Q17 56 33 56 L28 50 M55 25Q48 9 31 9 L36 15',1.8,'#d665a0'),
  '1f495': coloredHeart('1fa77',23,40,1.08)+heart(47,20,.75),
  '1f49f': rect(8,8,48,48,12,'#f39ac5','#bb558c')+coloredHeart('1f90d',32,34,1.13),
  '2763': coloredHeart('2764',32,27,1.31)+oval(32,52,5.8,5.8,'url(#ruby)','#932834'),
  '1f494': coloredHeart('2764')+path('M34 12 L26 25 L35 29 L27 41 L32 51 L30 41 L41 27 L31 24 L39 13Z','#501d2a'),
  '2764-200d-1f525': flame(32,35,1.01)+coloredHeart('2764',32,42,1.08)+flame(47,25,.39),
  '2764-200d-1fa79': coloredHeart('2764')+group('rotate(-31 32 33)',rect(11,26,43,14,4,'#edc596','#a47852')+rect(24,27,15,12,2,'#fff0d8')+line('M15 30H20 M15 35H20 M43 30H49 M43 35H49',1,'#9a6b4f')),
  ...Object.fromEntries(Object.keys(heartColors).map(id=>[id,coloredHeart(id as keyof typeof heartColors)])),
  '1f48b': path('M6 32 C15 25 21 17 27 17 Q30 18 32 22 Q38 16 42 19 Q51 24 59 32 Q46 48 33 50 Q18 48 6 32Z','url(#ruby)','#a12c45')+line('M8 32Q19 35 26 32Q31 35 37 32Q46 34 58 32',2,'#862d44')+line('M21 41Q27 45 34 45',1.6,'#ffacac'),
  '1f4af': group('rotate(-10 32 32)',digits),
  '1f4a2': line('M18 8 Q21 24 31 22 Q41 24 46 8 M56 19 Q40 22 42 32 Q40 43 56 47 M46 55 Q42 40 31 42 Q19 41 17 56 M7 46 Q23 42 21 32 Q22 21 7 17',4,'#c73d36'),
  '1faef': cloud(30,47,1.0)+paws(22,25,-41)+paws(42,27,44)+line('M18 46Q32 49 45 45',2,'#bc796a'),
  '1f4a5': path('M28 3 L35 18 L48 9 L48 25 L62 27 L50 39 L59 51 L42 48 L36 62 L27 47 L12 56 L14 41 L3 34 L17 26 L11 12 L25 18Z','url(#fire)','#b83a14')+star(32,34,16,'#fff5a0','#e9a435',7),
  '1f4ab': oval(32,33,24,10,'none','#ce8729',3)+line('M9 36Q31 48 55 34',1.8,'#ffe08c')+star(43,22,9,'url(#fire)','#c88723')+star(21,36,6,'#ffe27f','#c88723'),
  '1f4a6': drop(15,33,1.18,-25)+drop(33,22,1.36,13)+drop(47,45,1.13,35),
  '1f4a8': puff,
  '1f573': oval(32,36,27,17,'#726575','#4a424c',2)+oval(32,37,24,13,'#211f2a','#3e3242')+line('M12 29 Q32 18 51 30',2,'#b09aa8'),
  '1f4ac': balloon()+dots,
  '1f441-200d-1f5e8': balloon()+path('M15 30 Q32 11 49 30 Q32 49 15 30Z',ivory,'#68838e')+oval(32,30,8,8,'#6eaaac','#49767b')+oval(32,30,3.9,4.3,ink)+oval(30,27,1.4,1.4,ivory),
  '1f5e8': group('translate(0 1) scale(1 .96)',balloon('#f6f6ee'))+line('M16 25 H48 M16 33 H41 M16 41 H34',1.6,'#6b8795'),
  '1f5ef': path('M11 20L4 10L21 12L26 4L34 13L48 6L49 19L61 22L54 34L61 44L45 43L44 55L31 47L16 60L18 45L6 43L12 33L3 27Z','#ffeb99','#bb7652')+line('M23 24L35 24L28 33H39L31 42',2,'#996141'),
  '1f4ad': cloud(33,27,1.25)+oval(20,49,5,4,'url(#cloud)','#8ba8bb')+oval(11,56,3.2,2.8,'url(#cloud)','#8ba8bb'),
  '1f4a4': line('M29 6H58L33 27H59 M15 28H35L18 44H36 M6 46H20L8 58H21',3.9,'#4087b9')+line('M30 5H56 M16 27H33 M7 45H18',1.1,'#94ddf0'),
};
export const emotionObjectIds = Object.keys(objects);
export const emotionObject = (id:string) => Object.hasOwn(objects,id) ? objects[id] : undefined;
