package app.pulse.android.mirror

import android.text.BidiFormatter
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
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import app.pulse.android.R
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateSearchPage
import app.pulse.protocol.UpdateSearchRequest
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.util.UUID

/** Ephemeral search. Typing and expiration never send a request. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun UpdatesPublicSearch(reader:PulseRepository,onClose:()->Unit) {
    val scope=rememberCoroutineScope()
    var showingTopics by remember(reader){mutableStateOf(false)}
    var draft by remember{mutableStateOf("")};var submitted by remember{mutableStateOf<UpdateSearchRequest?>(null)}
    var trail by remember{mutableStateOf(emptyList<String>())};var opened by remember{mutableStateOf("")}
    var page by remember{mutableStateOf<UpdateSearchPage?>(null)};var error by remember{mutableStateOf<Int?>(null)}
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
                    404->R.string.updates_public_search_error_missing
                    409->R.string.updates_public_search_error_page_expired
                    429->R.string.updates_public_search_error_throttled
                    else->R.string.updates_public_search_error_unavailable
                }
            }
        }
    }
    if(showingTopics){UpdatesRisingTopics(reader,onBack={showingTopics=false});return}
    LaunchedEffect(page,generation){
        if(page==null)return@LaunchedEffect
        delay(60_000);page=null;error=R.string.updates_public_search_error_lease_expired
    }
    Dialog(onDismissRequest=onClose){
        // Use the dialog's focus owner / keyboard, not the feed Activity's controller.
        val focus=LocalFocusManager.current
        val keyboard=LocalSoftwareKeyboardController.current
        val bidi=BidiFormatter.getInstance(LocalLayoutDirection.current == LayoutDirection.Rtl)
        fun dismissInput(){focus.clearFocus();keyboard?.hide()}
        fun start(){
            val request=UpdateSearchRequest(draft.trim(),UUID.randomUUID().toString())
            if(!request.valid())return
            dismissInput();fetch(request,emptyList())
        }
        Surface(shape=UpdatesReaderPanelShape,modifier=Modifier.fillMaxWidth().fillMaxHeight(.88f)){
        Column(Modifier.fillMaxSize().padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
            Text(stringResource(R.string.updates_public_search_title),style=MaterialTheme.typography.titleLarge)
            OutlinedTextField(value=draft,onValueChange={value->
                if(value.codePointCount(0,value.length)<=100){clear();draft=value}
            },label={Text(stringResource(R.string.updates_public_search_query_hint))},singleLine=true,modifier=Modifier.fillMaxWidth(),
                keyboardOptions=KeyboardOptions(imeAction=ImeAction.Search),keyboardActions=KeyboardActions(onSearch={start()}))
            FlowRow(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalArrangement=Arrangement.spacedBy(4.dp)){
                TextButton(enabled=draft.trim().let{it.codePointCount(0,it.length) in 2..100} && !busy,onClick={start()}){Text(stringResource(R.string.updates_public_search_submit))}
                TextButton(onClick=onClose){Text(stringResource(R.string.updates_public_search_done))}
            }
            if(busy)LinearProgressIndicator(modifier=Modifier.fillMaxWidth())
            error?.let{Text(stringResource(it),style=MaterialTheme.typography.bodySmall)}
            val intent=submitted
            if(intent==null){TextButton(onClick={dismissInput();clear();showingTopics=true}){Text(stringResource(R.string.updates_public_search_browse_topics))};Text(stringResource(R.string.updates_public_search_intro),style=MaterialTheme.typography.bodyMedium)}
            else if(opened.isNotEmpty()){
                TextButton(onClick={fetch(intent,trail)}){Text(stringResource(R.string.updates_public_search_back_to_results))}
                val note=page?.items?.singleOrNull()
                if(note!=null){LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(10.dp)){item{Text(note.author.name,fontWeight=FontWeight.SemiBold)}
                    if(note.body.isNotEmpty())item{Text(note.body)}
                    if(note.media.isNotEmpty())item{ReaderMedia(reader,note.media)}
                    note.original?.let{o->item{Text(stringResource(R.string.updates_public_search_quoted_by,bidi.unicodeWrap(o.author.name)),fontWeight=FontWeight.SemiBold);Text(o.body)}}
                    if(note.originalUnavailable)item{Text(stringResource(R.string.updates_public_search_original_unavailable),style=MaterialTheme.typography.bodySmall)}
                }}
                if(!busy && note==null)TextButton(onClick={fetch(intent,trail,opened)}){Text(stringResource(R.string.updates_public_search_check_again))}
            }else{
                val rows=page
                if(rows!=null && rows.items.isEmpty())Text(stringResource(R.string.updates_public_search_empty))
                LazyColumn(Modifier.weight(1f)){items(rows?.items.orEmpty(),key={it.id}){note->
                    UpdatesReaderResultRow(note.author.name,note.body.ifEmpty{if(note.kind=="quote")stringResource(R.string.updates_public_search_quote_fallback) else stringResource(R.string.updates_public_search_media_fallback)}) {
                        fetch(intent,trail,note.id)
                    }
                    HorizontalDivider()
                }}
                FlowRow(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalArrangement=Arrangement.spacedBy(4.dp)){
                    if(trail.isNotEmpty())TextButton(enabled=!busy,onClick={fetch(intent,trail.dropLast(1))}){Text(stringResource(R.string.updates_public_search_previous))}
                    TextButton(enabled=!busy,onClick={fetch(intent,trail)}){Text(stringResource(R.string.updates_public_search_refresh))}
                    rows?.next?.let{next->TextButton(enabled=!busy,onClick={fetch(intent,trail+next)}){Text(stringResource(R.string.updates_public_search_next))}}
                }
            }
        }
    }}
}
