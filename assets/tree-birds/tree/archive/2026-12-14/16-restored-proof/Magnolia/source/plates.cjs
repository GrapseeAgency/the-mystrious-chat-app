/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#24382c',rose='#9c4657',grey='#53645c',paper='#fbf7f1'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'CIRCLET    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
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

const site=JSON.parse(fs.readFileSync(path.join(d,'circlet.json'),'utf8')).poses['01']
const limb=site.arms['trunk-lateSkirtLeft']
const width=y=>limb.width_mm[limb.years.indexOf(y)].toFixed(1)+' mm'
async function scar(){
 const rows=[['NewLeaf','Leaf stalk','Summer'],['LeafTurns','Last days','Autumn'],['Aside','Fresh scar','Day 1'],['Open','Drying','Day 9'],['WinterNode','Winter rest','Day 44'],['Closing','New bark','Next spring']]
 await paired('Circlet','01','Where a leaf grew',rows,'Follow the third leaf on the young leader. The warm ridge circles the stem.','Dark dots mark the former veins. The new wood gradually covers this little scar.')
}
async function limbYears(){
 const rows=[6,7,10,14,19,25].map(y=>['Fork'+y,'Year '+y,width(y)])
 await paired('First-Fork','02','A branch grows in',rows,'The same fork, each winter. Widths describe the first control ring of the branch.','The camera pulls back as the wood spreads. The branch stays at the same height.')
}
async function seasons(){
 const rows=[['Case','Winter bud','458'],['Cup','In bloom','482'],['Heart','At the centre','485'],['Few','Three left','489'],['Ground','Tepal fall','9633'],['Summer','Green leaves','9721'],['Fall','Autumn','9830'],['Winter','Winter wood','9904']]
 await paired('Seasonal-Life','03','The flower and the tree',rows,'The first four frames follow one flower in the survey. Then the view shifts to year 25.','Frame numbers follow the Blender timeline. The branches are bare again by day 365.')
}
async function leader(){
 const rows=[['Before','Before budbreak','Day 78'],['Flush','New shoot','Day 124'],['Twig','Side branch','Day 132'],['Blade','Blade opens','Day 175'],['YoungStem','Summer canopy','Day 182'],['YoungRest','First winter','Day 365']]
 await paired('First-Leaves','04','Stem and leaf',rows,'The same young plant in year two. The middle pair looks closer at the opening shoot.','The first and last pairs share a lens. The early laterals spread as the first leaves grow.')
}
async function reverse(){
 const rows=[['Scale02','A young stem','Winter'],['Winter00','Leaf 01','Ochre'],['Winter01','Leaf 02','Dawn'],['Winter02','Leaf 03','Ivory'],['Winter03','Leaf 04','Jade'],['Reverse6','First fork','Year 6']]
 await paired('The-Other-Side','09','Looking around the stem',rows,'Different leaves leave different marks. The first five views revisit frame 1509.','The last looks back across the first main fork from the other side. Widening is local.')
}
async function matched(){
 const W=1200,H=2180,photos=[]
 let words=heading(W,'06','At the same distance')+title(48,229,'Anthesis')+title(616,229,'Circlet')
 const rows=[['NewLeaf','SUMMER','The petiole meets the young stem.'],['WinterNode','WINTER','The leaf has gone; the seat remains.'],['Fork14','YEAR 14','The shoulder broadens under the branch.']]
 for(const [i,[file,y0,stmt]]of rows.entries()){
    const y=258+i*609
    photos.push(await picture('baseline/'+file,48,y,536),await image(file,616,y,536))
    words+=label(48,y+578,y0)+text(236,y+581,stmt,31,serif,pine)
 }
 words+=rule(W,2087)+text(48,2140,'Both editions rendered at the same frame, lens, position and camera angle.',23)
 await plate('Bark-Comparison',W,H,words,photos)
}
async function phone(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'07','A life in the profile')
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
async function phoneCompare(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'08','More room to grow')
 for(const [i,[file,cap]]of [['Seedling','Year 2'],['Youth','Year 6'],['Bloom','Year 25']].entries()){
   for(let j=0;j<2;j++){
    const x=48+436*i,y=195+914*j
    pics.push(await picture((j?'':'baseline/')+'Magnolia-Profile-'+file,x,y,416))
    words+=text(x,y+864,cap+'  /  '+(j?'Nurse':'Mirror'),35,serif,pine)
   }
 }
 words+=rule(W,2020)+text(48,2062,'Top: the fixed lens from Anthesis. Below: Circlet moves closer to the young tree.',24)
 words+=text(48,2096,'The original framing returns at maturity. Illustrative screens, not a live app.',24)
 await plate('Profile-Comparison',W,H,words,pics)
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'05','From stem to canopy')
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
(async()=>{sharp.concurrency(1);for (const action of [scar,limbYears,seasons,leader,growth,matched,phone,phoneCompare,reverse])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})

