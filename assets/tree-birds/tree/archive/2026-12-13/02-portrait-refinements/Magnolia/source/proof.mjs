/* Run from the release folder: node source/proof.mjs. ImageMagick is used only for page layout, not for generating the artwork. */
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
const conf=JSON.parse(fs.readFileSync('./camera-fit.json')).profiles.sort((a,b)=>a.width-b.width)
const F='/usr/share/fonts/truetype/artifacts/',fonts={display:F+'cormorant-garamond/CormorantGaramond_400Regular.ttf',it:F+'cormorant-garamond/CormorantGaramond_400Regular_Italic.ttf',sans:F+'inter/Inter_400Regular.ttf',mono:F+'dm-mono/DMMono_400Regular.ttf'}
let args=['-size','1416x1220','xc:#F7F5EF','-gravity','NorthWest']
function text(f,sz,x,y,str,color='#20382f'){args.push('-font',fs.existsSync(fonts[f])?fonts[f]:'DejaVu-Sans','-pointsize',String(sz),'-fill',color,'-annotate','+'+x+'+'+y,str)}
function rect(x,y,w,h,color){args.push('-fill',color,'-stroke','none','-draw','rectangle '+x+','+y+' '+(x+w-1)+','+(y+h-1))}
text('display',76,58,10,'Saucer magnolia')
text('mono',18,991,56,'ANUXEVE    /    SPRING    492','#586960')
rect(60,109,1296,1,'#a9afa8')
text('sans',20,58,128,'Each camera frames the same tree. The shaded bands reserve space for controls, not live app UI.','#48544e')
for (const [i,s]of conf.entries()){
   const w=s.width,h=s.height,x=[60,478,926][i],y=188+Math.round((932-h)/2)
   const file='./renders/492-'+w+'.png'
   args.push('(',file,')','-geometry','+'+x+'+'+y,'-composite')
   for(const [top,height,title] of [[y,s.header,'TOP'],[y+h-s.footer,s.footer,'BOTTOM']]){
      rect(x,top,w,height,'rgba(170,191,177,0.47)')
      rect(x,title==='TOP'?top+height-1:top,w,1,'rgba(72,93,82,0.47)')
      text('mono',16,x+18,top+Math.round((height-20)/2),title+'   '+height,'#3b5849')
   }
   text('sans',23,x,y+h+15,['Short','Narrow','Tall'][i])
   text('mono',20,x+w-118,y+h+17,w+' × '+h,'#5a6a62')
}
args.push('-quality','96','-sampling-factor','4:4:4','Magnolia-Phone-Proof.jpg')
execFileSync('convert',args)
