<script>
 import {onMount} from 'svelte'
 export let call
 export let owner
 let tickets=[],ticket=null,messages=[],staff=false,canStaff=false,busy=false,error='',subject='',category='help',body='',attempt=null
 function accept(r,expectedStaff){if(r.ownerId!==owner||r.staff!==expectedStaff||!Array.isArray(r.tickets)||!Array.isArray(r.messages))throw Error('Support receipt not confirmed.');if(r.ticket&&!expectedStaff&&r.ticket.ownerId!==owner)throw Error('Ticket ownership mismatch.');if(!expectedStaff&&r.tickets.some(t=>t.ownerId!==owner))throw Error('Ticket ownership mismatch.');canStaff=r.canStaff;staff=r.staff;tickets=r.tickets;ticket=r.ticket;messages=r.messages}
 async function load(id='',mode=staff){if(busy)return;busy=true;error='';try{const r=await call('/api/anuxeve/support?staff='+(mode?'1':'0')+'&ticketId='+encodeURIComponent(id));accept(r,mode);attempt=null;body=''}catch(e){error=e.message}finally{busy=false}}
 async function write(action){if(busy)return;busy=true;error='';const input={action,staff,ticketId:ticket?.id??'',subject:subject.trim(),category,body:body.trim()};const fingerprint=JSON.stringify(input);if(attempt?.fingerprint!==fingerprint)attempt={fingerprint,id:crypto.randomUUID()};try{const r=await call('/api/anuxeve/support',{method:'POST',body:{...input,clientId:attempt.id}});accept(r,staff);attempt=null;body='';subject=''}catch(e){error=e.message}finally{busy=false}}
 onMount(()=>load())
</script>
<section class="panel"><h2>Support</h2>
 <p class="muted">Contact the support team or report an issue. Elite and Legacy requests receive queue priority. Never include passwords or payment details.</p>
 {#if error}<p role="alert">{error}</p>{/if}
 {#if canStaff}<button disabled={busy} on:click={()=>load('',!staff)}>{staff?'My requests':'Staff queue'}</button>{/if}
 {#if ticket}
  <button disabled={busy} on:click={()=>load()}>Back to requests</button><h3>{ticket.subject}</h3><small>{ticket.state} · {['Standard','Elite priority','Legacy priority'][ticket.priority]}</small>
  {#each messages as m (m.id)}<article class="list-row"><div class="grow"><strong>{m.role==='staff'?'Support team':'Requester'}</strong><p style="white-space:pre-wrap;overflow-wrap:anywhere">{m.body}</p></div></article>{/each}
  {#if ticket.state==='open'}<textarea aria-label="Reply" maxlength="2000" bind:value={body} placeholder="Write a reply"></textarea><button disabled={busy||!body.trim()} on:click={()=>write('reply')}>Send reply</button><button disabled={busy} on:click={()=>{if(confirm('Close this support request?'))write('close')}}>Close request</button>{/if}
 {:else}
  {#each tickets as t (t.id)}<button class="list-row" disabled={busy} on:click={()=>load(t.id)}>{t.subject} · {t.state}</button>{:else}<p class="muted">No requests.</p>{/each}
  {#if !staff}<form on:submit|preventDefault={()=>write('create')}><label>Category<select bind:value={category}><option value="help">Help</option><option value="issue">Report an issue</option><option value="account">Account</option><option value="billing">Billing</option></select></label><input aria-label="Subject" bind:value={subject} maxlength="120" placeholder="Subject" required/><textarea aria-label="Details" maxlength="2000" bind:value={body} required placeholder="Describe the issue"></textarea><button class="primary" disabled={busy||!subject.trim()||!body.trim()}>Submit support request</button></form>{/if}
 {/if}
 <button disabled={busy} on:click={()=>load(ticket?.id??'')}>{busy?'Loading…':'Refresh support'}</button>
</section>
