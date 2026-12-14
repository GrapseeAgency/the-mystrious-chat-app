/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.resolve(process.argv[2]),crypto=require('crypto')
const sum=n=>crypto.createHash('sha256').update(fs.readFileSync(path.join(d,n))).digest('hex')
if(sum('SHA256SUMS.txt')!=='f75df3ccf6f4013583c58cfc085db39203c7a862e392f6736b02f238ad904257')throw Error('Expected Velvet manifest')
for(const line of fs.readFileSync(path.join(d,'SHA256SUMS.txt'),'utf8').trim().split('\n')){
 const name=line.slice(66)
 if(name==='./unions.json'||name==='./verification.json'||name.startsWith('./renders/')){
  if(sum(name)!==line.slice(0,64))throw Error('Mismatched source '+name)
 }
}
const arm='trunk-lateSkirtLeft',root=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))['01'].main_forks[arm]
const diam=JSON.parse(fs.readFileSync(path.join(d,'unions.json'),'utf8'))['01'].records.filter(q=>q.arm===arm)
const size=y=>diam.find(q=>q.year===y&&q.frame===1144+(y-1)*365).diameter_mm.toFixed(2)
if(root.at_birth_m!==1.8908||[7,14,25].map(size).join('/')!=='24.63/117.40/277.56')throw Error('Unexpected ring dimensions')
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#24382c',rose='#855e38',grey='#53645c',paper='#faf8ee'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'VELVET    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(__dirname,'Magnolia-'+name+'.jpg'))
}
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

async function branch(){
 const rows=[['Fork7','Young wood','Year 7'],['Hem10','Shoulder','Year 10'],['Fork14','Thicker wood','Year 14'],['Hem14','Cork ridge','Year 14'],['Fork25','Older bark','Year 25'],['Hem25','Under the arm','Year 25']]
 await paired('A-Living-Fork-Corrected','02','One growing fork',rows,`The low fork at ${root.at_birth_m.toFixed(2)} m measures ${size(7)}, ${size(14)} and ${size(25)} mm at years 7, 14 and 25.`,'Diameters refer to the first ring. Heel steps back; Hem uses a longer lens.')
}
sharp.concurrency(1);branch().catch(e=>{console.error(e);process.exit(1)})
