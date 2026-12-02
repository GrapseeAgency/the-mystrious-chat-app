<script>
 import {onMount,onDestroy} from 'svelte'
 export let call
 export let owner
 export let onClose
 let page=null,body='',busy=false,error='',notice='',agreed=false,attempt=null,reported=null,reason='spam',older=[],next=null
 let timer
 function confirmed(r){if(r.viewerId!==owner||r.rulesVersion!=='global-v1'||!Array.isArray(r.messages))throw Error('Global Chat state not confirmed.');return r}
 async function refresh(){try{page=confirmed(await call('/api/anuxeve/global-chat'));if(!page.joined||page.suspended){older=[];next=null}else if(!older.length)next=page.nextCursor}catch(e){error=e.message;page=null;older=[]}}
 async function action(fn){if(busy)return;busy=true;error='';notice='';try{await fn()}catch(e){error=e.message}finally{busy=false}}
 async function loadOlder(){if(!next)return;const r=confirmed(await call('/api/anuxeve/global-chat?before='+encodeURIComponent(next)));if(!r.joined||r.suspended){page=r;older=[];next=null;return}older=[...older,...r.messages.filter(m=>!older.some(x=>x.id===m.id)&&!page.messages.some(x=>x.id===m.id))];next=r.nextCursor}
 async function membership(join){const r=await call('/api/anuxeve/global-chat',{method:'POST',body:{action:join?'join':'leave',...(join?{rulesVersion:'global-v1'}:{})}});if(r.viewerId!==owner||r.joined!==join)throw Error('Membership not confirmed.');await refresh()}
 async function send(){const content=body.trim();if(!content)return;if(attempt?.content!==content)attempt={content,id:crypto.randomUUID()};const r=await call('/api/anuxeve/global-chat',{method:'POST',body:{action:'send',content,clientId:attempt.id}});if(r.viewerId!==owner||r.clientId!==attempt.id||r.message?.content!==content||r.message.authorId!==owner)throw Error('Send not confirmed.');body='';attempt=null;await refresh()}
 async function report(){const id=reported;const r=await call('/api/anuxeve/global-chat',{method:'POST',body:{action:'report',messageId:id,reason}});if(r.viewerId!==owner||r.reportedId!==id)throw Error('Report not confirmed.');reported=null;notice='Report submitted for review.'}
 onMount(()=>{void refresh();timer=setInterval(()=>{if(!busy&&document.visibilityState==='visible')void refresh()},8000)})
 onDestroy(()=>clearInterval(timer))
</script>
<section class="panel">
 <div class="section-title"><h2>Global Chat</h2><button on:click={onClose}>Close</button></div>
 {#if error}<p class="notice" role="alert">{error}</p><button on:click={()=>action(refresh)}>Retry</button>{/if}
 {#if notice}<p role="status">{notice}</p>{/if}
 {#if !page}<p class="muted">Global Chat is loading or unavailable.</p>
 {:else if page.suspended}<p>Global Chat access is suspended.</p>
 {:else if !page.joined}<p>Connect with people around the world. Messages are shared with members of this public room, not private chats.</p><p>No harassment, spam, threats, exploitation or sharing someone else's private information. Report harmful messages; moderators can remove content and suspend access.</p><label class="toggle"><input type="checkbox" bind:checked={agreed}>I accept the community rules.</label><button class="primary" disabled={!agreed||busy} on:click={()=>action(()=>membership(true))}>Join Global Chat</button>
 {:else}
  <button disabled={busy} on:click={()=>action(()=>membership(false))}>Leave Global Chat</button>
  <div class="message-list">{#if next}<button disabled={busy} on:click={()=>action(loadOlder)}>Load earlier messages</button>{/if}{#each [...page.messages,...older.filter(m=>!page.messages.some(x=>x.id===m.id))].reverse() as m (m.id)}<article class="message" class:mine={m.authorId===owner}><strong>{m.name}</strong><p>{m.content}</p><time>{new Date(m.createdAt).toLocaleTimeString()}</time>{#if m.authorId!==owner}<button on:click={()=>{reported=m.id;reason='spam'}}>Report</button>{/if}</article>{:else}<p class="muted">No messages yet.</p>{/each}</div>
  {#if reported}<div class="panel"><label>Report reason<select bind:value={reason}>{#each ['spam','harassment','unsafe','other'] as v}<option value={v}>{v}</option>{/each}</select></label><div class="actions"><button disabled={busy} on:click={()=>action(report)}>Submit report</button><button on:click={()=>reported=null}>Cancel</button></div></div>{/if}
  <form on:submit|preventDefault={()=>action(send)}><label>Message<textarea bind:value={body} required maxlength="1000" rows="3"></textarea></label><button class="primary" disabled={busy||!body.trim()}>Send</button></form>
 {/if}
</section>
