<script>
 import {onMount} from 'svelte'
 import StoryMusic from './StoryMusic.svelte'
 export let call
 export let owner
 export let subject=owner
 export let onClose=null
 let value=null,draft=null,error='',busy=false
 $: own=owner===subject
 $: premium=value?.membership?.premium===true
 $: elite=['elite','legacy'].includes(value?.membership?.tier)
 async function refresh(){try{const r=await call('/api/v2/expression?subject='+encodeURIComponent(subject));if(r.ownerId!==owner||r.subjectId!==subject||!r.expression||!r.membership)throw Error('Profile expression not confirmed.');value=r;draft={...r.expression};error=''}catch(e){error=e.message;value=null;draft=null}}
 async function save(){if(!draft||busy)return;busy=true;error='';try{const r=await call('/api/v2/expression',{method:'PATCH',body:draft});if(r.ownerId!==owner||r.subjectId!==owner||r.expression.revision!==draft.revision+1)throw Error('Profile change not confirmed.');value={...value,...r};draft={...r.expression}}catch(e){error=e.message}finally{busy=false}}
 onMount(refresh)
</script>
<section class="panel">
 <div class="section-title"><h2>Profile expression</h2>{#if onClose}<button on:click={onClose}>Close</button>{/if}</div>
 {#if error}<p role="alert">{error}</p><button on:click={refresh}>Refresh</button>{/if}
 {#if value&&draft}
 <div class={'expression-preview '+draft.theme+' '+draft.mood+' '+draft.layout}>
  <div class={'avatar large aura-'+draft.aura} style={'--avatar:'+value.profile.color}>{value.profile.name.slice(0,1)}</div>
  <h2>{value.profile.name}{#if value.membership.badge!=='none'}<span class={'verification '+value.membership.badge} title={value.membership.badge+' verification'}>{value.membership.badge==='premium'?'◆':value.membership.badge==='community'?'★':'✓'}</span>{/if}</h2>
  <p class={'bio-'+draft.bioStyle}>{value.profile.about||'A little world of your own.'}</p>
  {#key draft.music}<StoryMusic track={draft.music}/>{/key}
 </div>
 {#if own}<p>Membership · {value.membership.tier}</p><div class="verification-status"><small>Identity: {value.membership.standard?'confirmed':'not verified'}</small><small>Community: {value.membership.community?'confirmed':'not verified'}</small><small>Premium: {premium?'active':'inactive'}</small></div>
 <form on:submit|preventDefault={save}>
  <label>Environment<select bind:value={draft.theme}>{#each ['classic','forest','ocean','city'] as v}<option value={v} disabled={v!=='classic'&&!premium}>{v}</option>{/each}</select></label>
  <label>Mood<select bind:value={draft.mood}>{#each ['none','calm','joyful','reflective','focused','dreamy','vibrant','dark','dreamcore'] as v}<option value={v}>{v}</option>{/each}</select></label>
  <label>Aura<select bind:value={draft.aura}>{#each ['none','amber','jade','moon','rose','pulse','diamond'] as v}<option value={v} disabled={v==='pulse'&&!premium||v==='diamond'&&!elite}>{v}</option>{/each}</select></label>
  <label>Bio style<select bind:value={draft.bioStyle}>{#each ['plain','serif','mono','gradient'] as v}<option value={v} disabled={v==='gradient'&&!premium}>{v}</option>{/each}</select></label>
  <label>Layout<select bind:value={draft.layout}>{#each ['classic','dynamic','immersive'] as v}<option value={v} disabled={v==='dynamic'&&!premium||v==='immersive'&&!elite}>{v}</option>{/each}</select></label>
  <label>Profile music<select bind:value={draft.music}>{#each ['none','dawn','tide','starlight'] as v}<option value={v}>{v}</option>{/each}</select></label>
  <label>Visibility<select bind:value={draft.visibility}><option value="private">Only me</option><option value="connections">Connections</option></select></label>
  <button class="primary" disabled={busy}>Save expression</button>
 </form>{/if}
 {:else if !error}<p class="muted">Loading expression…</p>{/if}
</section>
