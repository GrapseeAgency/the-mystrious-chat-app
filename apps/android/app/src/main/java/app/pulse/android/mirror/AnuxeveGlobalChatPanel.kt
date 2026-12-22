package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import kotlinx.coroutines.*
import java.util.UUID

private class GlobalChatTargetReview(val id: String)

@Composable
internal fun AnuxeveGlobalChatPanel(repository:PulseRepository,owner:String,canPresent:()->Boolean){
 val boundary=repository.globalChatScope()?.takeIf{it.owner==owner} ?: return
 val bound=remember(repository,boundary){repository.boundToCurrentAccount()}
 var open by remember(bound,boundary){mutableStateOf(false)}
 var page by remember(bound,boundary){mutableStateOf<AnuxeveGlobalPage?>(null)}
 var pageDeadline by remember(bound,boundary){mutableStateOf(0L)}
 var before by remember(bound,boundary){mutableStateOf("")}
 var newerCursors by remember(bound,boundary){mutableStateOf(emptyList<String>())}
 var pageError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var actionError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var working by remember(bound,boundary){mutableStateOf<Any?>(null)}
 val busy=working!=null
 var draft by remember(bound,boundary){mutableStateOf("")}
 var sendKey by remember(bound,boundary){mutableStateOf<String?>(null)}
 var pendingSend by remember(bound,boundary){mutableStateOf<String?>(null)}
 var pendingMembership by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var restoredMembershipCheck by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var membershipReady by remember(bound,boundary){mutableStateOf(false)}
 var membershipLoadDeferred by remember(bound,boundary){mutableStateOf(false)}
 var membershipError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var membershipRetry by remember(bound,boundary){mutableStateOf(0)}
 var trackingReady by remember(bound,boundary){mutableStateOf(false)}
 var trackingLoadDeferred by remember(bound,boundary){mutableStateOf(false)}
 var autoCheckedPublicSend by remember(bound,boundary){mutableStateOf<String?>(null)}
 var trackingError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var trackingRevision by remember(bound,boundary){mutableIntStateOf(0)}
 var leaveReview by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var cancelReview by remember(bound,boundary){mutableStateOf<GlobalChatTargetReview?>(null)}
 var report by remember(bound,boundary){mutableStateOf<GlobalChatTargetReview?>(null)}
 var remove by remember(bound,boundary){mutableStateOf<GlobalChatTargetReview?>(null)}
 var revision by remember(bound,boundary){mutableStateOf(0)}
 var notice by remember(bound,boundary){mutableStateOf<String?>(null)}
 var confirmedPost by remember(bound,boundary){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 val lifecycle=LocalLifecycleOwner.current.lifecycle
 val phase by lifecycle.currentStateFlow.collectAsState()
 val presentNow by rememberUpdatedState(canPresent)
 val mounted=remember(bound,boundary,lifecycle){java.util.concurrent.atomic.AtomicBoolean(true)}
 var visit by remember(mounted){mutableStateOf(Any())}
 val shownVisit=visit
 fun current()=repository.globalChatScope()==boundary&&bound.globalChatScope()==boundary
 fun visible()=mounted.get()&&lifecycle.currentState==Lifecycle.State.RESUMED&&presentNow()&&current()
 fun owns()=shownVisit===visit&&open&&visible()
 fun freshPage():AnuxeveGlobalPage?=page.takeIf{owns()&&pageDeadline>android.os.SystemClock.elapsedRealtime()}
 fun retireVisit(){
  visit=Any()
  page=null;pageDeadline=0L;pageError=null;actionError=null;notice=null;confirmedPost=null
  report=null;remove=null;cancelReview=null;leaveReview=null
  membershipReady=false;membershipLoadDeferred=false;restoredMembershipCheck=null;membershipError=null
  trackingReady=false;trackingLoadDeferred=false;autoCheckedPublicSend=null;trackingError=null
 }
 fun endWork(ticket:Any){
  if(working!==ticket)return
  working=null
  // An operation from a covered visit may have completed or recorded its
  // intent. The new visit rereads its journals, never resends it.
  if(open&&visible()){
   // The parallel local reads can also be displaced by a same-visit receipt check.
   if(shownVisit!==visit||membershipLoadDeferred)membershipRetry++
   if(shownVisit!==visit||trackingLoadDeferred)trackingRevision++
  }
 }
 val presented=phase==Lifecycle.State.RESUMED&&visible()
 DisposableEffect(mounted,presented){
  if(!presented)retireVisit()
  onDispose{}
 }
 DisposableEffect(lifecycle,mounted){
  val observer=LifecycleEventObserver{_,event->if(event==Lifecycle.Event.ON_PAUSE)retireVisit()}
  lifecycle.addObserver(observer)
  onDispose{mounted.set(false);lifecycle.removeObserver(observer)}
 }
 LaunchedEffect(bound,boundary,shownVisit,pageDeadline){
  val deadline=pageDeadline
  if(deadline==0L)return@LaunchedEffect
  delay((deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
  if(owns()&&pageDeadline==deadline){
   page=null;pageDeadline=0L;report=null;remove=null
   pageError="Feed access needs a fresh confirmation."
  }
 }
 LaunchedEffect(bound,boundary,open,membershipRetry,presented,shownVisit){
  if(!owns())return@LaunchedEffect
  if(working!=null){membershipLoadDeferred=true;return@LaunchedEffect}
  membershipLoadDeferred=false
  membershipReady=false;pendingMembership=null;restoredMembershipCheck=null
  membershipError=null
  try {
   val saved=bound.pendingGlobalMembership(boundary)
   currentCoroutineContext().ensureActive()
   if(owns()){
    if(working!=null){membershipLoadDeferred=true;return@LaunchedEffect}
    pendingMembership=saved;membershipReady=true
    restoredMembershipCheck=saved
   }
  }catch(cancelled:CancellationException){throw cancelled}
  catch(_:Exception){if(owns()) membershipError="Couldn’t load membership recovery."}
 }
 LaunchedEffect(bound,boundary,open,trackingRevision,presented,shownVisit){
  if(!owns())return@LaunchedEffect
  if(working!=null){trackingLoadDeferred=true;return@LaunchedEffect}
  trackingLoadDeferred=false
  trackingReady=false;autoCheckedPublicSend=null
  trackingError=null
  try{
   val previous=bound.pendingGlobalSend(boundary)
   currentCoroutineContext().ensureActive()
   if(!owns())return@LaunchedEffect
   if(working!=null){trackingLoadDeferred=true;return@LaunchedEffect}
   pendingSend=previous;trackingReady=true
  }catch(cancelled:CancellationException){throw cancelled}
  catch(_:Exception){if(owns())trackingError="Couldn’t read public-send recovery. No new message was sent."}
 }
 LaunchedEffect(bound,boundary,open,before,revision,busy,presented,shownVisit){
  val cursor=before
  fun ownsRead()=owns()&&working==null&&before==cursor
  var failures=0
  while(ownsRead()){
   val started=android.os.SystemClock.elapsedRealtime()
   val r=bound.anuxeveGlobalPage(boundary,cursor,freshPage(),::ownsRead)
   currentCoroutineContext().ensureActive()
   if(!ownsRead())return@LaunchedEffect
   val result=r.getOrNull()
   val deadline=started+(if(result?.joined==true&&!result.suspended)12_000L else 25_000L)
   val refreshed=result?.takeIf{deadline>android.os.SystemClock.elapsedRealtime()}
   pageDeadline=if(refreshed!=null)deadline else 0L
   page=refreshed
   pageError=if(refreshed!=null)null else r.exceptionOrNull()?.message?:"Feed access needs a fresh confirmation."
   if(refreshed==null||!refreshed.joined||refreshed.suspended){report=null;remove=null}
   if(report!=null&&refreshed?.messages?.any{it.id==report?.id}!=true)report=null
   if(remove!=null&&refreshed?.messages?.any{it.id==remove?.id}!=true)remove=null
   failures=if(refreshed==null)(failures+1).coerceAtMost(3) else 0
   delay(if(failures>0)5_000L*(1 shl (failures-1)) else if(refreshed!=null&&refreshed.joined&&!refreshed.suspended)5_000L else 15_000L)
  }
 }
 fun navigate(cursor:String){before=cursor;page=null;pageDeadline=0L;pageError=null;report=null;remove=null;cancelReview=null}
 fun latest(){newerCursors=emptyList();navigate("")}
 fun older(cursor:String){
  if(cursor==before)return
  newerCursors=(newerCursors+before).takeLast(100)
  navigate(cursor)
 }
 fun newer(){
  val previous=newerCursors.lastOrNull()?:return latest()
  newerCursors=newerCursors.dropLast(1)
  navigate(previous)
 }
 fun membershipAction(reviewed:GlobalMembershipIntent,send:Boolean,cancel:Boolean=false){
  if(!owns()||working!=null||!membershipReady||
     (pendingMembership!=null&&pendingMembership!=reviewed)||((!send||cancel)&&pendingMembership!=reviewed))return
  val intent=reviewed.copy(cancelRequested=reviewed.cancelRequested||cancel)
  val newChoice=pendingMembership==null
  val ticket=Any()
  working=ticket;actionError=null;membershipError=null;notice=null
  fun ownsWork()=owns()&&working===ticket
  fun ownsIntent()=ownsWork()&&pendingMembership==intent
  fun maySubmit():Boolean {
   if(!ownsIntent())return false
   if(!newChoice)return true
   val state=freshPage()?.membership?:return false
   return state.revision==reviewed.reviewedRevision&&state.rulesVersion==reviewed.rulesVersion&&
       state.joined!=reviewed.join&&(!reviewed.join||!state.suspended)
  }
  scope.launch {
   try {
    if(!ownsWork())return@launch
    if(send){
     bound.recordGlobalMembership(boundary,intent)
     if(!ownsWork())return@launch
     pendingMembership=intent
    }
    val submitted=if(send)bound.changeGlobalMembership(boundary,intent,intent.cancelRequested,::maySubmit).getOrNull() else null
    if(!ownsIntent())return@launch
    val observed=submitted?:bound.globalMembership(boundary,::ownsIntent).getOrNull()
    currentCoroutineContext().ensureActive()
    if(!ownsIntent())return@launch
    when {
     observed!=null&&observed.confirms(owner,intent) -> {
      bound.forgetGlobalMembership(boundary,intent)
      if(current()&&working===ticket&&!observed.cancelled&&!intent.join){draft="";sendKey=null}
      if(!ownsIntent())return@launch
      pendingMembership=null
      latest();revision++
      notice=when{
       observed.cancelled->"Pending membership change cancelled."
       intent.cancelRequested->"The membership change had already been applied."
       intent.join->"Joined Global Chat."
       else->"Left Global Chat."
      }
     }
     observed!=null&&observed.revision!=intent.reviewedRevision -> {
      bound.forgetGlobalMembership(boundary,intent)
      if(!ownsIntent())return@launch
      pendingMembership=null;latest();revision++
      membershipError="Membership changed. Review the current choice before trying again."
     }
     else -> membershipError=if(intent.cancelRequested)
         "Cancellation isn’t confirmed. Check again or retry cancellation."
       else "Membership change isn’t confirmed. Check again or retry the same choice."
    }
   }catch(cancelled:CancellationException){throw cancelled}
    catch(_:Exception){if(ownsWork())membershipError="Couldn’t confirm the membership choice. Check again."}
    finally{endWork(ticket)}
  }
 }
 fun beginMembership(join:Boolean){
  val state=freshPage()?.membership?:return
  if(pendingMembership!=null||!membershipReady||state.joined==join||(join&&state.suspended))return
  membershipAction(GlobalMembershipIntent(join,state.rulesVersion,state.revision,UUID.randomUUID().toString()),send=true)
 }
 fun act(action:AnuxeveGlobalAction,moderation:GlobalChatTargetReview?=null){
  if(working!=null||!owns())return
  val messageKey=action.clientId
  fun eligible():Boolean {
   val reviewed=freshPage()?:return false
   if(!reviewed.joined||reviewed.suspended)return false
   return when(action.action){
    "send" -> membershipReady&&pendingMembership==null&&trackingReady&&messageKey!=null&&
        sendKey==messageKey&&AnuxeveGlobalText.trimmed(draft)==action.content&&
        (pendingSend==null||pendingSend==messageKey)
    "report" -> moderation!=null&&report===moderation&&
        reviewed.messages.any{it.id==action.messageId&&it.authorId!=owner}
    "remove" -> moderation!=null&&remove===moderation&&reviewed.canRemoveOwnMessages&&
        reviewed.messages.any{it.id==action.messageId&&it.authorId==owner}
    else -> false
   }
  }
  if(!eligible()){actionError="Refresh the feed before trying again.";return}
  val ticket=Any()
  working=ticket;notice=null;actionError=null
  fun ownsWork()=owns()&&working===ticket
  scope.launch{
   try{
    if(!ownsWork())return@launch
    if(action.action=="send"&&messageKey!=null){
     try{bound.recordGlobalSend(boundary,messageKey)}
     catch(cancelled:CancellationException){throw cancelled}
     catch(_:Exception){
      if(ownsWork()){trackingReady=false;trackingError="Couldn’t save public-send recovery. Nothing was sent."}
      return@launch
     }
     if(!ownsWork())return@launch
     pendingSend=messageKey
    }
    if(!ownsWork())return@launch
    val r=bound.anuxeveGlobalAction(boundary,action){ownsWork()&&eligible()}
    currentCoroutineContext().ensureActive()
    if(!ownsWork())return@launch
    val recovered = r.isFailure && action.action in setOf("remove", "report") &&
        bound.anuxeveGlobalModerationReceipt(boundary, action,::ownsWork).getOrNull() == true
    currentCoroutineContext().ensureActive()
    if(!ownsWork())return@launch
    if (r.isSuccess || recovered) {
     when(action.action){
      "send"->{
       if(messageKey!=null){
        try{
         bound.forgetGlobalSend(boundary,messageKey)
         // Already confirmed. Retire only its exact draft even if covered
         // while the cache write finishes; never present a stale receipt.
         if(current()&&working===ticket&&sendKey==messageKey){draft="";sendKey=null}
         if(ownsWork())pendingSend=null
        }catch(cancelled:CancellationException){throw cancelled}
        catch(_:Exception){if(ownsWork())trackingError="Message sent. Check the saved receipt to clear recovery."}
       }
       if(!ownsWork())return@launch
       confirmedPost = r.getOrNull()?.message?.id
       draft="";sendKey=null;latest();notice="Published to Global Chat."
      }
      "leave"->{draft="";sendKey=null;latest()}
      "join"->{latest()}
      "report"->{notice="Report received.";report=null}
      "remove"->{
       val id=action.messageId
       if(id!=null)page=page?.removingMessage(id)
       if(confirmedPost==id)confirmedPost=null
       remove=null
       notice="Message removed from Global Chat."
      }
     }
     revision++
    } else {
      actionError = r.exceptionOrNull()?.message ?: "Action not confirmed."
    }
   }finally{endWork(ticket)}
  }
 }
 fun hasExactDraft(key: String) = key == sendKey && AnuxeveGlobalText.trimmed(draft).isNotEmpty()

 fun resolvePending(key:String,cancellation:GlobalChatTargetReview?=null){
  if(working!=null||pendingSend!=key||!owns()||
     (cancellation!=null&&(cancelReview!==cancellation||cancellation.id!=key)))return
  val cancel=cancellation!=null
  val ticket=Any()
  cancelReview=null;working=ticket;trackingError=null;notice=null
  fun ownsRecovery()=owns()&&working===ticket&&pendingSend==key
  scope.launch{
   try{
    if(!ownsRecovery())return@launch
    val proof=if(cancel){
     val attempted=bound.cancelAnuxeveGlobalSend(boundary,key,::ownsRecovery)
     currentCoroutineContext().ensureActive()
     if(!ownsRecovery())return@launch
     // If the connection dropped after commit, observe the same operation
     // without sending another cancellation (or the original message).
     attempted.getOrNull() ?: bound.anuxeveGlobalSendReceipt(boundary,key,::ownsRecovery).getOrThrow()
    }else bound.anuxeveGlobalSendReceipt(boundary,key,::ownsRecovery).getOrThrow()
    currentCoroutineContext().ensureActive()
    if(!ownsRecovery())return@launch
    if(proof.state=="notObserved"){
     if(cancel)trackingError="Cancellation not confirmed. The earlier send is still tracked."
     else notice=if(hasExactDraft(key)) "No receipt yet. You can retry the exact text or cancel if not sent."
      else "No receipt yet. Cancel if not sent before writing a replacement."
    }else{
     bound.forgetGlobalSend(boundary,key)
     if(current()&&working===ticket&&sendKey==key){if(proof.state!="cancelled")draft="";sendKey=null}
     if(!ownsRecovery())return@launch
     pendingSend=null
     confirmedPost=proof.messageId.takeIf { proof.state=="published" }
     if(confirmedPost!=null)latest()
     notice=when(proof.state){
      "cancelled"->"The previous send was cancelled before publishing."
      "removed"->"The previous message was sent and later removed."
      else->"The previous message was already published. It was not removed."
     }
     revision++
    }
   }catch(cancelled:CancellationException){throw cancelled}
   catch(_:Exception){if(ownsRecovery()){
    trackingError=if(cancel)"Couldn’t confirm cancellation. The earlier send is still tracked."
        else "Couldn’t confirm the previous send. It’s still tracked."
   }}
   finally{endWork(ticket)}
  }
 }
 val restored = pendingSend?.takeUnless { hasExactDraft(it) }
 LaunchedEffect(open, restored, trackingReady, presented, shownVisit, busy) {
    if (owns() && trackingReady && working==null &&
        restored != null && restored != autoCheckedPublicSend) {
     autoCheckedPublicSend = restored
     resolvePending(restored)
    }
 }
 // Check the other recovered request only after the public-send receipt had
 // its one chance. This is read-only even if the membership change is still unclear.
 LaunchedEffect(bound,boundary,open,presented,shownVisit,restoredMembershipCheck,membershipReady,trackingReady,busy,restored,autoCheckedPublicSend) {
  val saved=restoredMembershipCheck ?: return@LaunchedEffect
  if(!owns()||!membershipReady||!trackingReady||working!=null||pendingMembership!=saved||
      (restored!=null&&restored!=autoCheckedPublicSend))return@LaunchedEffect
  restoredMembershipCheck=null
  membershipAction(saved,send=false)
 }
 if(!presented)return
 Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
  OutlinedButton(onClick={
   if(shownVisit===visit&&visible()&&working==null){
    open=!open
    if(!open){retireVisit();latest()}
   }
  },enabled=!busy,modifier=Modifier.fillMaxWidth()){Text(if(open)"Close Global Chat" else "Global Chat")}
  if(open){
   pageError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   notice?.let{Text(it)}
   trackingError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   membershipError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   if(!membershipReady&&membershipError!=null)TextButton(onClick={membershipRetry++},enabled=!busy){Text("Reload membership recovery")}
   pendingMembership?.let{choice->
    Text(if(choice.join)"A request to join is being tracked." else "A request to leave is being tracked.")
    TextButton(onClick={membershipAction(choice,send=false)},enabled=!busy){Text("Check membership")}
    if(choice.cancelRequested){
     TextButton(onClick={membershipAction(choice,send=true)},enabled=!busy){Text("Retry cancellation")}
    }else{
     TextButton(onClick={membershipAction(choice,send=true)},enabled=!busy){Text("Retry same choice")}
     TextButton(onClick={membershipAction(choice,send=true,cancel=true)},enabled=!busy){Text("Cancel pending change")}
    }
   }
   if(!trackingReady&&trackingError!=null)TextButton(onClick={trackingRevision++},enabled=!busy){Text("Reload recovery")}
   pendingSend?.let{key->
    Text(if(hasExactDraft(key)) "Checking whether this message reached Global Chat. Your text is still here."
        else "The previous send is tracked, but its text wasn’t saved. Check the receipt or cancel if not sent before posting a replacement.",
        style=MaterialTheme.typography.bodySmall)
    TextButton(onClick={resolvePending(key)},enabled=!busy){Text("Check previous send")}
    TextButton(onClick={if(owns()&&working==null&&pendingSend==key)cancelReview=GlobalChatTargetReview(key)},
        enabled=!busy){Text("Cancel if not sent")}
   }
   if(before.isNotEmpty())Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
    TextButton(onClick={if(owns()&&working==null)latest()},enabled=!busy){Text("Latest")}
    if(newerCursors.isNotEmpty())TextButton(onClick={if(owns()&&working==null)newer()},enabled=!busy){Text("Newer messages")}
   }
   val p=freshPage()
   if(p==null){if(pageError==null)CircularProgressIndicator() else TextButton(onClick={revision++}){Text("Retry feed")}}
   else if(!p.joined){
    Text("Global Chat",style=MaterialTheme.typography.titleLarge)
    Text("Your display name, username and messages are visible to joined members. Do not share private information, harass others or post spam. Leaving does not erase published messages.")
    if(p.membership==null)Text("This server doesn’t support reviewed membership changes.")
    Button(onClick={beginMembership(true)},enabled=!busy&&!p.suspended&&p.membership!=null&&membershipReady&&pendingMembership==null){Text("Accept rules and join")}
    if(p.suspended)Text("Your access is suspended.")
   }else{
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){Text("Global Chat",modifier=Modifier.weight(1f));TextButton(onClick={
        freshPage()?.membership?.takeIf { it.joined }?.let {
          leaveReview=GlobalMembershipIntent(false,it.rulesVersion,it.revision,UUID.randomUUID().toString())
        }
       },enabled=!busy&&p.membership!=null&&membershipReady&&pendingMembership==null&&trackingReady&&pendingSend==null){Text("Leave")}}
    if(p.membership==null)Text("This server doesn’t support reviewed membership changes.")
    if(p.suspended)Text("Feed access is suspended.")
    else if(p.messages.isEmpty())Text("No visible messages yet.")
    else key(before) {
     val newestPage=before.isEmpty()
     val timeline=rememberLazyListState()
     val postIndex=if(newestPage) p.messages.indexOfFirst { it.id == confirmedPost && it.authorId == owner } else -1
     if(postIndex >= 0) TextButton(enabled=!busy,onClick={
      val signedPage = freshPage()
      val id = confirmedPost
      val currentIndex = signedPage?.messages?.indexOfFirst { it.id == id && it.authorId == owner } ?: -1
      if (currentIndex >= 0 && before.isEmpty()) scope.launch {
       if (freshPage() === signedPage && before.isEmpty() && confirmedPost == id) timeline.scrollToItem(currentIndex)
      }
     }){Text("Find my published post")}
     // Count only newer rows below this viewport. Do not infer an unread receipt or
     // carry a count across a removal, block, membership change or expired feed.
     val newestVisible by remember(timeline){
      derivedStateOf {
       val layout=timeline.layoutInfo
       layout.visibleItemsInfo.firstOrNull { item ->
        item.offset < layout.viewportEndOffset && item.offset+item.size > layout.viewportStartOffset
       }?.key as? String
      }
     }
     val newerBelow=if(newestPage)p.messages.indexOfFirst { it.id==newestVisible } else -1
     val atNewest by remember(timeline){
      derivedStateOf{timeline.firstVisibleItemIndex==0&&timeline.firstVisibleItemScrollOffset==0}
     }
     LazyColumn(Modifier.fillMaxWidth().heightIn(max=360.dp),state=timeline,reverseLayout=newestPage,
      verticalArrangement=Arrangement.spacedBy(8.dp)){
      items(if(newestPage)p.messages else p.messages.asReversed(),key={it.id}){m->
       Column(Modifier.fillMaxWidth().padding(vertical=4.dp)){
        Text(m.name+(m.username?.let{" · @"+it}?:""),style=MaterialTheme.typography.labelMedium)
        val stamp=remember(m.createdAt,java.util.TimeZone.getDefault().id){
         runCatching {
          val instant=java.time.Instant.parse(m.createdAt)
          java.text.DateFormat.getDateTimeInstance(java.text.DateFormat.MEDIUM,java.text.DateFormat.SHORT)
           .format(java.util.Date(instant.toEpochMilli()))
         }.getOrNull()
        }
        if(stamp!=null)Text(stamp,style=MaterialTheme.typography.labelSmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
        if(m.id==confirmedPost && m.authorId==owner)
         Text("Your confirmed post",style=MaterialTheme.typography.labelSmall,color=MaterialTheme.colorScheme.primary)
        MirrorEmojiText(m.content,style=MaterialTheme.typography.bodyMedium)
        if(m.authorId!=owner)TextButton(onClick={
         val live=freshPage()
         if(working==null&&live!=null&&live.joined&&!live.suspended&&live.messages.any { it.id==m.id&&it.authorId!=owner })
          report=GlobalChatTargetReview(m.id)
        },enabled=!busy){Text("Report")}
        else if(p.canRemoveOwnMessages)TextButton(onClick={
         val live=freshPage()
         if(working==null&&live!=null&&live.joined&&!live.suspended&&live.canRemoveOwnMessages&&
             live.messages.any { it.id==m.id&&it.authorId==owner }){remove=GlobalChatTargetReview(m.id);actionError=null}
        },enabled=!busy){Text("Remove")}
        HorizontalDivider()
       }
      }
     }
     if(newestPage&&!atNewest)TextButton(enabled=!busy,onClick={
      scope.launch{
       val live=freshPage()
       if(!busy&&before.isEmpty()&&live?.joined==true&&!live.suspended&&live.messages.isNotEmpty())timeline.scrollToItem(0)
      }
     }){Text(if(newerBelow>0)"$newerBelow newer · Jump to newest" else "Jump to newest")}
    }
    p.nextCursor?.let{cursor->TextButton(onClick={if(freshPage()?.nextCursor==cursor)older(cursor)},enabled=!busy){Text("Older messages")}}
    if(!p.suspended&&restored == null){
     val content=AnuxeveGlobalText.trimmed(draft)
     OutlinedTextField(value=draft,onValueChange={
      if(!owns()||working!=null||!trackingReady||pendingSend!=null||!membershipReady||pendingMembership!=null)return@OutlinedTextField
      val clipped=AnuxeveGlobalText.clip(it)
      if(AnuxeveGlobalText.trimmed(clipped)!=content){sendKey=null;actionError=null}
      draft=clipped
     },enabled=!busy&&trackingReady&&pendingSend==null&&membershipReady&&pendingMembership==null,label={Text("Public message")},modifier=Modifier.fillMaxWidth(),
       supportingText={Text("${AnuxeveGlobalText.count(draft)} / ${AnuxeveGlobalText.MAX_LENGTH}")})
     Button(onClick={
      if(owns()&&working==null&&content==AnuxeveGlobalText.trimmed(draft)){
       val key=sendKey?:UUID.randomUUID().toString().also{sendKey=it}
       act(AnuxeveGlobalAction("send",content=content,clientId=key))
      }
     },
      enabled=!busy&&trackingReady&&membershipReady&&pendingMembership==null&&content.isNotEmpty()&&(pendingSend==null||pendingSend==sendKey),modifier=Modifier.fillMaxWidth()){
      Text(if(busy)"Confirming…" else if(pendingSend!=null)"Retry same message" else "Send")
     }
    }
   }
  }
 }
 leaveReview?.let { reviewed ->
  fun dismiss(){if(leaveReview==reviewed)leaveReview=null}
  AlertDialog(onDismissRequest=::dismiss,title={Text("Leave Global Chat?")},
   text={Text("You’ll stop seeing the feed. Your published messages stay visible to members. You can join again later.")},
   confirmButton={TextButton(enabled=!busy,onClick={
    if(!owns()||working!=null||leaveReview!=reviewed)return@TextButton
    dismiss()
    val latest=freshPage()?.membership
    if(latest?.joined==true&&latest.revision==reviewed.reviewedRevision&&latest.rulesVersion==reviewed.rulesVersion&&
       membershipReady&&pendingMembership==null&&trackingReady&&pendingSend==null){
     membershipAction(reviewed,send=true)
    }else membershipError="Your access changed. Review the current feed before leaving."
   }){Text("Leave Global Chat")}},
   dismissButton={TextButton(onClick=::dismiss){Text("Stay")}})
 }
 cancelReview?.let{reviewed->
  fun dismiss(){if(cancelReview===reviewed)cancelReview=null}
  AlertDialog(onDismissRequest=::dismiss,title={Text("Cancel this public send?")},
   text={Text("If it hasn’t published, this prevents it from being sent. If it already published, the message stays visible.")},
   confirmButton={TextButton(onClick={resolvePending(reviewed.id,cancellation=reviewed)},enabled=!busy){Text("Cancel if not sent")}},
   dismissButton={TextButton(onClick=::dismiss){Text("Keep tracking")}})
 }
 remove?.let{reviewed->
  fun dismiss(){if(working==null&&remove===reviewed)remove=null}
  AlertDialog(onDismissRequest=::dismiss,title={Text("Remove your public message?")},
   text={Column{Text("It will no longer be visible in Global Chat. Existing reports are retained.")
    actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   }},
   confirmButton={TextButton(onClick={act(AnuxeveGlobalAction("remove",messageId=reviewed.id),reviewed)},enabled=!busy){Text("Remove")}},
   dismissButton={TextButton(onClick=::dismiss,enabled=!busy){Text("Cancel")}})
 }
 report?.let{reviewed->
  fun dismiss(){if(working==null&&report===reviewed)report=null}
  AlertDialog(onDismissRequest=::dismiss,title={Text("Report public message")},text={
   Column{
    actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
    listOf("spam","harassment","unsafe","other").forEach{reason->
     TextButton(onClick={act(AnuxeveGlobalAction("report",messageId=reviewed.id,reason=reason),reviewed)},enabled=!busy){
      Text(reason.replaceFirstChar{it.uppercase()})
     }
    }
   }
  },confirmButton={},dismissButton={TextButton(onClick=::dismiss,enabled=!busy){Text("Cancel")}})
 }
}
