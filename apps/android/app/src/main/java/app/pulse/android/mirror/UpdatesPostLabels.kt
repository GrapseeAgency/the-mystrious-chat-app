package app.pulse.android.mirror

import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateTopic
import java.util.Locale
import kotlinx.coroutines.isActive

private val postTag=Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}")

/** This changes only unsent author metadata. Never initialize it from location, UI locale or viewer interests. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun UpdatesPostLabels(reader:PulseRepository,initialLanguage:String?,initialTopics:List<String>,
                               cancel:()->Unit,apply:(String?,List<String>)->Unit){
    val owner=remember(reader){reader.attachmentSessionKey()}
    if(owner==null || reader.attachmentSessionKey()!=owner){
        LaunchedEffect(reader,owner){cancel()}
        return
    }
    var tag by remember(reader,owner){mutableStateOf(initialLanguage?.takeIf{it.isNotBlank()})}
    var selected by remember(reader,owner){mutableStateOf(initialTopics.distinct())}
    var query by remember(reader,owner){mutableStateOf("")}
    var catalog by remember(reader,owner){mutableStateOf<List<UpdateTopic>?>(null)}
    var unavailable by remember(reader,owner){mutableStateOf(false)}
    var retry by remember(reader,owner){mutableIntStateOf(0)}
    LaunchedEffect(reader,owner,retry){
        catalog=null;unavailable=false
        val result=reader.readUpdatePostTopics()
        if(isActive && reader.attachmentSessionKey()==owner){catalog=result.getOrNull();unavailable=result.isFailure}
    }
    val display=Locale.getDefault()
    val languages=remember(display){Locale.getISOLanguages().filter{postTag.matches(it)}.map{it to Locale.forLanguageTag(it).getDisplayLanguage(display)}}
    val suggestions=remember(query,languages){
        val q=query.trim().lowercase(Locale.ROOT)
        if(q.isEmpty())emptyList() else buildList<String>{
            if(postTag.matches(q) && languages.any{it.first==q.substringBefore('-')})add(q)
            languages.filter{it.first.startsWith(q) || it.second.contains(q,ignoreCase=true)}.forEach{if(size<6 && it.first !in this)add(it.first)}
        }
    }
    val known=catalog?.associateBy{it.id}
    val eligible=labelsFit(selected,initialTopics,known)
    val dismiss by rememberUpdatedState(cancel)
    var closed by remember(reader,owner){mutableStateOf(false)}
    fun finish(applyChoices:Boolean){
        if(closed)return
        if(!applyChoices){closed=true;dismiss();return}
        val currentCatalog=catalog?.associateBy{it.id}
        if(reader.attachmentSessionKey()==owner && labelsFit(selected,initialTopics,currentCatalog)){
            closed=true
            apply(tag,selected)
        }
    }
    Dialog(onDismissRequest={finish(false)},
        properties=DialogProperties(usePlatformDefaultWidth=false,decorFitsSystemWindows=false)){
        BoxWithConstraints(
            Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime))
                .padding(horizontal=12.dp,vertical=8.dp),
            contentAlignment=Alignment.BottomCenter,
        ){
            val closeNow by rememberUpdatedState({finish(false)})
            Box(Modifier.matchParentSize().pointerInput(Unit){detectTapGestures(onTap={closeNow()})})
            val focus=LocalFocusManager.current
            val keyboard=LocalSoftwareKeyboardController.current
            val type=LocalDensity.current.fontScale
            // When the keyboard leaves very little room, put even the footer into the one scroller.
            val pinned=maxHeight >= if(type>1.3f)300.dp else 230.dp
            fun chooseLanguage(value:String?){
                tag=value;query="";focus.clearFocus();keyboard?.hide()
            }
            Surface(
                modifier=Modifier.widthIn(max=440.dp).fillMaxWidth().heightIn(max=maxHeight.coerceAtMost(570.dp))
                    .semantics{paneTitle="Post labels"}
                    .pointerInput(Unit){awaitPointerEventScope{while(true)awaitPointerEvent()}},
                shape=RoundedCornerShape(24.dp),color=MaterialTheme.colorScheme.surface,
            ){
                val actions:@Composable ()->Unit = {
                    PostLabelActions(eligible && !closed,onCancel={finish(false)},onApply={finish(true)})
                }
                Column(Modifier.fillMaxWidth()){
                    LazyColumn(
                        Modifier.fillMaxWidth().weight(1f,fill=false),
                        contentPadding=PaddingValues(start=16.dp,end=16.dp,top=16.dp,bottom=8.dp),
                        verticalArrangement=Arrangement.spacedBy(10.dp),
                    ){
                        item("intro"){
                            Column(verticalArrangement=Arrangement.spacedBy(4.dp)){
                                Text("Post labels",style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.SemiBold,
                                    modifier=Modifier.semantics{heading()})
                                Text("Optional. Label what you wrote, not what you want to read.",style=MaterialTheme.typography.bodySmall,
                                    color=MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                        item("language"){
                            Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                                Text("Language",style=MaterialTheme.typography.titleSmall,modifier=Modifier.semantics{heading()})
                                val chosen=tag
                                if(chosen!=null)FilterChip(selected=true,onClick={chooseLanguage(null)},
                                    modifier=Modifier.heightIn(min=48.dp),
                                    label={Text("Remove "+Locale.forLanguageTag(chosen).getDisplayName(display)+" ("+chosen+")")})
                                else Text("Not specified",style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                                Text("Find a language by name or tag",style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                                OutlinedTextField(query,{query=it.take(80)},singleLine=true,label={Text("Language or tag")},
                                    modifier=Modifier.fillMaxWidth(),
                                    keyboardOptions=KeyboardOptions(imeAction=ImeAction.Done),
                                    keyboardActions=KeyboardActions(onDone={focus.clearFocus();keyboard?.hide()}))
                                if(suggestions.isNotEmpty())FlowRow(
                                    Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp),
                                    verticalArrangement=Arrangement.spacedBy(4.dp),
                                ){
                                    suggestions.forEach{code->
                                        FilterChip(selected=tag==code,onClick={chooseLanguage(code)},modifier=Modifier.heightIn(min=48.dp),
                                            label={Text(Locale.forLanguageTag(code).getDisplayName(display)+" ("+code+")")})
                                    }
                                }
                            }
                        }
                        item("topics-heading"){
                            Text("Topics · "+selected.size+"/5",style=MaterialTheme.typography.titleSmall,
                                modifier=Modifier.semantics{heading()})
                        }
                        item("topics"){
                            FlowRow(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp),
                                verticalArrangement=Arrangement.spacedBy(4.dp)){
                                selected.forEach{id->
                                    val label=known?.get(id)?.label ?: id
                                    FilterChip(
                                        selected=true,onClick={selected=selected-id},modifier=Modifier.heightIn(min=48.dp),
                                        label={Text("Remove "+label+(if(known!=null && id !in known)" (no longer available)" else ""))},
                                    )
                                }
                                if(known!=null && selected.size<5)catalog.orEmpty().filterNot{it.id in selected}.forEach{topic->
                                    FilterChip(
                                        selected=false,onClick={selected=(selected+topic.id).distinct().take(5)},modifier=Modifier.heightIn(min=48.dp),
                                        label={Text("Add "+topic.label)},
                                    )
                                }
                            }
                        }
                        if(known==null)item("catalog-state"){
                            if(unavailable)Column(verticalArrangement=Arrangement.spacedBy(4.dp)){
                                Text("Available topics couldn’t be loaded.",modifier=Modifier.semantics{liveRegion=LiveRegionMode.Polite},
                                    style=MaterialTheme.typography.bodySmall)
                                TextButton(onClick={retry++}){Text("Retry topics")}
                            }else LinearProgressIndicator(Modifier.fillMaxWidth())
                        }
                        if(!pinned)item("actions"){actions()}
                    }
                    if(pinned)actions()
                }
            }
        }
    }
}

private fun labelsFit(selected:List<String>,original:List<String>,catalog:Map<String,UpdateTopic>?):Boolean =
    selected.size<=5 && selected.all{if(catalog==null)it in original else it in catalog}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PostLabelActions(eligible:Boolean,onCancel:()->Unit,onApply:()->Unit){
    FlowRow(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=6.dp),
        horizontalArrangement=Arrangement.spacedBy(8.dp,Alignment.End),verticalArrangement=Arrangement.spacedBy(4.dp)){
        TextButton(onClick=onCancel,modifier=Modifier.heightIn(min=48.dp)){Text("Cancel")}
        Button(enabled=eligible,onClick=onApply,modifier=Modifier.heightIn(min=48.dp),shape=RoundedCornerShape(999.dp)){
            Text("Use on this post")
        }
    }
}
