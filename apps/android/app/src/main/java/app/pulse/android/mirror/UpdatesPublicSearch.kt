package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateSearchPage
import app.pulse.protocol.UpdateSearchRequest
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.util.UUID

/** Ephemeral search. Typing and expiration never send a request. */
@Composable
internal fun UpdatesPublicSearch(reader:PulseRepository,onClose:()->Unit) {
    val scope=rememberCoroutineScope()
    var showingTopics by remember(reader){mutableStateOf(false)}
    var draft by remember{mutableStateOf("")};var submitted by remember{mutableStateOf<UpdateSearchRequest?>(null)}
    var trail by remember{mutableStateOf(emptyList<String>())};var opened by remember{mutableStateOf("")}
    var page by remember{mutableStateOf<UpdateSearchPage?>(null)};var error by remember{mutableStateOf<String?>(null)}
    var busy by remember{mutableStateOf(false)};var generation by remember{mutableLongStateOf(0L)};var job by remember{mutableStateOf<Job?>(null)}
    fun clear(){generation++;job?.cancel();busy=false;page=null;submitted=null;trail=emptyList();opened="";error=null}
    fun fetch(seed:UpdateSearchRequest,path:List<String>,id:String=""){
        generation++;val ticket=generation;job?.cancel();busy=true;page=null;error=null;submitted=seed;trail=path;opened=id
        val request=seed.copy(cursor=if(id.isEmpty())path.lastOrNull().orEmpty() else "",openId=id)
        job=scope.launch{
            val result=reader.searchPublicUpdates(request)
            if(ticket!=generation || reader.attachmentSessionKey()==null)return@launch
            busy=false;result.onSuccess{page=it}.onFailure{problem->
                error=when((problem as? PulseApiException)?.status){
                    404->"This update is no longer in this search."
                    409->"This search page expired. Start a new search."
                    429->"Too many searches. Wait a minute and try again."
                    else->"Search is unavailable. No saved copy is shown."
                }
            }
        }
    }
    if(showingTopics){UpdatesRisingTopics(reader,onBack={showingTopics=false});return}
    LaunchedEffect(page,generation){
        if(page==null)return@LaunchedEffect
        delay(60_000);page=null;error="This view has expired. Refresh to recheck access."
    }
    Dialog(onDismissRequest=onClose){
        // Use the dialog's focus owner / keyboard, not the feed Activity's controller.
        val focus=LocalFocusManager.current
        val keyboard=LocalSoftwareKeyboardController.current
        fun dismissInput(){focus.clearFocus();keyboard?.hide()}
        fun start(){
            val request=UpdateSearchRequest(draft.trim(),UUID.randomUUID().toString())
            if(!request.valid())return
            dismissInput();fetch(request,emptyList())
        }
        Surface(shape=UpdatesReaderPanelShape,modifier=Modifier.fillMaxWidth().fillMaxHeight(.88f)){
        Column(Modifier.fillMaxSize().padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
            Text("Search public updates",style=MaterialTheme.typography.titleLarge)
            OutlinedTextField(value=draft,onValueChange={value->
                if(value.codePointCount(0,value.length)<=100){clear();draft=value}
            },label={Text("Words or a phrase")},singleLine=true,modifier=Modifier.fillMaxWidth(),
                keyboardOptions=KeyboardOptions(imeAction=ImeAction.Search),keyboardActions=KeyboardActions(onSearch={start()}))
            Row{TextButton(enabled=draft.trim().let{it.codePointCount(0,it.length) in 2..100} && !busy,onClick={start()}){Text("Search")}
                Spacer(Modifier.weight(1f));TextButton(onClick=onClose){Text("Done")}}
            if(busy)LinearProgressIndicator(modifier=Modifier.fillMaxWidth())
            error?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
            val intent=submitted
            if(intent==null){TextButton(onClick={dismissInput();clear();showingTopics=true}){Text("Browse rising public topics")};Text("Find public posts and quotes from the past 90 days. Your searches aren’t saved here.",style=MaterialTheme.typography.bodyMedium)}
            else if(opened.isNotEmpty()){
                TextButton(onClick={fetch(intent,trail)}){Text("Back to results")}
                val note=page?.items?.singleOrNull()
                if(note!=null){LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(10.dp)){item{Text(note.author.name,fontWeight=FontWeight.SemiBold)}
                    if(note.body.isNotEmpty())item{Text(note.body)}
                    if(note.media.isNotEmpty())item{ReaderMedia(reader,note.media)}
                    note.original?.let{o->item{Text("Quoted · "+o.author.name,fontWeight=FontWeight.SemiBold);Text(o.body)}}
                    if(note.originalUnavailable)item{Text("Original update unavailable.",style=MaterialTheme.typography.bodySmall)}
                }}
                if(!busy && note==null)TextButton(onClick={fetch(intent,trail,opened)}){Text("Check again")}
            }else{
                val rows=page
                if(rows!=null && rows.items.isEmpty())Text("No matching public updates.")
                LazyColumn(Modifier.weight(1f)){items(rows?.items.orEmpty(),key={it.id}){note->
                    UpdatesReaderResultRow(note.author.name,note.body.ifEmpty{if(note.kind=="quote")"Quoted update" else "Media update"}) {
                        fetch(intent,trail,note.id)
                    }
                    HorizontalDivider()
                }}
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
                    if(trail.isNotEmpty())TextButton(enabled=!busy,onClick={fetch(intent,trail.dropLast(1))}){Text("Previous")}
                    TextButton(enabled=!busy,onClick={fetch(intent,trail)}){Text("Refresh")}
                    rows?.next?.let{next->TextButton(enabled=!busy,onClick={fetch(intent,trail+next)}){Text("Next")}}
                }
            }
        }
    }}
}
