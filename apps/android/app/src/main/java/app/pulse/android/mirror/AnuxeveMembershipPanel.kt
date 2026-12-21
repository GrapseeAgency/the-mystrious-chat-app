package app.pulse.android.mirror

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.border
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveMembership
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.currentCoroutineContext

@Composable
internal fun AnuxeveMembershipPanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 val lifecycle=LocalLifecycleOwner.current.lifecycle
 val phase by lifecycle.currentStateFlow.collectAsState()
 val bound=remember(repository,viewer,subject,epoch){repository.boundMembership()} ?: return
 var info by remember(bound,subject,epoch){mutableStateOf<AnuxeveMembership?>(null)}
 var quota by remember(bound,subject,epoch){mutableStateOf<app.pulse.protocol.AnuxeveUploadQuota?>(null)}
 var error by remember(bound,subject,epoch){mutableStateOf(false)}
 var retry by remember(bound,subject,epoch){mutableStateOf(0)}
 var loaded by remember(bound,subject,epoch){mutableStateOf(false)}
 val own=viewer==subject
 fun current()=epoch!=null&&bound.attachmentSessionKey()==epoch&&bound.viewerId==viewer
 LaunchedEffect(bound,subject,epoch,retry,lifecycle){
  if(!own)return@LaunchedEffect
  lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
   loaded=false;error=false;info=null;quota=null
   try{
    while(current()){
     val member=bound.anuxeveMembership(subject).getOrNull()
     currentCoroutineContext().ensureActive()
     if(!current())break
     val allowance=if(member==null)null else bound.anuxeveUploadQuota().getOrNull()
     currentCoroutineContext().ensureActive()
     if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))break
     info=member
     quota=allowance?.takeIf{it.ownerId==viewer&&it.tier==member?.tier&&
       runCatching{java.time.Instant.parse(it.resetsAt).isAfter(java.time.Instant.now())}.getOrDefault(false)}
     error=member==null;loaded=true
     delay(15000)
    }
   }finally{info=null;quota=null;loaded=false}
  }
 }
 if(!own||!current()||!phase.isAtLeast(Lifecycle.State.RESUMED))return
 val value=info
 if(value==null){
  if(error&&loaded)TextButton(onClick={retry++}){Text("Membership unavailable · Retry",color=BotanicalChrome.accent)}
  else Text("Loading membership…",style=MaterialTheme.typography.bodySmall,color=BotanicalChrome.muted)
  return
 }
 val shape = RoundedCornerShape(authoredChromeDp(16f))
 Column(
  modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(authoredChromeDp(12f)),
  verticalArrangement=Arrangement.spacedBy(authoredChromeDp(10f)),
 ){
  if(own)Text("Membership · "+value.tier.replaceFirstChar{it.uppercase()},style=authoredChromeTextStyle(MaterialTheme.typography.titleMedium),color=BotanicalChrome.text,
   maxLines=1,softWrap=false,overflow=TextOverflow.Ellipsis,modifier=Modifier.semantics{heading()})
  if(value.badge!="none")Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
   MembershipGlyph(value.badge)
   Text(when(value.badge){"premium"->"Premium Verified";"community"->"Community Verified";else->"Standard Verified"},color=BotanicalChrome.text)
  }
  if(own){
   value.ownBenefits?.let{benefits->
    benefits.paidSince?.let{stamp->
     val since=java.time.Instant.parse(stamp).atZone(java.time.ZoneId.systemDefault()).toLocalDate()
      .format(java.time.format.DateTimeFormatter.ofLocalizedDate(java.time.format.FormatStyle.MEDIUM))
     Text("Premium since " + since,color=BotanicalChrome.text,style=MaterialTheme.typography.bodySmall)
    }
    val window=if(benefits.editDeleteSeconds==86400)"24 hours" else "15 minutes"
    Text("Edit or delete eligible messages within " + window + ".",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    Text("Pin up to " + benefits.pinnedChats + " chats and " + benefits.pinnedMessages + " messages per chat.",
      color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    benefits.premiumCommunityAllowance?.let{allowance->
     Text("Premium communities: ${allowance.owned} of ${allowance.limit} active.",
      color=BotanicalChrome.text,style=MaterialTheme.typography.bodySmall)
     Text(when {
       value.tier=="basic" -> "An active premium membership is required to create another."
       allowance.canCreate -> "${allowance.limit - allowance.owned} creation slots left."
       else -> "All creation slots are in use."
      },color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    }
    benefits.communityParticipation?.let{points->
     Text("Community points: " + points.total + " · " + points.today + " earned today",color=BotanicalChrome.text,
      style=MaterialTheme.typography.bodySmall)
     Text(points.multiplier.toString() + "× participation credit. Once daily per community; not wallet coins.",
      color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    }
   }
   Text("Daily upload allowance",color=BotanicalChrome.text,style=MaterialTheme.typography.titleSmall)
   quota?.let{q->
    Text(String.format(java.util.Locale.US,"%.1f MB uploaded today",q.usedBytes/1000000.0)+if(q.limitBytes!=null)" of 100 MB" else " · Basic cap does not apply",color=BotanicalChrome.muted)
    if(q.limitBytes!=null)LinearProgressIndicator(progress={(q.usedBytes/100000000f).coerceIn(0f,1f)},modifier=Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
    Text("Resets at midnight UTC. Per-file size limits still apply.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   }?:TextButton(onClick={retry++}){Text("Upload allowance unavailable · Refresh",color=BotanicalChrome.accent)}
   if(value.tier=="elite"||value.tier=="legacy")key(viewer,epoch,value.tier){AnuxeveAnalyticsPanel(bound,viewer,epoch,value.tier)}
   Text("Verification status",style=MaterialTheme.typography.titleSmall,color=BotanicalChrome.text)
   listOf("Premium subscription or Legacy invitation" to value.verification.premium,"Community recognition" to value.verification.community,"Identity confirmation" to value.verification.standard).forEach{(label,active)->
    Text(label+" · "+if(active)"Confirmed" else "Not verified",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   }
   Text("Collectibles",style=MaterialTheme.typography.titleSmall,color=BotanicalChrome.text)
   val p=value.ownProgress
   if(value.collectibles.isEmpty())Text("No collectibles earned yet.",color=BotanicalChrome.muted)
   value.collectibles.forEach{Text(if(it.kind=="connections-100")"✦ 100 Connections" else "✦ Six-month loyalty",color=BotanicalChrome.text)}
   if(p!=null){
    Text("Connections: ${p.connections}/100",color=BotanicalChrome.muted)
    LinearProgressIndicator(progress={p.connections/100f},modifier=Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
    Text("Loyalty milestone: "+p.loyaltyTarget.take(10),color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    Text(if(p.communityAccountAge30Days)"30-day account milestone reached; community approval is separate." else "Community verification requires a separate review.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   }
  }
 }
}
@Composable
private fun MembershipGlyph(kind:String){
 val tint=when(kind){"premium"->Color(0xFF9B72F0);"community"->Color(0xFFFBC02D);else->Color(0xFF1DA1F2)}
 Canvas(Modifier.size(authoredChromeDp(24f)).semantics{contentDescription=kind+" verification"}){
  val w=size.width;val h=size.height
  if(kind=="standard"){
   drawCircle(tint,w*.43f,Offset(w/2,h/2))
   drawLine(Color.White,Offset(w*.28f,h*.51f),Offset(w*.44f,h*.67f),w*.09f)
   drawLine(Color.White,Offset(w*.44f,h*.67f),Offset(w*.72f,h*.35f),w*.09f)
  }else{
   val path=Path()
   val count=if(kind=="premium")4 else 10
   for(i in 0 until count){val a=2*Math.PI*i/count-Math.PI/2;val r=if(kind=="community"&&i%2==1)w*.22 else w*.44;val x=w/2+(kotlin.math.cos(a)*r).toFloat();val y=h/2+(kotlin.math.sin(a)*r).toFloat();if(i==0)path.moveTo(x,y)else path.lineTo(x,y)}
   path.close();drawPath(path,tint)
  }
 }
}

@Composable
private fun AnuxeveAnalyticsPanel(repository:PulseRepository,owner:String,epoch:String?,tier:String){
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&repository.viewerId==owner
 var days by remember{mutableStateOf(7)}
 var retry by remember{mutableStateOf(0)}
 var data by remember{mutableStateOf<app.pulse.protocol.AnuxeveAnalyticsReceipt?>(null)}
 var failed by remember{mutableStateOf(false)}
 LaunchedEffect(repository,owner,days,retry){
  data=null;failed=false
  while(current()){
   val result=repository.anuxeveAnalytics(days)
   currentCoroutineContext().ensureActive()
   if(!current())return@LaunchedEffect
   data=result.getOrNull()?.takeIf{it.tier==tier};failed=data==null
   if(failed)return@LaunchedEffect
   delay(30000)
  }
 }
 Text("Personal analytics",style=MaterialTheme.typography.titleSmall,color=BotanicalChrome.text)
 MembershipPeriodBand(days){period->data=null;days=period}
 val receipt=data
 if(current()&&receipt!=null&&receipt.days==days&&receipt.ownerId==owner){
  val m=receipt.metrics
  listOf("Messages sent" to m.sent,"Messages received" to m.received,"Messages with confirmed reads" to m.confirmedReads,"Active stories" to m.activeStories,"Visible story receipts" to m.visibleStoryReceipts,"Current connections" to m.connections).forEach{(label,count)->
   Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text(label,color=BotanicalChrome.muted,modifier=Modifier.weight(1f));Text(count.toString(),color=BotanicalChrome.text)}
  }
  Text("Only messages you can currently access are counted. View-once and masked messages are excluded.",style=MaterialTheme.typography.bodySmall,color=BotanicalChrome.muted)
 }else if(failed)TextButton(onClick={retry++}){Text("Analytics unavailable · Retry",color=BotanicalChrome.accent)}else CircularProgressIndicator(Modifier.size(20.dp),color=BotanicalChrome.accent)
}

@Composable
private fun MembershipPeriodBand(days:Int,select:(Int)->Unit) {
 Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
  horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(8f)),verticalAlignment=Alignment.CenterVertically){
  listOf(7,30).forEach{period->
   FilterChip(selected=days==period,onClick={select(period)},label={
    Text("$period days",style=authoredChromeTextStyle(MaterialTheme.typography.labelLarge),
     maxLines=1,softWrap=false,overflow=TextOverflow.Ellipsis)
   },colors=profileBotanicalChipColors())
  }
 }
}

private enum class SupportDestination(val title: String) {
    General("General support"), Membership("Membership support"), LegacyTeam("Legacy community team")
}
private data class SupportIssueReview(val subject: String, val body: String, val destination: SupportDestination)
private fun app.pulse.protocol.AnuxeveSupportTicket.destination() = when {
    legacyTeamLane == true -> SupportDestination.LegacyTeam
    membershipLane == true -> SupportDestination.Membership
    else -> SupportDestination.General
}

private data class SupportCloseReview(
 val ticket: String, val version: String, val subject: String,
)

private data class HelpCenterArticle(
 val id: String, val title: String, val category: String, val keywords: String, val answer: String,
) {
 val searchWords = helpCenterWords("$title $category $keywords $answer")
}

private val helpCenterNonWords = Regex("[^\\p{L}\\p{N}]+")
private val helpCenterDiacritics = Regex("\\p{M}+")

private fun helpCenterWords(text: String): List<String> =
 java.text.Normalizer.normalize(text, java.text.Normalizer.Form.NFD)
  .replace(helpCenterDiacritics, "").lowercase(java.util.Locale.ROOT)
  .split(helpCenterNonWords).filter { it.isNotBlank() }

private val helpCenterArticles = listOf(
 HelpCenterArticle("password", "Reset a forgotten password", "Account", "login sign in recover email otp code", "On the sign-in screen, choose Forgot password? Enter the recovery code there. Never send a recovery code or password to support."),
 HelpCenterArticle("drafts", "Find drafts and queued messages", "Chat", "offline pending outbox retry unsent discard", "Open Settings → Chat → Drafts & outbox. Review a saved draft or queued send before discarding it. A send already in progress may still arrive."),
 HelpCenterArticle("timer", "Set an auto-delete timer", "Chat", "disappearing message expiry retention delete", "Open Settings → Chat → Auto-delete timer and choose a chat to review its setting. Changes apply to new messages; they do not reset earlier messages."),
 HelpCenterArticle("audience", "Review your story audience", "Connections", "starlink stories visibility privacy close friends circle audience", "Open Settings → Privacy & Security → Story audience & close friends to review the default and manage your circle. Check the audience shown in the Story composer before posting."),
 HelpCenterArticle("requests", "Manage Spark and Flare requests", "Connections", "pending follow followers approval auto accept rules cap limit", "Open Settings → Connections to review which requests you allow, active auto-accept rules, and your connection limit. Lowering the limit keeps existing connections."),
 HelpCenterArticle("notifications", "Use quiet hours", "Notifications", "mute notifications sound vibration night do not disturb dnd", "Open Settings → Notifications → Quiet hours to choose the time window. Device notification permissions and alert settings still apply."),
 HelpCenterArticle("blocked", "Review blocked accounts", "Privacy", "block unblock safety direct chat", "Open Settings → Privacy & Security → Blocked accounts to review the list. Blocking prevents the account from messaging you in direct chats."),
 HelpCenterArticle("issue", "Report an app issue", "Support", "bug crash error broken feedback diagnostics screenshots", "In Settings → Support, choose Report an issue. Describe what happened, what you expected, and how to reproduce it. Review your text before sending. Anuxeve does not attach logs or screenshots."),
 HelpCenterArticle("support-send", "Check an unconfirmed support send", "Support", "ticket pending submitted duplicate retry recovery request missing not sent", "In Settings → Support, choose Check last send. It looks for your original request or reply without sending it again. If the server hasn’t confirmed it yet, wait and check again. Stopping tracking does not cancel the send."),
 HelpCenterArticle("voice", "Use voice to navigate chats", "Accessibility", "voice access voice control speech labels numbers dictate accessibility talk hands free", "Open Settings → Accessibility → Voice controls for device setup and chat command names. Anuxeve does not listen for commands."),
 HelpCenterArticle("photo-policy", "Control when chat photos load", "Data & Storage", "image wifi cellular data metered manual download jpeg photo quality", "Review Chat photos in Settings → Data & Storage. Choose Unmetered to limit automatic loading or Manually to choose each photo yourself. Photos you send is separate and doesn’t change GIFs or files."),
 HelpCenterArticle("signins", "Review your signed-in devices", "Account", "sessions device revoke login stolen unknown expiration passcode", "Open Account security from Settings to review sign-ins. If you don’t recognize a sign-in, select that exact row, review it, then revoke it. If the review expires, refresh before continuing."),
 HelpCenterArticle("cache", "Clear the image cache", "Data & Storage", "storage disk downloaded photos images network space clear cache", "Open Settings → Data & Storage → Cache management → Clear image cache. This clears replaceable image copies, not messages, drafts, or saved files."),
)

@Composable
private fun HelpGuideSeal(open: Boolean, modifier: Modifier = Modifier) {
 val active = LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState().value
 val animate = active.isAtLeast(Lifecycle.State.RESUMED) &&
  !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
 val gentle = app.pulse.ui.LocalPulseGentleMotion.current
 val reveal by animateFloatAsState(
  targetValue = if (open) 1f else 0f,
  animationSpec = if (animate) tween(if (gentle) 140 else 230) else snap(),
  label = "Help guide seal",
 )
 val ink = BotanicalChrome.accent
 Canvas(modifier.size(27.dp)) {
  val u = size.minDimension / 24f
  val jewel = Path().apply {
   moveTo(12*u, 1*u); lineTo(22*u, 7*u); lineTo(22*u, 17*u)
   lineTo(12*u, 23*u); lineTo(2*u, 17*u); lineTo(2*u, 7*u); close()
  }
  drawPath(jewel, ink.copy(alpha = 0.09f + reveal * 0.11f))
  drawPath(jewel, ink, style = androidx.compose.ui.graphics.drawscope.Stroke(width = u))
  val fold = (10f - 3f * reveal)*u
  drawLine(ink, Offset(12*u, 7*u), Offset(fold, 10*u), u)
  drawLine(ink, Offset(fold, 10*u), Offset(fold, 15*u), u)
  drawLine(ink, Offset(fold, 15*u), Offset(12*u, 17*u), u)
  drawLine(ink, Offset(12*u, 7*u), Offset(24*u-fold, 10*u), u)
  drawLine(ink, Offset(24*u-fold, 10*u), Offset(24*u-fold, 15*u), u)
  drawLine(ink, Offset(24*u-fold, 15*u), Offset(12*u, 17*u), u)
  drawLine(ink, Offset(12*u, 7*u), Offset(12*u, 17*u), u)
 }
}

@Composable
private fun AnuxeveOfflineHelpCenter(expanded: Boolean, onToggle: () -> Unit) {
 val shape = RoundedCornerShape(12.dp)
 Row(
  Modifier.fillMaxWidth().background(BotanicalChrome.panel, shape)
   .border(1.dp, BotanicalChrome.border, shape)
   .clickable(role = Role.Button, onClick = onToggle)
   .semantics { stateDescription = if (expanded) "Expanded" else "Collapsed" }
   .heightIn(min = 48.dp).padding(horizontal = 12.dp, vertical = 8.dp),
  verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp),
 ) {
  HelpGuideSeal(expanded)
  Text("Help Center", style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text)
 }
 if (!expanded) return
 // The search lives only in this open panel. Do not put it in saved state or the request draft.
 var query by remember { mutableStateOf("") }
 var category by remember { mutableStateOf<String?>(null) }
 var openedArticle by remember { mutableStateOf<String?>(null) }
 val focus = LocalFocusManager.current
 val categories = remember { helpCenterArticles.map { it.category }.distinct() }
 val results = remember(query, category) {
  val words = helpCenterWords(query).distinct()
  helpCenterArticles.filter { article ->
   (category == null || article.category == category) &&
    words.all { word -> article.searchWords.any { it.startsWith(word) } }
  }
 }
 Column(verticalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
  Text("Guides are available offline. Searching doesn’t send anything to support.",
   style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
  OutlinedTextField(
   value = query,
   onValueChange = { query = it.take(120); openedArticle = null },
   label = { Text("Search help") },
   keyboardOptions = KeyboardOptions(autoCorrectEnabled = false),
   singleLine = true, modifier = Modifier.fillMaxWidth(),
  )
  if (query.isNotEmpty()) TextButton(onClick = { query = ""; openedArticle = null }) { Text("Clear search") }
  var showTopics by remember { mutableStateOf(false) }
  Box {
   OutlinedButton(onClick = { focus.clearFocus(); showTopics = true }) { Text(category ?: "All topics") }
   DropdownMenu(expanded = showTopics, onDismissRequest = { showTopics = false }) {
    (listOf<String?>(null) + categories).forEach { topic ->
     DropdownMenuItem(
      text = { Text(topic ?: "All topics") },
      modifier = Modifier.semantics { stateDescription = if (category == topic) "Selected" else "Not selected" },
      onClick = { category = topic; openedArticle = null; showTopics = false },
     )
    }
   }
  }
  val summary = when (results.size) {
   0 -> "No guides match. Try another search or choose All topics."
   1 -> "1 guide"
   else -> "${results.size} guides"
  }
  Text(summary, style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted,
   modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
  results.forEach { article -> key(article.id) {
   val isOpen = openedArticle == article.id
   Column(Modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape)) {
    Row(
     Modifier.fillMaxWidth().clickable(role = Role.Button) { focus.clearFocus(); openedArticle = if (isOpen) null else article.id }
      .semantics { stateDescription = if (isOpen) "Expanded" else "Collapsed" }
      .heightIn(min = 48.dp).padding(horizontal = 12.dp, vertical = 8.dp),
     verticalAlignment = Alignment.CenterVertically,
    ) {
     Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
      Text(article.category, style = MaterialTheme.typography.labelSmall, color = BotanicalChrome.accent)
      Text(article.title, style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text,
       modifier = Modifier.semantics { heading() })
     }
     Text(if (isOpen) "−" else "+", color = BotanicalChrome.accent, modifier = Modifier.padding(start = 8.dp).clearAndSetSemantics {})
    }
    if (isOpen) Text(article.answer, style = MaterialTheme.typography.bodyMedium, color = BotanicalChrome.text,
     modifier = Modifier.padding(start = 12.dp, end = 12.dp, bottom = 12.dp))
   }
  } }
 }
}

@Composable
internal fun AnuxeveSupportPanel(repository:PulseRepository,owner:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 // The account repository owns an immutable credential and gateway.
 val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
 val lifecycle=LocalLifecycleOwner.current.lifecycle
 val phase by lifecycle.currentStateFlow.collectAsState()
 key(owner,epoch,bound){
  var data by remember{mutableStateOf<app.pulse.protocol.AnuxeveSupportReceipt?>(null)}
  var busy by remember{mutableStateOf(false)}
  var error by remember{mutableStateOf<String?>(null)}
  var followedUp by remember{mutableStateOf(false)}
  var subject by remember{mutableStateOf("")}
  var requestBody by remember{mutableStateOf("")}
  val replyDrafts=remember{mutableStateMapOf<String,String>()}
  var category by remember{mutableStateOf("help")}
  var destination by remember{mutableStateOf(SupportDestination.General)}
  var unresolved by remember{mutableStateOf<app.pulse.protocol.AnuxeveSupportOperation?>(null)}
  var draftOperation by remember{mutableStateOf<app.pulse.protocol.AnuxeveSupportOperation?>(null)}
  var journalReady by remember{mutableStateOf(false)}
  var confirmForget by remember{mutableStateOf(false)}
  var readFailed by remember{mutableStateOf(false)}
  var loadTarget by remember{mutableStateOf<String?>(null)}
  var loadCursor by remember{mutableStateOf<String?>(null)}
  var requestsCursor by remember{mutableStateOf<String?>(null)}
  var issueReview by remember{mutableStateOf<SupportIssueReview?>(null)}
  var closeReview by remember{mutableStateOf<SupportCloseReview?>(null)}
  var closeNeedsRefresh by remember{mutableStateOf(false)}
  var helpOpen by remember { mutableStateOf(false) }
  val scope=rememberCoroutineScope()
  fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
  fun available(route:SupportDestination):Boolean=when(route){
   SupportDestination.General -> true
   SupportDestination.Membership -> data?.membershipSupport==true
   SupportDestination.LegacyTeam -> data?.legacyTeamSupport==true
  }
  suspend fun load(id:String?,cursor:String?=null):Boolean{
   if(!current()||busy)return false
   busy=true;error=null;readFailed=false;loadTarget=id;loadCursor=cursor
   try{
    val result=bound.anuxeveSupport(id,cursor)
    currentCoroutineContext().ensureActive()
    if(current())result.onSuccess{
     closeReview=null;closeNeedsRefresh=false
     if(id==null) requestsCursor=it.pageCursor
     data=it
    }.onFailure{
     readFailed=true;error="Couldn't load support. Your draft is unchanged."
    }
    return current()&&result.isSuccess
   }finally{busy=false}
  }
  suspend fun prepareFollowUp(ticket:app.pulse.protocol.AnuxeveSupportTicket){
   if(!current()||busy||!journalReady||unresolved!=null||subject.isNotEmpty()||requestBody.isNotEmpty()||
      !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||
      data?.ticket?.id!=ticket.id||(data?.ticket?.state!="closed"&&data?.remainingThreadMessages!=0))return
   val reply=replyDrafts[ticket.id].orEmpty()
   if(!load(null,requestsCursor)||!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
   if(unresolved!=null||data?.ticket!=null||subject.isNotEmpty()||requestBody.isNotEmpty())return
   subject=ticket.subject
   requestBody=reply
   category=ticket.category.takeIf{it in listOf("help","issue","account","billing")} ?: "help"
   // Keep the reviewed team selected even if it is now unavailable.
   // Sending remains disabled until the user explicitly selects another team.
   destination=ticket.destination()
   followedUp=true
  }
  suspend fun reloadJournal(){
   if(!current())return
   try{
    val saved=bound.anuxeveSupportPending()
    if(current()){unresolved=saved;journalReady=true}
   }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
   catch(_:Exception){if(current())journalReady=false}
  }
  fun clearSentDraft(reference:app.pulse.protocol.AnuxeveSupportOperation){
   if(reference.action=="create"){subject="";requestBody="";destination=SupportDestination.General;followedUp=false}
   else if(reference.action=="reply"){replyDrafts.remove(reference.ticketId)}
  }
  fun submit(action:String, report:SupportIssueReview?=null){
   if(busy||!current()||!journalReady||unresolved!=null||data?.messageReceiptVersion!=1||data?.recoveryVersion!=1||
      !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
   if(action=="create"&&!available(destination))return
   if(action=="reply"&&data?.ticket?.legacyTeamLane==true&&data?.legacyTeamCanReply!=true)return
   if(action=="create"&&category=="issue"){
    if(report==null||data?.ticket!=null||subject.trim()!=report.subject||requestBody.trim()!=report.body||destination!=report.destination)return
   }else if(report!=null)return
   val reference=app.pulse.protocol.AnuxeveSupportOperation(action,java.util.UUID.randomUUID().toString(),
      if(action=="reply")data?.ticket?.id ?: return else "")
   val outboundBody=if(action=="create"){
    if(data?.ticket!=null||subject.isBlank())return
    report?.body ?: requestBody.trim()
   }else{
    if(data?.ticket?.state!="open"||data?.remainingThreadMessages==0)return
    replyDrafts[reference.ticketId].orEmpty().trim()
   }
   if(outboundBody.isEmpty())return
   val input=app.pulse.protocol.AnuxeveSupportWrite(action=action,ticketId=reference.ticketId,clientId=reference.clientId,
      subject=if(action=="create")report?.subject ?: subject.trim() else "",category=category,body=outboundBody,messageReceiptVersion=1,
      membershipLane=action=="create"&&destination==SupportDestination.Membership,
      legacyTeamLane=action=="create"&&destination==SupportDestination.LegacyTeam)
   busy=true;error=null;readFailed=false
   scope.launch{
    try{
     bound.recordAnuxeveSupportPending(reference)
     if(!current())return@launch
     draftOperation=reference;unresolved=reference
     if(!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
     val receipt=bound.anuxeveSupportWrite(input).getOrNull()
     currentCoroutineContext().ensureActive()
     if(!current())return@launch
     if(receipt==null){error="Send not confirmed. Check the last send before trying again.";return@launch}
     data=receipt;clearSentDraft(reference);draftOperation=null
     try{
      bound.forgetAnuxeveSupportPending(reference)
      if(current())unresolved=null
     }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
     catch(_:Exception){if(current())error="The send was accepted, but tracking couldn’t be cleared. Check the last send."}
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
    catch(_:Exception){
     if(current()){
      reloadJournal()
      error="Couldn’t complete the support send. Check its status before sending again."
     }
    }finally{busy=false}
   }
  }
  fun checkLastSend(reference:app.pulse.protocol.AnuxeveSupportOperation){
   if(busy||!current()||unresolved!=reference||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
   busy=true;error=null;readFailed=false
   scope.launch{
    try{
     if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
     val proof=bound.anuxeveSupportOperation(reference).getOrThrow()
     if(!current())return@launch
     val ticket=proof.ticketId
     if(proof.state!="accepted"||ticket==null){
      error="The server hasn’t confirmed this send. It could still arrive."
      return@launch
     }
     val receipt=bound.anuxeveSupport(ticket).getOrNull()
     if(!current())return@launch
     if(receipt==null||receipt.messages.none{it.id==proof.messageId&&it.role=="user"}){
      error="The send was accepted, but the request couldn’t be opened. Check again to load it."
      return@launch
     }
     bound.forgetAnuxeveSupportPending(reference)
     if(current()){
      data=receipt;unresolved=null
      if(draftOperation==reference){clearSentDraft(reference);draftOperation=null}
      error="Last send confirmed."
     }
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
    catch(_:Exception){if(current())error="Couldn’t check the last send. No message was resent."}
    finally{busy=false}
   }
  }
  fun forgetLastSend(reference:app.pulse.protocol.AnuxeveSupportOperation){
   if(busy||!current()||unresolved!=reference||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
   busy=true
   scope.launch{
    try{
     bound.forgetAnuxeveSupportPending(reference)
     if(current()){unresolved=null;if(draftOperation==reference)draftOperation=null;error="Stopped tracking the last send on this device."}
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
    catch(_:Exception){if(current())error="Couldn’t stop tracking the last send."}
    finally{busy=false}
   }
  }
  fun submitClose(review:SupportCloseReview){
   val ticket=data?.ticket ?: return
   if(busy||closeNeedsRefresh||!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||
      data?.staff!=false||ticket.id!=review.ticket||ticket.state!="open"||ticket.closeReview!=review.version)return
   val input=app.pulse.protocol.AnuxeveSupportWrite(action="close",ticketId=review.ticket,
    clientId=java.util.UUID.randomUUID().toString(),closeReview=review.version)
   busy=true;error=null;readFailed=false
   scope.launch{
    try{
     if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
     val result=bound.anuxeveSupportWrite(input)
     currentCoroutineContext().ensureActive()
     if(!current())return@launch
     val receipt=result.getOrNull()
     if(receipt!=null&&receipt.ownerId==owner&&!receipt.staff&&receipt.ticket?.let{it.id==review.ticket&&it.state=="closed"}==true&&
        receipt.closedFromReview==review.version&&receipt.closeClientId==input.clientId){
      data=receipt
     }else{
      closeNeedsRefresh=true
      error="Close not confirmed. Refresh the request and review it before trying again."
     }
    }finally{busy=false}
   }
  }
  LaunchedEffect(phase){if(!phase.isAtLeast(Lifecycle.State.RESUMED)){closeReview=null;confirmForget=false;issueReview=null}}
  LaunchedEffect(bound){reloadJournal();load(null)}
  val supportsRecovery=data?.messageReceiptVersion==1&&data?.recoveryVersion==1
  val canConfirmMessages=supportsRecovery&&journalReady&&unresolved==null&&phase.isAtLeast(Lifecycle.State.RESUMED)
  val shape = RoundedCornerShape(16.dp)
  if(current())Column(
   modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
   verticalArrangement=Arrangement.spacedBy(8.dp),
  ){
   Text("Support",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
   AnuxeveOfflineHelpCenter(helpOpen) { helpOpen = !helpOpen }
   val policyScope=bound.pushRegistrationScope()?.takeIf{it.owner==owner&&it.epoch==epoch}
   if(policyScope!=null){
    app.pulse.android.AnuxeveLegalLinks(policyScope.gateway,isCurrent={
     current()&&bound.pushRegistrationScope()==policyScope&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    })
   }
   Text("Contact support or report an issue. Elite and Legacy requests receive queue priority. Never include passwords or payment details.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   error?.let{
    Text(it,color=MaterialTheme.colorScheme.error,modifier=Modifier.semantics{liveRegion=LiveRegionMode.Polite})
   }
   val fieldColors=OutlinedTextFieldDefaults.colors(
    focusedTextColor=BotanicalChrome.text,unfocusedTextColor=BotanicalChrome.text,
    focusedContainerColor=BotanicalChrome.composerField,unfocusedContainerColor=BotanicalChrome.composerField,
    disabledContainerColor=BotanicalChrome.composerField,disabledTextColor=BotanicalChrome.muted,
    cursorColor=BotanicalChrome.accent,focusedBorderColor=BotanicalChrome.accent,
    unfocusedBorderColor=BotanicalChrome.composerRim,disabledBorderColor=BotanicalChrome.border,
    focusedLabelColor=BotanicalChrome.accent,unfocusedLabelColor=BotanicalChrome.muted,
    disabledLabelColor=BotanicalChrome.muted,
   )
   val actionColors=ButtonDefaults.buttonColors(
    containerColor=BotanicalChrome.accent,
    contentColor=app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent),
    disabledContainerColor=BotanicalChrome.field,disabledContentColor=BotanicalChrome.muted,
   )
   val linkColors=ButtonDefaults.textButtonColors(contentColor=BotanicalChrome.accent,disabledContentColor=BotanicalChrome.muted)
   val ticket=data?.ticket
   if(!journalReady&&!busy){
    Text("Support send recovery is unavailable on this device.",color=BotanicalChrome.muted)
    TextButton(onClick={scope.launch{reloadJournal()}}){Text("Retry opening recovery")}
   }
   unresolved?.let{reference->
    Text("A previous send hasn’t been reconciled. Checking does not resend it.",color=BotanicalChrome.muted)
    TextButton(enabled=!busy,onClick={checkLastSend(reference)}){Text("Check last send")}
    TextButton(enabled=!busy,onClick={confirmForget=true}){Text("Stop tracking on this device")}
   }
   if(data!=null&&!supportsRecovery){
    Text("This server can show requests but can’t confirm new messages. Update the server to send.",color=BotanicalChrome.muted)
   }
   if(ticket==null){
    data?.let{page->
     if(page.tickets.isEmpty()){
      Text(if(page.pageCursor==null) "No support requests yet." else "No older requests on this page.",color=BotanicalChrome.muted)
     }
     page.tickets.forEach{t->TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(t.id)}}){
      Text(t.subject+" · "+t.state+(t.destination().takeUnless{it==SupportDestination.General}?.let{" · "+it.title}.orEmpty()))
     }}
     if(page.pageCursor!=null){
      TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(null)}}){Text("Most recent requests")}
     }
     page.nextCursor?.let{next->
      TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(null,next)}}){Text("Older requests")}
     }
    }
    // Drafting and reviewing don't need a network response. Sending still
    // requires the authenticated support capabilities and recovery journal.
    run {
     Text(if (category == "issue") "Report an issue" else "Contact support", style = MaterialTheme.typography.titleSmall,
      color = BotanicalChrome.text)
     if(category!="issue"){
      OutlinedButton(enabled=!busy&&unresolved==null,onClick={category="issue"}){Text("Report an issue")}
     }else{
      Text("Describe what happened, what you expected, and how to reproduce it. Only the text you enter is sent. Don’t include passwords or recovery codes.",
       color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
     }
     if(followedUp)Text("Follow-up draft ready. Review it before sending.",color=BotanicalChrome.muted,
      style=MaterialTheme.typography.bodySmall,modifier=Modifier.semantics{liveRegion=LiveRegionMode.Polite})
     if(data==null){
      Text("You can write a draft now. Reconnect and load support before sending.",
       color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
     }
     val destinations=SupportDestination.entries.filter{available(it)||it==destination}
     if(destinations.size>1){
      Text("Send to",color=BotanicalChrome.text,style=MaterialTheme.typography.labelMedium)
      destinations.forEach{route->
       FilterChip(selected=destination==route,enabled=!busy&&unresolved==null&&available(route),
        onClick={destination=route},label={Text(route.title)},colors=profileBotanicalChipColors())
      }
      if(!available(destination))Text("That team is unavailable. Your draft is unchanged. Choose an available destination before sending.",
          color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
      else if(destination==SupportDestination.LegacyTeam)Text("Contact the authorized Anuxeve community team privately.",
          color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
     }
     SupportCategoryRail(category, enabled = !busy && unresolved == null) { category = it }
     OutlinedTextField(value=subject,onValueChange={if(it.length<=120)subject=it},label={Text("Subject")},enabled=!busy&&unresolved==null,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     OutlinedTextField(value=requestBody,onValueChange={if(it.length<=2000)requestBody=it},label={Text("Details")},enabled=!busy&&unresolved==null,minLines=3,maxLines=6,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     Button(enabled=!busy&&unresolved==null&&(category=="issue"||canConfirmMessages)&&
      phase.isAtLeast(Lifecycle.State.RESUMED)&&available(destination)&&subject.isNotBlank()&&requestBody.isNotBlank(),colors=actionColors,onClick={
      if(category=="issue")issueReview=SupportIssueReview(subject.trim(),requestBody.trim(),destination) else submit("create")
     }){Text(if(category=="issue") "Review issue report" else "Submit request")}
    }
   }else{
    TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(null,requestsCursor)}}){Text("Back to requests")}
    Text(ticket.subject,color=BotanicalChrome.text)
    if(ticket.destination()!=SupportDestination.General)Text(ticket.destination().title,color=BotanicalChrome.accent,style=MaterialTheme.typography.labelMedium)
    Text(ticket.state+" · "+(listOf("Standard","Elite priority","Legacy priority").getOrNull(ticket.priority) ?: "Priority unavailable"),color=BotanicalChrome.muted)
    data?.messages?.forEach{m->Text(if(m.role=="staff") ticket.destination().title else "You",style=MaterialTheme.typography.labelMedium,color=BotanicalChrome.muted);Text(m.body,color=BotanicalChrome.text)}
    if(subject.isNotBlank()||requestBody.isNotBlank()){
     Text("Your new request draft is kept while you browse.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    }
    val reply=replyDrafts[ticket.id].orEmpty()
    val remaining=data?.remainingThreadMessages
    val threadFull=remaining==0
    val closed=ticket.state=="closed"
    if(threadFull||closed){
      Text(if(closed) "This request is closed. Its messages are still available."
       else "This request is full. Its messages are still available.",color=BotanicalChrome.muted,
       modifier=Modifier.semantics{liveRegion=LiveRegionMode.Polite})
      if(subject.isNotEmpty()||requestBody.isNotEmpty()){
       Text("Finish your existing new request draft before preparing a follow-up.",color=BotanicalChrome.muted,
        style=MaterialTheme.typography.bodySmall)
      }else{
       TextButton(enabled=!busy&&journalReady&&unresolved==null&&phase.isAtLeast(Lifecycle.State.RESUMED),
        colors=linkColors,onClick={scope.launch{prepareFollowUp(ticket)}}){
        Text(if(reply.isEmpty()) "Prepare follow-up" else "Copy reply into follow-up")
       }
      }
    }else if(remaining!=null&&remaining<=5){
     Text(if(remaining==1) "1 message slot left in this request." else "$remaining message slots left in this request.",
      color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    }
    if(!closed){
     val laneAllowsReply=ticket.legacyTeamLane!=true||data?.legacyTeamCanReply==true
     val canReplyHere=laneAllowsReply&&!threadFull
     if(!laneAllowsReply)Text("This thread is read-only for you. General support is still available.",color=BotanicalChrome.muted)
     if(!threadFull||reply.isNotEmpty())OutlinedTextField(value=reply,onValueChange={
      if(it.length<=2000&&current()&&data?.ticket?.id==ticket.id&&data?.ticket?.state=="open"&&!busy&&unresolved==null){
       if(it.isEmpty())replyDrafts.remove(ticket.id) else replyDrafts[ticket.id]=it
      }
     },label={Text("Reply")},enabled=!busy&&unresolved==null&&canReplyHere,maxLines=6,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     if(!threadFull)Button(enabled=!busy&&canConfirmMessages&&canReplyHere&&reply.isNotBlank(),colors=actionColors,onClick={
      if(data?.ticket?.id==ticket.id)submit("reply")
     }){Text("Send reply")}
     val revision=ticket.closeReview
     if(revision!=null&&!closeNeedsRefresh&&data?.staff==false){
      TextButton(enabled=!busy&&phase.isAtLeast(Lifecycle.State.RESUMED),colors=linkColors,
       onClick={closeReview=SupportCloseReview(ticket.id,revision,ticket.subject)}){
       Text("Close request",color=MaterialTheme.colorScheme.error)
      }
     }else if(closeNeedsRefresh){
      Text("Refresh before closing this request.",color=BotanicalChrome.muted)
     }else{
      Text("Reviewed closing isn’t available on this server.",color=BotanicalChrome.muted)
     }
    }
   }
   if(busy){
    Row(horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically){
     CircularProgressIndicator(Modifier.size(18.dp),color=BotanicalChrome.accent,strokeWidth=2.dp)
     Text(if(data==null)"Loading support…" else "Updating support…",color=BotanicalChrome.muted)
    }
   }else{
    TextButton(colors=linkColors,onClick={scope.launch{load(if(readFailed)loadTarget else ticket?.id,if(readFailed)loadCursor else if(ticket==null)requestsCursor else null)}}){
     Text(if(readFailed)"Retry loading support" else "Refresh support")
    }
   }
  }
  issueReview?.takeIf{current()&&phase.isAtLeast(Lifecycle.State.RESUMED)}?.let{report->
   AlertDialog(
    onDismissRequest={issueReview=null},containerColor=BotanicalChrome.sheet,
    title={Text("Review issue report")},
    text={
     Column(Modifier.heightIn(max=authoredChromeDp(280f)).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
      Text("This goes to " + report.destination.title + ". No logs or screenshots are attached.")
      if(!canConfirmMessages)Text("Reconnect and load support before sending.")
      Text(report.subject,style=MaterialTheme.typography.titleSmall)
      Text(report.body,style=MaterialTheme.typography.bodyMedium)
     }
    },
    confirmButton={TextButton(enabled=!busy&&canConfirmMessages&&available(report.destination),onClick={issueReview=null;submit("create",report)}){Text("Send issue report")}},
    dismissButton={TextButton(onClick={issueReview=null}){Text("Keep editing")}},
   )
  }
  unresolved?.takeIf{confirmForget&&current()&&phase.isAtLeast(Lifecycle.State.RESUMED)}?.let{reference->
   AlertDialog(
    onDismissRequest={confirmForget=false},containerColor=BotanicalChrome.sheet,
    title={Text("Stop tracking this send?")},
    text={Text("This does not cancel the request. It may still arrive, and sending again could create a duplicate.",
     modifier = Modifier.verticalScroll(rememberScrollState()))},
    confirmButton={TextButton(enabled=!busy,onClick={confirmForget=false;forgetLastSend(reference)}){Text("Stop tracking")}},
    dismissButton={TextButton(onClick={confirmForget=false}){Text("Keep tracking")}},
   )
  }
  closeReview?.takeIf{current()&&phase.isAtLeast(Lifecycle.State.RESUMED)}?.let{review->
   AlertDialog(
    onDismissRequest={closeReview=null},containerColor=BotanicalChrome.sheet,
    titleContentColor=BotanicalChrome.text,textContentColor=BotanicalChrome.muted,
    title={Text("Close this request?")},text={Text("“"+review.subject+"” will remain readable, but you won’t be able to reply.",
     modifier = Modifier.verticalScroll(rememberScrollState()))},
    confirmButton={TextButton(enabled=!busy,onClick={closeReview=null;submitClose(review)}){
     Text("Close request",color=MaterialTheme.colorScheme.error)
    }},
    dismissButton={TextButton(onClick={closeReview=null}){Text("Cancel",color=BotanicalChrome.accent)}},
   )
  }
 }
}


/** A short device wraps the whole control, not the category label or the hit target. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun SupportCategoryRail(selected: String, enabled: Boolean, onSelect: (String) -> Unit) {
 val gap = authoredChromeDp(6f)
 FlowRow(
  Modifier.fillMaxWidth(),
  horizontalArrangement = Arrangement.spacedBy(gap),
  verticalArrangement = Arrangement.spacedBy(gap),
  maxItemsInEachRow = 2,
 ) {
  listOf("help", "issue", "account", "billing").forEach { item ->
   FilterChip(
    selected = selected == item, enabled = enabled, onClick = { onSelect(item) },
    label = { Text(item.replaceFirstChar { it.uppercase() }) },
    colors = profileBotanicalChipColors(),
    modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp),
   )
  }
 }
}
