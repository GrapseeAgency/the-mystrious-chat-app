package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateTrendPage
import app.pulse.protocol.UpdateTrendRequest
import java.util.Locale
import java.util.UUID
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive

@Composable
internal fun UpdatesRisingTopics(reader:PulseRepository,onBack:()->Unit){
    val session=reader.attachmentSessionKey() ?: return
    var draft by remember(reader,session){mutableStateOf("")}
    var seed by remember(reader,session){mutableStateOf<UpdateTrendRequest?>(null)}
    var topic by remember(reader,session){mutableStateOf("")};var opened by remember(reader,session){mutableStateOf("")}
    var trail by remember(reader,session){mutableStateOf(listOf(""))};var revision by remember{mutableIntStateOf(0)}
    fun directory(){topic="";opened="";trail=listOf("")}
    fun leave(){when{opened.isNotEmpty()->opened="";topic.isNotEmpty()->directory();else->onBack()}}
    val request=seed?.copy(topic=topic,cursor=if(opened.isEmpty())trail.last() else "",openId=opened)
    // Only the signed data lease is replaced on refresh or search. Do not dispose the
    // Android dialog (and its active text input connection) for a new response.
    key(reader,session){
        var page by remember(request,revision){mutableStateOf<UpdateTrendPage?>(null)}
        var busy by remember(request,revision){mutableStateOf(request!=null)};var problem by remember(request,revision){mutableStateOf<String?>(null)}
        LaunchedEffect(request,revision){
            val submitted=request ?: return@LaunchedEffect
            val result=reader.reviewRisingUpdates(submitted)
            if(!isActive || reader.attachmentSessionKey()!=session)return@LaunchedEffect
            busy=false
            result.onSuccess{page=it}.onFailure{
                problem=when((it as? PulseApiException)?.status){
                    404->"This topic or update no longer qualifies for this view."
                    409->"This page expired. Start again from the first topic page."
                    429->"Too many topic requests. Wait a minute before trying again."
                    else->"Topics could not be checked. No saved copy is shown."
                }
            }
            if(page!=null){delay(60_000);page=null;problem="This view expired. Refresh to check current access."}
        }
        Dialog(onDismissRequest={leave()}){
            val focus=LocalFocusManager.current
            val keyboard=LocalSoftwareKeyboardController.current
            fun begin(){
                if(busy)return
                val q=UpdateTrendRequest(UUID.randomUUID().toString(),draft.trim().lowercase(Locale.ROOT))
                if(!q.valid())return
                focus.clearFocus();keyboard?.hide();topic="";opened="";trail=listOf("");seed=q
            }
            Surface(shape=UpdatesReaderPanelShape,modifier=Modifier.fillMaxWidth().fillMaxHeight(.88f)){
            val listState=key(topic,opened,trail.last()){rememberLazyListState()}
            LazyColumn(Modifier.fillMaxSize().padding(16.dp),state=listState,verticalArrangement=Arrangement.spacedBy(9.dp)){
                item{Text(if(opened.isNotEmpty())"Public update" else if(topic.isNotEmpty())page?.topics?.firstOrNull()?.label ?: "Public topic" else "Rising public topics",
                    style=MaterialTheme.typography.titleLarge)}
                item{TextButton(onClick={leave()}){Text(if(opened.isNotEmpty())"Back to topic posts" else if(topic.isNotEmpty())"Back to topics" else "Back to search")}}
                if(topic.isEmpty()){
                    item{Text("Topics with more public authors posting in the last six hours than usual. Only public updates you can see count. This is not a news ranking.",style=MaterialTheme.typography.bodyMedium)}
                    item{OutlinedTextField(value=draft,onValueChange={v->if(v.length<=30){seed=null;directory();draft=v}},
                        modifier=Modifier.fillMaxWidth(),singleLine=true,label={Text("Optional language tag")},placeholder={Text("e.g. en or sw-KE")},
                        keyboardOptions=KeyboardOptions(imeAction=ImeAction.Search),keyboardActions=KeyboardActions(onSearch={begin()}))}
                    item{Text("Leave blank for all languages. A tag matches posts marked with that primary language; your feed preferences won’t change.",style=MaterialTheme.typography.bodySmall)}
                    item{TextButton(enabled=!busy && UpdateTrendRequest.acceptsLanguage(draft.trim().lowercase(Locale.ROOT)),onClick={begin()}){Text("Show rising topics")}}
                }
                if(busy)item{LinearProgressIndicator(Modifier.fillMaxWidth())}
                problem?.let{v->item{Text(v,Modifier.semantics{liveRegion=LiveRegionMode.Polite})}}
                if(request!=null && !busy && (topic.isNotEmpty() || problem!=null))item{TextButton(onClick={revision++}){Text("Refresh this view")}}
                page?.let{p->
                    if(topic.isEmpty()){
                        if(p.topics.isEmpty())item{Text("No public topics meet the threshold for this language selection.")}
                        items(p.topics,key={it.topic}){t->TextButton(onClick={topic=t.topic;trail=listOf("");opened=""}){Text(t.label)}}
                    }else if(opened.isEmpty()){
                        if(p.items.isEmpty())item{Text("No older qualifying updates on this page.")}
                        items(p.items,key={it.id}){v->
                            UpdatesReaderResultRow(v.author.name,v.body.ifEmpty{"Media update"}) { opened=v.id }
                            HorizontalDivider()
                        }
                        p.next?.let{next->item{TextButton(onClick={trail=(trail+next).takeLast(32)}){Text("Older updates")}}}
                    }else p.items.singleOrNull()?.let{v->
                        item{Text(v.author.name,fontWeight=FontWeight.SemiBold)}
                        if(v.body.isNotEmpty())item{Text(v.body)}
                        if(v.media.isNotEmpty())item{ReaderMedia(reader,v.media)}
                    }
                }
                if(topic.isNotEmpty() && opened.isEmpty()){
                    if(trail.size>1)item{TextButton(onClick={trail=trail.dropLast(1)}){Text("Previous page")}}
                    if(trail.last().isNotEmpty())item{TextButton(onClick={trail=listOf("")}){Text("First topic page")}}
                }
            }
        }}
    }
}
