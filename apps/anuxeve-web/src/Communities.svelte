<script>
 import {onMount,onDestroy} from 'svelte'
 export let call
 export let owner
 export let onClose
 let list=[],selected=null,members=[],messages=[],next=null,more=null,canPremium=false,creating=false,name='',premium=false,body='',busy=false,error='',notice='',attempt=null,createAttempt=null,peer='',connections=[],peerCursor=null,confirmClose=false,alive=true,timer
 function receipt(r,id){if(!alive||r.ownerId!==owner||(id&&r.communityId!==id))throw Error('Community receipt not confirmed.');return r}
 async function action(fn){if(busy)return;busy=true;error='';notice='';try{await fn()}catch(e){if(alive)error=e.message}finally{if(alive)busy=false}}
 async function refreshList(append=false){
  const r=receipt(await call('/api/v2/communities'+(append&&more?'?after='+encodeURIComponent(more):'')))
  list=append?[...list,...r.communities.filter(c=>!list.some(x=>x.id===c.id))]:r.communities;more=r.nextCursor;canPremium=r.canCreatePremium
  if(selected){const c=list.find(x=>x.id===selected.id);if(c)selected=c;else if(!append){selected=null;members=[];messages=[]}}
 }
 async function refresh(older=false){
  const id=selected?.id;if(!id)return
  const r=receipt(await call('/api/v2/communities/'+id+'/messages'+(older&&next?'?before='+encodeURIComponent(next):'')),id)
  if(selected?.id!==id)return
  messages=older?[...messages,...r.messages.filter(m=>!messages.some(x=>x.id===m.id))]:r.messages;next=r.nextCursor
  const m=receipt(await call('/api/v2/communities/'+id+'/members'),id)
  if(selected?.id===id)members=m.members
 }
 async function loadConnections(append=false){
  const r=receipt(await call('/api/anuxeve/connections?filter=all'+(append&&peerCursor?'&after='+encodeURIComponent(peerCursor):'')))
  connections=append?[...connections,...r.connections.filter(c=>c.state==='connected'&&!connections.some(x=>x.peerId===c.peerId))]:r.connections.filter(c=>c.state==='connected');peerCursor=r.nextCursor
 }
 async function open(c){selected=c;messages=[];members=[];next=null;confirmClose=false;peer='';body='';attempt=null;await refresh();if(c.role==='owner')await loadConnections()}
 async function create(){
  const label=name.trim(),key=JSON.stringify([label,premium]);if(!label)return
  if(createAttempt?.key!==key)createAttempt={key,id:crypto.randomUUID()}
  const r=receipt(await call('/api/v2/communities',{method:'POST',body:{name:label,premium,clientId:createAttempt.id}}))
  if(r.community?.name!==label||r.community.premium!==premium||r.community.role!=='owner')throw Error('Creation not confirmed.')
  creating=false;name='';premium=false;createAttempt=null;await refreshList();await open(r.community)
 }
 async function change(c,act,target){
  const r=receipt(await call('/api/v2/communities/'+c.id+'/membership',{method:'POST',body:{action:act,revision:c.revision,...(target?{peerId:target}:{})}}),c.id)
  if(r.action!==act)throw Error('Membership change not confirmed.')
  if(['leave','close','decline'].includes(act)){selected=null;messages=[];members=[]}
  peer='';confirmClose=false;await refreshList()
  if(selected)await refresh()
  notice=act==='invite'?'Invitation sent. The recipient must accept.':act==='accept'?'Community joined.':'Membership updated.'
 }
 async function send(){
  const id=selected?.id,text=body.trim();if(!id||!text)return
  const key=JSON.stringify([id,text]);if(attempt?.key!==key)attempt={key,id:crypto.randomUUID()}
  const r=receipt(await call('/api/v2/communities/'+id+'/messages',{method:'POST',body:{body:text,clientId:attempt.id}}),id)
  if(r.message?.clientId!==attempt.id||r.message.senderId!==owner||r.message.body!==text)throw Error('Message not confirmed.')
  if(selected?.id!==id)return
  body='';attempt=null;await refresh()
 }
 onMount(()=>{void action(refreshList);timer=setInterval(()=>{if(!busy&&document.visibilityState==='visible')void action(async()=>{await refreshList();if(selected)await refresh()})},15000)})
 onDestroy(()=>{alive=false;clearInterval(timer)})
