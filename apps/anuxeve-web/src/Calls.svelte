<script>
 import {onMount,onDestroy} from 'svelte'
 export let call
 export let owner
 export let room=null
 export let token
 let available=false,current=null,peerName='',status='',error='',busy=false,alive=true,polling=false,timer,pc=null,local=null,remote=null,muted=false,cameraOff=false,connected=false
 function receipt(r){if(!alive||r.ownerId!==owner)throw Error('Call owner not confirmed.');return r}
 function media(node,stream){node.srcObject=stream;return {update(s){node.srcObject=s},destroy(){node.srcObject=null}}}
 function release(){
  const old=pc;pc=null;if(old){old.ontrack=null;old.onconnectionstatechange=null;old.close()}
  local?.getTracks().forEach(t=>t.stop());local=null;remote=null;muted=false;cameraOff=false;connected=false
 }
 function finish(message='Call ended.'){release();current=null;status=message}
 async function config(){
  const r=receipt(await call('/api/v2/calls/config'));available=r.available===true&&Array.isArray(r.iceServers)&&r.iceServers.length>0
  return r
 }
 async function prepare(mode){
  const r=await config();if(!available)throw Error('Voice/video infrastructure is not configured.')
  if(!navigator.mediaDevices?.getUserMedia||typeof RTCPeerConnection==='undefined')throw Error('Calls require a secure context and supported browser.')
  const stream=await navigator.mediaDevices.getUserMedia({audio:true,video:mode==='video'?{width:{ideal:1280},height:{ideal:720},facingMode:'user'}:false})
  if(!alive){stream.getTracks().forEach(t=>t.stop());throw Error('Call view closed.')}
  release();local=stream;remote=new MediaStream()
  const connection=new RTCPeerConnection({iceServers:r.iceServers,iceTransportPolicy:'relay',bundlePolicy:'max-bundle'})
  pc=connection
  connection.ontrack=e=>{if(pc!==connection)return;for(const t of e.streams[0]?.getTracks()??[e.track])if(!remote.getTracks().some(x=>x.id===t.id))remote.addTrack(t)}
  connection.onconnectionstatechange=()=>{if(pc!==connection)return;connected=connection.connectionState==='connected';status=connected?'Connected':connection.connectionState==='failed'?'Connection failed. End the call and retry.':connection.connectionState==='disconnected'?'Reconnecting…':'Connecting…'}
  stream.getTracks().forEach(t=>connection.addTrack(t,stream))
  return connection
 }
 async function gather(connection,description){
  await connection.setLocalDescription(description)
  if(connection.iceGatheringState!=='complete')await new Promise((resolve,reject)=>{
   const stop=()=>{clearTimeout(timeout);connection.removeEventListener('icegatheringstatechange',changed)}
   const changed=()=>{if(connection.iceGatheringState==='complete'){stop();resolve()}}
   const timeout=setTimeout(()=>{stop();reject(Error('Could not gather relay candidates.'))},12000)
   connection.addEventListener('icegatheringstatechange',changed);changed()
  })
  if(!alive||pc!==connection)throw Error('Call canceled.')
  const sdp=connection.localDescription?.sdp??''
  if(!/a=candidate:[^\r\n]* typ relay(?: |\r|\n)/.test(sdp))throw Error('TURN relay unavailable.')
  return sdp
 }
 async function start(mode){
  const target=room?.id;if(!target||busy||current)return
  busy=true;error='';status='Preparing call…'
  try{
   const connection=await prepare(mode),offer=await gather(connection,await connection.createOffer())
   const r=receipt(await call('/api/v2/rooms/'+encodeURIComponent(target)+'/calls',{method:'POST',body:{mode,offer,clientId:crypto.randomUUID()}}))
   const c=r.call
   if(!c?.id||c.callerId!==owner||c.roomId!==target||c.mode!==mode||c.state!=='ringing')throw Error('Call start not confirmed.')
   current=c;peerName=room?.id===target?room.name:'Contact';status='Ringing…'
  }catch(e){release();status='';error=e.message}finally{busy=false}
 }
 async function detail(id){
  const r=receipt(await call('/api/v2/calls/'+encodeURIComponent(id))),c=r.call
  if(!c||c.id!==id||![c.callerId,c.calleeId].includes(owner))throw Error('Call not confirmed.')
  return c
 }
 async function act(c,action,answer){
  const r=receipt(await call('/api/v2/calls/'+encodeURIComponent(c.id),{method:'POST',body:{action,revision:c.revision,...(answer?{answer}:{})}}))
  if(r.call?.id!==c.id||![r.call.callerId,r.call.calleeId].includes(owner))throw Error('Call action not confirmed.')
  return r.call
 }
 async function accept(){
  if(busy||!current||current.calleeId!==owner)return
  const id=current.id;busy=true;error='';status='Preparing call…'
  try{
   const c=await detail(id);if(c.state!=='ringing'||!c.offer)throw Error('Call no longer ringing.')
   const connection=await prepare(c.mode)
   await connection.setRemoteDescription({type:'offer',sdp:c.offer})
   const answer=await gather(connection,await connection.createAnswer())
   const next=await act(c,'accept',answer)
   if(next.state!=='active')throw Error('Acceptance not confirmed.')
   current=next;status='Connecting…'
  }catch(e){release();error=e.message;status='';try{current=await detail(id)}catch{current=null}}finally{busy=false}
 }
 async function end(decline=false){
  if(busy||!current)return;const id=current.id;busy=true;error=''
  try{const c=await detail(id),r=await act(c,decline?'decline':'end');if(!['ended','declined','expired'].includes(r.state))throw Error('Call end not confirmed.');finish(r.state==='declined'?'Call declined.':'Call ended.')}
  catch(e){release();error=e.message;status='Media stopped locally. Retry ending the call.'}
  finally{busy=false}
 }
 async function refresh(){
  if(!alive||busy||polling)return;polling=true
  try{
   if(current){
    const id=current.id,c=await detail(id);if(!alive||current?.id!==id||busy)return
    if(['ended','declined','expired'].includes(c.state)){finish(c.state==='declined'?'Call declined.':c.state==='expired'?'Call expired.':'Call ended.');return}
    current=c
    if(c.state==='active'&&c.callerId===owner&&pc&&c.answer&&!pc.currentRemoteDescription){await pc.setRemoteDescription({type:'answer',sdp:c.answer});status='Connecting…'}
    if(c.state==='active'&&!pc)status='No local media session. End this call before starting another.'
   }else{
    const r=receipt(await call('/api/v2/calls'));if(!alive||busy)return
    const c=r.calls?.[0];if(c&&[c.callerId,c.calleeId].includes(owner)){current=c;peerName=c.peerName;status=c.state==='ringing'&&c.calleeId===owner?'Incoming '+c.mode+' call':c.state==='ringing'?'Ringing…':'Call active on another device'}
   }
  }catch(e){if(current&&(e.status===404||e.status===403||e.status===401)){finish('Call unavailable.');error=e.message}}
  finally{polling=false}
 }
 function toggleMic(){muted=!muted;local?.getAudioTracks().forEach(t=>t.enabled=!muted)}
 function toggleCamera(){cameraOff=!cameraOff;local?.getVideoTracks().forEach(t=>t.enabled=!cameraOff)}
 onMount(()=>{void config().catch(()=>{});void refresh();timer=setInterval(refresh,1500)})
 onDestroy(()=>{
  alive=false;clearInterval(timer);const c=current,hadMedia=!!pc;release()
  if(c&&hadMedia)void fetch('/api/v2/calls/'+encodeURIComponent(c.id),{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify({action:'end',revision:c.revision}),keepalive:true,credentials:'omit'}).catch(()=>{})
 })
