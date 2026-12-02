<script>
 import {onMount,onDestroy} from 'svelte'
 export let call
 export let owner
 let quota=null,error='',timer,alive=true
 async function refresh(){try{
  const r=await call('/api/v2/upload-quota')
  if(!alive)return
  if(r.ownerId!==owner||!Number.isSafeInteger(r.usedBytes)||r.usedBytes<0||!['basic','pro','elite','legacy'].includes(r.tier)||!Number.isFinite(Date.parse(r.resetsAt))||(r.tier==='basic'?(r.limitBytes!==100000000||r.remainingBytes!==Math.max(0,r.limitBytes-r.usedBytes)):(r.limitBytes!==null||r.remainingBytes!==null)))throw Error('Upload allowance not confirmed.')
  quota=r;error=''
 }catch(e){if(alive){quota=null;error=e.message}}}
 onMount(()=>{void refresh();timer=setInterval(refresh,15000)})
 onDestroy(()=>{alive=false;clearInterval(timer)})
</script>
<section class="panel">
 <h2>Media & storage</h2>
 {#if quota}
 <p>{(quota.usedBytes/1000000).toFixed(1)} MB uploaded today{quota.limitBytes?' of 100 MB':' · no Basic daily cap'}</p>
 {#if quota.limitBytes}<progress max={quota.limitBytes} value={Math.min(quota.usedBytes,quota.limitBytes)} aria-label="Daily upload allowance"></progress>{/if}
 <small>Resets {new Date(quota.resetsAt).toLocaleString()} · maximum 10 MiB per file.</small>
 {:else}<p class="muted">{error||'Loading upload allowance…'}</p>{/if}
 <button on:click={refresh}>Refresh usage</button>
</section>
