<script>
 import {onDestroy,tick} from 'svelte'
 import Auth from './Auth.svelte'
 import Message from './Message.svelte'
 import Attachment from './Attachment.svelte'
 import UploadAllowance from './UploadAllowance.svelte'
 import ChatPreferences from './ChatPreferences.svelte'
 import BlockedAccounts from './BlockedAccounts.svelte'
 import PersonalStatus from './PersonalStatus.svelte'
 import Analytics from './Analytics.svelte'
 import Support from './Support.svelte'
 import RoomPins from './RoomPins.svelte'
 import MessageActions from './MessageActions.svelte'
 import GlobalChat from './GlobalChat.svelte'
 import Communities from './Communities.svelte'
 import Calls from './Calls.svelte'
 import LivingTree from './LivingTree.svelte'
 import StoryMusic from './StoryMusic.svelte'
 import StoryComposer from './StoryComposer.svelte'
 import StoryCard from './StoryCard.svelte'
 import Circles from './Circles.svelte'
 import Constellation from './Constellation.svelte'
 import Expression from './Expression.svelte'
 import {api,requireOwner} from './api.js'
 import {connectLive} from './live.js'
 let session=null,epoch=0,tab='home',error='',busy=false,reading=false,loadSerial=0,stopLive=null,pendingLive=false
 let profile=null,draft=null,rooms=[],connections=[],people=[],stories=[],room=null,messages=[],nextMessages=null
 let search='',scope='global',nextPeople=null,nextConnections=null
 let body='',effect='none',sendAttempt=null,file=null,fileAttempt=null,chatPrefs=null,activity=null,typingAt=0
 let caption='',background='dawn',visibility='private',music='none',storyAttempt=null
 let security=null,armed=false,composer=false,retireArmed=false,scroller,globalOpen=false,tree=null,constellationRoot=null,expressionPeer=null,communitiesOpen=false
 const tabs=[['home','⌂','Home'],['explore','✧','Explore'],['plus','＋','Create'],['alerts','♧','Notifications'],['profile','◉','Profile']]
 function current(e){return session&&epoch===e}
 async function call(path,options={}){const e=epoch,token=session?.token;if(!token)throw Error('Sign in.');const r=await api(path,{...options,token});if(!current(e)||session.token!==token)throw Error('Account changed.');return r}
 function owner(r,key){return requireOwner(r,session.user.id,key)}
 function reset(){stopLive?.();stopLive=null;pendingLive=false;epoch++;loadSerial++;session=null;globalOpen=false;communitiesOpen=false;reading=false;tree=null;constellationRoot=null;expressionPeer=null;tab='home';profile=null;draft=null;rooms=[];connections=[];people=[];stories=[];room=null;messages=[];error='';busy=false;composer=false;body='';caption='';file=null;fileAttempt=null;chatPrefs=null;activity=null;typingAt=0;sendAttempt=null;storyAttempt=null;security=null;armed=false}
 function signIn(r){reset();session=r;const e=epoch;stopLive=connectLive(r.token,r.user.id,()=>{if(!current(e))return;if(busy||reading){pendingLive=true;return}if(document.visibilityState==='visible')void load()},()=>{if(current(e)){reset();error='Session expired. Sign in again.'}});void load()}
 async function action(fn){if(busy||!session)return;const e=epoch;busy=true;error='';try{await fn()}catch(err){if(current(e))error=err.message}finally{if(current(e)){busy=false;if(pendingLive&&!reading){pendingLive=false;void load()}}}}
 async function load(){
  if(!session||reading)return;reading=true;const e=epoch,serial=++loadSerial,active=tab,target=room?.id
  const owns=()=>current(e)&&serial===loadSerial&&tab===active
  try{
   if(!chatPrefs||active==='profile'){const p=owner(await call('/api/v2/chat-preferences'));if(!owns())return;chatPrefs=p}
   if(active==='home'||active==='alerts'){
    const r=owner(await call('/api/v2/rooms'));if(!owns())return;rooms=r.rooms
    if(active==='home'){const r=owner(await call('/api/v2/stories'));if(!owns())return;stories=r.stories}
   }
   if(active==='explore'||active==='alerts'){
    const r=owner(await call('/api/anuxeve/connections?filter='+(active==='alerts'?'incoming':'all')))
    if(!owns())return;connections=r.connections;nextConnections=r.nextCursor
   }
   if(active==='profile'||active==='explore'){
    const p=await call('/api/v2/profile');if(!owns())return;if(p.id!==session.user.id)throw Error('Profile identity mismatch.');profile=p
    if(active==='profile'&&!draft)draft={...profile}
    if(active==='explore'&&profile.discovery!=='off'&&!people.length)await discover(false)
    if(active==='profile'){const q=owner(await call('/api/anuxeve/auth/security'));if(!owns())return;security=q;const t=owner(await call('/api/v2/tree'));if(!owns())return;tree=t}
   }
   if(target&&room?.id===target){if(!rooms.some(x=>x.id===target)){room=null;messages=[];activity=null;return}await refreshMessages()}
  }catch(err){if(owns())error=err.message}
  finally{if(serial===loadSerial){reading=false;if(pendingLive&&!busy){pendingLive=false;void load()}}}
 }
 const timer=setInterval(()=>{if(session&&document.visibilityState==='visible'){void call('/api/v2/presence',{method:'POST'}).catch(()=>{});if(!busy)void load()}},10000)
 onDestroy(()=>{clearInterval(timer);stopLive?.()})
 function navigate(next){if(busy)return;loadSerial++;reading=false;globalOpen=false;communitiesOpen=false;constellationRoot=null;expressionPeer=null;error='';room=null;messages=[];activity=null;typingAt=0;file=null;fileAttempt=null;retireArmed=false;draft=null;connections=[];nextConnections=null
  if(next==='plus'){composer=true;return}
  composer=false;tab=next;void load()
 }
 async function discover(more){
  const requestScope=scope,requestSearch=search,serial=loadSerial
  const suffix=more&&nextPeople?'&after='+encodeURIComponent(nextPeople):''
  const r=owner(await call('/api/anuxeve/discovery?scope='+scope+'&q='+encodeURIComponent(search)+suffix))
  if(serial!==loadSerial||tab!=='explore'||scope!==requestScope||search!==requestSearch)return
  if(r.scope!==requestScope)throw Error('Discovery scope mismatch.')
  people=more?[...people,...r.people]:r.people;nextPeople=r.nextCursor
 }
 async function moreConnections(){
  if(!nextConnections)return
  const active=tab,serial=loadSerial
  const r=owner(await call('/api/anuxeve/connections?filter='+(active==='alerts'?'incoming':'all')+'&after='+encodeURIComponent(nextConnections)))
  if(serial!==loadSerial||tab!==active)return
  connections=[...connections,...r.connections];nextConnections=r.nextCursor
 }
 function actions(state){return state==='incoming'?[['accept','Ignite'],['decline','Decline']]:state==='outgoing'?[['cancel','Cancel Spark']]:state==='connected'?[['remove','Disconnect']]:[['spark','Spark']]}
 async function change(peer,act,revision){
  const r=owner(await call('/api/anuxeve/connections/'+encodeURIComponent(peer),{method:'POST',body:{action:act,revision}}))
  if(r.peerId!==peer||r.revision!==revision+1)throw Error('Connection change not confirmed.')
  await load()
 }
 async function spark(peer){
  const r=owner(await call('/api/anuxeve/connections/'+encodeURIComponent(peer)))
  if(r.peerId!==peer)throw Error('Connection mismatch.')
  if(r.state==='none')await change(peer,'spark',r.revision)
  else if(r.state==='connected')await openPeer(peer)
  else error='This connection already has a pending Spark.'
 }
 async function openPeer(peer){
  const r=owner(await call('/api/v2/rooms',{method:'POST',body:{peerId:peer}}));if(!r.roomId)throw Error('Room not confirmed.')
  const item=connections.find(c=>c.peerId===peer)||people.find(p=>p.id===peer)
  loadSerial++;reading=false;tab='home';room={id:r.roomId,peerId:peer,name:item?.name??'Conversation'};messages=[];nextMessages=null;await refreshMessages()
 }
 async function refreshMessages(older=false){
  const id=room?.id;if(!id)return
  // Re-read the entire loaded recent window rather than retain stale deleted
  // messages or expired attachment previews from an earlier poll.
  const limit=Math.min(200,Math.max(50,messages.length+(older?50:0)))
  try{
   const r=owner(await call('/api/v2/rooms/'+id+'/messages?limit='+limit))
   if(room?.id!==id||r.roomId!==id)return
   messages=[...r.messages].reverse();nextMessages=limit<200?r.nextCursor:null
   const a=owner(await call('/api/v2/rooms/'+id+'/activity'))
   if(room?.id===id&&a.roomId===id)activity=a
  }catch(e){if(room?.id===id){messages=[];activity=null;nextMessages=null;if(e.status===404||e.status===403)room=null}throw e}
 }
 async function signalTyping(active=true){
  const id=room?.id;if(!id||!chatPrefs?.preferences?.typingVisible)return
  if(active&&Date.now()-typingAt<3000)return
  typingAt=Date.now()
  try{await call('/api/v2/rooms/'+id+'/typing',{method:'POST',body:{active}})}catch{}
 }
 async function mutateMessage(item,text,remove){
  const id=room?.id;if(!id)return
  const r=owner(await call('/api/v2/rooms/'+id+'/messages/'+item.id,{method:remove?'DELETE':'PATCH',body:{revision:item.revision,...(remove?{}:{body:text})}}))
  if(r.roomId!==id||r.message?.id!==item.id||r.message.senderId!==session.user.id||(remove?!r.message.deletedAt:r.message.body!==text))throw Error('Message change not confirmed.')
  await refreshMessages()
 }
 async function send(){
  const id=room?.id,text=body.trim();if(!id||!text)return
  const expirySeconds=chatPrefs?.preferences?.expirySeconds??0
  const key=JSON.stringify([id,text,effect,expirySeconds]);if(sendAttempt?.key!==key)sendAttempt={key,id:crypto.randomUUID()}
  const r=await call('/api/v2/rooms/'+id+'/messages',{method:'POST',body:{body:text,effect,clientId:sendAttempt.id,expirySeconds}})
  if(r.roomId!==id||r.message?.senderId!==session.user.id||r.message.clientId!==sendAttempt.id||r.message.body!==text)throw Error('Send not confirmed.')
  if(room?.id!==id)return
  body='';effect='none';sendAttempt=null;void signalTyping(false);await refreshMessages();await tick();if(scroller)scroller.scrollTop=scroller.scrollHeight
 }
 async function sendFile(){
  const id=room?.id,selected=file,e=epoch,token=session?.token;if(!id||!selected||!token)return
  if(selected.size<1||selected.size>10485760)throw Error('Choose a file no larger than 10 MiB.')
  const expiry=chatPrefs?.preferences?.expirySeconds??0
  if(fileAttempt?.file!==selected||fileAttempt.room!==id||fileAttempt.expiry!==expiry)fileAttempt={file:selected,room:id,expiry,id:crypto.randomUUID()}
  const attempt=fileAttempt,form=new FormData();form.append('file',selected,selected.name)
  const response=await fetch('/api/v2/rooms/'+encodeURIComponent(id)+'/attachments',{method:'POST',body:form,headers:{Authorization:'Bearer '+token,'X-Client-Id':attempt.id,'X-Expiry-Seconds':String(attempt.expiry)},cache:'no-store',credentials:'omit'})
  const r=await response.json().catch(()=>null)
  if(!current(e)||session.token!==token||room?.id!==id)return
  if(!response.ok)throw Error(r?.error??'Upload not confirmed.')
  if(r?.roomId!==id||r.message?.senderId!==session.user.id||r.message?.clientId!==attempt.id||r.message?.mediaSize!==selected.size||!r.message?.fileName)throw Error('Attachment not confirmed.')
  file=null;fileAttempt=null;await refreshMessages()
 }
 async function downloadFile(id,messageId,signal){
  const e=epoch,token=session?.token
  if(!token||room?.id!==id)throw Error('Conversation unavailable.')
  const response=await fetch('/api/v2/rooms/'+encodeURIComponent(id)+'/attachments/'+encodeURIComponent(messageId),{headers:{Authorization:'Bearer '+token},cache:'no-store',credentials:'omit',signal})
  if(!response.ok)throw Error('Attachment unavailable.')
  const blob=await response.blob()
  if(!current(e)||session.token!==token||room?.id!==id||signal.aborted)throw Error('Conversation changed.')
  return blob
 }
 async function markRead(){const id=room?.id,last=messages.at(-1);if(!id||!last)return
  const r=owner(await call('/api/v2/rooms/'+id+'/read',{method:'POST',body:{messageId:last.id}}));if(r.roomId!==id||r.messageId!==last.id)throw Error('Read state not confirmed.');await load()
 }
 async function retire(){const id=room?.id;if(!id)return
  const r=owner(await call('/api/v2/rooms/'+id,{method:'DELETE',body:{confirmBoth:true}}));if(r.roomId!==id||!r.retired)throw Error('Deletion not confirmed.');room=null;messages=[];retireArmed=false;await load()
 }
 async function publish(){
  const key=JSON.stringify([caption.trim(),background,music,visibility]);if(storyAttempt?.key!==key)storyAttempt={key,id:crypto.randomUUID()}
  const r=owner(await call('/api/v2/stories',{method:'POST',body:{caption:caption.trim(),background,music,visibility,clientId:storyAttempt.id}}))
  if(r.story?.authorId!==session.user.id||r.story.caption!==caption.trim()||r.story.music!==music)throw Error('Story not confirmed.')
  caption='';storyAttempt=null;composer=false;tab='home';await load()
 }
 async function removeStory(id){const r=owner(await call('/api/v2/stories/'+id,{method:'DELETE'}));if(r.storyId!==id||!r.deleted)throw Error('Story deletion not confirmed.');await load()}
 async function saveProfile(){
  const {name,about,privateAccount,presence,discovery,region,revision}=draft
  const r=await call('/api/v2/profile',{method:'PATCH',body:{name,about,privateAccount,presence,discovery,region:discovery==='region'?region:null,revision}})
  if(r.id!==session.user.id||r.revision!==revision+1)throw Error('Profile save not confirmed.')
  profile=r;draft={...r};session={...session,user:{...session.user,...r}}
 }
 async function signOut(){try{const r=await call('/api/anuxeve/auth/session',{method:'DELETE'});if(!r.ok)throw Error('Sign-out not confirmed.');reset()}catch(err){error=err.message+' Local sign-out is available below.'}}
 function localSignOut(){reset()}
 async function revoke(){const r=owner(await call('/api/anuxeve/auth/security',{method:'POST',body:{action:'revoke-others'}}));if(r.otherSessions!==0)throw Error('Revocation not confirmed.');security=r;armed=false}
