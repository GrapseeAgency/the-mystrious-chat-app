/* A full-resolution paired strip. All labels and rules outside the pictures. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const read=n=>JSON.parse(fs.readFileSync(path.join(d,'loupe-'+n+'.json'),'utf8'))
const a=read('Axil'),b=read('Unfurl')
if(JSON.stringify(a.lens.camera_matrix)!==JSON.stringify(b.lens.camera_matrix)||a.frame!==b.frame||a.distinct_strips_hit!==0||b.distinct_strips_hit<3)throw Error('Loupe lens or surface counts differ')
const paper='#faf8ee', pine='#24382c', rose='#855e38', grey='#53645c'
const serif='Cormorant Garamond, serif', sans='Inter, sans-serif'
const text=(x,y,str,size,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const line=y=>`<path d="M48 ${y}H1364" stroke="#b7bfaf" stroke-width="1.5"/>`
let notes=text(48,54,'UNFURL    /    12',21,sans,rose,'letter-spacing="2.8"')+
text(48,135,'A closer look beneath',73,serif,pine)+
text(1364,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+line(164)+
text(48,225,'Axil',38,serif,pine)+text(724,225,'Unfurl',38,serif,pine)+line(924)+
text(48,976,'The underside of leaf 06, day 175. The same patch of the blade fills both views.',26)+
text(48,1022,'A 5.2 mm field with depth of field switched off. Same magnification and daylight.',26)
const base={width:1412,height:1064}
const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1412" height="1064">${notes}</svg>`)
;(async()=>{
 const parts=[{input:svg,left:0,top:0}]
 for(const [name,x] of [['baseline',48],['renders',724]]) {
  const loc=path.join(d,name,'Loupe.png')
  const info=await sharp(loc).metadata()
  if (info.width!==640||info.height!==640)throw Error('Loupe area changed')
  parts.push({left:x,top:253,input:loc})
 }
 await sharp({create:{...base,channels:3,background:paper}}).composite(parts).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-Beneath.jpg'))
})().catch(e=>{console.error(e);process.exit(1)})

