package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.Role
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
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateRankControls
import java.util.Locale
import kotlinx.coroutines.launch

private val tagPattern=Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}")
private enum class Review { Reset, Enable, Discard, Reload }

@Composable
private fun ConsentSwitch(title:String,detail:String,checked:Boolean,enabled:Boolean,onChange:(Boolean)->Unit){
    val colors=MaterialTheme.colorScheme
    val shape=RoundedCornerShape(14.dp)
    Column(Modifier.fillMaxWidth().heightIn(min=48.dp).clip(shape)
        .background(colors.surfaceContainerLow).toggleable(checked,enabled,Role.Switch,onChange)
        .padding(horizontal=12.dp,vertical=9.dp),verticalArrangement=Arrangement.spacedBy(3.dp)){
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
            Text(title,Modifier.weight(1f),style=MaterialTheme.typography.titleSmall)
            Switch(checked=checked,onCheckedChange=null,enabled=enabled)
        }
        Text(detail,style=MaterialTheme.typography.bodySmall,color=colors.onSurfaceVariant)
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun UpdatesRankControlsDialog(reader:PulseRepository,onClose:()->Unit,onChanged:()->Unit){
    val scope=rememberCoroutineScope()
    var baseline by remember{mutableStateOf<UpdateRankControls?>(null)};var wanted by remember{mutableStateOf<UpdateRankControls?>(null)}
    var busy by remember{mutableStateOf(false)};var stale by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf<String?>(null)};var confirm by remember{mutableStateOf<Review?>(null)}
    var query by remember{mutableStateOf("")}
    val dirty=wanted!=baseline
    val display=Locale.getDefault()
    val names=remember(display){Locale.getISOLanguages().filter{tagPattern.matches(it)}.map{it to Locale.forLanguageTag(it).getDisplayLanguage(display)}}
    fun reload(){
        if(busy || reader.attachmentSessionKey()==null)return
        busy=true;scope.launch{
            val result=reader.readUpdateRankControls()
            if(reader.attachmentSessionKey()==null)return@launch
            result.onSuccess{baseline=it;wanted=it;stale=false;message=null;query=""}
                .onFailure{message="Couldn’t load current settings. No changes were applied."};busy=false
        }
    }
    fun save(reset:Boolean){
        val original=baseline?:return;val desired=wanted?:return
        if(busy || stale || (reset && dirty) || reader.attachmentSessionKey()==null)return
        busy=true;scope.launch{
            val result=reader.writeUpdateRankControls(original,desired,reset)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{baseline=it;wanted=it;onChanged()}.onFailure{
                stale=(it as? PulseApiException)?.status==409
                message=if(stale)"These settings changed elsewhere. Review the current values before applying your choices." else "The server didn’t confirm the change. Your selections remain here."
            }
        }
    }
    LaunchedEffect(reader){reload()}
    fun close(){
        if(confirm!=null){confirm=null;return}
        if(!busy){if(dirty)confirm=Review.Discard else onClose()}
    }
    fun apply(){
        if((wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false) ||
            (wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false))confirm=Review.Enable
        else save(false)
    }
    fun finishReview(action:Review){
        if(confirm!=action)return
        confirm=null
        when(action){
            Review.Reset->save(true)
            Review.Enable->save(false)
            Review.Discard->onClose()
            Review.Reload->reload()
        }
    }
    val editList=rememberLazyListState()
    Dialog(onDismissRequest={close()},properties=DialogProperties(usePlatformDefaultWidth=false,decorFitsSystemWindows=false)){
        BoxWithConstraints(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime))
            .padding(horizontal=12.dp,vertical=8.dp),contentAlignment=Alignment.BottomCenter){
            val dismiss by rememberUpdatedState({close()})
            Box(Modifier.matchParentSize().pointerInput(Unit){detectTapGestures(onTap={dismiss()})})
            val type=LocalDensity.current.fontScale
            val fixedActions=maxHeight >= if(type>1.3f)304.dp else 232.dp
            val review=confirm
            val title=when(review){
                null->"Ranking and privacy"
                Review.Reset->"Reset feed learning?"
                Review.Enable->"Enable optional data use?"
                Review.Discard->"Discard these changes?"
                Review.Reload->"Replace unsaved selections?"
            }
            val colors=MaterialTheme.colorScheme
            val keyboard=LocalSoftwareKeyboardController.current
            val focus=LocalFocusManager.current
            val footer:@Composable ()->Unit = {
                if(review==null)RankFooter("Close","Save choices",!busy,!busy && !stale && dirty,
                    onBack={close()},onApply={apply()})
                else RankFooter("Keep editing",when(review){
                    Review.Reset->"Reset learning"
                    Review.Enable->"Save choices"
                    Review.Discard->"Discard"
                    Review.Reload->"Load current"
                },true,true,onBack={confirm=null},onApply={finishReview(review)})
            }
            Surface(Modifier.widthIn(max=470.dp).fillMaxWidth().heightIn(max=maxHeight.coerceAtMost(640.dp))
                .semantics{paneTitle=title}
                .pointerInput(Unit){awaitPointerEventScope{while(true)awaitPointerEvent()}},
                shape=RoundedCornerShape(24.dp),color=colors.surface){
                Column(Modifier.fillMaxWidth()){
                    LazyColumn(
                        Modifier.fillMaxWidth().weight(1f,fill=false),
                        state=if(review==null)editList else rememberLazyListState(),
                        contentPadding=PaddingValues(start=16.dp,end=16.dp,top=16.dp,bottom=8.dp),
                        verticalArrangement=Arrangement.spacedBy(12.dp),
                    ){
                        item("title"){Text(title,style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.SemiBold,
                            modifier=Modifier.semantics{heading()})}
                        if(review!=null)item("confirm"){
                            Text(when(review){
                                Review.Reset->"Updates will stop using earlier activity for recommendations and remove recorded feed impressions. Your saved posts, Nods and chosen interests stay."
                                Review.Enable->listOfNotNull("Record which posts appeared in your For You feed.".takeIf{wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false},
                                    "Use your public follows to help discover creators.".takeIf{wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false}).joinToString(" ")
                                Review.Discard->"These unsaved selections will not be applied."
                                Review.Reload->"Local selections are replaced only if the current settings load."
                            },style=MaterialTheme.typography.bodyMedium)
                        }
                        if(review==null){
                            if(busy)item("busy"){LinearProgressIndicator(Modifier.fillMaxWidth())}
                            message?.let{notice->item("notice"){
                                Text(notice,modifier=Modifier.semantics{liveRegion=LiveRegionMode.Polite},
                                    style=MaterialTheme.typography.bodySmall)
                            }}
                            wanted?.let{v->
                                item("language"){
                                    Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(6.dp)){
                                        Text("Preferred feed languages",style=MaterialTheme.typography.titleSmall,
                                            modifier=Modifier.semantics{heading()})
                                        Text("Choose up to eight. This guides ranking; it does not translate posts.",
                                            style=MaterialTheme.typography.bodySmall,color=colors.onSurfaceVariant)
                                        if(v.languages.isNotEmpty())FlowRow(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp),
                                            verticalArrangement=Arrangement.spacedBy(4.dp)){
                                            v.languages.forEach{tag->FilterChip(selected=true,enabled=!busy && !stale,
                                                onClick={wanted=v.copy(languages=v.languages-tag)},modifier=Modifier.heightIn(min=48.dp),
                                                label={Text("Remove "+Locale.forLanguageTag(tag).getDisplayName(display)+" ("+tag+")")})}
                                        }
                                        if(v.languages.size<8){
                                            Text("Find a language by name or tag",style=MaterialTheme.typography.bodySmall,color=colors.onSurfaceVariant)
                                            OutlinedTextField(query,{query=it.take(80)},label={Text("Language or tag")},
                                                singleLine=true,enabled=!busy && !stale,modifier=Modifier.fillMaxWidth(),
                                                keyboardOptions=KeyboardOptions(imeAction=ImeAction.Done),
                                                keyboardActions=KeyboardActions(onDone={focus.clearFocus();keyboard?.hide()}))
                                            val raw=query.trim().lowercase(Locale.ROOT)
                                            if(raw.isNotEmpty()){
                                                val tags=((if(tagPattern.matches(raw))listOf(raw)else emptyList())+
                                                    names.filter{(code,label)->code.startsWith(raw) || label.contains(raw,ignoreCase=true)}.map{it.first})
                                                    .distinct().filter{it !in v.languages}.take(6)
                                                if(tags.isNotEmpty())FlowRow(Modifier.fillMaxWidth(),
                                                    horizontalArrangement=Arrangement.spacedBy(6.dp),verticalArrangement=Arrangement.spacedBy(4.dp)){
                                                    tags.forEach{tag->FilterChip(selected=false,enabled=!busy && !stale,
                                                        onClick={wanted=v.copy(languages=(v.languages+tag).sorted());query="";focus.clearFocus();keyboard?.hide()},
                                                        modifier=Modifier.heightIn(min=48.dp),
                                                        label={Text("Add "+Locale.forLanguageTag(tag).getDisplayName(display)+" ("+tag+")")})}
                                                }
                                            }
                                        }
                                    }
                                }
                                item("data-header"){Text("Data used for recommendations",style=MaterialTheme.typography.titleSmall,
                                    modifier=Modifier.semantics{heading()})}
                                item("learn"){ConsentSwitch("Learn from my activity","Use my activity to personalize For You. Explicit interests still apply when this is off.",
                                    v.learnFromActivity,!busy && !stale){
                                    wanted=v.copy(learnFromActivity=it,recordFeedImpressions=it && v.recordFeedImpressions)
                                }}
                                item("impressions"){ConsentSwitch("Record feed impressions","Allow measurement of which posts appeared in my ranked feed. Requires activity learning.",
                                    v.recordFeedImpressions,!busy && !stale && v.learnFromActivity){
                                    wanted=v.copy(recordFeedImpressions=it)
                                }}
                                item("share"){ConsentSwitch("Contribute public follows","Allow public follows to contribute to creator discovery. Only available on public accounts.",
                                    v.sharePublicFollowsForDiscovery,!busy && !stale && v.canSharePublicFollows){
                                    wanted=v.copy(sharePublicFollowsForDiscovery=it)
                                }}
                                item("reset"){TextButton(enabled=!busy && !dirty && !stale,onClick={confirm=Review.Reset},
                                    modifier=Modifier.heightIn(min=48.dp)){Text("Reset earlier feed learning")}}
                            }
                            if(stale || baseline==null)item("retry"){
                                TextButton(enabled=!busy,onClick={if(dirty)confirm=Review.Reload else reload()},
                                    modifier=Modifier.heightIn(min=48.dp)){Text("Load current settings")}
                            }
                        }
                        if(!fixedActions)item("actions"){footer()}
                    }
                    if(fixedActions)footer()
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun RankFooter(back:String,save:String,backEnabled:Boolean,saveEnabled:Boolean,onBack:()->Unit,onApply:()->Unit){
    FlowRow(Modifier.fillMaxWidth().padding(horizontal=10.dp,vertical=6.dp),
        horizontalArrangement=Arrangement.spacedBy(8.dp,Alignment.End),verticalArrangement=Arrangement.spacedBy(4.dp)){
        TextButton(onClick=onBack,enabled=backEnabled,modifier=Modifier.heightIn(min=48.dp)){Text(back)}
        Button(enabled=saveEnabled,onClick=onApply,modifier=Modifier.heightIn(min=48.dp),shape=RoundedCornerShape(999.dp)){Text(save)}
    }
}
