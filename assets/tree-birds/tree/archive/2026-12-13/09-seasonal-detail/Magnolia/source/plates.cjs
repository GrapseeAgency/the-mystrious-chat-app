/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#183d32',rose='#865562',grey='#53645c',paper='#f8f6f1'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'MAGNOLIA   /   '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
async function ages(){
 const W=1416,H=2662,pictures=[]
 let words=heading(W,'01','From first flowers to a full crown')
 words+=text(48,220,'Spring',42,serif,pine)+text(716,220,'Summer',42,serif,pine)
 for(const [i,y]of [6,14,25].entries()){
  const a=data['01'].almanac.calendar[y-2].days
  const row=242+i*766
  pictures.push(await image('Years-'+a[78].frame,48,row,652),await image('Years-'+a[182].frame,716,row,652))
  words+=text(48,row+704,'Year '+y,40,serif,pine,'font-weight="600"')
  words+=text(694,row+702,a[78].Cup.toLocaleString('en-US')+' flowers',25,sans,grey,'text-anchor="end"')
  words+=text(716,row+702,a[182].Blade.toLocaleString('en-US')+' leaves',25,sans,grey)
  words+=text(1366,row+702,Math.round(a[182].stem_diameter_mm_at_12cm)+' mm stem',25,sans,grey,'text-anchor="end"')
  words+=rule(W,row+741)
 }
 words+=text(48,2580,'The camera pulls back as the tree grows. The two views sample days 78 and 182 of each year.',24,sans,grey)
 words+=text(48,2622,'Stem width is measured 12 cm above the soil, without the root flares.',24,sans,grey)
 await plate('Age-and-Season',W,H,words,pictures)
}
async function study(n,title,filename,rows,note){
 const W=1496,H=1840,pictures=[]
 let words=heading(W,n,title)
 for(const [i,[shot,cap]] of rows.entries()){
  const x=48+707*(i%2),y=193+785*Math.floor(i/2)
  pictures.push(await image(shot,x,y,692))
  words+=text(x,y+743,cap,39,serif,pine)
 }
 words+=rule(W,1753)+text(48,1804,note,24,sans,grey)
 await plate(filename,W,H,words,pictures)
}
async function details(){
 await study('02','One twig through the year','Flower-to-Fruit',[
  ['Silk-452','A winter bud'],['First-479','The cup opens'],
  ['Anthers-480','Inside the flower'],['Embers-670','Ripening fruit and red seeds']
 ],'Four cameras on the same terminal, from the first winter casing to the late-summer fruit.')
}
async function seasons(){
 await study('03','The twenty-fifth year','Four-Seasons',[
  ['Years-9617','Spring  /  flowers before leaves'],['Years-9721','Summer  /  green canopy'],
  ['Years-9826','Autumn  /  changing colour'],['Years-9904','Winter  /  next year’s buds']
 ],'One model through its last full year. The spring view uses the wood laid down the previous summer.')
}
async function profile(){
 const W=1838,H=1208,pictures=[]
 let words=heading(W,'04','The trained form')
 for(const [i,[id,age]]of [['Young','Year 6  /  spring'],['Adolescent','Year 14  /  spring'],['Bloom','Mature  /  bloom'],['Summer','Mature  /  leaves']].entries()){
  const x=48+i*441
  pictures.push(await picture('Magnolia-Profile-'+id,x,193,420))
  words+=text(x,1074,age,38,serif,pine)
 }
 words+=rule(W,1115)+text(48,1166,'Same locked camera and foreground verge. Native Blender images with example profile controls, not app screenshots.',25,sans,grey)
 await plate('Trained-Profile',W,H,words,pictures)
}
async function vital(){
 const W=1416,H=1784,pictures=[]
 let words=heading(W,'05','A saucer magnolia')
 pictures.push(await image('Years-485',48,190,866),await picture('Magnolia-Profile-Bloom',928,190,440))
 words+=text(48,1112,'The orchard specimen',37,serif,pine)+text(928,1112,'The trained profile',37,serif,pine)
 words+=rule(W,1144)
 for(const [i,[id,cap]]of [['Years-1326','A young stem'],['Anthers-480','Inside a spring flower'],['Embers-670','Red seeds in late summer']].entries()){
  const x=48+i*445
  pictures.push(await image(id,x,1173,430))
  words+=text(x,1654,cap,34,serif,pine)
 }
 words+=rule(W,1692)+text(48,1742,'Blender studies of the same existing models. The phone layout is an illustration.',24,sans,grey)
 await plate('Almanac',W,H,words,pictures)
}
(async()=>{sharp.concurrency(1);for (const action of [ages,details,seasons,profile,vital])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})
