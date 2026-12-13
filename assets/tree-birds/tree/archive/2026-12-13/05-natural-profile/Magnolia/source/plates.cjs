/* Regenerate presentation sheets from saved Cycles renders and the phone-layout mock. */
const path=require('node:path'),sharp=require('sharp'),fs=require('node:fs')
const D=path.join(__dirname,'..')
const svg=(w,h,contents)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'">'+contents+'</svg>')
const text=(x,y,size,name,face='Inter',fill='#2b3930',style='')=>'<text x="'+x+'" y="'+y+'" font-family="'+face+'" fill="'+fill+'" font-size="'+size+'" '+style+'>'+name+'</text>'
const mono=(x,y,n)=>text(x,y,19,n,'DM Mono, DejaVu Sans Mono','#755862')
const header=(w,heading,line)=>text(54,92,79,heading,'Cormorant Garamond, Georgia, serif','#273e33')+text(w-54,88,32,line,'Cormorant Garamond, Georgia, serif','#744c5a','font-style="italic" text-anchor="end"')+'<path d="M56 125H'+(w-56)+'" stroke="#b8b7a9"/>'
const bg=(w,h)=>sharp({create:{width:w,height:h,channels:3,background:'#f7f5ef'}})
const img=async(name,x,y,height)=>({input:await sharp(path.join(D,name+'.png')).resize({height}).png().toBuffer(),left:x,top:y})
const save=(name,sheet,all)=>sheet.composite(all).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(D,name+'.jpg'))
async function hero(){
 const W=1690,H=1285,top=161
 const words=header(W,'Saucer magnolia','Magnolia × soulangeana')+mono(56,1208,'01   /   WHOLE SPECIMEN')+mono(542,1208,'04   /   PROFILE STUDY')+mono(1074,1208,'01   /   CUP AND LEAF')+text(56,1250,20,'The profile shows the same branches trained towards the open header. The controls are illustrative.','Inter','#53675c')
 const all=[{input:svg(W,H,words),left:0,top:0},await img('renders/485-Saucer',56,top,1010),await img('Magnolia-Profile-Bloom',542,top,1010),await img('renders/492-Cup',1074,top,471),await img('renders/596-Leaf',1074,700,471)]
 return save('Magnolia-Profile-and-Detail',bg(W,H),all)
}
async function study(){
 const W=1732,H=1636,top=155
 let words=header(W,'The seasons and the bark','Magnolia × soulangeana')
 const all=[]
 for(const [j,[n,label]] of [['485-Saucer','Saucer bloom'],['596-Foliage','Summer foliage'],['704-Release','Autumn release'],['764-Rest','Winter rest']].entries()){
  let x=56+410*j;all.push(await img('renders/'+n,x,top,844));words+=text(x,1042,25,label)+mono(x+319,1041,'F '+n.slice(0,3))
 }
 for(const [j,[n,label]] of [['764-Fork','Low scaffold'],['764-Cambium','Healed branch scar'],['492-Cup','Outer and inner tepals'],['596-Leaf','Leaves and veins']].entries()){
  let x=56+410*j;all.push({input:await sharp(path.join(D,'renders',n+'.png')).resize(390,390,{fit:'cover'}).png().toBuffer(),left:x,top:1111});words+=text(x,1546,25,label)
 }
 words+=mono(56,1600,'CYCLES     /     EDITABLE STUDY     /     SCENE 01')
 all.unshift({input:svg(W,H,words),left:0,top:0})
 return save('Magnolia-Season-Study',bg(W,H),all)
}
(async()=>{await study();if(fs.existsSync(path.join(D,'Magnolia-Profile-Bloom.png')))await hero()})().catch(e=>{console.error(e);process.exit(1)})
