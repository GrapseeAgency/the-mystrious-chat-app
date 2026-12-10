package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateSavedReplyContext
import app.pulse.protocol.UpdateSavedReplyTarget
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

@Composable
internal fun ReplyLibraryControl(reader:PulseRepository,target:UpdateSavedReplyTarget,saved:Boolean,onSettled:(String)->Unit){
    val session=reader.attachmentSessionKey() ?: return
    if(!target.valid())return
    key(reader,session,target,saved){
        val scope=rememberCoroutineScope()
        var ask by remember{mutableStateOf(false)};var sending by remember{mutableStateOf(false)}
        fun submit(){
            if(sending || reader.attachmentSessionKey()!=session)return
            ask=false;sending=true
            scope.launch{
                val answer=reader.setSavedDiscussionReply(target,!saved)
                if(!isActive || reader.attachmentSessionKey()!=session)return@launch
                sending=false
                onSettled(answer.fold({if(saved)"Reply removed from Saved." else "Reply saved privately."},{
                    if((it as? PulseApiException)?.status==404)"This reply is no longer available in this discussion."
                    else "The save change was not confirmed. Rechecking the discussion."
                }))
            }
        }
        TextButton(enabled=!sending,onClick={if(saved)ask=true else submit()}){Text(if(sending)"Checking…" else if(saved)"Remove saved reply" else "Save reply privately")}
        if(ask)AlertDialog(onDismissRequest={ask=false},title={Text("Remove this saved reply?")},text={Text("This only removes your private bookmark, not the reply.")},
            dismissButton={TextButton(onClick={ask=false}){Text("Keep saved")}},confirmButton={TextButton(onClick={submit()}){Text("Remove from Saved")}})
    }
}

@Composable
internal fun UpdatesSavedReplyView(reader:PulseRepository,target:UpdateSavedReplyTarget,close:()->Unit,all:()->Unit){
    val session=reader.attachmentSessionKey() ?: return
    var revision by remember(reader,session,target){mutableIntStateOf(0)}
    key(reader,session,target,revision){
        var proof by remember{mutableStateOf<UpdateSavedReplyContext?>(null)}
        var message by remember{mutableStateOf<String?>(null)};var busy by remember{mutableStateOf(true)}
        LaunchedEffect(Unit){
            val value=reader.readSavedReplyContext(target)
            if(!isActive || reader.attachmentSessionKey()!=session)return@LaunchedEffect
            busy=false;value.onSuccess{proof=it}.onFailure{
                message=if((it as? PulseApiException)?.status==404)"This reply is no longer saved or its conversation is unavailable."
                else "Could not confirm this saved conversation. No previous copy is shown."
            }
            if(proof!=null){delay(60_000);proof=null;message="This view expired. Check its current access."}
        }
        AlertDialog(onDismissRequest=close,title={Text("Saved conversation")},text={
            LazyColumn(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)){
                if(busy)item{LinearProgressIndicator(Modifier.fillMaxWidth())}
                message?.let{v->item{Text(v)}}
                proof?.let{c->
                    item{Text("In reply to "+c.parent.author.name,fontWeight=FontWeight.SemiBold)
                        if(c.parent.body.isNotEmpty())Text(c.parent.body+if(c.parent.hasMore)"…" else "",style=MaterialTheme.typography.bodySmall);HorizontalDivider()}
                    item{Text("Saved reply",style=MaterialTheme.typography.labelSmall);Text(c.reply.author.name,fontWeight=FontWeight.SemiBold)
                        if(c.reply.body.isNotEmpty())Text(c.reply.body)}
                    if(c.reply.media.isNotEmpty())item{ReaderMedia(reader,c.reply.media)}
                    item{TextButton(onClick=all){Text("All replies")}}
                }
            }
        },dismissButton={TextButton(onClick=close){Text("Back to Saved")}},confirmButton={TextButton(enabled=!busy,onClick={revision++}){Text("Refresh")}})
    }
}
