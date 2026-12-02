<script>
 import {onDestroy} from 'svelte'
 import StoryMusic from './StoryMusic.svelte'
 export let story
 export let owner
 export let token
 export let call
 export let onLink
 export let onRemove
 let opened=false,url='',viewers=null,busy=false,error='',alive=true,controller=null
 async function open(){
  if(busy)return;busy=true;error=''
  try{
   if(story.mediaType){
    controller=new AbortController()
    const r=await fetch('/api/v2/stories/'+encodeURIComponent(story.id)+'/media',{headers:{Authorization:'Bearer '+token},cache:'no-store',credentials:'omit',signal:controller.signal})
    if(!r.ok)throw Error('Story media unavailable.')
    const blob=await r.blob()
    if(!alive)return
    if(blob.type!==story.mediaType||blob.size!==story.mediaSize)throw Error('Story media mismatch.')
    if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob)
   }
   const receipt=await call('/api/v2/stories/'+story.id+'/view',{method:'POST'})
   if(!alive)return
   if(receipt.ownerId!==owner||receipt.storyId!==story.id)throw Error('Story not confirmed.')
   opened=true
  }catch(e){if(alive){error=e.message;close()}}finally{if(alive)busy=false}
 }
 function close(){opened=false;viewers=null;if(url)URL.revokeObjectURL(url);url='';controller?.abort()}
 async function showViewers(){
  try{const r=await call('/api/v2/stories/'+story.id+'/viewers');if(!alive)return;if(r.ownerId!==owner||r.storyId!==story.id)throw Error('Viewers not confirmed.');viewers=r.viewers}catch(e){if(alive)error=e.message}
 }
 onDestroy(()=>{alive=false;close()})
</script>
<article class={'story-preview '+story.background}>
 <strong>{story.name}</strong>
 {#if opened}
  {#if url}<div class="story-media-frame">
   {#if story.mediaType.startsWith('video/')}<video class={'story-media filter-'+story.filter} src={url} controls playsinline preload="metadata"><track kind="captions" src="data:text/vtt,WEBVTT" /></video>
   {:else}<img class={'story-media filter-'+story.filter} src={url} alt={story.caption||'Story photo'}>{/if}
   {#if story.sticker!=='none'}<span class="story-sticker" aria-label={story.sticker}>{story.sticker==='star'?'✦':story.sticker==='heart'?'♥':'☾'}</span>{/if}
  </div>{/if}
  <p>{story.caption}</p>
  {#if story.music!=='none'}<StoryMusic track={story.music}/>{/if}
  <button on:click={close}>Close story</button>
 {:else}<small>{story.mediaType?.startsWith('video/')?'Video story':story.mediaType?'Photo story':'Text story'}</small><button disabled={busy} on:click={open}>{busy?'Opening…':'Open story'}</button>{/if}
 <button on:click={onLink}>Starlink</button>
 {#if story.authorId===owner}<button on:click={showViewers}>Viewers</button><button on:click={onRemove}>Remove</button>{/if}
 {#if viewers}<div><small>Viewers who share receipts</small>{#each viewers as v}<p>{v.name}</p>{:else}<p>No visible views</p>{/each}</div>{/if}
 {#if error}<small role="alert">{error}</small>{/if}
</article>
