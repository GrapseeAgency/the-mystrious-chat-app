<script>
 import {onMount} from 'svelte'
 export let call
 export let owner
 let rows=[],next=null,armed=null,busy=false,error='',notice='',loaded=false
 async function refresh(more=false){
  const r=await call('/api/users/'+encodeURIComponent(owner)+'/blocks?userId='+encodeURIComponent(owner)+(more&&next?'&cursor='+encodeURIComponent(next):''))
  if(r.userId!==owner||r.blockListVersion!==1||!Array.isArray(r.blocks))throw Error('Block list not confirmed.')
  rows=more?[...rows,...r.blocks.filter(x=>!rows.some(y=>y.id===x.id))]:r.blocks
  next=r.nextCursor;loaded=true
 }
 async function action(fn){if(busy)return;busy=true;error='';notice='';try{await fn()}catch(e){error=e.message}finally{busy=false}}
 async function unblock(id){
  const r=await call('/api/v2/blocks/'+encodeURIComponent(id),{method:'DELETE'})
  if(r.ownerId!==owner||r.peerId!==id||r.blocked!==false)throw Error('Unblock not confirmed.')
  armed=null;await refresh();notice='Account unblocked. A new Spark is needed to reconnect.'
 }
 onMount(()=>void action(refresh))
</script>
<section class="panel"><h2>Blocked accounts</h2><small>Blocking stops direct contact and removes the existing Spark. Your block list is private.</small>
 {#if error}<p role="alert">{error}</p>{/if}{#if notice}<p role="status">{notice}</p>{/if}
 <button disabled={busy} on:click={()=>action(refresh)}>Refresh</button>
 {#each rows as p (p.id)}<div class="list-row"><span class="avatar" style={'--avatar:'+p.color}>{p.name.slice(0,1)}</span><div class="grow"><strong>{p.name}</strong><small>@{p.username}</small></div><button disabled={busy} on:click={()=>armed===p.id?action(()=>unblock(p.id)):armed=p.id}>{armed===p.id?'Confirm unblock':'Unblock'}</button>{#if armed===p.id}<button disabled={busy} on:click={()=>armed=null}>Cancel</button>{/if}</div>{:else}<p class="muted">{loaded?'No blocked accounts.':'Loading blocked accounts…'}</p>{/each}
 {#if next}<button disabled={busy} on:click={()=>action(()=>refresh(true))}>More accounts</button>{/if}
</section>
