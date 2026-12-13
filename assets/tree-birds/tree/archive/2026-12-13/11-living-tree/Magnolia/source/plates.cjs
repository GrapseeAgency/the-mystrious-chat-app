/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#183d32',rose='#865562',grey='#53645c',paper='#f8f6f1'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'BUDBREAK    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
const self=data['01']
const yr=self.first_year.days
const census=y=>self.almanac.calendar[y-2].days
const note=fs.readFileSync(path.join(d,'terminals.json'),'utf8')
const focus=JSON.parse(note).primaries[0]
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
async function vital(){
 const W=1200,H=1880,photos=[]
 let words=heading(W,'01','A season of new wood')
 for(const [i,[file,attr,detail]]of [['Dormant','The overwintered twig','26.5 cm'],['Summer','The second shoot','44.0 cm']].entries()){
   const x=48+i*568
   photos.push(await image(file,x,196,536))
   words+=cap(x,779,attr)+small(x+536,775,detail)
 }
 words+=text(48,831,'One fixed lens. The leader grows taller, then continues to thicken at its base.',25)
 words+=rule(W,870)
 const age=focus.year_at_rest
 const rows=[['Early','First flowers','Year 6'],['Young','Filling out','Year 14'],['Mature','Mature spring','Year 25'],
             ['Site-1','A flower opens','Year '+(age-1)],['Site-3','A resting bud','Year '+age],['Site-5','In bloom again','Year '+(age+1)]]
 for(const [i,[file,label,attr]]of rows.entries()){
   const x=48+376*(i%3),y=903+427*Math.floor(i/3)
   photos.push(await image(file,x,y,352))
   words+=text(x,y+394,label,32,serif,pine)+small(x+352,y+391,attr)
 }
 words+=rule(W,1755)+text(48,1800,'Below the crowns: one site on a single branch, photographed in three springs.',23)
 words+=text(48,1837,'The close lens moves in for the narrow bud. Heights above refer to the main stem.',23)
 await plate('Budbreak',W,H,words,photos)
}
async function year(){
 const days=[78,106,124,134,144,182,305,365]
 const names=['Dormant','Flush','New','Extend','Bough','Summer','Ochre','Rest']
 const caps=['One lateral','First leaf','Leader extends','A new branch','Leaves open','Fully in leaf','Autumn','Next winter']
 const rows=days.map((day,i)=>[names[i],caps[i],'Day '+day+'  /  '+(yr[day].leader_tip_mm/10).toFixed(1)+' cm'])
 await paired('Shoot-by-Shoot','02','The first season',rows,
 'Start and end at the same distance from the sapling. Heights are to the leader tip.',
 'The stem thickens from 9.78 to 13.25 mm. The lower branch stays 21.8 cm up.')
}
async function comparison(){
 const W=1280,H=2316,photos=[]
 let words=heading(W,'03','Before and after')
 words+=title(48,231,'First Light')+title(656,231,'Budbreak')
 const rows=[['Winter','Renewed',78,'The upper shoot is still inside the winter bud.'],['Bronze','Copper',137,'The new lateral emerges as the leader clears its node.'],['Green','Crown',182,'By summer, the blades occupy separate nodes along the stem.']]
 for(const [i,[prev,now,day,stmt]]of rows.entries()){
    const y=262+i*652
    photos.push(await picture('baseline/'+prev,48,y,576),await image(now,656,y,576))
    words+=label(48,y+619,'DAY '+day)+text(215,y+622,stmt,31,serif,pine)
 }
 words+=rule(W,2222)+text(48,2272,'The same camera, scene, dates and Cycles sample count. The old frames are unchanged.',23)
 await plate('Before-and-After',W,H,words,photos)
}
async function fork(){
 const rows=[['Before','Before release','Day 124'],['Branch','First outward push','Day 130'],['Lateral','Turning up','Day 134'],['Developed','Clear of the stem','Day 144']]
 await paired('At-the-Node','04','A new lateral',rows,'The branch starts where the leader passes 34.3 cm. Its base stays there.',
 'By day 144 the curved shoot measures '+(yr[144].lateral_arc_lengths_mm[1]/10).toFixed(1)+' cm from that point to its tip.')
}
async function watch(){
 const rows=focus.samples.map((q,i)=>['Site-'+i,['Flower bud','Open cup','Narrower bud','No bloom here','Flower bud','Flower returns'][i],'Year '+q.year+'  /  day '+q.day])
 await paired('One-Branch','05','A spring without a flower',rows,
 'The same site on the same branch, from winter bud to spring. Each row is a year.',
 'The lens moves closer to the smaller bud. Other branches flower while this site rests.')
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'06','From stem to canopy')
 const a=[['Two',2],['Three',3],['Four',4],['Early',6],['Young',14],['Mature',25]]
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
async function seasons(){
 const z=census(25)
 const rows=[['Mature','Spring',int(z[78].Cup)+' cups'],['Leaf','Summer',int(z[182].Blade)+' leaves'],['Amber','Autumn','Day 287'],['Winter','Winter','Day 365']]
 await paired('Year-25','07','In the orchard',rows,
 'The flowers open on last year’s wood. Leaves and shoots follow.',
 'By the end of the year only the branch framework and the next buds remain.')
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
(async()=>{sharp.concurrency(1);for (const action of [vital,year,comparison,fork,watch,growth,seasons,profile])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})
