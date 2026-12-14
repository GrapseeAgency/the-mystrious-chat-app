/* Append an opaque caption BELOW each unaltered Cycles frame. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const work=path.resolve(process.argv[2]),out=path.join(work,'labelled')
fs.mkdirSync(out,{recursive:true})
const shots=JSON.parse(fs.readFileSync(path.join(work,'shots.json'),'utf8'))
const nth=i=>String(i).padStart(3,'0')+'.png'
async function make(){
 let o=0;
 for(const [i,s] of shots.entries()){
  const strip=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="448" height="50"><rect width="448" height="50" fill="#faf8f2"/><text x="14" y="32" font-size="23" font-family="Cormorant Garamond, serif" fill="#254537">Magnolia</text><text x="432" y="30" font-size="14" font-family="Inter, sans-serif" text-anchor="end" fill="#815260">${s.label}</text></svg>`)
  const src=s.original ? await sharp(path.join(__dirname,'..','renders',s.original+'.png')).resize(448,448).png().toBuffer() : path.join(work,nth(i));
  const b=await sharp(src).extend({bottom:50,background:'#faf8f2'}).composite([{input:strip,top:448,left:0}]).png().toBuffer()
  for(let j=0;j<s.hold;j++)fs.writeFileSync(path.join(out,nth(o++)),b)
 }
 console.log(shots.length,'separate native Cycles renders;',o,'frames incl. holds')
}
make().catch(e=>{console.error(e);process.exit(1)})




