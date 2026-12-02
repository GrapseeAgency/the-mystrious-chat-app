<script>
 import {onMount} from 'svelte'
 export let root
 export let owner
 export let call
 export let onClose
 let graph=null,error='',busy=false
 $: points=(graph?.nodes??[]).map((n,i)=>({...n,x:i===0?150:150+Math.cos((i-1)*2*Math.PI/Math.max(1,graph.nodes.length-1))*112,y:i===0?130:130+Math.sin((i-1)*2*Math.PI/Math.max(1,graph.nodes.length-1))*98}))
 $: byId=new Map(points.map(p=>[p.id,p]))
 let selected=''
 function linked(id){return graph?.edges.some(e=>e.lowId===root&&e.highId===id||e.highId===root&&e.lowId===id)??false}
 async function refresh(){try{const r=await call('/api/v2/stories/'+root+'/links');if(r.ownerId!==owner||r.rootId!==root||!r.nodes.some(n=>n.id===root))throw Error('Constellation not confirmed.');graph=r;error=''}catch(e){error=e.message;graph=null}}
 async function change(){if(!selected||busy)return;busy=true;try{const expected=linked(selected),r=await call('/api/v2/stories/'+root+'/links',{method:'POST',body:{targetId:selected,expected,linked:!expected}});if(r.ownerId!==owner||r.rootId!==root||r.targetId!==selected||r.linked===expected)throw Error('Link not confirmed.');await refresh()}catch(e){error=e.message}finally{busy=false}}
 onMount(refresh)
</script>
<section class="panel">
 <div class="section-title"><h2>Starlink</h2><button on:click={onClose}>Close</button></div>
 {#if error}<p role="alert">{error}</p><button on:click={refresh}>Retry</button>{/if}
 {#if graph}<svg class="constellation" viewBox="0 0 300 260" role="img" aria-label="Story constellation">
  {#each graph.edges as e}{#if byId.has(e.lowId)&&byId.has(e.highId)}<line x1={byId.get(e.lowId).x} y1={byId.get(e.lowId).y} x2={byId.get(e.highId).x} y2={byId.get(e.highId).y} stroke="#d0b583" stroke-width="1.5"/>{/if}{/each}
  {#each points as p}<circle cx={p.x} cy={p.y} r={p.id===root?9:5} fill={p.id===selected?'#fff':p.id===root?'#ffd48c':'#b4c8e7'}/>{/each}
 </svg>
 <div class="star-list">{#each points as p}<button class:active={p.id===selected} on:click={()=>selected=p.id}>{p.id===root?'✦ ':linked(p.id)?'★ ':'· '}{p.caption}</button>{/each}</div>
 {#if graph.editable&&selected&&selected!==root}<button class="primary" disabled={busy} on:click={change}>{linked(selected)?'Unlink story':'Link story'}</button>{/if}
 {/if}
</section>
