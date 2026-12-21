package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateFollowCard
import app.pulse.protocol.UpdateFollowTarget
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

private enum class FollowWork { Idle, Reading, Writing }

@Composable
internal fun UpdatesFollowDialog(reader:PulseRepository,target:UpdateFollowTarget,onClose:(Boolean)->Unit){
    val owner=reader.attachmentSessionKey()
    key(reader,target,owner){FollowForCurrentAuthor(reader,target,owner,onClose)}
}

@Composable
private fun FollowForCurrentAuthor(reader:PulseRepository,target:UpdateFollowTarget,owner:String?,onClose:(Boolean)->Unit){
    val scope=rememberCoroutineScope()
    var card by remember{mutableStateOf<UpdateFollowCard?>(null)}
    var work by remember{mutableStateOf(FollowWork.Idle)}
    val busy=work!=FollowWork.Idle
    var refresh by remember{mutableStateOf(false)}
    var left by remember{mutableStateOf(false)}
    fun close(){if(!left && work!=FollowWork.Writing){left=true;onClose(refresh)}}
    var message by remember{mutableStateOf<String?>(null)}
    fun load(){
        if(left || work!=FollowWork.Idle)return
        if(owner==null || reader.attachmentSessionKey()!=owner){card=null;message="These following options are unavailable. Check the current update.";return}
        work=FollowWork.Reading;card=null;message=null
        scope.launch{
            val r=reader.readUpdateFollow(target)
            if(!isActive || left)return@launch
            work=FollowWork.Idle
            if(reader.attachmentSessionKey()!=owner){card=null;message="These following options are unavailable. Check the current update.";return@launch}
            r.onSuccess{card=it}.onFailure{e->
                if((e as? PulseApiException)?.status in setOf(401,403,404,410))refresh=true
                message="These following options are unavailable. Check the current update."
            }
        }
    }
    fun apply(){
        val original=card?:return
        if(left || work!=FollowWork.Idle || owner==null || reader.attachmentSessionKey()!=owner)return
        work=FollowWork.Writing;refresh=true;message=null
        scope.launch{
            val r=reader.writeUpdateFollow(target,original.review,!original.review.enabled)
            if(!isActive || left)return@launch
            work=FollowWork.Idle
            if(reader.attachmentSessionKey()!=owner){card=null;message="The change wasn’t confirmed. Review the current state.";return@launch}
            r.onSuccess{confirmed->card=original.copy(review=confirmed);message=if(confirmed.enabled)"Following in Updates." else "No longer following in Updates."}
                .onFailure{e->card=null;message=if((e as? PulseApiException)?.status==409)"This changed elsewhere. Review the current state before trying again." else "The change wasn’t confirmed. Review the current state."}
        }
    }
    LaunchedEffect(Unit){load()}
    AlertDialog(onDismissRequest={close()},title={Text("Following in Updates")},text={
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
            card?.let{c->
                Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(2.dp)){
                    Text(c.author.name.ifBlank{c.author.username.orEmpty().ifBlank{"Updates author"}},fontWeight=FontWeight.SemiBold,style=MaterialTheme.typography.titleMedium)
                    Text(if(target.role=="reposter")"Shared this repost." else "Author of this update.",style=MaterialTheme.typography.bodySmall)
                }
                Text(if(c.review.enabled)"You follow this account in Updates." else "You don’t follow this account in Updates.")
            }
            Text("This only changes your Following feed and recommendations. It doesn’t send a Spark or Flare or unlock private posts.",style=MaterialTheme.typography.bodySmall)
            if(busy)LinearProgressIndicator();message?.let{Text(it)}
        }
    },dismissButton={TextButton(enabled=work!=FollowWork.Writing,onClick={close()}){Text("Done")}},confirmButton={
        if(card==null)TextButton(enabled=!busy,onClick={load()}){Text("Review current state")}
        else TextButton(enabled=!busy,onClick={apply()}){Text(if(card?.review?.enabled==true)"Unfollow in Updates" else "Follow in Updates")}
    })
}
