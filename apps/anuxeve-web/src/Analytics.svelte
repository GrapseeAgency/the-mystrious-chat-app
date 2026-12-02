<script>
 import {onMount} from 'svelte'
 export let call
 export let owner
 let tier=null,days=7,metrics=null,busy=false,error=''
 async function refresh(){
  if(busy)return;busy=true;error='';metrics=null
  try{const m=await call('/api/v2/membership');if(m.ownerId!==owner)throw Error('Membership not confirmed.');tier=m.membership?.tier
   if(!['elite','legacy'].includes(tier))return
   const r=await call('/api/v2/analytics?days='+days)
   if(r.ownerId!==owner||r.days!==days||!['elite','legacy'].includes(r.tier))throw Error('Analytics not confirmed.')
   metrics=r.metrics
  }catch(e){error=e.message}finally{busy=false}
 }
 onMount(refresh)
</script>
<section class="panel"><h2>Analytics dashboard</h2>
 {#if error}<p role="alert">{error}</p>{/if}
 {#if ['elite','legacy'].includes(tier)}
 <label>Period<select bind:value={days} disabled={busy} on:change={refresh}><option value={7}>Last 7 days</option><option value={30}>Last 30 days</option></select></label>
 {#if metrics}<div class="analytics-grid">{#each [['Messages sent','sent'],['Messages received','received'],['Confirmed reads','confirmedReads'],['Active stories','activeStories'],['Visible story receipts','visibleStoryReceipts'],['Current connections','connections']] as item}<article><strong>{metrics[item[1]]}</strong><small>{item[0]}</small></article>{/each}</div><small>Counts retained content and disclosed receipts, not estimated reach. Expired or deleted content is excluded; connection count is current.</small>{/if}
 {:else if tier}<p class="muted">Analytics is an Elite and Legacy benefit.</p>{/if}
 <button disabled={busy} on:click={refresh}>{busy?'Loading…':'Refresh analytics'}</button>
</section>
<style>.analytics-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px}.analytics-grid article{display:grid;gap:4px;padding:12px;border:1px solid #ffffff20;border-radius:14px}.analytics-grid strong{font-size:1.5rem;font-variant-numeric:tabular-nums}</style>
