/* Regenerate presentation sheets from saved Cycles renders and the phone-layout mock. */
const path=require('node:path'),sharp=require('sharp'),fs=require('node:fs')
const D=path.join(__dirname,'..')
const svg=(w,h,contents)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+contents+'</svg>')
const text=(x,y,size,name,face='Inter',fill='#2b3930',style='')=>'<text x="'+x+'" y="'+y+'" font-family="'+face+'" fill="'+fill+'" font-size="'+size+'" '+style+'>'+name+'</text>'
const mono=(x,y,n)=>text(x,y,19,n,'DM Mono, DejaVu Sans Mono','#755862')
const header=(w,heading,line)=>text(54,92,79,heading,'Cormorant Garamond, Georgia, serif','#273e33')+text(w-54,88,32,line,'Cormorant Garamond, Georgia, serif','#744c5a','font-style="italic" text-anchor="end"')+'<path d="M56 125H'+(w-56)+'" stroke="#b8b7a9"/>'
const bg=(w,h)=>sharp({create:{width:w,height:h,channels:3,background:'#f7f5ef'}})
const img=async(name,x,y,height)=>({input:await sharp(path.join(D,name+'.png')).resize({height}).png().toBuffer(),left:x,top:y})
const saveSheet=(name,sheet,all)=>sheet.composite(all).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(D,name+'.jpg'))
async function hero(){
 const W=1913,H=1365,top=147
 const words=header(W,'Saucer magnolia','Magnolia × soulangeana')+text(56,1336,24,'Whole tree in bloom')+text(1278,1336,24,'Anuxeve profile study')
 const all=[{input:svg(W,H,words),left:0,top:0},await img('renders/485-Orchard',56,top,1142),await img('Magnolia-Profile-Bloom',1278,top,1142)]
 return saveSheet('Magnolia-Orchard-and-Profile',bg(W,H),all)
}
async function seasons(){
 const W=1816,H=1370,top=147,all=[]
 let words=header(W,'From flower to winter bud','Magnolia × soulangeana')
 for (const [j,[n,label]] of [['485','Spring'],['596','Summer'],['704','Autumn'],['764','Winter']].entries()){
 const x=56+430*j
 all.push(await img('renders/'+n+'-Orchard',x,top,390))
 words+=text(x,578,25,label)
 }
 all.push(await img('renders/492-Cup',56,625,646),await img('renders/596-Blade',820,625,646))
 all.push({input:await sharp(path.join(D,'renders','596-Trained.png')).flatten({background:'#efece3'}).extract({left:531,top:510,width:218,height:764}).resize({height:646}).png().toBuffer(),left:1577,top:625})
 words+=text(56,1318,25,'Nine tepals')+text(820,1318,25,'Young leaf and terminal bud')+text(1577,1318,25,'Bark')
 all.unshift({input:svg(W,H,words),left:0,top:0})
 return saveSheet('Magnolia-Seasons-and-Detail',bg(W,H),all)
}
(async()=>{await hero();if(fs.existsSync(path.join(D,'renders','704-Orchard.png')))await seasons()})().catch(e=>{console.error(e);process.exit(1)})
