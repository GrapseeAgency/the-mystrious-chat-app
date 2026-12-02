<script>
 import {onDestroy} from 'svelte'
 export let item
 export let roomId
 export let mine=false
 export let download
 let busy=false,error='',preview=null,controller=null,urls=new Set()
 const raster=['image/jpeg','image/png','image/gif','image/webp']
 async function read(show){
  if(busy)return
  busy=true;error='';controller=new AbortController()
  const signal=controller.signal
  try{
   const bytes=await download(roomId,item.id,signal)
   if(signal.aborted)return
   if(bytes.size!==item.mediaSize)throw Error('Attachment size mismatch.')
   if(show&&!raster.includes(bytes.type))throw Error('Image preview unavailable.')
   const url=URL.createObjectURL(bytes);urls.add(url)
   if(show){if(preview){URL.revokeObjectURL(preview);urls.delete(preview)}preview=url}
   else{const link=document.createElement('a');link.href=url;link.download=item.fileName;link.rel='noopener';link.click();setTimeout(()=>{URL.revokeObjectURL(url);urls.delete(url)},1000)}
  }catch(e){if(!signal.aborted)error=e.message}
  finally{busy=false}
 }
 onDestroy(()=>{controller?.abort();for(const url of urls)URL.revokeObjectURL(url);urls.clear()})
</script>
<article class="message" class:mine>
 <strong>{item.fileName}</strong>
 <p class="muted">{(item.mediaSize/1048576).toFixed(2)} MiB</p>
 {#if preview}<img class="attachment-preview" src={preview} alt={item.fileName}>{/if}
 <div class="actions">
  {#if raster.includes(item.mediaType)&&!preview}<button disabled={busy} on:click={()=>read(true)}>Preview</button>{/if}
  <button disabled={busy} on:click={()=>read(false)}>{busy?'Loading…':'Download'}</button>
 </div>
 {#if error}<p role="alert">{error}</p>{/if}
 <time datetime={item.createdAt}>{new Date(item.createdAt).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})}</time>
</article>
