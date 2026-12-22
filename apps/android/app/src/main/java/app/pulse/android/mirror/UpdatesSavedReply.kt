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
import app.pulse.protocol.UpdateFollowedReplyTarget
import app.pulse.protocol.UpdateThreadHeader
import app.pulse.protocol.UpdateNote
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

private data class ViewedReply(val parent:UpdateThreadHeader,val reply:UpdateNote)

@Composable
internal fun UpdatesFocusedReplyView(reader:PulseRepository,target:UpdateSavedReplyTarget,close:()->Unit,all:()->Unit,followed:UpdateFollowedReplyTarget?=null){
    val session=reader.attachmentSessionKey() ?: return
    val isSaved=followed==null
    val back=if(isSaved || followed?.surface=="saved")"Back to Saved" else "Back to feed"
    var revision by remember(reader,session,target,followed){mutableIntStateOf(0)}
    key(reader,session,target,followed,revision){
        var proof by remember{mutableStateOf<ViewedReply?>(null)}
        var message by remember{mutableStateOf<String?>(null)};var busy by remember{mutableStateOf(true)}
        LaunchedEffect(Unit){
            val value=if(followed==null)reader.readSavedReplyContext(target).map{ViewedReply(it.parent,it.reply)}
            else reader.readFollowedReplyContext(followed).map{ViewedReply(it.parent,it.reply)}
            if(!isActive || reader.attachmentSessionKey()!=session)return@LaunchedEffect
            busy=false;value.onSuccess{proof=it}.onFailure{
                message=if((it as? PulseApiException)?.status==404)if(isSaved)"This reply is no longer saved or its conversation is unavailable." else "This followed reply is no longer available."
                else "Could not confirm this conversation. No previous copy is shown."
            }
            if(proof!=null){delay(60_000);proof=null;message="This view expired. Check its current access."}
        }
        AlertDialog(onDismissRequest=close,title={Text(if(isSaved)"Saved conversation" else "Followed reply")},text={
            LazyColumn(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)){
                if(busy)item{LinearProgressIndicator(Modifier.fillMaxWidth())}
                message?.let{v->item{Text(v)}}
                proof?.let{c->
                    item{Text("In reply to "+c.parent.author.name,fontWeight=FontWeight.SemiBold)
                        if(c.parent.body.isNotEmpty())MirrorEmojiText(c.parent.body+if(c.parent.hasMore)"…" else "",style=MaterialTheme.typography.bodySmall);HorizontalDivider()}
                    item{Text(if(isSaved)"Saved reply" else "From someone you follow",style=MaterialTheme.typography.labelSmall);Text(c.reply.author.name,fontWeight=FontWeight.SemiBold)
                        if(c.reply.body.isNotEmpty())MirrorEmojiText(c.reply.body)}
                    if(c.reply.media.isNotEmpty())item{ReaderMedia(reader,c.reply.media)}
                    item{TextButton(onClick=all){Text("All replies")}}
                }
            }
        },dismissButton={TextButton(onClick=close){Text(back)}},confirmButton={TextButton(enabled=!busy,onClick={revision++}){Text("Refresh")}})
    }
}
