package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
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
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveMembership
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.currentCoroutineContext

@Composable
internal fun AnuxeveMembershipPanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,viewer,epoch){repository.boundToCurrentAccount()}
 var info by remember(bound,subject,epoch){mutableStateOf<AnuxeveMembership?>(null)}
 var quota by remember(bound,subject,epoch){mutableStateOf<app.pulse.protocol.AnuxeveUploadQuota?>(null)}
 var error by remember(bound,subject,epoch){mutableStateOf(false)}
 var retry by remember(bound,subject,epoch){mutableStateOf(0)}
 val own=viewer==subject
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==viewer
 LaunchedEffect(bound,subject,epoch,retry){
  while(current()){
   val r=bound.anuxeveMembership(subject)
   currentCoroutineContext().ensureActive()
   if(!current())return@LaunchedEffect
   info=r.getOrNull();error=r.isFailure
   if(own&&info!=null){val q=bound.anuxeveUploadQuota();currentCoroutineContext().ensureActive();if(!current())return@LaunchedEffect;quota=q.getOrNull()}
   delay(15000)
  }
 }
 if(!current())return
 val value=info
 if(value==null){
  if(own&&error)TextButton(onClick={retry++}){Text("Membership unavailable · Retry",color=BotanicalChrome.accent)}
  return
 }
 if(!own&&value.badge=="none")return
 val shape = RoundedCornerShape(16.dp)
 Column(
  modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
  verticalArrangement=Arrangement.spacedBy(10.dp),
 ){
  if(own)Text("Membership · "+value.tier.replaceFirstChar{it.uppercase()},style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
  if(value.badge!="none")Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
   MembershipGlyph(value.badge)
   Text(when(value.badge){"premium"->"Premium Verified";"community"->"Community Verified";else->"Standard Verified"},color=BotanicalChrome.text)
  }
  if(own){
   Text("Daily upload allowance",color=BotanicalChrome.text,style=MaterialTheme.typography.titleSmall)
   quota?.let{q->
    Text(String.format(java.util.Locale.US,"%.1f MB uploaded today",q.usedBytes/1000000.0)+if(q.limitBytes!=null)" of 100 MB" else " · Basic cap does not apply",color=BotanicalChrome.muted)
    if(q.limitBytes!=null)LinearProgressIndicator(progress={(q.usedBytes/100000000f).coerceIn(0f,1f)},modifier=Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
    Text("Resets at midnight UTC. Per-file size limits still apply.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   }?:TextButton(onClick={retry++}){Text("Upload allowance unavailable · Refresh",color=BotanicalChrome.accent)}
   if(value.tier=="elite"||value.tier=="legacy")key(viewer,epoch){AnuxeveAnalyticsPanel(bound,viewer)}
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
 Canvas(Modifier.size(24.dp).semantics{contentDescription=kind+" verification"}){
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
private fun AnuxeveAnalyticsPanel(repository:PulseRepository,owner:String){
 var days by remember{mutableStateOf(7)}
 var retry by remember{mutableStateOf(0)}
 var data by remember{mutableStateOf<app.pulse.protocol.AnuxeveAnalyticsReceipt?>(null)}
 var failed by remember{mutableStateOf(false)}
 LaunchedEffect(repository,owner,days,retry){
  data=null;failed=false
  while(repository.viewerId==owner){
   val result=repository.anuxeveAnalytics(days)
   currentCoroutineContext().ensureActive()
   if(repository.viewerId!=owner)return@LaunchedEffect
   data=result.getOrNull();failed=result.isFailure
   if(failed)return@LaunchedEffect
   delay(30000)
  }
 }
 Text("Personal analytics",style=MaterialTheme.typography.titleSmall,color=BotanicalChrome.text)
 Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
  listOf(7,30).forEach{period->FilterChip(selected=days==period,onClick={data=null;days=period},label={Text("$period days")},colors=profileBotanicalChipColors())}
 }
 val receipt=data
 if(receipt!=null&&receipt.days==days&&receipt.ownerId==owner){
  val m=receipt.metrics
  listOf("Messages sent" to m.sent,"Messages received" to m.received,"Messages with confirmed reads" to m.confirmedReads,"Active stories" to m.activeStories,"Visible story receipts" to m.visibleStoryReceipts,"Current connections" to m.connections).forEach{(label,count)->
   Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text(label,color=BotanicalChrome.muted,modifier=Modifier.weight(1f));Text(count.toString(),color=BotanicalChrome.text)}
  }
  Text("Retained messages and current privacy permissions only. Stories and connections reflect current activity.",style=MaterialTheme.typography.bodySmall,color=BotanicalChrome.muted)
 }else if(failed)TextButton(onClick={retry++}){Text("Analytics unavailable · Retry",color=BotanicalChrome.accent)}else CircularProgressIndicator(Modifier.size(20.dp),color=BotanicalChrome.accent)
}

@Composable
internal fun AnuxeveSupportPanel(repository:PulseRepository,owner:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
 key(owner,epoch){
  var data by remember{mutableStateOf<app.pulse.protocol.AnuxeveSupportReceipt?>(null)}
  var busy by remember{mutableStateOf(false)}
  var error by remember{mutableStateOf<String?>(null)}
  var subject by remember{mutableStateOf("")}
  var body by remember{mutableStateOf("")}
  var category by remember{mutableStateOf("help")}
  var pending by remember{mutableStateOf<app.pulse.protocol.AnuxeveSupportWrite?>(null)}
  var readFailed by remember{mutableStateOf(false)}
  var loadTarget by remember{mutableStateOf<String?>(null)}
  var confirmClose by remember{mutableStateOf(false)}
  val scope=rememberCoroutineScope()
  fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
  suspend fun load(id:String?){
   if(!current()||busy)return
   busy=true;error=null;readFailed=false;loadTarget=id
   try{
    val result=bound.anuxeveSupport(id)
    currentCoroutineContext().ensureActive()
    if(current())result.onSuccess{
     if(data?.ticket?.id!=it.ticket?.id){body="";pending=null}
     data=it
    }.onFailure{
     readFailed=true;error="Couldn't load support. Your draft is unchanged."
    }
   }finally{busy=false}
  }
  fun submit(action:String){
   if(busy||!current())return
   val draft=app.pulse.protocol.AnuxeveSupportWrite(action=action,ticketId=data?.ticket?.id?:"",subject=if(action=="create")subject.trim()else "",category=category,body=if(action=="close")""else body.trim())
   val input=pending?.takeIf{it.copy(clientId="")==draft}?:draft.copy(clientId=java.util.UUID.randomUUID().toString())
   pending=input;busy=true;error=null;readFailed=false
   scope.launch{
    try{val r=bound.anuxeveSupportWrite(input);currentCoroutineContext().ensureActive();if(current()){r.onSuccess{data=it;pending=null;body="";subject=""}.onFailure{error="Request not confirmed. Retry the same request."}}}finally{busy=false}
   }
  }
  LaunchedEffect(bound){load(null)}
  val shape = RoundedCornerShape(16.dp)
  if(current())Column(
   modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
   verticalArrangement=Arrangement.spacedBy(8.dp),
  ){
   Text("Support",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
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
   if(ticket==null){
    data?.tickets?.forEach{t->TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(t.id)}}){Text(t.subject+" · "+t.state)}}
    if(data!=null){
     listOf("help","issue","account","billing").chunked(2).forEach{pair->Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){pair.forEach{item->FilterChip(selected=category==item,onClick={category=item},label={Text(item.replaceFirstChar{it.uppercase()})},enabled=!busy,colors=profileBotanicalChipColors())}}}
     OutlinedTextField(value=subject,onValueChange={if(it.length<=120)subject=it},label={Text("Subject")},enabled=!busy,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     OutlinedTextField(value=body,onValueChange={if(it.length<=2000)body=it},label={Text("Details")},enabled=!busy,minLines=3,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     Button(enabled=!busy&&subject.isNotBlank()&&body.isNotBlank(),colors=actionColors,onClick={submit("create")}){Text("Submit request")}
    }
   }else{
    TextButton(enabled=!busy,colors=linkColors,onClick={scope.launch{load(null)}}){Text("Back to requests")}
    Text(ticket.subject,color=BotanicalChrome.text);Text(ticket.state+" · "+listOf("Standard","Elite priority","Legacy priority")[ticket.priority],color=BotanicalChrome.muted)
    data?.messages?.forEach{m->Text(if(m.role=="staff")"Support team" else "You",style=MaterialTheme.typography.labelMedium,color=BotanicalChrome.muted);Text(m.body,color=BotanicalChrome.text)}
    if(ticket.state=="open"){
     OutlinedTextField(value=body,onValueChange={if(it.length<=2000)body=it},label={Text("Reply")},enabled=!busy,colors=fieldColors,modifier=Modifier.fillMaxWidth())
     Button(enabled=!busy&&body.isNotBlank(),colors=actionColors,onClick={submit("reply")}){Text("Send reply")}
     TextButton(enabled=!busy,colors=linkColors,onClick={confirmClose=true}){Text("Close request",color=MaterialTheme.colorScheme.error)}
    }
   }
   if(busy){
    Row(horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically){
     CircularProgressIndicator(Modifier.size(18.dp),color=BotanicalChrome.accent,strokeWidth=2.dp)
     Text(if(data==null)"Loading support…" else "Updating support…",color=BotanicalChrome.muted)
    }
   }else{
    TextButton(colors=linkColors,onClick={scope.launch{load(if(readFailed)loadTarget else ticket?.id)}}){
     Text(if(readFailed)"Retry loading support" else "Refresh support")
    }
   }
  }
  if(confirmClose&&current())AlertDialog(
   onDismissRequest={confirmClose=false},containerColor=BotanicalChrome.sheet,
   titleContentColor=BotanicalChrome.text,textContentColor=BotanicalChrome.muted,
   title={Text("Close this request?")},text={Text("You will no longer be able to reply to this thread.")},
   confirmButton={TextButton(onClick={confirmClose=false;submit("close")}){Text("Close request",color=MaterialTheme.colorScheme.error)}},
   dismissButton={TextButton(onClick={confirmClose=false}){Text("Cancel",color=BotanicalChrome.accent)}},
  )
 }
}
