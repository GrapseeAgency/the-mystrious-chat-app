package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.Conversation
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveConnectionsDto
import kotlinx.coroutines.*

@Composable
internal fun MirrorNotifications(repository:PulseRepository,owner:String,conversations:List<Conversation>,onOpenRoom:(String)->Unit,onOpenProfile:(String)->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
    var page by remember(bound,epoch){mutableStateOf<AnuxeveConnectionsDto?>(null)}
    var after by remember(bound,epoch){mutableStateOf("")}
    var loading by remember(bound,epoch){mutableStateOf(true)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,epoch){mutableStateOf<String?>(null)}
    var busy by remember(bound,epoch){mutableStateOf(false)}
    var retry by remember(bound,epoch){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
    LaunchedEffect(bound,epoch,after,retry,busy){
        if(busy)return@LaunchedEffect
        while(current()){
            val result=bound.anuxeveIncomingSparks(after)
            currentCoroutineContext().ensureActive()
            if(!current())return@LaunchedEffect
            result.fold(onSuccess={page=it;error=null},onFailure={page=null;error=it.message?:"Could not load Spark requests."})
            loading=false
            delay(15000)
        }
    }
    val unread=conversations.filter{!it.isSelf&&(it.unreadCount>0||it.myManualUnread)}
    LazyColumn(Modifier.fillMaxSize().statusBarsPadding().background(SubPageInk.Page),
        contentPadding=PaddingValues(start=16.dp,end=16.dp,top=20.dp,bottom=100.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
        item{Text("Notifications",style=MaterialTheme.typography.headlineMedium,color=MirrorArt.Text);Text("Unread conversations and pending requests",color=MirrorArt.TextSoft)}
        item{Text("Unread conversations",style=MaterialTheme.typography.titleMedium,color=MirrorArt.Text)}
        if(unread.isEmpty())item{Text("You’re caught up.",color=MirrorArt.TextSoft)}
        items(unread,key={"room:"+it.id}){room->
            OutlinedButton(onClick={if(current())onOpenRoom(room.id)},modifier=Modifier.fillMaxWidth()){
                Column(Modifier.weight(1f)){Text(room.title);Text((if(room.unreadCount>0)"${room.unreadCount} unread" else "Marked unread")+(if(room.isArchived)" · Archived" else ""),style=MaterialTheme.typography.bodySmall)}
                Text("Open")
            }
        }
        item{Text("Spark requests",style=MaterialTheme.typography.titleMedium,color=MirrorArt.Text)}
        if(loading)item{CircularProgressIndicator()}
        if(error!=null)item{Text(error.orEmpty(),color=MirrorArt.TextSoft);TextButton(onClick={retry++}){Text("Retry")}}
        if(!loading&&error==null&&page?.connections.isNullOrEmpty())item{Text(if(page==null)"Spark requests are unavailable on this server." else "No pending requests on this page.",color=MirrorArt.TextSoft)}
        items(page?.connections.orEmpty(),key={"spark:"+it.peerId}){entry->
            Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(4.dp)){
                TextButton(onClick={if(current())onOpenProfile(entry.peerId)}){Text(entry.name)}
                entry.username?.let{Text("@"+it,color=MirrorArt.TextSoft)}
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    listOf("accept" to "Accept Spark","decline" to "Decline").forEach{(action,label)->
                        OutlinedButton(enabled=!busy,onClick={
                            if(!current()||busy)return@OutlinedButton
                            busy=true;actionError=null
                            scope.launch{
                                try{
                                    val result=bound.anuxeveChange(entry.peerId,action,entry.revision)
                                    currentCoroutineContext().ensureActive()
                                    if(!current())return@launch
                                    result.fold(onSuccess={page=page?.copy(connections=page!!.connections.filterNot{it.peerId==entry.peerId})},onFailure={actionError=it.message})
                                }finally{busy=false}
                            }
                        }){Text(label)}
                    }
                }
                HorizontalDivider()
            }
        }
        item{
            if(actionError!=null)Text(actionError.orEmpty(),color=MaterialTheme.colorScheme.error)
            Row{
                if(after.isNotEmpty())TextButton(enabled=!busy,onClick={page=null;loading=true;after=""}){Text("First page")}
                page?.nextCursor?.let{cursor->TextButton(enabled=!busy,onClick={page=null;loading=true;after=cursor}){Text("Next page")}}
            }
        }
    }
}
