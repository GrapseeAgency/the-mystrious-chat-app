<script>
 import {onDestroy} from 'svelte'
 import StoryMusic from './StoryMusic.svelte'
 export let call
 export let owner
 export let token
 export let onClose
 export let onPublished
 let caption='',background='dawn',music='none',visibility='private',filter='original',sticker='none',file=null,url='',busy=false,error='',attempt=null,alive=true,controller=null
 function choose(e){
  const selected=e.currentTarget.files?.[0]??null
  if(url)URL.revokeObjectURL(url);url='';file=null;attempt=null;error=''
  if(!selected)return
  if(selected.size<1||selected.size>10485760){error='Choose media no larger than 10 MiB.';return}
  if(!['image/jpeg','image/png','image/webp','video/mp4','video/webm'].includes(selected.type)){error='Choose JPEG, PNG, WebP, MP4 or WebM.';return}
  file=selected;url=URL.createObjectURL(file)
 }
 function clear(){if(url)URL.revokeObjectURL(url);url='';file=null;attempt=null;filter='original';sticker='none'}
 async function publish(){
  if(busy||(!file&&!caption.trim()))return
  busy=true;error=''
  const metadata={caption:caption.trim(),background,music,visibility}
  const key=JSON.stringify([metadata,filter,sticker])
  if(attempt?.key!==key||attempt.file!==file)attempt={key,file,id:crypto.randomUUID()}
  const expected=attempt,selected=file
  try{
   let r
   if(selected){
    controller=new AbortController()
    const form=new FormData();form.append('metadata',JSON.stringify({...metadata,clientId:expected.id,filter,sticker}));form.append('file',selected,selected.name)
    const response=await fetch('/api/v2/stories/media',{method:'POST',headers:{Authorization:'Bearer '+token},body:form,cache:'no-store',credentials:'omit',signal:controller.signal})
    r=await response.json().catch(()=>null)
    if(!response.ok)throw Error(r?.error??'Publication not confirmed.')
    if(r.story?.mediaSize!==selected.size||r.story.filter!==filter||r.story.sticker!==sticker)throw Error('Story media not confirmed.')
   }else r=await call('/api/v2/stories',{method:'POST',body:{...metadata,clientId:expected.id}})
   if(!alive)return
   if(r.ownerId!==owner||r.story?.authorId!==owner||r.story.caption!==metadata.caption||r.story.music!==metadata.music||r.story.visibility!==metadata.visibility||!r.story.id)throw Error('Publication not confirmed.')
   onPublished()
  }catch(e){if(alive)error=e.message}finally{if(alive)busy=false}
 }
 onDestroy(()=>{alive=false;controller?.abort();if(url)URL.revokeObjectURL(url)})
</script>
<section class="panel">
 <h2>Share a moment</h2>
 <div class={'story-preview '+background}>
  {#if url}<div class="story-media-frame">
   {#if file.type.startsWith('video/')}<video class={'story-media filter-'+filter} src={url} controls playsinline preload="metadata"><track kind="captions" src="data:text/vtt,WEBVTT" /></video>
   {:else}<img class={'story-media filter-'+filter} src={url} alt="Your story preview">{/if}
   {#if sticker!=='none'}<span class="story-sticker" aria-label={sticker}>{sticker==='star'?'✦':sticker==='heart'?'♥':'☾'}</span>{/if}
  </div>{/if}
  <p>{caption||(!url?'Your words, your world':'')}</p>
 </div>
 {#if error}<p role="alert">{error}</p>{/if}
 <form on:submit|preventDefault={publish}>
  <label>Photo or video<input type="file" accept="image/jpeg,image/png,image/webp,video/mp4,video/webm" disabled={busy} on:change={choose}></label>
  {#if file}<button type="button" disabled={busy} on:click={clear}>Remove media</button>
   <label>Filter<select bind:value={filter} disabled={busy}>{#each ['original','warm','cool','mono'] as v}<option value={v}>{v}</option>{/each}</select></label>
   <label>Sticker<select bind:value={sticker} disabled={busy}>{#each ['none','star','heart','moon'] as v}<option value={v}>{v}</option>{/each}</select></label>
  {/if}
  <label>Story caption<textarea bind:value={caption} disabled={busy} required={!file} maxlength="280" rows="3"></textarea></label>
  <label>Background<select bind:value={background} disabled={busy}>{#each ['dawn','forest','ocean','night'] as v}<option value={v}>{v}</option>{/each}</select></label>
  <label>Soundtrack<select bind:value={music} disabled={busy}>{#each ['none','dawn','tide','starlight'] as v}<option value={v}>{v}</option>{/each}</select></label>
  {#key music}<StoryMusic track={music}/>{/key}
  <label>Audience<select bind:value={visibility} disabled={busy}><option value="private">Only me</option><option value="connections">Connections</option><option value="close">Close friends</option></select></label>
  <button class="primary" disabled={busy||(!file&&!caption.trim())}>{busy?'Publishing…':'Publish story'}</button>
 </form>
 <button disabled={busy} on:click={onClose}>Cancel</button>
</section>
