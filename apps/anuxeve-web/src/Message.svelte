<script>
 export let item
 export let mine=false
 let revealed=false
 let dx=0,dy=0,start=null
 function down(e){if(mine||item.effect==='none')return;start={x:e.clientX,y:e.clientY};e.currentTarget.setPointerCapture(e.pointerId)}
 function move(e){if(!start)return;dx=e.clientX-start.x;dy=e.clientY-start.y}
 function up(){if(start&&Math.hypot(dx,dy)>28)revealed=true;start=null;dx=0;dy=0}
</script>
<article class="message" class:mine>
 {#if item.deletedAt}<p class="muted">Message deleted</p>
 {:else if !mine&&item.effect!=='none'&&!revealed}
  <button class="effect" on:pointerdown={down} on:pointermove={move} on:pointerup={up} on:pointercancel={()=>{start=null;dx=0;dy=0}} on:click={()=>revealed=true}>
   {#if item.effect==='explosive'}<span class="scatter" aria-hidden="true">{#each Array.from(item.body).slice(0,36) as letter,i}<span style={'--x:'+((i%7-3)*8)+'px;--y:'+((i%5-2)*8)+'px;--r:'+((i%9-4)*8)+'deg'}>{letter}</span>{/each}</span><small>Drag or tap to reconstruct message</small>
   {:else}<span class="blurred" aria-hidden="true">{item.body}</span><small>Swipe or tap to reveal</small>{/if}
  </button>
 {:else}<p>{item.body}</p>{/if}
 {#if item.editedAt&&!item.deletedAt}<small>Edited</small>{/if}
 <time datetime={item.createdAt}>{new Date(item.createdAt).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'})}</time>
</article>
