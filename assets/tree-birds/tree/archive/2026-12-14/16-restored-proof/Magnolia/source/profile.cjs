/* Native Cycles art stays unscaled. SVG supplies the illustrative profile controls and sky, not a screenshot. */
const sharp=require('sharp'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const D=path.join(__dirname,'..'),render=path.join(D,'renders'),W=752,H=1482;
const file=n=>path.join(render,n+'.png'),svg=body=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 752 1482">'+body+'</svg>');
const sky=svg(`<defs><linearGradient id="sky" x2="0.11" y2="1"><stop stop-color="#9db8be"/><stop offset=".55" stop-color="#e3e7d7"/><stop offset="1" stop-color="#faf4e2"/></linearGradient>
<radialGradient id="light"><stop stop-color="#fff9e7" stop-opacity=".78"/><stop offset="1" stop-color="#fffff5" stop-opacity="0"/></radialGradient>
<linearGradient id="meadow" x2="0" y2="1"><stop stop-color="#e9ecd9"/><stop offset="1" stop-color="#d6e3c9"/></linearGradient>
</defs>
<rect width="752" height="1482" fill="#fcf8f3"/>
<rect width="752" height="58" fill="#fff"/>
<rect width="752" height="391" y="58" fill="url(#sky)"/>
<ellipse cx="268" cy="261" rx="460" ry="183" fill="url(#light)"/>
<path d="M0 400 Q75 361 135 383 C228 429 255 360 318 384 Q425 419 504 380 Q597 364 752 391 V449 H0 Z" fill="#c3d7cd" opacity=".39"/>
<path d="M0 411 Q120 379 214 406 T429 410 Q510 382 618 403 T752 414 V449 H0 Z" fill="url(#meadow)" opacity=".88"/>`);
const label=(x,y,size,str,bold=false,color='#191d1c')=>`<text x="${x}" y="${y}" font-family="Inter, DejaVu Sans" font-weight="${bold?700:400}" font-size="${size}" fill="${color}">${str}</text>`
const lines=['Profile Details','Bio','User Stats','Posts/activity','Social Links','Profile Widgets','Saved Items','Achievements','Settings','Notifications','Privacy'];
const controls=svg(`<defs><linearGradient id="avatar" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f6ede3"/><stop offset="1" stop-color="#eadccf"/></linearGradient><clipPath id="round"><circle cx="113" cy="450" r="78"/></clipPath></defs>
${label(32,39,25,'9:16',true)}
<path d="M626 22Q639 11 652 22L639 36Z M657 36L673 19V36Z" fill="#191d1c"/>
<rect x="687" y="20" width="30" height="15" rx="3" fill="none" stroke="#191d1c" stroke-width="1.7"/><rect x="690" y="23" width="24" height="9" rx="1" fill="#191d1c"/><rect x="719" y="24" width="2" height="7" rx="1" fill="#191d1c"/>
<circle cx="113" cy="453" r="87" fill="#1e1813" opacity=".08"/><circle cx="113" cy="450" r="82" fill="url(#avatar)" stroke="#fff" stroke-width="8"/>
<g clip-path="url(#round)"><circle cx="113" cy="426" r="30" fill="#d9c8b1"/><path d="M41 527C42 450 185 450 185 527" fill="#d9c8b1"/></g>
${label(67,459,25,'Avatar',true)}${label(215,498,29,'User Name',true)}${label(215,530,23,'Name',false,'#353b3a')}
${label(44,592,24,'Info',true,'#087a4f')}${label(136,592,24,'Posts')}${label(244,592,24,'Collection')}${label(402,592,24,'Achievements')}
<rect x="34" y="599" width="66" height="3.4" rx="1.7" fill="#087a4f"/>
${label(61,663,28,'Profile Info',true)}${label(61,698,23,'User Profile Stuff')}
${lines.map((l,i)=>label(61,757+i*53,23,l)).join('')}
<rect x="281" y="1457" width="190" height="8" fill="white" rx="4"/>`)
const zones={time:[26,9,78,44],connectivity:[619,12,109,32],avatar:[21,359,184,183],name:[206,466,206,72],tabs:[32,561,543,49],heading:[48,630,240,82],details:[50,727,241,571]};
// Give the illustrated controls their own backdrop, in front of the animation.
// Keep every raw tree plate untouched, including petals in transit behind the UI.
const regions=svg(Object.values(zones).map(([x,y,w,h])=>
 `<rect x="${x-9}" y="${y-9}" width="${w+18}" height="${h+18}" fill="white" rx="10"/>`).join(''))
async function make(season,k) {
 let pathTree=file(k+'-Trained')
 const im=sharp(pathTree);const tree=await im.png().toBuffer()
 const r=await sharp(tree).metadata();if (r.width!==W||r.height!==H||!r.hasAlpha)throw Error('Check plate size or transparency')
 const grass=fs.readFileSync(file('Verge-Front'))
 if(crypto.createHash('sha256').update(grass).digest('hex')!=='4b3272c2063c9157e641bf77a478bdb0f4e71db5a793cb49409ace002c210e88')throw Error('Wrong Verge plate')
 const backing=await sharp(sky).composite([{input:regions,blend:'dest-in'}]).png().toBuffer()
 const matte=await sharp(backing).ensureAlpha().raw().toBuffer()
 const rgba=await sharp(tree).raw().toBuffer(),summary={}
 for(const [name,[x,y,w,h]] of Object.entries(zones)){
  let count=0,max=0,visible=0
  for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){const a=rgba[(j*W+i)*4+3];if(a>8)count++;max=Math.max(max,a);if(a && matte[(j*W+i)*4+3]!==255)visible++}
  summary[name]={rect:[x,y,w,h],treePixelsOver8of255:count,maxAlpha:max,visibleTreePixelsAfterBacking:visible}
  if(visible)throw Error('Foreground control backing does not fully cover its reserved area')
 }
 const art=await sharp(sky).composite([{input:tree},{input:grass},{input:backing},{input:controls}]).png().toBuffer()
 fs.writeFileSync(path.join(D,'Magnolia-Profile-'+season+'.png'),art)
 return summary
}
(async()=>{
 const q={dimensions:[W,H],scope:'Raw tree alpha against illustrative rectangles taken from the supplied phone layout. Visible counts also account for the opaque illustrated control backing. No app or hardware was exercised. The right and top canopy may extend to the profile edge. Grass is a separate foreground plate.'}
 for (const [s,k] of [['Start',1222],['Seedling',1326],['YoungRest',1509],['Third',1691],['Fourth',2056],['Youth',2786],['Adolescent',5602],['Bloom',9617],['Summer',9721],['Autumn',9826]]){q[s]=await make(s,k); console.log(s,q[s]);}
 fs.writeFileSync(path.join(D,'profile-safe-areas.json'),JSON.stringify(q,null,2)+'\n')
})().catch(e=>{console.error(e);process.exit(1)})

