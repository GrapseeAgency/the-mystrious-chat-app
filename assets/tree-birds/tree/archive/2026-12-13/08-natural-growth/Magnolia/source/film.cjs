/* Frame-for-frame proof. Only the separate lower caption is drawn. */
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp')
const work=path.resolve(process.argv[2]),out=path.join(work,'labelled')
fs.mkdirSync(out,{recursive:true})
const frames=fs.readFileSync(path.join(work,'frames.txt'),'utf8').trim().split(' ').map(Number)
const stage=f=>f<=231?'Summer    /    Year '+Math.floor(2+(f-1)/10)+((f-1)%10?'½':''):f<327?'Late summer':f<347?'Autumn colour':f<390?'Leaf fall':f<458?'Winter rest':f<481?'Bud break':f<505?'Spring bloom':f<525?'Tepal fall':f<560?'Leaf out':'Summer'
async function make() {
 let j=0
 for(const f of frames) {
  const label=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="384" height="50"><rect width="384" height="50" fill="#f7f5ef"/><text x="18" y="32" fill="#264035" font-size="22" font-family="Cormorant Garamond, Georgia, serif">Saucer magnolia</text><text x="369" y="31" fill="#744c5a" text-anchor="end" font-size="14" font-family="Inter">'+stage(f)+'</text></svg>')
  const data=await sharp(path.join(work,String(f).padStart(3,'0')+'.png')).extend({bottom:50,background:'#f7f5ef'}).composite([{input:label,top:384,left:0}]).png().toBuffer()
  const hold=f===1||f===596?7:f===231||f===414||f===492?4:1
  for (let k=0;k<hold;k++)fs.writeFileSync(path.join(out,String(j++).padStart(3,'0')+'.png'),data)
 }
 console.log(j,'frames with end and seasonal holds')
}
make().catch(e=>{console.error(e);process.exit(1)})
