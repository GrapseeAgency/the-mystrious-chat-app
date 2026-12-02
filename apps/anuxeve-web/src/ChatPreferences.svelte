<script>
 import {onMount} from 'svelte'
 export let call
 export let owner
 export let onSaved
 let draft=null,premium=false,error='',notice='',busy=false
 function accept(r){if(r.ownerId!==owner||!r.preferences||!Number.isInteger(r.preferences.revision))throw Error('Preferences not confirmed.');draft={...r.preferences};premium=r.premium===true;onSaved(r)}
 async function refresh(){try{accept(await call('/api/v2/chat-preferences'));error=''}catch(e){error=e.message}}
 async function save(){if(busy)return;busy=true;error='';notice='';try{const revision=draft.revision,r=await call('/api/v2/chat-preferences',{method:'PATCH',body:draft});if(r.preferences?.revision!==revision+1)throw Error('Save not confirmed.');accept(r);notice='Preferences saved.'}catch(e){error=e.message}finally{busy=false}}
 onMount(refresh)
</script>
<section class="panel"><h2>Chat & accessibility</h2>
 {#if error}<p role="alert">{error}</p><button on:click={refresh}>Refresh</button>{/if}
 {#if notice}<p role="status">{notice}</p>{/if}
 {#if draft}<form on:submit|preventDefault={save}>
 <label>Auto-delete my new messages<select bind:value={draft.expirySeconds}><option value={0}>Never</option><option value={3600}>1 hour</option><option value={86400}>24 hours</option><option value={604800}>7 days</option></select></label>
 <small>Applies only to new direct messages and attachments you send, for both participants.</small>
 <label class="toggle"><input type="checkbox" bind:checked={draft.readReceipts}>Share read receipts</label>
 <label class="toggle"><input type="checkbox" bind:checked={draft.typingVisible}>Show typing indicator</label>
 <label class="toggle"><input type="checkbox" bind:checked={draft.reducedMotion}>Reduce motion</label>
 <label>Chat theme<select bind:value={draft.theme}>{#each ['standard','aurora','neon','ember'] as t}<option value={t} disabled={t!=='standard'&&!premium}>{t}</option>{/each}</select></label>
 <button class="primary" disabled={busy}>Save chat preferences</button>
 </form>{:else}<p class="muted">Loading preferences…</p>{/if}
</section>
