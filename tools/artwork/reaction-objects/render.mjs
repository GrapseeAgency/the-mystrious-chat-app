import { chromium } from 'playwright-core';
import runtime from '@sparticuz/chromium';
import fs from 'node:fs/promises';
const browser=await chromium.launch({executablePath:await runtime.executablePath(),args:[...runtime.args,'--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try {
 const page=await browser.newPage({viewport:{width:320,height:320}});
 page.on('pageerror',e=>console.error(String(e)));
 page.on('console',m=>{if(m.type()==='error') console.error(m.text())});
 for(const object of ['prism','ember','drift']) {
  await fs.mkdir(object,{recursive:true});
  await page.goto('http://127.0.0.1:8775/?object='+object);
  await page.waitForFunction(()=>typeof window.capture==='function',{},{timeout:18000});
  for(let i=0;i<72;i++) {
    const s=await page.evaluate(i=>window.capture(i),i);
    await fs.writeFile(object+'/'+String(i).padStart(2,'0')+'.png',Buffer.from(s.split(',')[1],'base64'));
  }
 }
} finally { await browser.close(); }