</script>
{#if !session}<Auth onSignIn={signIn}/>
{:else}
 <div class={"app-shell theme-"+(chatPrefs?.preferences?.theme??"standard")} class:reduced={chatPrefs?.preferences?.reducedMotion===true}>
  <header class="app-header"><div><span class="eyebrow">Anuxeve</span><h1>{room?room.name:composer?'New story':tab==='home'?'Your world':tab==='explore'?'Explore':tab==='alerts'?'Notifications':'Your profile'}</h1></div><div class="avatar" style={'--avatar:'+session.user.color}>{session.user.name.slice(0,1)}</div></header>
  {#if error}<div class="notice" role="alert">{error}<button aria-label="Dismiss error" on:click={()=>error=''}>×</button></div>{/if}
  <Calls {call} owner={session.user.id} room={room} token={session.token}/>
  <main class="main-content">
   {#if communitiesOpen}<Communities {call} owner={session.user.id} onClose={()=>communitiesOpen=false}/>
   {:else if expressionPeer}{#key expressionPeer}<Expression {call} owner={session.user.id} subject={expressionPeer} onClose={()=>expressionPeer=null}/>{/key}
   {:else if constellationRoot}{#key constellationRoot}<Constellation root={constellationRoot} owner={session.user.id} {call} onClose={()=>constellationRoot=null}/>{/key}
   {:else if globalOpen}<GlobalChat {call} owner={session.user.id} onClose={()=>globalOpen=false}/>
   {:else if composer}
    <StoryComposer {call} owner={session.user.id} token={session.token} onClose={()=>composer=false} onPublished={()=>{composer=false;tab='home';void load()}}/>
   {:else if room}
    <div class="actions"><button on:click={()=>{room=null;messages=[];void load()}}>← All chats</button><button disabled={busy||!messages.length} on:click={()=>action(markRead)}>Mark read</button><button class="danger" disabled={busy} on:click={()=>retireArmed=!retireArmed}>Delete chat</button></div>
    {#if retireArmed}<section class="panel"><p>Delete this entire conversation for both people? This cannot be undone.</p><div class="actions"><button class="danger" disabled={busy} on:click={()=>action(retire)}>Confirm deletion</button><button on:click={()=>retireArmed=false}>Cancel</button></div></section>{/if}
    {#key room.id}<RoomPins {call} owner={session.user.id} roomId={room.id} pinned={rooms.find(r=>r.id===room.id)?.pinnedAt??null} onChange={async()=>{await load();await refreshMessages()}}/>{/key}
    <div class="message-list" bind:this={scroller}>{#if nextMessages}<button disabled={busy} on:click={()=>action(()=>refreshMessages(true))}>Load earlier messages</button>{/if}{#if !messages.length}<p class="muted">Start your conversation.</p>{/if}{#each messages as item (item.id)}<div class="message-unit" class:mine={item.senderId===session.user.id}>{#if item.fileName}{#key item.id+":"+item.revision}<Attachment {item} roomId={room.id} mine={item.senderId===session.user.id} download={downloadFile}/>{/key}{:else}<Message {item} mine={item.senderId===session.user.id}/>{/if}{#if !item.deletedAt}<button class="pin-control" disabled={busy} on:click={()=>action(async()=>{const r=await call("/api/messages/"+item.id+"/pin-state",{method:"POST",body:{userId:session.user.id,pinned:!item.pinnedAt}});if(r.pin?.messageId!==item.id||r.pin.pinned===!!item.pinnedAt)throw Error("Pin not confirmed.");await refreshMessages()})}>{item.pinnedAt?"Unpin":"Pin"}</button>{/if}{#if item.senderId===session.user.id&&!item.deletedAt}<MessageActions {item} premium={chatPrefs?.premium===true} disabled={busy} change={mutateMessage}/>{#if activity?.peerReadIds?.includes(item.id)}<small class="read-receipt">Seen</small>{/if}{/if}</div>{/each}</div>
    {#if activity?.peerTyping}<p class="muted" role="status">Typing…</p>{/if}
    {#if chatPrefs?.preferences?.expirySeconds}<small>New messages expire after {chatPrefs.preferences.expirySeconds/3600} hours.</small>{/if}
    <form class="composer" on:submit|preventDefault={()=>action(send)}><label>Message<textarea rows="2" bind:value={body} maxlength="8000" required on:input={()=>void signalTyping()} on:blur={()=>void signalTyping(false)}></textarea></label><div class="actions"><select aria-label="Message effect" bind:value={effect}><option value="none">Ordinary</option><option value="explosive">Explosive</option><option value="magic">Magic gesture</option></select><button class="primary" disabled={busy||!body.trim()}>Send</button></div></form>
    <section class="panel compact"><label>Attach photo, audio or document<input type="file" disabled={busy} on:change={e=>{file=e.currentTarget.files?.[0]??null;fileAttempt=null}}></label>{#if file}<p>{file.name} · {(file.size/1048576).toFixed(2)} MiB</p><div class="actions"><button class="primary" disabled={busy} on:click={()=>action(sendFile)}>Send attachment</button><button disabled={busy} on:click={()=>{file=null;fileAttempt=null}}>Cancel</button></div>{/if}<small>Private chat attachments · maximum 10 MiB each.</small></section>
   {:else if tab==='home'}
    <section><div class="section-title"><h2>Stories</h2><button on:click={()=>navigate('plus')}>+ Your story</button></div><div class="story-grid">{#each stories as story (story.id)}<StoryCard {story} {call} owner={session.user.id} token={session.token} onLink={()=>constellationRoot=story.id} onRemove={()=>action(()=>removeStory(story.id))}/>{:else}<p class="muted">No stories yet. Share your first moment.</p>{/each}</div></section>
    <button class="list-row" on:click={()=>globalOpen=true}><span class="avatar">◎</span><div class="grow"><strong>Global Chat</strong><small>Meet people worldwide</small></div>→</button>
    <button class="list-row" on:click={()=>communitiesOpen=true}><span class="avatar">♧</span><div class="grow"><strong>Communities</strong><small>Private groups and premium communities</small></div>→</button>
    <section><h2>Conversations</h2>{#each rooms as r (r.id)}<button class="list-row" on:click={()=>action(async()=>{room=r;messages=[];nextMessages=null;await refreshMessages()})}><span class="avatar">{r.name.slice(0,1)}</span><strong>{r.name}</strong>{#if r.unreadCount}<span class="count">{r.unreadCount}</span>{/if}</button>{:else}<p class="muted">Your chats will appear here. Find a connection in Explore.</p>{/each}</section>
   {:else if tab==='explore'}
    <button class="list-row" on:click={()=>globalOpen=true}><span class="avatar">◎</span><strong>Global Chat</strong>→</button>
    <button class="list-row" on:click={()=>communitiesOpen=true}><span class="avatar">♧</span><strong>Communities</strong>→</button>
    <section class="panel"><h2>Find people</h2>{#if !profile||profile.discovery==='off'}<p class="muted">Discovery is opt-in. Enable it in your profile.</p><button on:click={()=>navigate('profile')}>Discovery settings</button>{:else}<form class="actions" on:submit|preventDefault={()=>action(()=>discover(false))}><input aria-label="Search name or username" bind:value={search} placeholder="Name or @username"><select aria-label="Discovery scope" bind:value={scope}><option value="global">Global</option><option value="region">My region</option></select><button class="primary" disabled={busy}>Search</button></form>{#each people as p (p.id)}<div class="list-row"><span class="avatar" style={'--avatar:'+p.color}>{p.name.slice(0,1)}</span><div class="grow"><strong>{p.name}</strong><small>@{p.username}</small></div><button disabled={busy} on:click={()=>action(()=>spark(p.id))}>Spark / chat</button></div>{:else}<p class="muted">No matching people.</p>{/each}{#if nextPeople}<button disabled={busy} on:click={()=>action(()=>discover(true))}>More people</button>{/if}{/if}</section>
    <section><h2>Connections</h2>{#each connections as c (c.peerId)}<article class="panel compact"><strong>{c.name}</strong><small>@{c.username} · {c.state}</small><div class="actions">{#if c.state==='connected'}<button disabled={busy} on:click={()=>action(()=>openPeer(c.peerId))}>Chat</button><button on:click={()=>expressionPeer=c.peerId}>Profile world</button>{/if}{#each actions(c.state) as a}<button disabled={busy} on:click={()=>action(()=>change(c.peerId,a[0],c.revision))}>{a[1]}</button>{/each}<button disabled={busy} on:click={()=>action(async()=>{await call('/api/v2/blocks/'+c.peerId,{method:'POST'});await load()})}>Block</button></div></article>{:else}<p class="muted">No connections yet.</p>{/each}{#if nextConnections}<button disabled={busy} on:click={()=>action(moreConnections)}>More connections</button>{/if}</section>
   {:else if tab==='alerts'}
    <section><h2>Unread conversations</h2>{#each rooms.filter(r=>r.unreadCount>0) as r (r.id)}<button class="list-row" on:click={()=>action(async()=>{loadSerial++;reading=false;tab='home';room=r;messages=[];nextMessages=null;await refreshMessages()})}><strong>{r.name}</strong><span class="count">{r.unreadCount}</span></button>{:else}<p class="muted">You're caught up.</p>{/each}</section>
    <section><h2>Incoming Sparks</h2>{#each connections as c (c.peerId)}<article class="panel compact"><strong>{c.name}</strong><small>@{c.username}</small><div class="actions">{#each actions(c.state) as a}<button disabled={busy} on:click={()=>action(()=>change(c.peerId,a[0],c.revision))}>{a[1]}</button>{/each}</div></article>{:else}<p class="muted">No pending requests.</p>{/each}{#if nextConnections}<button disabled={busy} on:click={()=>action(moreConnections)}>More requests</button>{/if}</section>
   {:else if tab==='profile'}
    {#if tree}<LivingTree {tree}/>{/if}
    {#if draft}<section class="panel"><div class="profile-hero"><div class="avatar large" style={'--avatar:'+session.user.color}>{session.user.name.slice(0,1)}</div><h2>{session.user.name}</h2><small>@{session.user.username} · {session.user.treeStyle} tree</small></div><form on:submit|preventDefault={()=>action(saveProfile)}><label>Display name<input bind:value={draft.name} maxlength="60" required></label><label>Bio<textarea bind:value={draft.about} maxlength="280"></textarea></label><label>Availability<select bind:value={draft.presence}><option value="available">Available</option><option value="away">Away</option><option value="dnd">Do not disturb</option><option value="invisible">Invisible</option></select></label><label class="toggle"><input type="checkbox" bind:checked={draft.privateAccount}>Private account</label><label>Discovery<select bind:value={draft.discovery} disabled={draft.privateAccount}><option value="off">Off</option><option value="region">My region</option><option value="global">Global</option></select></label>{#if draft.discovery==='region'&&!draft.privateAccount}<label>Broad region<input bind:value={draft.region} maxlength="64" required></label>{/if}<button class="primary" disabled={busy}>Save profile</button></form></section>{:else}<p class="muted">Loading profile…</p>{/if}
    <Expression {call} owner={session.user.id}/>
    <UploadAllowance {call} owner={session.user.id}/>
    <ChatPreferences {call} owner={session.user.id} onSaved={r=>chatPrefs=r}/>
    <BlockedAccounts {call} owner={session.user.id}/>
    <PersonalStatus {call} owner={session.user.id}/>
    <Analytics {call} owner={session.user.id}/>
    <Support {call} owner={session.user.id}/>
    <Circles {call} owner={session.user.id}/>
    <section class="panel"><h2>Account security</h2><p>{security?security.otherSessions+' other active credentials':'Session count unavailable'}</p><div class="actions"><button disabled={busy} on:click={()=>action(async()=>{security=owner(await call('/api/anuxeve/auth/security'))})}>Refresh</button>{#if security?.otherSessions>0}<button class="danger" disabled={busy} on:click={()=>armed?action(revoke):armed=true}>{armed?'Confirm revocation':'Revoke other sessions'}</button>{/if}{#if armed}<button on:click={()=>armed=false}>Cancel</button>{/if}</div><button disabled={busy} on:click={()=>action(signOut)}>Sign out</button><button on:click={localSignOut}>Forget local credential</button></section>
   {/if}
  </main>
  <nav class="dock" aria-label="Main navigation">{#each tabs as t}<button class:active={tab===t[0]&&!composer} class:plus={t[0]==='plus'} aria-label={t[2]} on:click={()=>navigate(t[0])}><span aria-hidden="true">{t[1]}</span><small>{t[2]}</small></button>{/each}</nav>
 </div>
{/if}
