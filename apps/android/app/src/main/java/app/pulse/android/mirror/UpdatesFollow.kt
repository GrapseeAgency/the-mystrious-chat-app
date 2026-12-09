package app.pulse.android.mirror

import androidx.compose.foundation.layout.Column
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.text.font.FontWeight
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateFollowCard
import app.pulse.protocol.UpdateFollowTarget
import kotlinx.coroutines.launch

@Composable
internal fun UpdatesFollowDialog(reader:PulseRepository,target:UpdateFollowTarget,onClose:(Boolean)->Unit){
    val scope=rememberCoroutineScope()
    var card by remember(reader,target){mutableStateOf<UpdateFollowCard?>(null)}
    var busy by remember{mutableStateOf(false)};var refresh by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf<String?>(null)}
    fun load(){
        if(busy)return
        busy=true;card=null;message=null
        scope.launch{
            val r=reader.readUpdateFollow(target)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            r.onSuccess{card=it}.onFailure{e->
                if((e as? PulseApiException)?.status in setOf(401,403,404,410))refresh=true
                message="These following options are unavailable. Check the current update."
            }
        }
    }
    fun apply(){
        val original=card?:return
        if(busy)return
        busy=true;refresh=true;message=null
        scope.launch{
            val r=reader.writeUpdateFollow(target,original.review,!original.review.enabled)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            r.onSuccess{confirmed->card=original.copy(review=confirmed);message=if(confirmed.enabled)"Following in Updates." else "No longer following in Updates."}
                .onFailure{e->card=null;message=if((e as? PulseApiException)?.status==409)"This changed elsewhere. Review the current state before trying again." else "The change wasn’t confirmed. Review the current state."}
        }
    }
    LaunchedEffect(reader,target){load()}
    AlertDialog(onDismissRequest={if(!busy)onClose(refresh)},title={Text("Following in Updates")},text={
        Column{
            card?.let{c->Text(c.author.name.ifBlank{c.author.username.orEmpty().ifBlank{"Updates author"}},fontWeight=FontWeight.Bold)
                Text(if(target.role=="reposter")"Shared this repost." else "Author of this update.")
                Text(if(c.review.enabled)"You follow this account in Updates." else "You don’t follow this account in Updates.")}
            Text("This only changes your Following feed and recommendations. It doesn’t send a Spark or Flare or unlock private posts.")
            if(busy)LinearProgressIndicator();message?.let{Text(it)}
        }
    },dismissButton={TextButton(enabled=!busy,onClick={onClose(refresh)}){Text("Done")}},confirmButton={
        if(card==null)TextButton(enabled=!busy,onClick={load()}){Text("Review current state")}
        else TextButton(enabled=!busy,onClick={apply()}){Text(if(card?.review?.enabled==true)"Unfollow in Updates" else "Follow in Updates")}
    })
}
