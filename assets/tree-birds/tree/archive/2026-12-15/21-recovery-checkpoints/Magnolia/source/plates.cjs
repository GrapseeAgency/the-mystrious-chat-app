/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#24382c',rose='#855e38',grey='#53645c',paper='#faf8ee'
const text=(x,y,str,size=25,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'SILK    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
// Guard every printed date against the shot list emitted by Blender, including
// the separate adult flower study, which uses native frames rather than dates.
const framesByFile=new Map()
for (const g of ['spring','vein','join','loupe','air','bud','wood','tip','field','crown']) {
 const shots=JSON.parse(fs.readFileSync(path.join(d,g+'-shots.json'),'utf8'))
 for (const [spp,scene,lens,f,w,h,file] of shots) {
    if (scene!=='01'||framesByFile.has(file))throw Error('Study file mismatch: '+file)
    framesByFile.set(file,f)
 }
}
function checkDate(file,att) {
 const f=framesByFile.get(file)
 if (f===undefined)throw Error('Missing native shot: '+file)
 if (/^Day /.test(att)&&1144+Number(att.slice(4))===f)return
 if (/^Frame /.test(att)&&Number(att.slice(6))===f)return
 if (/^Year /.test(att)&&1144+(Number(att.slice(5))-1)*365===f)return
 if (/^\d/.test(att)&&Math.abs(Number(att)-f)<.005)return
 throw Error(file+': mismatched date '+att+' / '+f)
}
const self=data['01']
const yr=self.first_year.days
const census=y=>self.almanac.calendar[y-2].days
const note=fs.readFileSync(path.join(d,'flowerproof.json'),'utf8')
const focus=JSON.parse(note)
const int=n=>n.toLocaleString('en-US')
const small=(x,y,s)=>text(x,y,s,21,sans,rose,'text-anchor="end"')
const cap=(x,y,s)=>text(x,y,s,38,serif,pine)
const title=(x,y,s)=>text(x,y,s,38,serif,pine,'font-style="italic"')
async function paired(filename,num,headline,rows,a,b){
 const W=1200,N=rows.length/2,H=200+625*N+114,photos=[]
 let words=heading(W,num,headline)
 for(const [i,[file,name,att]]of rows.entries()){
  const x=48+568*(i%2),y=200+625*Math.floor(i/2)
  checkDate(file,att)
  if (/^Day /.test(name))checkDate(file,name)
  photos.push(await image(file,x,y,536))
  words+=cap(x,y+581,name)+small(x+536,y+578,att)
 }
 words+=rule(W,H-110)+text(48,H-65,a,23)+text(48,H-29,b,23)
 await plate(filename,W,H,words,photos)
}

async function leaf(){
 const rows=[['Sprig','Between the scales','Day 141'],['Reach','Reaching out','Day 150'],['Pinnate','From above','Day 175'],['Under','From below','Day 175'],['Turning','Green to gold','Day 272'],['AutumnUnder','Autumn light','Day 290']]
 await paired('One-Blade','01','A leaf through the year',rows,'The same leaf on the second-year shoot, from its first fold to autumn.','The pale underside follows the same ribs as the upper face.')
}
async function anatomy(){
 const rows=[['Upper','Along the shoot','Day 175'],['Network','The smaller veins','Day 175'],['Bridle','Back to the stalk','Day 175'],['Back','Looking up','Day 175'],['Yoke','Two flanks','Day 175'],['Loupe','Fine hairs','Day 175']]
 await paired('Silk','02','Under the leaf',rows,'From the stalk, the raised veins turn out into the green on either side.','The lower right image spans just 5.2 mm, with depth of field switched off.')
}
async function pairing(name,no,headline,rows,footer){
 const W=1584,H=247+805*rows.length+110,photos=[]
 let words=heading(W,no,headline)+title(48,225,'Unfurl')+title(802,225,'Silk')
 const prior=JSON.parse(fs.readFileSync(path.join(d,'baseline','inputs.json'),'utf8'))
 for(const [i,[file,subtitle]]of rows.entries()){
  if (prior[file].frame!==framesByFile.get(file)) throw Error(file+' does not match input')
  const y=247+805*i
  photos.push(await picture('baseline/'+file,48,y,734),await image(file,802,y,734))
  words+=cap(48,y+779,subtitle)+small(W-48,y+778,'Frame '+framesByFile.get(file))
 }
 words+=rule(W,H-95)+text(48,H-47,footer,25)
 await plate(name,W,H,words,photos)
}
async function compare(){
 await pairing('Rib-Comparison','03','The midrib up close',[
    ['Back','The smaller veins reach the midrib on the underside.'],
    ['Network','On the other face, they sweep towards the edge.'],
    ['AutumnUnder','A little green lingers beside the raised veins.']
  ],'Matching camera, light, time and samples. Both columns use the same leaf on the same shoot.')
}
async function adult(){
 const notes=JSON.parse(fs.readFileSync(path.join(d,'crown-check.json'),'utf8'))
 const ref=notes.observations.find(q=>q.frame===9721)
 if(!ref || !ref.active_station || ref.station_before.length<1) throw Error('No comparison')
 const n=ref.station_before.length, m=ref.station_after.length
 await pairing('Room-for-Light','04','Room for light',[
    ['Bower','Two neighbouring leaf stalks turn away from the central blade.'],
    ['Ripple','Closer, from the same direction.']
  ],'Year 25, day 182. Neighbouring blades passing through the central leaf: '+n+' before, '+m+' after. Same light, same lenses.')
}
async function release(){
 const rows=[1450,1455,1457,1463].map(f=>['Drift'+f,'Day '+(f-1144),'Frame '+f])
 await paired('Drifting','06','One leaf lets go',rows,'The leaf that opened on day 141, back in autumn. The camera follows its fall.','The motion is keyed in the scene. It is not a physical wind simulation.')
}
async function detail(){
 await pairing('Under-the-Lens','11','Five millimetres',[
    ['Loupe','Shorter fibres lie closer to the blade.']
  ],'A 5.2 mm field with depth of field off. This close, individual tapered strips remain visible.')
}
async function crown(){
 const rows=[['Bower','On the outer branch','9721'],['Ripple','Below the blade','9721'],['ShadeB','Late summer','9795'],['AmberB','First gold','9826'],['BronzeB','Autumn light','9830'],['LooseB','After the fall','9850']]
 await paired('Crown','12','High in the crown',rows,'A mature branch seen from below, in the twenty-fifth year. Numbers are Blender frames.','This is another leaf, not the one that fell in the second year.')
}
async function nap(){
 const rows=[['NewLeaf','Leaf and twig','1326'],['Swelling','The axil','1424'],['Part','The stalk parts','1466.32'],['Bared','An autumn scar','1473'],['WinterNode','Winter','1509'],['NewBud','Another spring','1610']]
 await paired('A-Leaf-and-Its-Bud','05','The scar stays',rows,'Follow another leaf base from summer to winter and back to spring.','Numbers are Blender frames. The bud and stalk share a node on the twig.')
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'07','From stem to canopy')
 const a=[['Age2',2],['Age3',3],['Age4',4],['FirstBloom',6],['Young',14],['Bloom',25]]
 for(const [i,[file,y]]of a.entries()){
  const x=48+496*(i%3),top=253+618*Math.floor(i/3)
  if(i%3===0)words+=title(48,top-24,i===0?'The first three summers, from a fixed camera':'Three springs, framed to the growing crown')
  if (framesByFile.get(file)!==1144+(y-2)*365+(i<3?182:78))throw Error(file+': age mismatch')
  pics.push(await image(file,x,top,480))
  words+=cap(x,top+526,'Year '+y)+small(x+480,top+523,i<3?census(y)[182].stem_diameter_mm_at_12cm.toFixed(2)+' mm stem':int(census(y)[78].Cup)+' centres')
 }
 words+=rule(W,1435)+text(48,1481,'Stem width is measured 12 cm above the ground. The sapling has no permanent arms yet.',24)
 words+=text(48,1516,'Day 78 in each spring. Centres include spent flowers that have lost some or all of their tepals.',24)
 await plate('From-Stem-to-Canopy',W,H,words,pics)
}
async function branch(){
 const rows=[['Fork7','Young wood','Year 7'],['Fork14','Thicker wood','Year 14'],['Hem14','Cork ridge','Year 14'],['Fork25','Older bark','Year 25']]
 const arm='trunk-lateSkirtLeft',root=self.main_forks[arm]
 const diam=JSON.parse(fs.readFileSync(path.join(d,'unions.json'),'utf8'))['01'].records.filter(q=>q.arm===arm)
 const size=y=>diam.find(q=>q.year===y&&q.frame===1144+(y-1)*365).diameter_mm.toFixed(2)
 if(root.at_birth_m!==1.8908||[7,14,25].map(size).join('/')!=='24.63/117.40/277.56')throw Error('Unexpected ring dimensions')
 await paired('Where-Wood-Meets','08','One growing fork',rows,'The low fork at '+root.at_birth_m.toFixed(2)+' m measures '+size(7)+', '+size(14)+' and '+size(25)+' mm at years 7, 14 and 25.','Diameters refer to the first ring. The arm presses out and the trunk rises around it.')
}
async function seasonal(){
 const rows=[['Case','Winter bud','458'],['Cup','In bloom','482'],['Heart','At the centre','485'],['Few',focus.tracked.release_frames.filter(f=>f>=489).length+' still attached','489'],['Bloom','Spring','9617'],['Summer','Green leaves','9721'],['Fall','Autumn','9830'],['Winter','Winter wood','9904']]
 await paired('Seasonal-Life','09','Spring to winter',rows,'The first four frames follow one flower in the survey. Then the view shifts to year 25.','Frame numbers follow the Blender timeline. The branches are bare again by day 365.')
}
async function phone(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'10','A life in the profile')
 const a=[['Seedling','Year 2  /  summer'],['Third','Year 3  /  summer'],['Fourth','Year 4  /  summer'],['Youth','Year 6  /  summer'],['Adolescent','Year 14  /  spring'],['Bloom','Year 25  /  blossom']]
 for(const [i,[file,cap]]of a.entries()){
   const x=48+436*(i%3),y=195+914*Math.floor(i/3)
   pics.push(await picture('Magnolia-Profile-'+file,x,y,416))
   words+=text(x,y+864,cap,35,serif,pine)
 }
 words+=rule(W,2020)+text(48,2062,'The camera steps back as the tree grows, keeping the base in one place.',24)
 words+=text(48,2096,'Native Blender views with the original verge. Example layout, not app screenshots.',24)
 await plate('Life-in-Profile',W,H,words,pics)
}
(async()=>{sharp.concurrency(1);sharp.cache(false);for(const action of [leaf,anatomy,compare,adult,nap,release,growth,branch,seasonal,phone,detail,crown])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})
