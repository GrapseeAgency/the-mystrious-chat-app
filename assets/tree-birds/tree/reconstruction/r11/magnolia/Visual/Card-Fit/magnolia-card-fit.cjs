// Magnolia card-fit: Node 18+, built-ins only, JSON to stdout; never writes images.
// node magnolia-card-fit.cjs /directory/containing/the/three/original-PNGs
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),zlib=require('node:zlib');
const inputs=[[9564,"dormant-Profile-f9564.native.png",93325,"581a37573d8064d4ce9f380fe038c473de284b96cbd86f85df6dc183a8e62a66",15.145233154296875,[[133,331],[136,320],[154,307],[141,296],[147,285],[151,273],[153,264],[144,256]]],[9615,"full-cups-Profile-f9615.native.png",100031,"7f267d7ec86fe7b4ff807c971edf9c2cc167ebfa275cd5fb2e91b8dfdbd1b893",15.159977912902832,[[132,331],[135,320],[153,307],[140,296],[147,285],[150,273],[152,264],[144,256]]],[9721,"summer-Profile-f9721.native.png",93593,"d771b31e35361d7e48210abf711b0edf78041f20bf78e8ac6ecd6d048e672771",15.15999984741211,[[132,331],[136,319],[154,308],[141,296],[147,285],[150,273],[153,264],[136,246]]]];
function decode(p, spec) {
  if(p.length!==spec[2]||crypto.createHash('sha256').update(p).digest('hex')!==spec[3])throw Error('unexpected input '+spec[1]);
  if(p.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||p.toString('ascii',12,16)!=='IHDR'||p.readUInt32BE(8)!==13||p[24]!==8||p[25]!==6||p[26]||p[27]||p[28])throw Error('expected 8-bit noninterlaced RGBA');
  const w=p.readUInt32BE(16),h=p.readUInt32BE(20),stride=w*4, parts=[];
  if(w!==203||h!==400)throw Error('unexpected source geometry');
  for(let j=8;j<p.length;){
    const n=p.readUInt32BE(j),k=p.toString('ascii',j+4,j+8),end=j+8+n;
    if(end+4>p.length)throw Error('truncated chunk');
    if(['sRGB','gAMA','iCCP','cICP'].includes(k))throw Error('unexpected PNG color tag');
    if(k==='IDAT')parts.push(p.subarray(j+8,end)); j=end+4;
  }
  const f=zlib.inflateSync(Buffer.concat(parts),{maxOutputLength:(stride+1)*h});
  if(f.length!==(stride+1)*h)throw Error('PNG decode length');
  const pix=Buffer.alloc(w*h*4);
  let n=0,o=0;
  for(let y=0;y<h;y++){
    const t=f[n++];if(t>4)throw Error('PNG filter');
    for(let x=0;x<stride;x++,o++){
      const a=x>=4?pix[o-4]:0,b=y?pix[o-stride]:0,c=y&&x>=4?pix[o-stride-4]:0;
      const pr=a+b-c,da=Math.abs(pr-a),db=Math.abs(pr-b),dc=Math.abs(pr-c);
      const offset=t===0?0:t===1?a:t===2?b:t===3?(a+b)>>1:da<=db&&da<=dc?a:db<=dc?b:c;
      pix[o]=(f[n++]+offset)&255;
    }
  }
  return {w,h,pix};
}
function measure(images, inputs) {
  const W=360,H=168,s=H/400,left=(W-203*s)/2;
  const linear=(x)=>{ const a=x/255; return a<=.04045 ? a/12.92 : ((a+.055)/1.055)**2.4; };
  const encode=(x)=>255*(x<=.0031308 ? 12.92*x : 1.055*x**(1/2.4)-.055);
  const luma=(r,g,b)=>.2126*r+.7152*g+.0722*b;
  function back(X,Y) {
    const x=X+.5;
    const [a,b,c,t]=x<180?[.85,.76,.85,x/180]:[.85,.92,.84,(x-180)/180];
    return (Y+.5>=H*(a*(1-t)**2+2*b*t*(1-t)+c*t*t)?[41,73,62]:[24,44,44]).map(linear);
  }
  const outputs=[];
  const sig=images.map(({w,h,pix},i)=>{
    if(w!==203||h!==400||pix.length!==w*h*4) throw Error('unexpected decoded geometry');
    const card=new Float64Array(W*H*4),edge=[0,0],src=[0,0,0],bbox=[W,H,-1,-1];
    let alphaArea=0,alpha50=0;
    for(let j=3;j<pix.length;j+=4){ const a=pix[j];src[a===0?0:a===255?2:1]++; }
    for(let y=0;y<h;y++){ edge[0]+=pix[(y*w)*4+3]>=128;edge[1]+=pix[(y*w+w-1)*4+3]>=128; }
    for(let Y=0;Y<H;Y++)for(let X=0;X<W;X++){
      const o=(Y*W+X)*4, x0=(X-left)/s,x1=(X+1-left)/s,y0=Y/s,y1=(Y+1)/s;
      let alpha=0;const rgb=[0,0,0];
      for(let y=Math.max(0,Math.floor(y0));y<Math.min(h,Math.ceil(y1));y++)
        for(let x=Math.max(0,Math.floor(x0));x<Math.min(w,Math.ceil(x1));x++){
          const p=(y*w+x)*4;
          const k=(Math.min(y1,y+1)-Math.max(y0,y))*(Math.min(x1,x+1)-Math.max(x0,x))*s*s*(pix[p+3]/255);
          alpha+=k;for(let z=0;z<3;z++)rgb[z]+=k*linear(pix[p+z]);
        }
      card[o]=alpha;back(X,Y).forEach((v,k)=>{card[o+1+k]=rgb[k]+v*(1-alpha);});
      alphaArea+=alpha;if(alpha>=.5){alpha50++;bbox[0]=Math.min(bbox[0],X);bbox[1]=Math.min(bbox[1],Y);bbox[2]=Math.max(bbox[2],X);bbox[3]=Math.max(bbox[3],Y);}
    }
    const witnesses=inputs[i][5].map(([x,y])=>{
      const cx=Math.floor(left+(x+.5)*s),cy=Math.floor((y+.5)*s);
      let alpha=0,delta=0;
      for(let Y=cy-1;Y<=cy+1;Y++)for(let X=cx-1;X<=cx+1;X++){
        const o=(Y*W+X)*4;
        alpha=Math.max(alpha,card[o]);
        delta=Math.max(delta,Math.abs(luma(...card.slice(o+1,o+4).map(encode))-luma(...back(X,Y).map(encode))));
      }
      return [cx,cy,+card[(cy*W+cx)*4].toFixed(3),+alpha.toFixed(3),+delta.toFixed(1)];
    });
    outputs.push({frame:inputs[i][0],source_alpha_zero_partial_opaque:src,source_left_right_rows_alpha50:edge,card_alpha50_pixels:alpha50,card_alpha_area:+alphaArea.toFixed(3),card_alpha50_bbox_xyxy_inclusive:bbox,witnesses});
    return card;
  });
  const pairs=[[0,1],[1,2],[0,2]].map(([i,j])=>{
    let intersection=0,union=0,compared=0,changed=0,maxChannelDeltaSum=0;
    const a=sig[i],b=sig[j];
    for(let o=0;o<a.length;o+=4){
      if(a[o]>=.5&&b[o]>=.5)intersection++;
      if(a[o]>=.5||b[o]>=.5)union++;
      if(Math.max(a[o],b[o])>=.25){
        compared++;let d=0;
        for(let k=1;k<=3;k++)d=Math.max(d,Math.abs(encode(a[o+k])-encode(b[o+k])));
        if(d>=12)changed++;maxChannelDeltaSum+=d;
      }
    }
    return {frames:[inputs[i][0],inputs[j][0]],alpha50_iou:+(intersection/union).toFixed(4),union_alpha25_pixels:compared,delta12_pixels:changed,mean_max_encoded_rgb_delta:+(maxChannelDeltaSum/compared).toFixed(2)};
  });
  return {per_frame:outputs,pairs};
}
if(require.main===module){
  if(process.argv.length!==3)throw Error('pass the directory containing the three exact original PNGs');
  const directory=process.argv[2];
  const result=measure(inputs.map(spec=>decode(fs.readFileSync(path.join(directory,spec[1])),spec)),inputs);
  console.log(JSON.stringify(result,null,2));
}
module.exports={inputs,decode,measure};