</script>
<section class="panel">
 <div class="section-title"><h2>{selected?selected.name:'Communities'}</h2><button on:click={selected?()=>{selected=null;messages=[];members=[];void action(refreshList)}:onClose}>{selected?'Back':'Close'}</button></div>
 {#if error}<p role="alert" class="notice">{error}</p><button on:click={()=>action(async()=>{await refreshList();if(selected)await refresh()})}>Refresh</button>{/if}
 {#if notice}<p role="status">{notice}</p>{/if}
 {#if selected}
  <p class="muted">{selected.premium?'Premium community':'Private group'} · {members.filter(m=>m.state==='joined').length} members</p>
  <div class="message-list">
   {#if next}<button disabled={busy} on:click={()=>action(()=>refresh(true))}>Earlier messages</button>{/if}
   {#each [...messages].reverse() as m (m.id)}<article class="message" class:mine={m.senderId===owner}><strong>{m.name}</strong><p>{m.body}</p><time>{new Date(m.createdAt).toLocaleTimeString()}</time></article>{:else}<p class="muted">No messages yet.</p>{/each}
  </div>
  <form on:submit|preventDefault={()=>action(send)}><label>Message<textarea bind:value={body} maxlength="8000" rows="3" required></textarea></label><button class="primary" disabled={busy||!body.trim()}>Send</button></form>
  <details><summary>Members and settings</summary>
   {#each members as m (m.id)}<div class="list-row"><div class="grow"><strong>{m.name}</strong><small>{m.role} · {m.state}</small></div>{#if selected.role==='owner'&&m.id!==owner}<button disabled={busy} on:click={()=>action(()=>change(selected,'remove',m.id))}>Remove</button>{/if}</div>{/each}
   {#if selected.role==='owner'}
    <label>Invite an accepted connection<select bind:value={peer}><option value="">Choose connection</option>{#each connections.filter(c=>!members.some(m=>m.id===c.peerId)) as c}<option value={c.peerId}>{c.name}</option>{/each}</select></label>
    <div class="actions"><button disabled={busy||!peer} on:click={()=>action(()=>change(selected,'invite',peer))}>Send invitation</button>{#if peerCursor}<button disabled={busy} on:click={()=>action(()=>loadConnections(true))}>More contacts</button>{/if}</div>
    <button class="danger" disabled={busy} on:click={()=>confirmClose=true}>Close community</button>
    {#if confirmClose}<p>Close this community for all members?</p><div class="actions"><button class="danger" disabled={busy} on:click={()=>action(()=>change(selected,'close'))}>Confirm closure</button><button on:click={()=>confirmClose=false}>Cancel</button></div>{/if}
   {:else}<button class="danger" disabled={busy} on:click={()=>action(()=>change(selected,'leave'))}>Leave community</button>{/if}
  </details>
 {:else}
  <button class="primary" on:click={()=>creating=!creating}>{creating?'Cancel creation':'New community'}</button>
  {#if creating}<form on:submit|preventDefault={()=>action(create)}><label>Community name<input bind:value={name} maxlength="60" required></label><label class="toggle"><input type="checkbox" bind:checked={premium} disabled={!canPremium}>Premium community</label><small>{canPremium?'Up to five active premium communities.':'Premium community creation requires a paid or Legacy membership.'}</small><button disabled={busy}>Create</button></form>{/if}
  {#each list as c (c.id)}<article class="panel compact"><strong>{c.name}</strong><small>{c.premium?'Premium':'Private group'} · {c.state}</small><div class="actions">{#if c.state==='invited'}<button class="primary" disabled={busy} on:click={()=>action(()=>change(c,'accept'))}>Accept</button><button disabled={busy} on:click={()=>action(()=>change(c,'decline'))}>Decline</button>{:else}<button disabled={busy} on:click={()=>action(()=>open(c))}>Open</button>{/if}</div></article>{:else}<p class="muted">Create a community or accept an invitation.</p>{/each}
  {#if more}<button disabled={busy} on:click={()=>action(()=>refreshList(true))}>More communities</button>{/if}
 {/if}
</section>
