<script>
 export let item
 export let premium=false
 export let disabled=false
 export let change
 let editing=false,confirm=false,text='',busy=false,error=''
 $: eligible=Date.now()-Date.parse(item.createdAt)<=(premium?86400000:900000)
 async function submit(remove){
  if(busy)return;busy=true;error=''
  try{await change(item,text.trim(),remove);editing=false;confirm=false}catch(e){error=e.message}finally{busy=false}
 }
</script>
{#if eligible}<div class="message-actions">
 {#if editing}<form on:submit|preventDefault={()=>submit(false)}><textarea aria-label="Edit message" bind:value={text} required maxlength="8000"></textarea><div class="actions"><button disabled={disabled||busy}>Save</button><button type="button" on:click={()=>editing=false}>Cancel</button></div></form>
 {:else if confirm}<p>Delete this message for both people?</p><div class="actions"><button class="danger" disabled={disabled||busy} on:click={()=>submit(true)}>Delete</button><button on:click={()=>confirm=false}>Cancel</button></div>
 {:else}<div class="actions">{#if !item.fileName}<button disabled={disabled} on:click={()=>{text=item.body;editing=true}}>Edit</button>{/if}<button disabled={disabled} on:click={()=>confirm=true}>Delete</button></div>{/if}
 {#if error}<small role="alert">{error}</small>{/if}
</div>{/if}
