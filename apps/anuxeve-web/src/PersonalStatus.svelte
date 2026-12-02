<script>
 import {onMount} from 'svelte'
 export let owner
 export let call
 let text='',icon='',loaded=false,busy=false,error='',notice='',attempt=null
 const icons=['flame','sparkles','target','coffee','headphones','moon','bulb','rocket','sleep','food','vacation']
 async function refresh(){try{const r=await call('/api/users/'+encodeURIComponent(owner));if(r.user?.id!==owner)throw Error('Profile not confirmed.');text=r.user.statusText??'';icon=r.user.statusEmoji??'';loaded=true;error=''}catch(e){error=e.message}}
 async function save(){if(busy)return;busy=true;notice='';error='';try{
  const payload={statusText:text.trim(),statusEmoji:icon},key=JSON.stringify(payload)
  if(attempt?.key!==key)attempt={key,id:crypto.randomUUID()}
  const r=await call('/api/users/'+encodeURIComponent(owner),{method:'PATCH',body:{...payload,clientId:attempt.id}})
  if(r.user?.id!==owner||(r.user.statusText??'')!==payload.statusText||(r.user.statusEmoji??'')!==icon)throw Error('Status not confirmed.')
  attempt=null;notice='Status saved.'
 }catch(e){error=e.message}finally{busy=false}}
 onMount(refresh)
</script>
<section class="panel"><h2>Custom status</h2>
 {#if error}<p role="alert">{error}</p><button on:click={refresh}>Refresh</button>{/if}
 {#if loaded}<form on:submit|preventDefault={save}><label>Current mood or activity<input bind:value={text} maxlength="48" placeholder="Listening to music"></label><label>Status symbol<select bind:value={icon}><option value="">None</option>{#each icons as i}<option value={i}>{i}</option>{/each}</select></label><button class="primary" disabled={busy}>Save status</button></form>{:else}<p class="muted">Loading status…</p>{/if}
 {#if notice}<p role="status">{notice}</p>{/if}
</section>
