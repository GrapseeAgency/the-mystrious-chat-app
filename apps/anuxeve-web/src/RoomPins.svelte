<script>
 import {onMount,onDestroy} from 'svelte'
 export let call
 export let owner
 export let roomId
 export let pinned=null
 export let onChange
 let items=[],busy=false,error='',alive=true,timer
 async function refresh(){try{const r=await call('/api/conversations/'+roomId+'/pinned?userId='+encodeURIComponent(owner));if(!alive)return;if(r.ownerId!==owner||r.roomId!==roomId)throw Error('Pins not confirmed.');items=r.messages}catch(e){if(alive){items=[];error=e.message}}}
 async function toggle(){if(busy)return;busy=true;error='';try{const desired=!pinned,r=await call('/api/conversations/'+roomId+'/pin',{method:'PATCH',body:{userId:owner,pinned:desired}});if(r.userId!==owner||r.conversationId!==roomId||r.pinned!==desired)throw Error('Pin not confirmed.');pinned=r.pinnedAt;await onChange()}catch(e){error=e.message}finally{busy=false}}
 async function remove(m){if(busy)return;busy=true;error='';try{const r=await call('/api/messages/'+m.id+'/pin-state',{method:'POST',body:{userId:owner,pinned:false}});if(r.pin?.messageId!==m.id||r.pin.pinned!==false)throw Error('Unpin not confirmed.');await refresh();await onChange()}catch(e){error=e.message}finally{busy=false}}
 onMount(()=>{void refresh();timer=setInterval(()=>{if(!busy)void refresh()},10000)})
 onDestroy(()=>{alive=false;clearInterval(timer)})
</script>
<section class="panel compact"><div class="actions"><button disabled={busy} on:click={toggle}>{pinned?'Unpin conversation':'Pin conversation'}</button><button disabled={busy} on:click={refresh}>Refresh pins</button></div>
 {#if error}<small role="alert">{error}</small>{/if}
 {#if items.length}<details><summary>Pinned messages ({items.length})</summary>{#each items as item (item.id)}<div class="list-row"><div class="grow"><small>{item.sender?.name}</small><p>{item.content}</p></div><button disabled={busy} on:click={()=>remove(item)}>Unpin</button></div>{/each}</details>{/if}
</section>
