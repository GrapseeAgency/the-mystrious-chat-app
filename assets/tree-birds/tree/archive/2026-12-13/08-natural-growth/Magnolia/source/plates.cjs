/* Assemble unaltered Blender renders. Labels come from the reopened native mesh. */
const path=require('node:path'),sharp=require('sharp'),fs=require('node:fs')
const D=path.join(__dirname,'..')
const report=JSON.parse(fs.readFileSync(path.join(D,'verification.json'),'utf8'))
sharp.concurrency(1)
const svg=(w,h,contents)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+contents+'</svg>')
const text=(x,y,size,name,face='Inter',fill='#29372e',style='')=>'<text x="'+x+'" y="'+y+'" font-family="'+face+'" fill="'+fill+'" font-size="'+size+'" '+style+'>'+name+'</text>'
const serif='Cormorant Garamond, Georgia, serif'
const header=(w,heading,line)=>text(51,93,78,heading,serif,'#223f36')+text(w-53,88,37,line,serif,'#744c5a','font-style="italic" text-anchor="end"')+'<path d="M54 123H'+(w-54)+'" stroke="#b8b7a9"/>'
const bg=(w,h)=>sharp({create:{width:w,height:h,channels:3,background:'#f7f5ef'}})
const img=async(n,x,y,width)=>({input:await sharp(path.join(D,n+'.png')).resize({width}).png().toBuffer(),left:x,top:y})
const save=async(n,w,h,contents,all)=>bg(w,h).composite([{input:svg(w,h,contents),left:0,top:0},...all]).jpeg({quality:94,chromaSubsampling:'4:4:4'}).toFile(path.join(D,n+'.jpg'))
async function years(){
 const W=1490,H=2540,all=[]
 let words=header(W,'Growing a saucer magnolia','Magnolia × soulangeana')
 for (const [j,f] of [1,31,71,111,151,231].entries()){
  const a=report['01'].summer.find(z=>z.frame===f),x=54+j%2*702,y=147+Math.floor(j/2)*780
  all.push(await img('renders/'+String(f).padStart(3,'0')+'-Orchard',x,y,680))
  words+=text(x,y+729,37,'Year '+a.year,serif,'#2b3c30','font-weight="600"')
  words+=text(x+679,y+727,25,a.wood_height_m.toFixed(2)+' m tall     /     '+Math.round(a.stem_diameter_mm_at_12cm)+' mm stem','Inter','#5e4d4a','text-anchor="end"')
 }
 words+='<path d="M54 2471H1436" stroke="#b8b7a9"/>'+text(54,2514,24,'The camera pulls back as the tree grows. Stem diameter is measured 12 cm above the soil.','Inter','#4d6557')
 await save('Magnolia-Through-the-Years',W,H,words,all)
}
async function trained(){
 const W=1802,H=1119,all=[]
 let words=header(W,'The trained form','Anuxeve profile study')
 for (const [j,[name,lab]] of [['Five','Year 5'],['Eleven','Year 11'],['Seventeen','Year 17'],['Bloom','Year 25  ·  Spring']].entries()){
  const x=54+429*j
  all.push(await img('Magnolia-Profile-'+name,x,151,407));words+=text(x,1007,37,lab,serif,'#2b3c30','font-weight="600"')
 }
 words+='<path d="M54 1045H1748" stroke="#b8b7a9"/>'+text(54,1091,25,'The camera and ground stay fixed. The crown spreads above the reading column.','Inter','#4d6557')
 await save('Magnolia-Profile-Years',W,H,words,all)
}
async function hero(){
 const W=1355,H=1037,all=[]
 const words=header(W,'Saucer magnolia in spring','Magnolia × soulangeana')+text(54,1002,25,'The open-grown form')+text(885,1002,25,'The trained form')
 all.push(await img('renders/485-Orchard',54,150,800),await img('Magnolia-Profile-Bloom',895,150,406))
 await save('Magnolia-Bloom',W,H,words,all)
}
(async()=>{await years();if(fs.existsSync(path.join(D,'Magnolia-Profile-Bloom.png'))){await trained();await hero()}})().catch(e=>{console.error(e);process.exit(1)})
