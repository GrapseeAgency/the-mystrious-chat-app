<script>
 import {onMount} from 'svelte'
 export let call
 export let owner
 let state=null,selected=[],receipts=true,defaultVisibility='connections',people=[],next=null,error='',busy=false,notice=''
 async function contacts(append=false){
  const r=await call('/api/anuxeve/connections?filter=all'+(append&&next?'&after='+encodeURIComponent(next):''))
  if(r.ownerId!==owner)throw Error('Connections not confirmed.')
  const accepted=r.connections.filter(c=>c.state==='connected')
  people=append?[...people,...accepted.filter(c=>!people.some(x=>x.peerId===c.peerId))]:accepted;next=r.nextCursor
 }
 async function refresh(){
  try{const r=await call('/api/v2/circles');if(r.ownerId!==owner||!Array.isArray(r.selected)||r.selected.length>100)throw Error('Circle not confirmed.');state=r;selected=[...r.selected];receipts=r.storyViewReceipts;defaultVisibility=r.defaultVisibility;await contacts();error=''}catch(e){error=e.message}
 }
 function toggle(id,checked){if(checked&&selected.length>=100)return;selected=checked?[...selected,id]:selected.filter(x=>x!==id)}
 async function save(){
  if(busy||!state)return;busy=true;error='';notice=''
  try{
   const r=await call('/api/v2/circles',{method:'PATCH',body:{revision:state.revision,selected,storyViewReceipts:receipts,defaultVisibility}})
   if(r.ownerId!==owner||r.revision!==state.revision+1||r.storyViewReceipts!==receipts||r.defaultVisibility!==defaultVisibility||JSON.stringify([...r.selected].sort())!==JSON.stringify([...selected].sort()))throw Error('Circle save not confirmed.')
   state=r;notice='Close friends and story privacy saved.'
  }catch(e){error=e.message}finally{busy=false}
 }
 onMount(refresh)
</script>
<section class="panel"><h2>Story privacy & circles</h2>
 {#if error}<p role="alert">{error}</p><button on:click={refresh}>Refresh</button>{/if}
 {#if notice}<p role="status">{notice}</p>{/if}
 {#if state}<label class="toggle"><input type="checkbox" bind:checked={receipts} disabled={busy}>Share story view receipts</label>
  <label>Default audience for new native stories<select bind:value={defaultVisibility} disabled={busy}><option value="connections">Connections</option><option value="close">Close friends</option><option value="private">Only me</option></select></label>
  <p>Close friends · {selected.length} of 100</p><small>Only accepted, unblocked connections can see close-friend stories. Current circle membership applies to active stories.</small>
  {#each people as p (p.peerId)}<label class="toggle"><input type="checkbox" checked={selected.includes(p.peerId)} disabled={busy||(!selected.includes(p.peerId)&&selected.length>=100)} on:change={e=>toggle(p.peerId,e.currentTarget.checked)}>{p.name}</label>{/each}
  {#if next}<button disabled={busy} on:click={()=>contacts(true).catch(e=>error=e.message)}>More contacts</button>{/if}
  <button class="primary" disabled={busy} on:click={save}>Save circle</button>
 {:else}<p class="muted">Loading privacy settings…</p>{/if}
</section>
