/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#183d32',rose='#865562',grey='#53645c',paper='#f8f6f1'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'FIRST LIGHT    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
async function year(){
 const W=1280,H=3010,pics=[]
 let words=heading(W,'01','A sapling’s first seasons')
 const rows=[
  ['Winter',78,'Winter buds'],['Flush',124,'Tiny leaf tips'],
  ['Bronze',137,'Leaves open upright'],['Green',182,'Summer'],
  ['Ochre',282,'Colours turn'],['Drop',305,'The first fall'],
  ['Settle',333,'Among the grasses'],['Rest',365,'The next buds wait']
 ]
 for(const [i,[file,day,cap]] of rows.entries()){
  const col=48+608*(i%2),y=201+681*Math.floor(i/2)
  pics.push(await image(file,col,y,576))
  words+=text(col,y+624,cap,38,serif,pine)
  words+=text(col+575,y+620,'Day '+day,23,sans,rose,'text-anchor="end"')
 }
 words+=rule(W,2901)
 words+=text(48,2942,'Year 2, the first modelled year. The camera never moves.',24)
 words+=text(48,2976,'On day 333, all 14 remaining leaf bases are in the meadow, less than 5 cm above the ground.',23)
 await plate('First-Seasons',W,H,words,pics)
}
async function ages(){
 const W=1640,H=2232,pics=[]
 let words=heading(W,'02','Growing into the light')
 const rows=[
  ['Two',2],['Three',3],['Four',4],
  ['Six',6],['Eight',8],['Ten',10],
  ['Early',6],['Young',14],['Mature',25]]
 const titles=['One fixed camera through the first three summers','A wider fixed camera as permanent branches appear','Spring returns on last summer’s wood']
 for(const [i,[file,age]]of rows.entries()){
  const row=Math.floor(i/3),column=i%3, x=48+520*column,y=247+646*row
  if(column===0)words+=text(x,y-30,titles[row],32,serif,pine,'font-style="italic"')
  pics.push(await image(file,x,y,504))
  const item=data['01'].almanac.calendar[age-2].days
  const label=row===2?item[78].Cup.toLocaleString('en-US')+' cups':item[182].stem_diameter_mm_at_12cm.toFixed(1)+' mm stem'
  words+=text(x,y+548,'Year '+age,36,serif,pine)+text(x+504,y+545,label,22,sans,rose,'text-anchor="end"')
 }
 words+=rule(W,2125)
 words+=text(48,2165,'The top two rows show summer. Stem diameter is measured 12 cm above the soil.',25)
 words+=text(48,2201,'In the final row the lens moves back with the canopy. Each image is day 78 of the year shown.',25)
 await plate('Growing-Into-Light',W,H,words,pics)
}
async function detail(){
 const W=1296,H=1604,pics=[]
 let words=heading(W,'03','One leaf unfurls')
 const rows=[['Sheath','In its sheath',112],['Parting','The seam opens',118],['Open','A folded blade',134],['Leaf','The blade spreads',175]]
 for(const [i,[file,cap,day]]of rows.entries()){
  const x=48+616*(i%2),y=188+670*Math.floor(i/2)
  pics.push(await image(file,x,y,584));words+=text(x,y+630,cap,37,serif,pine)
  words+=text(x+584,y+627,'Day '+day,23,sans,rose,'text-anchor="end"')
 }
 words+=rule(W,1522)+text(48,1568,'A close lens on one node, then a wider view as the petiole extends. Year 2.',24)
 await plate('Leaf-Unfolding',W,H,words,pics)
}
async function ground(){
 const W=1296,H=1604,pics=[]
 let words=heading(W,'04','Where the leaves land')
 const rows=[['Colour','Old gold',292],['Tumble','In the air',306],['Drift','A thinning crown',316],['Litter','Among the grass',333]]
 for(const [i,[file,cap,day]]of rows.entries()){
  const x=48+616*(i%2),y=188+670*Math.floor(i/2)
  pics.push(await image(file,x,y,584));words+=text(x,y+630,cap,37,serif,pine)
  words+=text(x+584,y+627,'Day '+day,23,sans,rose,'text-anchor="end"')
 }
 words+=rule(W,1522)+text(48,1568,'Looking down on the same sapling through autumn. Year 2.',24)
 await plate('Above-the-Grass',W,H,words,pics)
}
async function profile(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'05','A life in the profile')
 const a=[['Seedling','Year 2  /  first leaves'],['Youth','Year 6  /  summer'],['Adolescent','Year 14  /  spring'],['Bloom','Year 25  /  blossom'],['Summer','Year 25  /  summer'],['Autumn','Year 25  /  autumn']]
 for(const [i,[file,cap]]of a.entries()){
  const x=48+436*(i%3),y=195+914*Math.floor(i/3)
  pics.push(await picture('Magnolia-Profile-'+file,x,y,416))
  words+=text(x,y+864,cap,35,serif,pine)
 }
 words+=rule(W,2020)+text(48,2062,'Blender views with the original verge and an example layout. The controls have their',24)
 words+=text(48,2096,'own backing so leaves can drift behind them. These are not app screenshots.',24)
 await plate('Life-in-Profile',W,H,words,pics)
}
async function vital(){
 const W=1568,H=1786,pics=[]
 let words=heading(W,'06','From whip to flowering crown')
 for(const [i,[file,cap]]of [['Green','18 leaves in year two'],['Mature','6,280 flowers in year 25']].entries()){
  const x=48+748*i
  pics.push(await image(file,x,197,724))
  words+=text(x,972,cap,39,serif,pine)
 }
 words+=rule(W,1005)
 for(const [i,[file,cap]]of [['Drift','The sapling’s first fall'],['Four','New shoots in year four'],['Early','First flowers in year six']].entries()){
  const x=48+496*i
  pics.push(await image(file,x,1035,480));words+=text(x,1563,cap,36,serif,pine)
 }
 words+=rule(W,1603)+text(48,1651,'Across the 24 modelled summers the stem broadens from 13 mm to 693 mm.',28)
 words+=text(48,1698,'These are views of the same orchard specimen, with a different lens for each stage.',28)
 words+=text(48,1741,'Stem measurements are taken 12 cm above the ground.',24)
 await plate('First-Light',W,H,words,pics)
}
(async()=>{sharp.concurrency(1);for (const action of [year,ages,detail,ground,profile,vital])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})
