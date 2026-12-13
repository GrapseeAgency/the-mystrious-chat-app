/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#24382c',rose='#9c4657',grey='#53645c',paper='#fbf7f1'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'ANTHESIS    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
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
  photos.push(await image(file,x,y,536))
  words+=cap(x,y+581,name)+small(x+536,y+578,att)
 }
 words+=rule(W,H-110)+text(48,H-65,a,23)+text(48,H-29,b,23)
 await plate(filename,W,H,words,photos)
}

const centre=Object.fromEntries(focus.tracked.samples.map(x=>[x.label,x]))
const census25=Object.fromEntries(focus['01'].samples.filter(x=>x.year==25).map(x=>[x.day,x]))
async function release(){
 const W=1200,H=1932,photos=[]
 let words=heading(W,'01','Nine tepals fall away')
 const rows=[['Full',485],['Part',487],['Few',489],['Gone',491]]
 for(const [i,[name,frame]]of rows.entries()){
  const x=48+568*(i%2),y=200+622*Math.floor(i/2)
  photos.push(await image(name,x,y,536))
  const N=centre[frame].attached
  words+=text(x,y+589,N+' still attached',39,serif,pine)+small(x+536,y+583,'Frame '+frame)
 }
 words+=rule(W,1450)
 photos.push(await image('Heart',48,1481,342))
 words+=label(435,1523,'TERMINAL 558    /    MATURE SURVEY')
 words+=text(435,1608,'The same flower',54,serif,pine,'font-style="italic"')
 words+=text(435,1666,'The outer pieces of the cup come loose first.',25)
 words+=text(435,1707,'As the inner ones fall, the small green centre',25)
 words+=text(435,1748,'stays on the twig. This one will bear fruit.',25)
 words+=rule(W,1854)+text(48,1900,'The four views above follow one native flower. The detail shows the same cup from above.',22)
 await plate('Anthesis',W,H,words,photos)
}
async function opening(){
 const rows=[['Case','The casing','450'],['First','First pink','468'],['Shell','Folded','471'],['Opening','Unfurling','475'],['Cup','The open cup','481'],['Heart','Through the rim','482']]
 await paired('One-Flower','02','Inside a flower',rows,'The camera starts close to the bud and moves back to watch its nine parts open.','Numbers are survey frames. The last view looks down on the ring of stamens.')
}
async function fruits(){
 const rows=[['Cup','Open','481'],['Few','Last petals','489'],['Gone','Exposed centre','491'],['Ovary','Still on the twig','500'],['Set','Summer fruit','601'],['Fruit','The seeds show','687']]
 await paired('From-Flower-to-Fruit','03','One fertile tip',rows,'Each view follows tip 558 in the mature survey. Only some flowers become fruit.','The camera moves closer after the last tepals fall. Numbers indicate Blender frames.')
}
async function comparison(){
 const W=1200,H=2180,photos=[]
 let words=heading(W,'05','Before and after')
 words+=title(48,229,'Understory')+title(616,229,'Anthesis')
 const rows=[['FirstBloom',6,'The first flowers sit on the young, open framework.'],
             ['Young',14,'A taller crown keeps the same off-centre outline.'],
             ['Bloom',25,'Late cups open beside the first shedding flowers.']]
 for(const [i,[file,y0,stmt]]of rows.entries()){
    const y=258+i*609
    photos.push(await picture('baseline/'+file,48,y,536),await image(file,616,y,536))
    words+=label(48,y+578,'YEAR '+y0)+text(236,y+581,stmt,31,serif,pine)
 }
 words+=rule(W,2087)+text(48,2140,'Same tree, camera and calendar day 78 in each pair. The earlier renders are unchanged.',23)
 await plate('Before-and-After',W,H,words,photos)
}
async function year(){
 const rows=[['Early','Breaking bud','Day 55'],['Budding','First cups','Day 65'],['Bloom','Full spring','Day 78'],['Fire','Falling petals','Day 88'],['Spent','Last flowers','Day 103'],['New','New leaves','Day 130'],['Summer','Summer','Day 182'],['Fall','Autumn','Day 291'],['Winter','Winter','Day 365'],['Ground','On the grass','Day 94']]
 await paired('Year-25','06','A year in the orchard',rows,
  'Year 25 in the long calendar. The final image returns to spring, this time under the branches.',
  'On day 94, '+int(census25[94].at_rest)+' tepals are resting on the ground below the whole crown.')
}
async function flight(){
 const q=JSON.parse(fs.readFileSync(path.join(d,'tepal-flight.json'),'utf8')).samples
 const rows=[['Loose','At the flower','drop00'],['Over','First turn','drop02'],['Air','In flight','drop05'],['Near','Near the grass','drop09'],['Resting','On the meadow','drop12'],['Dry','Six days later','493']].map(([name,title,key])=>[name,title,(q.find(x=>x.label===key).origin[2]*100).toFixed(1)+' cm'])
 await paired('A-Single-Tepal','08','From flower to grass',rows,
 'Look in the centre of each view. The camera follows one original tepal as it falls and turns.',
 'Heights follow the base of the tepal, measured above the reference ground plane.')
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'04','From stem to canopy')
 const a=[['Age2',2],['Age3',3],['Age4',4],['FirstBloom',6],['Young',14],['Bloom',25]]
 for(const [i,[file,y]]of a.entries()){
  const x=48+496*(i%3),top=253+618*Math.floor(i/3)
  if(i%3===0)words+=title(48,top-24,i===0?'The first three summers, from a fixed camera':'Three springs, framed to the growing crown')
  pics.push(await image(file,x,top,480))
  words+=cap(x,top+526,'Year '+y)+small(x+480,top+523,i<3?census(y)[182].stem_diameter_mm_at_12cm.toFixed(2)+' mm stem':int(census(y)[78].Cup)+' centres')
 }
 words+=rule(W,1435)+text(48,1481,'Stem width is measured 12 cm above the ground. The sapling has no permanent arms yet.',24)
 words+=text(48,1516,'Day 78 in each spring. Centres include spent flowers that have lost some or all of their tepals.',24)
 await plate('From-Stem-to-Canopy',W,H,words,pics)
}
async function profile(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'07','A life in the profile')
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
(async()=>{sharp.concurrency(1);for (const action of [release,opening,fruits,growth,comparison,year,profile,flight])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})

