<script>
 import {onDestroy} from 'svelte'
 export let track='none'
 let active=null,playing=false,error=false
 function stop(){const a=active;active=null;playing=false;if(a){try{a.source.stop()}catch{}void a.context.close().catch(()=>{})}}
 async function play(){
  if(active){stop();return}
  error=false
  const notes={dawn:[130.8128,164.8138,195.9977,261.6256],tide:[110,146.8324,164.8138,220],starlight:[146.8324,185,220,293.6648]}[track]
  if(!notes)return
  try{
   const context=new AudioContext(),source=context.createBufferSource();active={context,source}
   const rate=24000,seconds=5,buffer=context.createBuffer(1,rate*seconds,rate),data=buffer.getChannelData(0)
   for(let i=0;i<data.length;i++){const t=i/rate,env=Math.min(1,t/.6,(seconds-t)/.8);data[i]=notes.reduce((v,f,n)=>v+Math.sin(2*Math.PI*f*t)*(.65+.35*Math.sin(2*Math.PI*(.1+n*.035)*t+n)),0)/notes.length*env*.16}
   source.buffer=buffer;source.connect(context.destination);source.onended=()=>{if(active?.source===source)stop()}
   await context.resume();if(active?.source!==source)return;source.start();playing=true
  }catch{stop();error=true}
 }
 function hidden(){if(document.hidden)stop()}
 onDestroy(stop)
</script>
<svelte:window on:pagehide={stop}/>
<svelte:document on:visibilitychange={hidden}/>
{#if track!=='none'}<button type="button" on:click={play}>{playing?'Stop music':error?'Retry sound':'♪ Play '+track}</button>{/if}
