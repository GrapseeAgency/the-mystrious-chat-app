/* Native proof layouts. Frames are unretouched; captions sit in margins. */
const fs=require('fs'),path=require('path'),sharp=require('sharp')
const d=path.join(__dirname,'..')
const data=JSON.parse(fs.readFileSync(path.join(d,'verification.json'),'utf8'))
const serif='Cormorant Garamond, Georgia, serif',sans='Inter, sans-serif'
const pine='#24382c',rose='#855e38',grey='#53645c',paper='#faf8ee'
const text=(x,y,str,size=26,font=sans,col=grey,attrs='')=>`<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" fill="${col}" ${attrs}>${str}</text>`
const rule=(w,y)=>`<path d="M48 ${y} H${w-48}" stroke="#b7bfaf" stroke-width="1.5"/>`
const label=(x,y,str)=>text(x,y,str,21,sans,rose,'letter-spacing="2.8" font-weight="550"')
const heading=(w,n,h)=>label(48,54,'AXIL    /    '+n)+text(48,135,h,73,serif,pine,'font-weight="500"')+text(w-49,128,'Magnolia × soulangeana',34,serif,rose,'text-anchor="end" font-style="italic"')+rule(w,165)
const picture=async(name,x,y,w)=>({input:await sharp(path.join(d,name+'.png')).resize({width:w}).png().toBuffer(),left:x,top:y})
const image=(name,x,y,w)=>picture('renders/'+name,x,y,w)
async function plate(name,w,h,words,photos){
 const svg=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${words}</svg>`)
 await sharp({create:{width:w,height:h,channels:3,background:paper}}).composite([{input:svg,left:0,top:0},...photos]).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path.join(d,'Magnolia-'+name+'.jpg'))
}
const self=data['01']
const yr=self.first_year.days
const census=y=>self.almanac.calendar[y-2].days
const note=fs.readFileSync(path.join(d,'flowerproof.json'),'utf8')
const focus=JSON.parse(note)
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

async function nap(){
 const rows=[['NewLeaf','Leaf and twig','1326'],['Swelling','From the side','1424'],['Aside','The stalk parts','1466.32'],['Bared','A new scar','1473'],['WinterNode','Winter','1509'],['NewBud','Another spring','1610']]
 await paired('Axil','01','A leaf comes away',rows,'One node through summer, autumn, winter and the following spring.','The last photograph moves closer to the bud. Numbers mark frames in Blender.')
}
async function vascular(){
 const rows=[['Rush','Late to open','Day 154'],['Upper','The upper shoot','Day 175'],['Pinnate','New blade','Day 175'],['Network','Fine veins','Day 175'],['Green','Late summer','Day 246'],['Copper','Autumn','Day 290']]
 await paired('Veins-and-Light','08','Along the midrib',rows,'The top row shows the upper shoot. Look closer at one of its leaves below.','The vessels move with the thin blade as it folds. Numbers count from the start of year two.')
}
async function branch(){
 const rows=[['Fork7','Young wood','Year 7'],['Hem10','Shoulder','Year 10'],['Fork14','Thicker wood','Year 14'],['Hem14','Cork ridge','Year 14'],['Fork25','Older bark','Year 25'],['Hem25','Under the arm','Year 25']]
 const arm='trunk-lateSkirtLeft',root=self.main_forks[arm]
 const diam=JSON.parse(fs.readFileSync(path.join(d,'unions.json'),'utf8'))['01'].records.filter(q=>q.arm===arm)
 const size=y=>diam.find(q=>q.year===y&&q.frame===1144+(y-1)*365).diameter_mm.toFixed(2)
 if(root.at_birth_m!==1.8908||[7,14,25].map(size).join('/')!=='24.63/117.40/277.56')throw Error('Unexpected ring dimensions')
 await paired('Where-Wood-Meets','02','One growing fork',rows,'The low fork at '+root.at_birth_m.toFixed(2)+' m measures '+size(7)+', '+size(14)+' and '+size(25)+' mm at years 7, 14 and 25.','Diameters refer to the first ring. The arm presses out and the trunk rises around it.')
}
async function leaf(){
 const rows=[['Folds','Before it opens','Day 127'],['Twig','New growth','Day 132'],['Growing','Unfolding','Day 138'],['Blade','Early summer','Day 175'],['BladeSummer','Leaf margin','Day 213'],['BladeAutumn','Before the fall','Day 290']]
 await paired('First-Blades','03','From bronze to green',rows,'One lateral and its neighbours. Compare the sheaths with the exposed leaf.','The second lens stays with the same shoot as summer turns to autumn.')
}
async function seasonal(){
 const rows=[['Case','Winter bud','458'],['Cup','In bloom','482'],['Heart','At the centre','485'],['Few',focus.tracked.release_frames.filter(f=>f>=489).length+' still attached','489'],['Ground','Tepal fall','9633'],['Summer','Green leaves','9721'],['Fall','Autumn','9830'],['Winter','Winter wood','9904']]
 await paired('Seasonal-Life','04','Spring to winter',rows,'The first four frames follow one flower in the survey. Then the view shifts to year 25.','Frame numbers follow the Blender timeline. The branches are bare again by day 365.')
}
async function matched(){
 const W=1200,H=2820,photos=[]
 let words=heading(W,'06','From the same spot')+title(48,229,'Velvet')+title(616,229,'Axil')
 const rows=[['NewLeaf','SEAT','A swelling at the base of the summer leaf.'],['Twig','SHOOT','The narrow scales part beside young bronze leaves.'],['Blade','GREEN','Young leaves open near the tip.'],['Fork14','YEAR 14','The trunk rises to meet the branch.']]
 for(const [i,[file,y0,stmt]]of rows.entries()){
    const y=255+i*613
    photos.push(await picture('baseline/'+file,48,y,536),await image(file==='NewLeaf'?'FixedSummer':file,616,y,536))
    words+=label(48,y+578,y0)+text(236,y+581,stmt,31,serif,pine)
 }
 words+=rule(W,2711)+text(48,2764,'Unretouched Cycles images. Same camera and time, resized here for comparison.',23)
 await plate('Velvet-and-Axil',W,H,words,photos)
}
async function phone(){
 const W=1384,H=2134,pics=[]
 let words=heading(W,'07','A life in the profile')
 const a=[['Seedling','Year 2  /  summer'],['Third','Year 3  /  summer'],['Fourth','Year 4  /  summer'],['Youth','Year 6  /  summer'],['Adolescent','Year 14  /  spring'],['Bloom','Year 25  /  blossom']]
 for(const [i,[file,cap]]of a.entries()){
   const x=48+436*(i%3),y=195+914*Math.floor(i/3)
   pics.push(await picture('Magnolia-Profile-'+file,x,y,416))
   words+=text(x,y+864,cap,35,serif,pine)
 }
 words+=rule(W,2020)+text(48,2062,'The camera steps back as the tree grows, keeping the base in one place.',24)
 words+=text(48,2096,'Native Blender views with the original verge. Example layout, not app screenshots.',24)
 await plate('Life-in-Profile',W,H,words,pics)
}
async function growth(){
 const W=1568,H=1554,pics=[]
 let words=heading(W,'05','From stem to canopy')
 const a=[['Age2',2],['Age3',3],['Age4',4],['FirstBloom',6],['Young',14],['Bloom',25]]
 for(const [i,[file,y]]of a.entries()){
  const x=48+496*(i%3),top=253+618*Math.floor(i/3)
  if(i%3===0)words+=title(48,top-24,i===0?'The first three summers, from a fixed camera':'Three springs, framed to the growing crown')
  pics.push(await image(file,x,top,480))
  words+=cap(x,top+526,'Year '+y)+small(x+480,top+523,i<3?census(y)[182].stem_diameter_mm_at_12cm.toFixed(2)+' mm stem':int(census(y)[78].Cup)+' centres')
 }
 words+=rule(W,1435)+text(48,1481,'Stem width is measured 12 cm above the ground. The sapling has no permanent arms yet.',24)
 words+=text(48,1516,'Day 78 in each spring. Centres include spent flowers that have lost some or all of their tepals.',24)
 await plate('From-Stem-to-Canopy',W,H,words,pics)
}
(async()=>{sharp.concurrency(1);for(const action of [nap,branch,leaf,seasonal,growth,matched,phone,vascular])if(!process.argv[2]||process.argv.slice(2).includes(action.name))await action()})().catch(e=>{console.error(e);process.exit(1)})


