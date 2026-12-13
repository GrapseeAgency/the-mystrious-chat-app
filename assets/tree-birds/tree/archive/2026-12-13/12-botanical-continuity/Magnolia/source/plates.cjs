/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#263e2b',rose='#99542f',grey='#53645c',paper='#fbf7ee'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'UNDERSTORY    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
const self=data['01']
const yr=self.first_year.days
const census=y=>self.almanac.calendar[y-2].days
const note=fs.readFileSync(path.join(d,'flight.json'),'utf8')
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
  photos.push(await image(file,x,y,536))
  words+=cap(x,y+581,name)+small(x+536,y+578,att)
 }
 words+=rule(W,H-110)+text(48,H-65,a,23)+text(48,H-29,b,23)
 await plate(filename,W,H,words,photos)
}
const fall=JSON.parse(fs.readFileSync(path.join(d,'abscission.json'),'utf8'))['01']
const seen=Object.fromEntries(fall.samples.map(v=>[v.day,v]))
const site=Object.fromEntries(focus.samples.map(v=>[v.key,v]))
async function vital(){
 const W=1200,H=1960,photos=[]
 let words=heading(W,'01','Under the magnolia')
 const rows=[['Amber','Early gold',287],['Shed','The crown opens',300]]
 for(const [i,[file,label,day]]of rows.entries()){
   const x=48+i*568
   photos.push(await image(file,x,196,536))
   words+=cap(x,782,label)+small(x+536,777,'Day '+day)
   const b=seen[day]
   words+=text(x,830,int(b.attached)+' attached    /    '+int(b.airborne)+' in flight',23)
 }
 words+=rule(W,867)+title(48,934,'One blade from the outer crown')
 const a=[['BladeGreen','Summer'],['BladeOchre','Nine days before release'],['BladeDown','At rest']]
 for(const [i,[file,caption]] of a.entries()){
   const x=48+i*376
   photos.push(await image(file,x,968,352))
   words+=text(x,1364,caption,30,serif,pine)
 }
 photos.push(await image('Floor',48,1414,446))
 const n=seen[304]
 words+=label(539,1463,'DAY 304    /    YEAR 25')
 words+=text(539,1547,int(n.landed)+' leaves',57,serif,pine)
 words+=text(539,1601,'rest on the ground.',41,serif,pine)
 words+=text(539,1677,'As the leaves come off, the outer branches',24)
 words+=text(539,1714,'lift. Leaves tumble into the grass and',24)
 words+=text(539,1751,'darken after they settle.',24)
 words+=rule(W,1896)+text(48,1937,'Counts from the orchard in Blender. The ground view shows only part of the tree.',22)
 await plate('Understory',W,H,words,photos)
}
async function year(){
 const rows=[['Dormant','Overwintered','Day 78'],['Summer','In leaf','Day 182'],['FirstAmber','Autumn','Day 305'],['Rim','At the roots','Day 322']]
 await paired('First-Year','02','A place in the grass',rows,
   'This is the first season in the model. The stem grows from 26.5 to 44.0 cm.',
   'The lens stays fixed until the final view, which moves closer to the ground.')
}
async function comparison(){
 const W=1200,H=2180,photos=[]
 let words=heading(W,'03','Before and after')
 words+=title(48,229,'Budbreak')+title(616,229,'Understory')
 const rows=[['Dormant',2,78,'The young stem stands clear of the spring grass.'],
             ['Summer',2,182,'The same lower twig stays in place as the leader grows.'],
             ['Amber',25,287,'Leaf colour now follows remaining time on the twig.']]
 for(const [i,[file,yr,day,stmt]]of rows.entries()){
    const y=258+i*609
    photos.push(await picture('baseline/'+file,48,y,536),await image(file,616,y,536))
    words+=label(48,y+578,'Y'+yr+'    /    '+day)+text(244,y+581,stmt,31,serif,pine)
 }
 words+=rule(W,2087)+text(48,2140,'Year and day below each pair. Same lens, frame and size. The old renders are unchanged.',23)
 await plate('Before-and-After',W,H,words,photos)
}
async function floor(){
 const stages=[['Deep','In shade',182],['Gold','First arrivals',293],['Floor','Accumulation',304],['Wood','Lower layers',318],['Thin','Thinning',335],['Cold','Winter',365]]
 const rows=stages.map(([pic,name,d])=>[pic,name,'Day '+d+'  /  '+int(seen[d].landed)+' at rest'])
 await paired('Beneath-the-Crown','04','On the orchard floor',rows,
   'The camera is still. Counts cover all grounded leaf origins on the tree, not this crop.',
   'The litter gradually recedes. Its timing is an illustration, not a decay forecast.')
}
async function watch(){
 const steps=[['BladeGreen','Summer','green'],['BladeLate','The first yellow','late'],['BladeTurn','Colour moves in','turn'],['BladeOchre','Ochre','ochre'],['BladeHeld','The last instant','f00'],['BladeTip','First turn','f06'],['BladeHalf','Halfway down','f12'],['BladeSpin','Nearly down','f18'],['BladeDown','Settled','down'],['BladeDry','Four days later','dry']]
 const rows=steps.map(([pic,label,k])=>[pic,label,Math.round(site[k].base[2]*100)+' cm above ground'])
 await paired('One-Leaf','05','One leaf comes down',rows,
   'The close lens follows one leaf on its way down. Heights follow the base of its stalk.',
   'The last two positions are the same. Look for the changes in the drying blade.')
}
async function seasons(){
 const n=census(25)
 const rows=[['Bloom','Spring',int(n[78].Cup)+' flowers'],['Green','Summer',int(n[182].Blade)+' leaves'],
   ['Amber','Early gold','Day 287'],['Shed','In flight','Day 300'],['Bare','Late autumn','Day 312'],['Rest','Winter','Day 365']]
 await paired('Year-25','07','The changing canopy',rows,
   'The same orchard tree in its final recorded year. Flowers precede the new leaves.',
   'By winter the branches are bare apart from buds for the following season.')
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'06','From stem to canopy')
 const a=[['Age2',2],['Age3',3],['Age4',4],['FirstBloom',6],['Young',14],['Bloom',25]]
 for(const [i,[file,y]]of a.entries()){
  const x=48+496*(i%3),top=253+618*Math.floor(i/3)
  if(i%3===0)words+=title(48,top-24,i===0?'The first three summers, from a fixed camera':'Three springs, framed to the growing crown')
  pics.push(await image(file,x,top,480))
  words+=cap(x,top+526,'Year '+y)+small(x+480,top+523,i<3?census(y)[182].stem_diameter_mm_at_12cm.toFixed(2)+' mm stem':int(census(y)[78].Cup)+' cups')
 }
 words+=rule(W,1435)+text(48,1481,'Stem width is measured 12 cm above the ground. The sapling has no permanent arms yet.',24)
 words+=text(48,1516,'Each spring view is day 78. First flowers appear on temporary shoots before the main crown closes.',24)
 await plate('From-Stem-to-Canopy',W,H,words,pics)
}
async function profile(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'08','A life in the profile')
 const a=[['Seedling','Year 2  /  summer'],['Youth','Year 6  /  summer'],['Adolescent','Year 14  /  spring'],['Bloom','Year 25  /  blossom'],['Summer','Year 25  /  summer'],['Autumn','Year 25  /  autumn']]
 for(const [i,[file,cap]]of a.entries()){
  const x=48+436*(i%3),y=195+914*Math.floor(i/3)
  pics.push(await picture('Magnolia-Profile-'+file,x,y,416))
  words+=text(x,y+864,cap,35,serif,pine)
 }
 words+=rule(W,2020)+text(48,2062,'Blender views with the original verge and an example layout. The controls have their',24)
 words+=text(48,2096,'own backing so leaves can drift behind them. These are not app screenshots.',24)
 await plate('Life-in-Profile',W,H,words,pics)
}
(async()=>{sharp.concurrency(1);for (const action of [vital,year,comparison,floor,watch,growth,seasons,profile])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})

