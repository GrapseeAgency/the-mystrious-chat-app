/* Run from the release folder. Each view is a direct, unscaled Cycles render. */
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
const F='/usr/share/fonts/truetype/artifacts/',fonts={display:F+'cormorant-garamond/CormorantGaramond_400Regular.ttf',sans:F+'inter/Inter_400Regular.ttf',mono:F+'dm-mono/DMMono_400Regular.ttf'}
let args=['-size','2556x1100','xc:#F7F5EF','-gravity','NorthWest']
function text(f,sz,x,y,str,color='#20382f'){args.push('-font',fs.existsSync(fonts[f])?fonts[f]:'DejaVu-Sans','-pointsize',String(sz),'-fill',color,'-annotate','+'+x+'+'+y,str)}
text('display',84,54,14,'Magnolia through the seasons')
text('mono',20,2012,63,'ONE TREE    /    FIXED CAMERA   390 × 844','#586960')
const poses=[[111,'Young crown'],[492,'Flowering'],[512,'Petal fall'],[704,'Autumn'],[764,'Dormancy'],[961,'New canopy']]
for (const [i,[frame,name]]of poses.entries()){
   const x=58+410*i
   args.push('(','./renders/'+frame+'-390.png',')','-geometry','+'+x+'+144','-composite')
   text('sans',27,x,1010,name)
   text('mono',22,x+317,1015,'F '+frame,'#5a6a62')
}
args.push('-quality','95','-sampling-factor','4:4:4','Magnolia-Seasons.jpg')
execFileSync('convert',args)
