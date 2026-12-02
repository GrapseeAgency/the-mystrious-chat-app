package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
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
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveMembership
import kotlinx.coroutines.delay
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
  if(own&&error)TextButton(onClick={retry++}){Text("Membership unavailable · Retry")}
  return
 }
 if(!own&&value.badge=="none")return
 Column(modifier.fillMaxWidth().border(1.dp,MirrorArt.Text.copy(alpha=.12f),RoundedCornerShape(16.dp)).padding(12.dp),verticalArrangement=Arrangement.spacedBy(10.dp)){
  if(own)Text("Membership · "+value.tier.replaceFirstChar{it.uppercase()},style=MaterialTheme.typography.titleMedium,color=MirrorArt.Text)
  if(value.badge!="none")Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
   MembershipGlyph(value.badge)
   Text(when(value.badge){"premium"->"Premium Verified";"community"->"Community Verified";else->"Standard Verified"},color=MirrorArt.Text)
  }
  if(own){
   Text("Daily upload allowance",color=MirrorArt.Text,style=MaterialTheme.typography.titleSmall)
   quota?.let{q->
    Text(String.format(java.util.Locale.US,"%.1f MB uploaded today",q.usedBytes/1000000.0)+if(q.limitBytes!=null)" of 100 MB" else " · Basic cap does not apply",color=MirrorArt.TextSoft)
    if(q.limitBytes!=null)LinearProgressIndicator(progress={(q.usedBytes/100000000f).coerceIn(0f,1f)},modifier=Modifier.fillMaxWidth())
    Text("Resets at midnight UTC. Per-file size limits still apply.",color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
   }?:TextButton(onClick={retry++}){Text("Upload allowance unavailable · Refresh")}
   if(value.tier=="elite"||value.tier=="legacy")key(viewer,epoch){AnuxeveAnalyticsPanel(bound,viewer)}
   Text("Verification status",style=MaterialTheme.typography.titleSmall,color=MirrorArt.Text)
   listOf("Premium subscription or Legacy invitation" to value.verification.premium,"Community recognition" to value.verification.community,"Identity confirmation" to value.verification.standard).forEach{(label,active)->
    Text(label+" · "+if(active)"Confirmed" else "Not verified",color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
   }
   Text("Collectibles",style=MaterialTheme.typography.titleSmall,color=MirrorArt.Text)
   val p=value.ownProgress
   if(value.collectibles.isEmpty())Text("No collectibles earned yet.",color=MirrorArt.TextSoft)
   value.collectibles.forEach{Text(if(it.kind=="connections-100")"✦ 100 Connections" else "✦ Six-month loyalty",color=MirrorArt.Text)}
   if(p!=null){
    Text("Connections: ${p.connections}/100",color=MirrorArt.TextSoft)
    LinearProgressIndicator(progress={p.connections/100f},modifier=Modifier.fillMaxWidth())
    Text("Loyalty milestone: "+p.loyaltyTarget.take(10),color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
    Text(if(p.communityAccountAge30Days)"30-day account milestone reached; community approval is separate." else "Community verification requires a separate review.",color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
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
 Text("Personal analytics",style=MaterialTheme.typography.titleSmall,color=MirrorArt.Text)
 Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
  listOf(7,30).forEach{period->FilterChip(selected=days==period,onClick={data=null;days=period},label={Text("$period days")})}
 }
 val receipt=data
 if(receipt!=null&&receipt.days==days&&receipt.ownerId==owner){
  val m=receipt.metrics
  listOf("Messages sent" to m.sent,"Messages received" to m.received,"Messages with confirmed reads" to m.confirmedReads,"Active stories" to m.activeStories,"Visible story receipts" to m.visibleStoryReceipts,"Current connections" to m.connections).forEach{(label,count)->
   Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){Text(label,color=MirrorArt.TextSoft,modifier=Modifier.weight(1f));Text(count.toString(),color=MirrorArt.Text)}
  }
  Text("Retained messages and current privacy permissions only. Stories and connections reflect current activity.",style=MaterialTheme.typography.bodySmall,color=MirrorArt.TextSoft)
 }else if(failed)TextButton(onClick={retry++}){Text("Analytics unavailable · Retry")}else CircularProgressIndicator(Modifier.size(20.dp))
}