</script>
{#if current||status||error}
 <section class="panel call-panel">
  <div class="section-title"><h2>{peerName||'Voice & video'}</h2>{#if !current}<button on:click={()=>{status='';error=''}}>Dismiss</button>{/if}</div>
  {#if status}<p role="status">{status}</p>{/if}{#if error}<p role="alert">{error}</p>{/if}
  {#if local&&current?.mode==='video'}<div class="call-video"><video use:media={remote} autoplay playsinline aria-label="Remote video"><track kind="captions"/></video><video class="local-video" use:media={local} autoplay muted playsinline aria-label="Local video"><track kind="captions"/></video></div>
  {:else if remote}<audio use:media={remote} autoplay controls aria-label="Remote audio"></audio>{/if}
  {#if current}
   <div class="actions">
    {#if current.state==='ringing'&&current.calleeId===owner&&!local}<button class="primary" disabled={busy} on:click={accept}>Accept {current.mode}</button><button class="danger" disabled={busy} on:click={()=>end(true)}>Decline</button>
    {:else}
     {#if local}<button on:click={toggleMic}>{muted?'Unmute':'Mute'}</button>{#if current.mode==='video'}<button on:click={toggleCamera}>{cameraOff?'Camera on':'Camera off'}</button>{/if}{/if}
     <button class="danger" disabled={busy} on:click={()=>end(false)}>End call</button>
    {/if}
   </div>
  {/if}
 </section>
{:else if room}
 <div class="actions">
  <button disabled={busy||!available} on:click={()=>start('voice')}>Voice call</button><button disabled={busy||!available} on:click={()=>start('video')}>Video call</button>
  {#if !available}<small>Call relay unavailable.</small>{/if}
 </div>
{/if}
