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
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import kotlinx.coroutines.*
import java.util.UUID

@Composable
internal fun AnuxeveGlobalChatPanel(repository:PulseRepository,owner:String){
 val boundary=repository.globalChatScope()?.takeIf{it.owner==owner} ?: return
 val bound=remember(repository,boundary){repository.boundToCurrentAccount()}
 var open by remember(bound,boundary){mutableStateOf(false)}
 var page by remember(bound,boundary){mutableStateOf<AnuxeveGlobalPage?>(null)}
 var pageDeadline by remember(bound,boundary){mutableStateOf(0L)}
 var before by remember(bound,boundary){mutableStateOf("")}
 var newerCursors by remember(bound,boundary){mutableStateOf(emptyList<String>())}
 var pageError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var actionError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var busy by remember(bound,boundary){mutableStateOf(false)}
 var draft by remember(bound,boundary){mutableStateOf("")}
 var sendKey by remember(bound,boundary){mutableStateOf<String?>(null)}
 var pendingSend by remember(bound,boundary){mutableStateOf<String?>(null)}
 var pendingMembership by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var restoredMembershipCheck by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var membershipReady by remember(bound,boundary){mutableStateOf(false)}
 var membershipError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var membershipRetry by remember(bound,boundary){mutableStateOf(0)}
 var trackingReady by remember(bound,boundary){mutableStateOf(false)}
 var autoCheckedPublicSend by remember(bound,boundary){mutableStateOf<String?>(null)}
 var trackingError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var trackingRevision by remember(bound,boundary){mutableIntStateOf(0)}
 var leaveReview by remember(bound,boundary){mutableStateOf<GlobalMembershipIntent?>(null)}
 var cancelReview by remember(bound,boundary){mutableStateOf<String?>(null)}
 var report by remember(bound,boundary){mutableStateOf<String?>(null)}
 var remove by remember(bound,boundary){mutableStateOf<String?>(null)}
 var revision by remember(bound,boundary){mutableStateOf(0)}
 var notice by remember(bound,boundary){mutableStateOf<String?>(null)}
 var confirmedPost by remember(bound,boundary){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 val lifecycle by androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
 fun current()=repository.globalChatScope()==boundary&&bound.globalChatScope()==boundary
 fun foreground()=lifecycle==androidx.lifecycle.Lifecycle.State.RESUMED
 fun freshPage():AnuxeveGlobalPage?=page.takeIf{open&&current()&&foreground()&&
    pageDeadline>android.os.SystemClock.elapsedRealtime()}
 LaunchedEffect(bound,boundary,pageDeadline){
  val deadline=pageDeadline
  if(deadline==0L)return@LaunchedEffect
  delay((deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
  if(pageDeadline==deadline){
   page=null;pageDeadline=0L;report=null;remove=null
   if(open&&foreground()&&current())pageError="Feed access needs a fresh confirmation."
  }
 }
 LaunchedEffect(bound,boundary,open,membershipRetry,lifecycle){
  membershipReady=false;pendingMembership=null;restoredMembershipCheck=null
  if(!open||!foreground()||!current())return@LaunchedEffect
  membershipError=null
  try {
   val saved=bound.pendingGlobalMembership(boundary)
   currentCoroutineContext().ensureActive()
   if(open&&foreground()&&current()){
    pendingMembership=saved;membershipReady=true
    restoredMembershipCheck=saved
   }
  }catch(cancelled:CancellationException){throw cancelled}
  catch(_:Exception){if(open&&foreground()&&current()) membershipError="Couldn’t load membership recovery."}
 }
 LaunchedEffect(bound,boundary,open,trackingRevision,lifecycle){
  trackingReady=false;autoCheckedPublicSend=null
  if(!open||!foreground()||!current())return@LaunchedEffect
  trackingError=null
  try{
   val previous=bound.pendingGlobalSend(boundary)
   currentCoroutineContext().ensureActive()
   if(!current()||!foreground())return@LaunchedEffect
   pendingSend=previous;trackingReady=true
  }catch(cancelled:CancellationException){throw cancelled}
  catch(_:Exception){if(current())trackingError="Couldn’t read public-send recovery. No new message was sent."}
 }
 LaunchedEffect(bound,boundary,open,before,revision,busy,lifecycle){
  if(!open||lifecycle!=androidx.lifecycle.Lifecycle.State.RESUMED){
   page=null;pageDeadline=0L;pageError=null;report=null;remove=null;cancelReview=null;leaveReview=null
   return@LaunchedEffect
  }
  if(busy)return@LaunchedEffect
  val cursor=before
  var failures=0
  while(current()){
   val started=android.os.SystemClock.elapsedRealtime()
   val r=bound.anuxeveGlobalPage(boundary,cursor,freshPage())
   currentCoroutineContext().ensureActive()
   if(!current()||!open||!foreground()||busy||before!=cursor)return@LaunchedEffect
   val result=r.getOrNull()
   val deadline=started+(if(result?.joined==true&&!result.suspended)12_000L else 25_000L)
   val refreshed=result?.takeIf{deadline>android.os.SystemClock.elapsedRealtime()}
   pageDeadline=if(refreshed!=null)deadline else 0L
   page=refreshed
   pageError=if(refreshed!=null)null else r.exceptionOrNull()?.message?:"Feed access needs a fresh confirmation."
   if(refreshed==null||!refreshed.joined||refreshed.suspended){report=null;remove=null}
   if(report!=null&&refreshed?.messages?.any{it.id==report}!=true)report=null
   if(remove!=null&&refreshed?.messages?.any{it.id==remove}!=true)remove=null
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
  if(!open||!foreground()||!current()||busy||!membershipReady||
     (pendingMembership!=null&&pendingMembership!=reviewed)||((!send||cancel)&&pendingMembership!=reviewed))return
  val intent=reviewed.copy(cancelRequested=reviewed.cancelRequested||cancel)
  busy=true;actionError=null;membershipError=null;notice=null
  scope.launch {
   try {
    if(!open||!foreground()||!current())return@launch
    if(send){
     bound.recordGlobalMembership(boundary,intent)
     if(!open||!foreground()||!current())return@launch
     pendingMembership=intent
    }
    val submitted=if(send)bound.changeGlobalMembership(boundary,intent,intent.cancelRequested).getOrNull() else null
    if(!open||!foreground()||!current())return@launch
    val observed=submitted?:bound.globalMembership(boundary).getOrNull()
    currentCoroutineContext().ensureActive()
    if(!open||!foreground()||!current()||pendingMembership!=intent)return@launch
    when {
     observed!=null&&observed.confirms(owner,intent) -> {
      bound.forgetGlobalMembership(boundary,intent)
      if(!open||!foreground()||!current())return@launch
      pendingMembership=null
      if(!observed.cancelled&&!intent.join){draft="";sendKey=null}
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
      if(!open||!foreground()||!current())return@launch
      pendingMembership=null;latest();revision++
      membershipError="Membership changed. Review the current choice before trying again."
     }
     else -> membershipError=if(intent.cancelRequested)
         "Cancellation isn’t confirmed. Check again or retry cancellation."
       else "Membership change isn’t confirmed. Check again or retry the same choice."
    }
   }catch(cancelled:CancellationException){throw cancelled}
    catch(_:Exception){if(open&&foreground()&&current())membershipError="Couldn’t confirm the membership choice. Check again."}
   finally{busy=false}
  }
 }
 fun beginMembership(join:Boolean){
  val state=freshPage()?.membership?:return
  if(pendingMembership!=null||!membershipReady||state.joined==join||(join&&state.suspended))return
  membershipAction(GlobalMembershipIntent(join,state.rulesVersion,state.revision,UUID.randomUUID().toString()),send=true)
 }
 fun act(action:AnuxeveGlobalAction){
  if(busy||!open||!foreground()||!current())return
  val reviewed=freshPage()
  val eligible=when(action.action){
   "send" -> reviewed?.joined==true&&!reviewed.suspended&&membershipReady&&pendingMembership==null
   "report" -> reviewed?.joined==true&&!reviewed.suspended&&reviewed.messages.any{it.id==action.messageId&&it.authorId!=owner}
   "remove" -> reviewed?.joined==true&&!reviewed.suspended&&reviewed.canRemoveOwnMessages&&
       reviewed.messages.any{it.id==action.messageId&&it.authorId==owner}
   else -> false
  }
  if(!eligible){actionError="Refresh the feed before trying again.";return}
  val messageKey=action.clientId
  if(action.action=="send"&&(!trackingReady||messageKey==null||
     (pendingSend!=null&&pendingSend!=messageKey)))return
  busy=true;notice=null;actionError=null
  scope.launch{
   try{
    if(!open||!foreground()||!current())return@launch
    if(action.action=="send"&&messageKey!=null){
     try{bound.recordGlobalSend(boundary,messageKey)}
     catch(cancelled:CancellationException){throw cancelled}
     catch(_:Exception){
      if(current()){trackingReady=false;trackingError="Couldn’t save public-send recovery. Nothing was sent."}
      return@launch
     }
     if(!current())return@launch
     pendingSend=messageKey
     if(!foreground())return@launch
    }
    val r=bound.anuxeveGlobalAction(boundary,action)
    currentCoroutineContext().ensureActive()
    if(!current()||!foreground())return@launch
    val recovered = r.isFailure && action.action in setOf("remove", "report") &&
        bound.anuxeveGlobalModerationReceipt(boundary, action).getOrNull() == true
    currentCoroutineContext().ensureActive()
    if (!current() || !foreground()) return@launch
    if (r.isSuccess || recovered) {
     when(action.action){
      "send"->{
       if(messageKey!=null){
        try{bound.forgetGlobalSend(boundary,messageKey);pendingSend=null}
        catch(cancelled:CancellationException){throw cancelled}
        catch(_:Exception){trackingError="Message sent. Check the saved receipt to clear recovery."}
       }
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
   }finally{busy=false}
  }
 }
 fun hasExactDraft(key: String) = key == sendKey && AnuxeveGlobalText.trimmed(draft).isNotEmpty()

 fun resolvePending(key:String,cancel:Boolean=false){
  if(busy||!open||pendingSend!=key||!foreground()||!current())return
  cancelReview=null;busy=true;trackingError=null;notice=null
  scope.launch{
   try{
    if(!current()||!foreground()||pendingSend!=key)return@launch
    val proof=if(cancel){
     val attempted=bound.cancelAnuxeveGlobalSend(boundary,key)
     currentCoroutineContext().ensureActive()
     if(!current()||!foreground()||pendingSend!=key)return@launch
     // If the connection dropped after commit, observe the same operation
     // without sending another cancellation (or the original message).
     attempted.getOrNull() ?: bound.anuxeveGlobalSendReceipt(boundary,key).getOrThrow()
    }else bound.anuxeveGlobalSendReceipt(boundary,key).getOrThrow()
    currentCoroutineContext().ensureActive()
    if(!current()||!foreground()||pendingSend!=key)return@launch
    if(proof.state=="notObserved"){
     if(cancel)trackingError="Cancellation not confirmed. The earlier send is still tracked."
     else notice=if(hasExactDraft(key)) "No receipt yet. You can retry the exact text or cancel if not sent."
      else "No receipt yet. Cancel if not sent before writing a replacement."
    }else{
     bound.forgetGlobalSend(boundary,key)
     if(!current()||!foreground()||pendingSend!=key)return@launch
     pendingSend=null
     if(sendKey==key){if(proof.state!="cancelled")draft="";sendKey=null}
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
   catch(_:Exception){if(current()&&foreground()){
    trackingError=if(cancel)"Couldn’t confirm cancellation. The earlier send is still tracked."
        else "Couldn’t confirm the previous send. It’s still tracked."
   }}
   finally{busy=false}
  }
 }
 val restored = pendingSend?.takeUnless { hasExactDraft(it) }
 LaunchedEffect(open, restored, trackingReady, lifecycle, busy) {
    if (open && trackingReady && foreground() && current() && !busy &&
        restored != null && restored != autoCheckedPublicSend) {
     autoCheckedPublicSend = restored
     resolvePending(restored)
    }
 }
 // Check the other recovered request only after the public-send receipt had
 // its one chance. This is read-only even if the membership change is still unclear.
 LaunchedEffect(bound,boundary,open,lifecycle,restoredMembershipCheck,membershipReady,trackingReady,busy,restored,autoCheckedPublicSend) {
  val saved=restoredMembershipCheck ?: return@LaunchedEffect
  if(!open||!foreground()||!current()||!membershipReady||!trackingReady||busy||pendingMembership!=saved||
      (restored!=null&&restored!=autoCheckedPublicSend))return@LaunchedEffect
  restoredMembershipCheck=null
  membershipAction(saved,send=false)
 }
 Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
  OutlinedButton(onClick={open=!open;if(!open){latest();actionError=null;notice=null;confirmedPost=null}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text(if(open)"Close Global Chat" else "Global Chat")}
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
    TextButton(onClick={cancelReview=key},enabled=!busy){Text("Cancel if not sent")}
   }
   if(before.isNotEmpty())Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
    TextButton(onClick={latest()},enabled=!busy){Text("Latest")}
    if(newerCursors.isNotEmpty())TextButton(onClick={newer()},enabled=!busy){Text("Newer messages")}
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
        Text(m.content,style=MaterialTheme.typography.bodyMedium)
        if(m.authorId!=owner)TextButton(onClick={
         val live=freshPage()
         if(!busy&&live!=null&&live.joined&&!live.suspended&&live.messages.any { it.id==m.id&&it.authorId!=owner })report=m.id
        },enabled=!busy){Text("Report")}
        else if(p.canRemoveOwnMessages)TextButton(onClick={
         val live=freshPage()
         if(!busy&&live!=null&&live.joined&&!live.suspended&&live.canRemoveOwnMessages&&
             live.messages.any { it.id==m.id&&it.authorId==owner }){remove=m.id;actionError=null}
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
      val clipped=AnuxeveGlobalText.clip(it)
      if(AnuxeveGlobalText.trimmed(clipped)!=content){sendKey=null;actionError=null}
      draft=clipped
     },enabled=!busy&&trackingReady&&pendingSend==null&&membershipReady&&pendingMembership==null,label={Text("Public message")},modifier=Modifier.fillMaxWidth(),
       supportingText={Text("${AnuxeveGlobalText.count(draft)} / ${AnuxeveGlobalText.MAX_LENGTH}")})
     Button(onClick={val key=sendKey?:UUID.randomUUID().toString().also{sendKey=it};act(AnuxeveGlobalAction("send",content=content,clientId=key))},
      enabled=!busy&&trackingReady&&membershipReady&&pendingMembership==null&&content.isNotEmpty()&&(pendingSend==null||pendingSend==sendKey),modifier=Modifier.fillMaxWidth()){
      Text(if(busy)"Confirming…" else if(pendingSend!=null)"Retry same message" else "Send")
     }
    }
   }
  }
 }
 leaveReview?.let { reviewed ->
  AlertDialog(onDismissRequest={leaveReview=null},title={Text("Leave Global Chat?")},
   text={Text("You’ll stop seeing the feed. Your published messages stay visible to members. You can join again later.")},
   confirmButton={TextButton(enabled=!busy,onClick={
    leaveReview=null
    val latest=freshPage()?.membership
    if(latest?.joined==true&&latest.revision==reviewed.reviewedRevision&&latest.rulesVersion==reviewed.rulesVersion&&
       membershipReady&&pendingMembership==null&&trackingReady&&pendingSend==null){
     membershipAction(reviewed,send=true)
    }else membershipError="Your access changed. Review the current feed before leaving."
   }){Text("Leave Global Chat")}},
   dismissButton={TextButton(onClick={leaveReview=null}){Text("Stay")}})
 }
 cancelReview?.let{key->
  AlertDialog(onDismissRequest={cancelReview=null},title={Text("Cancel this public send?")},
   text={Text("If it hasn’t published, this prevents it from being sent. If it already published, the message stays visible.")},
   confirmButton={TextButton(onClick={resolvePending(key,cancel=true)},enabled=!busy){Text("Cancel if not sent")}},
   dismissButton={TextButton(onClick={cancelReview=null}){Text("Keep tracking")}})
 }
 remove?.let{id->
  AlertDialog(onDismissRequest={if(!busy)remove=null},title={Text("Remove your public message?")},
   text={Column{Text("It will no longer be visible in Global Chat. Existing reports are retained.")
    actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   }},
   confirmButton={TextButton(onClick={act(AnuxeveGlobalAction("remove",messageId=id))},enabled=!busy){Text("Remove")}},
   dismissButton={TextButton(onClick={remove=null},enabled=!busy){Text("Cancel")}})
 }
 report?.let{id->
  AlertDialog(onDismissRequest={if(!busy)report=null},title={Text("Report public message")},text={
   Column{actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)};listOf("spam","harassment","unsafe","other").forEach{reason->TextButton(onClick={act(AnuxeveGlobalAction("report",messageId=id,reason=reason))},enabled=!busy){Text(reason.replaceFirstChar{it.uppercase()})}}}
  },confirmButton={},dismissButton={TextButton(onClick={report=null},enabled=!busy){Text("Cancel")}})
 }
}
