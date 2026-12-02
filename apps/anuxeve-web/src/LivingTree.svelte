<script>
 import {onMount} from 'svelte'
 export let tree
 let hour=new Date().getHours()
 onMount(()=>{const timer=setInterval(()=>hour=new Date().getHours(),60000);return()=>clearInterval(timer)})
 $: day=hour>=5&&hour<10?'dawn':hour>=10&&hour<17?'noon':hour>=17&&hour<21?'dusk':'night'
 $: leaves=tree?.treeStyle==='willow'?[[-36,5],[-20,-12],[0,-22],[23,-12],[38,5]]:tree?.treeStyle==='pine'?[[0,-29],[0,-6],[0,18]]:[[-35,-4],[-18,-24],[12,-26],[37,-5],[0,11]]
 const flowers=[[-27,-8],[-15,-28],[3,-20],[27,-9],[-4,1],[18,12],[-36,9],[36,11]]
</script>
<div class={'living-tree '+day}>
 <svg viewBox="0 0 320 188" role="img" aria-label={'Living '+(tree?.treeStyle??'oak')+' tree, growth stage '+(tree?.stage??0)}>
  {#if day==='night'}<circle cx="244" cy="42" r="19" fill="#e8dcc6"/><circle cx="253" cy="34" r="18" fill="#242d48"/>{#each [31,75,108,163,207,283] as x,i}<circle cx={x} cy={20+i%3*16} r="1.7" fill="#f2e2bd"/>{/each}
  {:else}<circle cx="244" cy="42" r="24" fill={day==='noon'?'#fff2bc':'#e8be83'}/>{/if}
  <path d="M0 144Q70 102 145 141T320 136V188H0Z" fill="#718173" opacity=".52"/><path d="M0 160Q72 135 145 156T320 150V188H0Z" fill="#35463b"/>
  <g transform={'translate(160 165) scale('+(.52+(tree?.stage??0)*.14)+')'}>
   <path d="M0 0V-81M0 -33L-35 -63M0 -53L32 -79M0 -18L32 -40" fill="none" stroke="#947753" stroke-width="7" stroke-linecap="round"/>
   {#each leaves as leaf,i}
    {#if tree?.treeStyle==='pine'}<path d={'M'+leaf[0]+' '+(leaf[1]-90)+'l-40 47h80Z'} fill={i%2?'#65876b':'#496c55'}/>
    {:else}<ellipse cx={leaf[0]} cy={leaf[1]-69} rx={tree?.treeStyle==='willow'?18:29} ry={tree?.treeStyle==='willow'?36:24} fill={i%2?'#91a37c':'#708966'}/>{/if}
   {/each}
   {#each flowers.slice(0,tree?.blossoms??0) as f}<g transform={'translate('+f[0]+' '+(f[1]-70)+')'}><circle r="4.5" fill="#f1c6af"/><circle r="1.5" fill="#f5e7ab"/></g>{/each}
  </g>
  {#each Array.from({length:tree?.birds??0}) as _,i}<path d={'M'+(45+i*40)+' '+(55+i%2*12)+'q5 -7 10 0q5 -7 10 0'} fill="none" stroke="#d8d7bd" stroke-width="1.5" stroke-linecap="round"/>{/each}
 </svg>
 <div class="tree-caption"><strong>{tree?.treeStyle??'Oak'} · Stage {tree?.stage??0}</strong><span>{tree?.blossoms??0} blossoms · {tree?.birds??0} birds</span></div>
</div>
