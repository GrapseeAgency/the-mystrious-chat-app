@file:OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)

package app.pulse.android.mirror

import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.clickable
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.result.PickVisualMediaRequest
import android.net.Uri
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.draw.clip
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.withContext
import java.util.UUID

/** Save only the stable owner's UI preference for the ordinary Following tab.
 * Never save Saved, credentials, post IDs, ranked cursors, drafts or private subroutes. */
internal fun readerLaneHintSaver(verifiedOwner:()->String?):Saver<UpdateLane,ArrayList<String>> =
    Saver(
        save={lane->verifiedOwner()?.takeIf{it.isNotBlank() && lane==UpdateLane.Following}
            ?.let { arrayListOf(it,lane.wire) }},
        restore={hint->UpdateLane.Following.takeIf{
            hint.size==2 && hint[0].isNotBlank() && hint[0]==verifiedOwner() &&
                hint[1]==UpdateLane.Following.wire
        }},
    )

/** A voluntary reading place is not a save, a Nod or an impression. Store only opaque
 * pointers in memory; never persist the caption, media or an unvalidated old page. */
@Composable
internal fun UpdatesReader(repository: PulseRepository, viewer: String,
    readStories: suspend () -> Result<List<StoryGroup>>,
    openStory: (StoryGroup) -> Unit, addStory: () -> Unit,
    openHistoryStory: ((StoryHistoryTarget) -> Boolean)? = null,
    returningHistory:StoryHistoryLane? = null, consumeHistoryReturn:()->Unit = {},
    onStatusInk: ((Boolean?) -> Unit)? = null,
    dockEdge: Dp? = null,
) {
    val viewLifecycle=LocalLifecycleOwner.current.lifecycle
    val lifecycle by viewLifecycle.currentStateFlow.collectAsState()
    val foreground = lifecycle.isAtLeast(Lifecycle.State.RESUMED)
    val focus=LocalFocusManager.current
    val keyboard=LocalSoftwareKeyboardController.current
    val accountEpoch=repository.attachmentSessionKey()
    val laneHintSaver=readerLaneHintSaver {
        viewer.takeIf{it.isNotBlank() && it==repository.viewerId &&
            accountEpoch!=null && repository.attachmentSessionKey()==accountEpoch}
    }
    var lane by rememberSaveable(viewer,repository,accountEpoch,stateSaver=laneHintSaver) {
        mutableStateOf(UpdateLane.ForYou)
    }
    var savedReturn by remember(viewer,repository.attachmentSessionKey()){mutableStateOf<UpdateWindow?>(null)}
    var restoring by remember(viewer,repository.attachmentSessionKey()){mutableStateOf<UpdateWindow?>(null)}
    fun leaveSaved(){val prior=savedReturn;savedReturn=null;restoring=prior;lane=prior?.lane ?: UpdateLane.ForYou}
    androidx.activity.compose.BackHandler(enabled=lane==UpdateLane.Saved && foreground){leaveSaved()}
    val places = remember(viewer, repository.attachmentSessionKey()) { mutableStateMapOf<UpdateLane, UpdateWindow>() }
    val returnWindows=remember(viewer,repository.attachmentSessionKey()){mutableStateMapOf<UpdateLane,List<UpdateWindow>>()}
    val postBuffer=remember(viewer,repository,accountEpoch){ReaderPostBuffer(accountEpoch)}
    var composeEntry by remember(viewer,repository.attachmentSessionKey()){mutableStateOf<ReaderComposeEntry?>(null)}
    var published by remember(viewer,repository.attachmentSessionKey()){mutableStateOf<UpdateTarget?>(null)}
    // Preserve only the signed route while the composer or media picker covers a discussion.
    var thread by remember(viewer,repository.attachmentSessionKey(),lane){mutableStateOf<ReaderReplyPlace?>(null)}
    val appContext=androidx.compose.ui.platform.LocalContext.current.applicationContext
    LaunchedEffect(appContext){withContext(Dispatchers.IO){UpdateMovieFiles.prepare(appContext.cacheDir)}}
    val reader = remember(viewer, repository, accountEpoch) { repository.boundUpdateReader() }
    fun inlineAvailable()=viewLifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        composeEntry==null && thread==null && accountEpoch!=null && reader?.attachmentSessionKey()==accountEpoch
    fun openPostEditor(media:Boolean) {
        val next=postBuffer.state.beginReview(reader?.attachmentSessionKey(),visible=inlineAvailable()) ?: return
        // Retire the inline writer before releasing focus. A keyboard can
        // deliver its last callback during dismissal of the old input target.
        postBuffer.state=next
        focus.clearFocus(force=true)
        keyboard?.hide()
        composeEntry=ReaderComposeEntry(UpdateTarget(),accountEpoch.takeIf{media})
    }
    if(reader!=null) composeEntry?.let{ entry->
        val target=entry.target
        key(viewer,reader,entry){
            val buffer=if(target.kind==UpdatePublicationKind.Post)postBuffer else remember(reader,target){ReaderPostBuffer(reader.attachmentSessionKey())}
            ReaderComposer(reader,target,foreground,entry.mediaEpoch,buffer,onClose={buffer.handOff();composeEntry=null},onPosted={ completedRoot ->
            if(completedRoot!=null){thread=ReaderReplyPlace(completedRoot)} else if(target.kind==UpdatePublicationKind.Reply){
                thread=thread?.takeIf{it.root==target.id}?.first(published=true)
            }else published=target
            if(target.kind==UpdatePublicationKind.Post)postBuffer.reset();composeEntry=null
        })}
    }
    if(!foreground)return
    if (onStatusInk != null) {
        // WCAG black/white contrast crossover; use the actual material, not the global theme preference.
        val darkInk = readerFloor().luminance() > .179f
        DisposableEffect(onStatusInk, darkInk) {
            onStatusInk(darkInk)
            onDispose { onStatusInk(null) }
        }
    }
    var initialHistory by remember(viewer,repository.attachmentSessionKey()){mutableStateOf(returningHistory)}
    var storiesOpen by remember(viewer,repository.attachmentSessionKey()) { mutableStateOf(initialHistory!=null) }
    LaunchedEffect(Unit){if(initialHistory!=null)consumeHistoryReturn()}
    if (reader == null || reader.attachmentSessionKey() == null) {
        Column(
            Modifier.fillMaxSize().background(readerFloor()).shellDestinationViewport(dockEdge).nativePhoneStage()
                .verticalScroll(rememberScrollState()).padding(authoredChromeDp(20f)),
            verticalArrangement = Arrangement.spacedBy(authoredChromeDp(10f)),
        ) {
            ReaderChromeLabel("Updates", style = MaterialTheme.typography.headlineMedium,
                color = MaterialTheme.colorScheme.onSurface,
                modifier = Modifier.semantics { heading() })
            Text("Updates needs a signed-in connection.", style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        return
    }
    if (storiesOpen) {
        UpdatesStories(reader, viewer, readStories, openHistoryStory, initialHistory, dockEdge, close = { initialHistory=null;storiesOpen=false }, view = { group -> initialHistory=null;storiesOpen=false; openStory(group) },
            add = { initialHistory=null;storiesOpen=false; addStory() })
        return
    }
    val displayedLane=lane;val displayedKey=reader.attachmentSessionKey()
    key(reader, displayedLane) {
        ReaderLane(reader,postBuffer,::inlineAvailable,lane, { lane = it }, places[lane], { p -> if (p == null) places.remove(lane) else places[lane] = p },
            compose={ if(it.kind==UpdatePublicationKind.Post)openPostEditor(media=false) else composeEntry=ReaderComposeEntry(it) },
            composeMedia={openPostEditor(media=true)},editing=composeEntry!=null,discussion=thread,goToThread={thread=it},
            published=published,onConsumed={published=null},initial=restoring?.takeIf{it.lane==lane},
            entry=returnWindows[displayedLane].orEmpty(),keepEntry={
                if(displayedKey!=null && lane==displayedLane && reader.attachmentSessionKey()==displayedKey){
                    if(it.isEmpty())returnWindows.remove(displayedLane) else returnWindows[displayedLane]=it
                }
            },
            didRestore={restoring=null},dockEdge=dockEdge,invalidateForYou={places.remove(UpdateLane.ForYou);returnWindows.remove(UpdateLane.ForYou)},invalidateFollows={
                places.remove(UpdateLane.ForYou);places.remove(UpdateLane.Following);returnWindows.remove(UpdateLane.ForYou);returnWindows.remove(UpdateLane.Following);savedReturn=savedReturn?.let{UpdateWindow(it.lane)}
            },openSaved={prior->savedReturn=prior;lane=UpdateLane.Saved},leaveSaved={leaveSaved()},openStories={storiesOpen=true})
    }
}

@Composable
private fun UpdatesStories(reader:PulseRepository, viewer:String, read:suspend ()->Result<List<StoryGroup>>,
    replay:((StoryHistoryTarget)->Boolean)?, initial:StoryHistoryLane?, dockEdge:Dp?, close:()->Unit,view:(StoryGroup)->Unit, add:()->Unit) {
    var history by remember(reader,viewer) { mutableStateOf(initial) }
    if(history!=null) {
        UpdatesStoryHistory(reader,viewer,read,history!!,replay,dockEdge) { history=null }
        return
    }
    var refresh by remember(reader){mutableIntStateOf(0)}
    var groups by remember(reader,refresh){mutableStateOf<List<StoryGroup>?>(null)}
    var failed by remember(reader,refresh){mutableStateOf(false)}
    val load by rememberUpdatedState(read)
    LaunchedEffect(reader,refresh) {
        val key=reader.attachmentSessionKey() ?: return@LaunchedEffect
        val result=load()
        if(reader.attachmentSessionKey()!=key)return@LaunchedEffect
        groups=result.getOrNull()?.filter { it.user?.id?.isNotBlank()==true && it.stories.isNotEmpty() }
        failed=result.isFailure
    }
    androidx.activity.compose.BackHandler(onBack=close)
    BoxWithConstraints(Modifier.fillMaxSize().background(readerFloor()).shellDestinationViewport(dockEdge).nativePhoneStage()){
        val short = readerScrollableHeader(maxHeight,authoredChromeDp(146f))
        val header: @Composable () -> Unit = {
            ReaderHorizontalRail(Modifier.padding(horizontal=authoredChromeDp(14f),vertical=authoredChromeDp(8f))){
                val spacer=Modifier.padding(horizontal=authoredChromeDp(10f))
                ReaderControl("Back to Updates",true,close){MirrorLucideIcon("LArrowLeft",readerAccent(),Modifier.size(authoredChromeDp(20f)))}
                ReaderChromeLabel("Stories",spacer.semantics{heading()},style=MaterialTheme.typography.headlineMedium);Spacer(Modifier.weight(1f))
                ReaderChromeTextButton(onClick={history=StoryHistoryLane.Yours}) { ReaderChromeLabel("History") }
                ReaderControl("Refresh stories",true,{refresh++}){MirrorLucideIcon("LRefreshCw",readerAccent(),Modifier.size(authoredChromeDp(19f)))}
            }
        }
        Column(Modifier.fillMaxSize()) {
            if(!short)header()
            LazyColumn(Modifier.fillMaxWidth().weight(1f)){
                if(short)item{header()}
                item{Spacer(Modifier.height(4.dp))}
                item { Column(Modifier.padding(horizontal=authoredChromeDp(20f))){
                    ListItem(headlineContent={Text("Add a story")},supportingContent={Text("Share text, a photo, or a video for 24 hours.")},
                        leadingContent={MirrorLucideIcon("LPlus",readerAccent(),Modifier.size(authoredChromeDp(25f)))},
                        colors=ListItemDefaults.colors(containerColor=Color.Transparent),
                        modifier=Modifier.clip(RoundedCornerShape(16.dp)).clickable(role=Role.Button,onClick=add))
                    HorizontalDivider()
                }}
                when {
                    failed -> item { Column(Modifier.padding(start=authoredChromeDp(20f),top=16.dp)){
                        Text("Stories couldn’t refresh.")
                        TextButton(onClick={refresh++}){Text("Try again")}
                    }}
                    groups==null -> item {LinearProgressIndicator(Modifier.fillMaxWidth().padding(horizontal=authoredChromeDp(20f),vertical=16.dp))}
                    groups?.isEmpty()==true -> item {Text("No live stories yet.",Modifier.padding(horizontal=authoredChromeDp(20f),vertical=20.dp))}
                }
                items(groups.orEmpty(),key={it.user!!.id}) { group ->
                    val name=if(group.mine)"Your story" else group.user?.name.orEmpty()
                    ListItem(headlineContent={Text(name)},supportingContent={Text(if(group.allSeen)"Viewed" else "New story")},
                        leadingContent={Box(Modifier.size(authoredChromeDp(42f)).border(authoredChromeDp(if(group.allSeen)1f else 2f),if(group.allSeen)MaterialTheme.colorScheme.outline else readerAccent(),CircleShape),contentAlignment=Alignment.Center){
                            ReaderChromeLabel(name.take(1),style=MaterialTheme.typography.titleMedium)
                        }},colors=ListItemDefaults.colors(containerColor=Color.Transparent),
                        modifier=Modifier.padding(horizontal=authoredChromeDp(20f)).clip(RoundedCornerShape(16.dp)).clickable(role=Role.Button,onClick={view(group)}))
                }
            }
        }
    }
}

/** Read-only. Merely opening History must never mark a story viewed or fetch its media. */
@Composable
private fun UpdatesStoryHistory(reader:PulseRepository,viewer:String,read:suspend ()->Result<List<StoryGroup>>,initial:StoryHistoryLane,
    replay:((StoryHistoryTarget)->Boolean)?,dockEdge:Dp?,close:()->Unit) {
    var lane by remember(reader,viewer){mutableStateOf(initial)}
    var refresh by remember(reader,viewer){mutableIntStateOf(0)}
    var rows by remember(reader,viewer,lane,refresh){mutableStateOf<List<StoryHistoryEntry>?>(null)}
    var failed by remember(reader,viewer,lane,refresh){mutableStateOf(false)}
    var chosen by remember(reader,viewer,lane,refresh){mutableStateOf<StoryHistoryTarget?>(null)}
    var replayNotice by remember(reader,viewer,lane,refresh){mutableStateOf<String?>(null)}
    val load by rememberUpdatedState(read)
    LaunchedEffect(reader,viewer,lane,refresh,chosen) {
        val target=chosen ?: return@LaunchedEffect
        val epoch=reader.attachmentSessionKey() ?: return@LaunchedEffect
        val result=load()
        if(reader.attachmentSessionKey()!=epoch || chosen!=target)return@LaunchedEffect
        val fresh=result.getOrNull()
        if(fresh==null){rows=null;failed=true;chosen=null;return@LaunchedEffect}
        val now=System.currentTimeMillis()
        rows=liveStoryHistory(fresh,viewer,lane,now)
        if(target.reviewed(fresh,viewer,now)==null || replay?.invoke(target)!=true)
            replayNotice="This story can’t be opened now."
        chosen=null
    }
    LaunchedEffect(reader,viewer,lane,refresh) {
        val key = reader.attachmentSessionKey() ?: return@LaunchedEffect
        val result = load()
        if(reader.attachmentSessionKey()!=key)return@LaunchedEffect
        val groups = result.getOrNull()
        if(groups==null){failed=true;return@LaunchedEffect}
        rows=liveStoryHistory(groups,viewer,lane,System.currentTimeMillis())
    }
    // Expire at the nearest deadline without waiting for a manual reload.
    LaunchedEffect(reader,lane,refresh,rows) {
        val live=rows ?: return@LaunchedEffect
        val expiry=live.minOfOrNull { it.expires } ?: return@LaunchedEffect
        delay((expiry-System.currentTimeMillis()).coerceAtLeast(1L))
        rows=live.filter { it.expires>System.currentTimeMillis() }
    }
    LaunchedEffect(reader,viewer,lane,refresh) { delay(60_000);refresh++ }
    androidx.activity.compose.BackHandler(onBack=close)
    BoxWithConstraints(Modifier.fillMaxSize().background(readerFloor()).shellDestinationViewport(dockEdge).nativePhoneStage()){
        val short = readerScrollableHeader(maxHeight,authoredChromeDp(146f))
        val header: @Composable () -> Unit = {
            ReaderHorizontalRail(Modifier.padding(horizontal=authoredChromeDp(14f),vertical=authoredChromeDp(8f))) {
                ReaderControl("Back to Stories",true,close){MirrorLucideIcon("LArrowLeft",readerAccent(),Modifier.size(authoredChromeDp(20f)))}
                ReaderChromeLabel("Story history",Modifier.padding(horizontal=authoredChromeDp(10f)).semantics{heading()},style=MaterialTheme.typography.headlineMedium);Spacer(Modifier.weight(1f))
                ReaderControl("Refresh history",true,{refresh++}){MirrorLucideIcon("LRefreshCw",readerAccent(),Modifier.size(authoredChromeDp(19f)))}
            }
        }
        Column(Modifier.fillMaxSize()) {
            if(!short)header()
            LazyColumn(Modifier.fillMaxWidth().weight(1f)){
                if(short)item{header()}
                item {
                    ReaderHorizontalRail(Modifier.padding(horizontal=authoredChromeDp(20f)),horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(10f))) {
                        StoryHistoryLane.entries.forEach { target -> FilterChip(selected=lane==target,onClick={lane=target},label={ReaderChromeLabel(target.title)}) }
                    }
                    Spacer(Modifier.height(authoredChromeDp(12f)))
                }
                item {Text(if(lane==StoryHistoryLane.Yours) "Your live stories, newest posts first. Expired stories aren’t archived."
                    else "Stories you viewed that are still live, sorted by when they were posted.",style=MaterialTheme.typography.bodyMedium,
                    color=MaterialTheme.colorScheme.onSurfaceVariant,modifier=Modifier.padding(horizontal=authoredChromeDp(20f)).padding(bottom=12.dp))}
                when {
                    failed -> item { Column(Modifier.padding(horizontal=authoredChromeDp(20f))){
                        Text("History couldn’t refresh.")
                        TextButton(onClick={refresh++}){Text("Try again")}
                    }}
                    rows==null -> item { LinearProgressIndicator(Modifier.fillMaxWidth().padding(horizontal=authoredChromeDp(20f))) }
                    rows?.isEmpty()==true -> item {
                        Text(if(lane==StoryHistoryLane.Yours) "No live stories of your own." else "No viewed stories are still live.",
                            Modifier.padding(horizontal=authoredChromeDp(20f)))
                    }
                }
                if(replayNotice!=null)item{
                    Text(replayNotice!!,Modifier.padding(horizontal=authoredChromeDp(20f)),style=MaterialTheme.typography.bodySmall)
                }
                items(rows.orEmpty(), key={it.id}) { story ->
                    val at=java.text.DateFormat.getDateTimeInstance(java.text.DateFormat.SHORT,java.text.DateFormat.SHORT).format(java.util.Date(story.posted))
                    val select=if(replay==null)Modifier else Modifier.clickable(enabled=chosen==null,role=Role.Button,onClickLabel="Open this story"){
                        replayNotice=null;chosen=StoryHistoryTarget(viewer,story.author,story.id,lane)
                    }
                    Column(Modifier.fillMaxWidth().padding(horizontal=authoredChromeDp(20f)).then(select).padding(vertical=12.dp),verticalArrangement=Arrangement.spacedBy(4.dp)) {
                        Text(story.byline+" · "+story.kind,style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.SemiBold)
                        if(story.caption.isNotEmpty()) Text(story.caption,style=MaterialTheme.typography.bodyMedium,maxLines=3,overflow=TextOverflow.Ellipsis)
                        Text("Posted "+at,style=MaterialTheme.typography.labelMedium,color=MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    HorizontalDivider(Modifier.padding(horizontal=authoredChromeDp(20f)))
                }
            }
        }
    }
}

/** The native window and inset ownership stay unchanged. On short windows the caller
 * can scroll the very same header with its body rather than reserving body-less chrome. */
@Composable
private fun ReaderSocialPage(onDismissRequest:()->Unit,title:String,
    text:@Composable (inlineHeader: (@Composable () -> Unit)?) ->Unit,
    dismissButton:@Composable ()->Unit,confirmButton:@Composable ()->Unit) {
    androidx.compose.ui.window.Dialog(onDismissRequest=onDismissRequest,
        properties=androidx.compose.ui.window.DialogProperties(usePlatformDefaultWidth=false)){
        Surface(Modifier.fillMaxSize(),color=readerFloor()) {
            BoxWithConstraints(Modifier.fillMaxSize().shellDestinationViewport(dockFootprint = null)) {
                val header:@Composable ()->Unit = { ReaderSocialHeader(title,dismissButton,confirmButton) }
                val inline = readerScrollableHeader(maxHeight,authoredChromeDp(146f))
                Column(Modifier.fillMaxSize()) {
                    if(!inline)header()
                    Box(Modifier.fillMaxWidth().weight(1f)){text(if(inline)header else null)}
                }
            }
        }
    }
}

// The remaining budget after insets must leave at least two native target heights
// for scrollable content before a band can be fixed.
internal fun readerScrollableHeader(usableHeight:Dp, authoredThreshold:Dp):Boolean =
    usableHeight < maxOf(authoredThreshold,120.dp)
internal fun readerScrollablePager(usableHeight:Dp, authoredThreshold:Dp):Boolean =
    usableHeight < maxOf(authoredThreshold,144.dp)

internal fun readerScrollablePhoto(usableHeight:Dp,authoredThreshold:Dp):Boolean =
    usableHeight < maxOf(authoredThreshold,168.dp)

internal fun readerShortPhotoHeight(usableHeight:Dp,minimumPhoto:Dp,chromePadding:Dp):Dp =
    maxOf(minimumPhoto,usableHeight-chromePadding)

internal fun readerVideoHeight(width:Dp,height:Dp,edge:Dp,controls:Dp,minimumVideo:Dp,maximumVideo:Dp,short:Boolean):Dp {
    val usable=height-edge*2f-controls
    val cap=if(short)maxOf(minimumVideo,usable) else usable
    return maxOf(0.dp,minOf(maximumVideo,(width-edge*2f)/.83f,cap))
}

@Composable
private fun ReaderSocialHeader(title:String,dismissButton:@Composable ()->Unit,confirmButton:@Composable ()->Unit) {
    ReaderHorizontalRail(Modifier.padding(horizontal=authoredChromeDp(12f),vertical=authoredChromeDp(6f)),
        horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(6f))) {
        dismissButton()
        Spacer(Modifier.weight(1f))
        ReaderChromeLabel(title,Modifier.semantics{heading()},style=MaterialTheme.typography.titleMedium)
        Spacer(Modifier.weight(1f))
        confirmButton()
    }
    HorizontalDivider()
}
private data class ReaderReportTarget(val id:String,val root:String?=null)
private data class FeedFeedback(val id:String,val type:UpdateSignal?=null,val restoreEnabled:Boolean=false)
private data class ReaderReplyPlace(val root:String,val order:UpdateReplyOrder=UpdateReplyOrder.Latest,
                                  val trail:List<String> = emptyList(),val clipped:Boolean=false,val published:Boolean=false,val reportSent:Boolean=false,
                                  val savedAnchor:String?=null,val focusSaved:Boolean=false,
                                  val followed:UpdateFollowedReplyTarget?=null,val focusFollowed:Boolean=false){
    val cursor:String get()=trail.lastOrNull().orEmpty()
    val hasPrevious:Boolean get()=trail.size>1 || (trail.isNotEmpty() && !clipped)
    fun next(token:String)=copy(trail=(trail+token).takeLast(32),clipped=clipped || trail.size>=32,published=false,reportSent=false)
    fun previous()=copy(trail=trail.dropLast(1),published=false,reportSent=false)
    fun first(newOrder:UpdateReplyOrder=order,published:Boolean=false)=copy(order=newOrder,trail=emptyList(),clipped=false,published=published,reportSent=false,focusSaved=false,focusFollowed=false)
}
private data class OwnerTarget(val id:String,val kind:String,val isPublic:Boolean)
private enum class OwnerConfirm { Reload,Restrict,Delete,Discard }
private data class AuthorControl(val author:UpdateAuthor,val block:Boolean)
@Composable
private fun ReaderLane(reader: PulseRepository,postBuffer:ReaderPostBuffer,canEditInline:()->Boolean,lane: UpdateLane, switch: (UpdateLane) -> Unit,
                       place: UpdateWindow?, setPlace: (UpdateWindow?) -> Unit, compose:(UpdateTarget)->Unit,composeMedia:()->Unit,editing:Boolean,
                       discussion:ReaderReplyPlace?,goToThread:(ReaderReplyPlace?)->Unit,published:UpdateTarget?,onConsumed:()->Unit,initial:UpdateWindow?,entry:List<UpdateWindow>,keepEntry:(List<UpdateWindow>)->Unit,didRestore:()->Unit,invalidateForYou:()->Unit,invalidateFollows:()->Unit,openSaved:(UpdateWindow)->Unit,leaveSaved:()->Unit,openStories:()->Unit,dockEdge:Dp?) {
    val scope = rememberCoroutineScope()
    val list = rememberLazyListState()
    var rows by remember { mutableStateOf(emptyList<UpdateNote>()) }
    var next by remember { mutableStateOf<UpdateWindow?>(null) }
    var snapshot by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var mutating by remember { mutableStateOf(false) }
    var epoch by remember { mutableIntStateOf(0) }
    var updated by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf<String?>(null) }
    var manage by remember { mutableStateOf<OwnerTarget?>(null) }
    var report by remember { mutableStateOf<ReaderReportTarget?>(null) }
    var quoted by remember { mutableStateOf<UpdateQuoteTarget?>(null) }
    var undo by remember { mutableStateOf<FeedFeedback?>(null) }
    var authorControl by remember { mutableStateOf<AuthorControl?>(null) }
    var reviewFollow by remember { mutableStateOf<UpdateFollowTarget?>(null) }
    var interests by remember { mutableStateOf(false) }
    var controls by remember { mutableStateOf(false) }
    var activity by remember { mutableStateOf(false) };var cases by remember{mutableStateOf(false)};var receiptHistory by remember{mutableStateOf(false)}
    var search by remember { mutableStateOf(false) }
    var relationships by remember { mutableStateOf(false) }
    var waiting by remember { mutableStateOf<UpdateFreshness?>(null) }
    var showFreshness by remember { mutableStateOf(false) }
    var lastFailed by remember { mutableStateOf<UpdateWindow?>(null) }
    // Keep only presently mounted IDs in RAM. This is not a bookmark, exposure log or disk history.
    fun nearby(exclude:String?=null):List<UpdateWindow>{
        if(rows.isEmpty() || (lane==UpdateLane.ForYou && snapshot==null))return emptyList()
        val visible = list.layoutInfo.visibleItemsInfo.firstOrNull { item ->
            val rowIndex = item.index - ReaderVisiblePost.LeadingSlot
            rows.getOrNull(rowIndex)?.id == item.key
        } ?: return emptyList()
        val index = visible.index - ReaderVisiblePost.LeadingSlot
        return listOf(index,index+1,index-1,index+2).mapNotNull{rows.getOrNull(it)?.id}.filter{it!=exclude}.distinct().take(2)
            .map{UpdateWindow(lane,snapshot=snapshot,anchor=it)}
    }
    fun load(request: UpdateWindow, append: Boolean,recovery:List<UpdateWindow> = emptyList()) {
        if (busy || mutating) return
        busy = true; message = null; lastFailed = null
        val ticket = ++epoch
        if (!append) { rows = emptyList(); next = null; snapshot = null; updated = false;waiting=null;showFreshness=false }
        scope.launch {
            val result = reader.readUpdates(request)
            if (epoch != ticket || reader.attachmentSessionKey() == null) return@launch
            busy = false
            result.onSuccess { page ->
                rows = if (append) (rows + page.items).distinctBy { it.id } else page.items
                snapshot = page.snapshot; next = page.continuation(lane); updated = true
                if (!append) { waiting=null; showFreshness=false }
                if (request.anchor != null) scope.launch { list.scrollToItem(ReaderVisiblePost.viewportIndex(page.anchorIndex ?: 0)) }
                else if (!append && rows.isNotEmpty()) scope.launch { list.scrollToItem(0) }
            }.onFailure { failure ->
                val status = (failure as? PulseApiException)?.status
                if (status in setOf(401,403,404,410) || ((append || request.anchor!=null) && status == 409)) {
                    rows = emptyList(); next = null; snapshot = null; updated = false
                    if(place==request)setPlace(null)
                    keepEntry(emptyList())
                    if(status in setOf(404,409,410) && !append && request.anchor!=null && recovery.isNotEmpty()){
                        load(recovery.first(),false,recovery.drop(1));return@onFailure
                    }
                    message = if (request.anchor != null || append) "That reading window is no longer available. Open a fresh page." else "Updates isn’t available on this account or server."
                    lastFailed = UpdateWindow(lane)
                } else { lastFailed = request; message = "Couldn’t refresh Updates. Try again." }
            }
        }
    }
    fun refreshRankingChoices() {
        invalidateForYou()
        if (lane == UpdateLane.ForYou) {
            ++epoch;busy=false;mutating=false;undo=null;waiting=null;showFreshness=false
            load(UpdateWindow(lane),false)
        } else message="Your For You settings were saved."
    }
    fun act(note: UpdateNote, signal: UpdateSignal, enabled: Boolean) {
        if (busy || mutating) return
        mutating = true; message = null
        scope.launch {
            val result = reader.markUpdate(note.id,signal,enabled)
            if (reader.attachmentSessionKey() == null) return@launch
            mutating = false
            result.onSuccess {
                if(signal==UpdateSignal.Hide || signal==UpdateSignal.NotInterested){
                    undo=FeedFeedback(note.id,signal)
                    message=if(signal==UpdateSignal.Hide)"Post hidden." else "Feedback saved."
                    if(place?.anchor==note.id)setPlace(null)
                } else if(lane==UpdateLane.Saved && signal==UpdateSignal.Save && !enabled){
                    undo=FeedFeedback(note.id,UpdateSignal.Save,true);message="Removed from saved updates."
                    rows=rows.filterNot{it.id==note.id};if(place?.anchor==note.id)setPlace(null)
                } else undo=null
                rows = when (signal) {
                    UpdateSignal.Hide,UpdateSignal.NotInterested -> rows.filterNot { it.id == note.id || it.original?.id == note.id }
                    else -> rows.map { if (it.id != note.id) it else if (signal == UpdateSignal.Nod) it.copy(nodded=enabled) else it.copy(saved=enabled) }
                }
            }.onFailure {
                if ((it as? PulseApiException)?.status in setOf(401,403,404,410)) {
                    rows=emptyList(); next=null; snapshot=null; updated=false; lastFailed=UpdateWindow(lane)
                }
                message = "Couldn’t confirm that action. Refresh to check."
            }
        }
    }
    fun undoFeedback(step:FeedFeedback) {
        if(busy || mutating)return
        mutating=true
        scope.launch {
            val result=step.type?.let{reader.markUpdate(step.id,it,step.restoreEnabled)} ?: reader.muteUpdateAuthor(step.id,false)
            if(reader.attachmentSessionKey()==null)return@launch
            mutating=false
            result.onSuccess { undo=null;load(UpdateWindow(lane),false) }
                .onFailure { message="Undo was not confirmed." }
        }
    }
    fun applyAuthor(control:AuthorControl) {
        if(busy || mutating)return
        mutating=true
        scope.launch {
            val result=if(control.block) reader.blockUpdateAuthor(control.author.id) else reader.muteUpdateAuthor(control.author.id,true)
            if(reader.attachmentSessionKey()==null)return@launch
            mutating=false
            result.onSuccess {
                authorControl=null;setPlace(null)
                // Reload under the new relationship. No saved caption, child reply or quote is resurrected.
                load(UpdateWindow(lane),false)
                undo=if(control.block)null else FeedFeedback(control.author.id)
                message=if(control.block)"Account blocked." else "Author muted in Updates."
            }.onFailure { authorControl=null;message="The account action was not confirmed." }
        }
    }
    LaunchedEffect(Unit) {
        val fallback=UpdateWindow(lane)
        val hops=if(initial!=null && initial.anchor==null)listOf(initial) else
            (listOfNotNull(initial)+entry.filter{it.lane==lane && it.anchor!=null}).distinct().take(2)+fallback
        load(hops.first(),false,hops.drop(1));didRestore()
    }
    val retain by rememberUpdatedState(keepEntry)
    LaunchedEffect(reader,lane){
        snapshotFlow{if(updated && !busy && !mutating)nearby() else emptyList()}.collectLatest{ids->
            if(ids.isNotEmpty()){delay(160);retain(ids)}
        }
    }
    val nearEnd by remember { derivedStateOf { list.layoutInfo.visibleItemsInfo.lastOrNull()?.index?.let { ReaderVisiblePost.nearEnd(it, rows.size) } == true } }
    LaunchedEffect(nearEnd, next, lastFailed, busy, mutating, editing, discussion, quoted, cases, receiptHistory) {
        if (nearEnd && !cases && !receiptHistory && !editing && quoted==null && discussion==null && !busy && !mutating && lastFailed == null) next?.let { load(it, true) }
    }
    val head=rows.firstOrNull()?.id.orEmpty()
    val canReadNow by rememberUpdatedState(!editing && quoted==null && !busy && !mutating && lastFailed==null && discussion==null && manage==null && report==null &&
        authorControl==null && reviewFollow==null && !interests && !controls && !activity && !cases && !receiptHistory && !search && !relationships)
    LaunchedEffect(lane,head,updated) {
        if(lane!=UpdateLane.Following || !updated) return@LaunchedEffect
        while(true) {
            delay(45_000)
            if(!canReadNow) continue
            val checkedEpoch=epoch
            val r=reader.updatesWaiting(head)
            if(reader.attachmentSessionKey()==null) return@LaunchedEffect
            if(!canReadNow || epoch!=checkedEpoch || rows.firstOrNull()?.id.orEmpty()!=head)continue
            r.onSuccess{waiting=it;showFreshness=it.count>0}.onFailure {
                val status=(it as? PulseApiException)?.status
                if(status in setOf(404,410) && head.isNotEmpty()){
                    val hops=nearby(exclude=head)+UpdateWindow(lane)
                    if(place?.anchor==head)setPlace(null)
                    keepEntry(emptyList());waiting=null;showFreshness=false
                    load(hops.first(),false,hops.drop(1))
                }else if(status in setOf(401,403,404,410)){
                    rows=emptyList();next=null;snapshot=null;updated=false;waiting=null;showFreshness=false;keepEntry(emptyList())
                    message="This reading window has changed.";lastFailed=UpdateWindow(lane)
                }
            }
        }
    }
    val quiet = MaterialTheme.colorScheme.onSurfaceVariant
    val accent = readerAccent()
    val ink = MaterialTheme.colorScheme.onSurface
    Box(Modifier.fillMaxSize().readerFeedCanvas()) {
        val textInset = authoredChromeDp(NativePhoneDesign.updatesGutter.value)
        val mediaInset = textInset
        val writerOffscreen by remember(list) { derivedStateOf { list.firstVisibleItemIndex >= ReaderVisiblePost.LeadingSlot } }
        // Keep the shortcut out of the typing area. The same native sheet remains the post review entry.
        val showShortcut = lane != UpdateLane.Saved && writerOffscreen && !mirrorViewportImeOpen() && !editing
        UpdatesReaderViewport(list, dockEdge, showShortcut, header = {
            ReaderHorizontalRail(
                Modifier.heightIn(min = authoredChromeDp(56f)).padding(start = textInset, end = authoredChromeDp(8f)),
            ) {
                ReaderChromeLabel(
                    if (lane == UpdateLane.Saved) "Saved updates" else "Updates",
                    modifier = Modifier.semantics { heading() },
                    style = MaterialTheme.typography.headlineMedium.copy(letterSpacing = (-0.65).sp),
                    fontWeight = FontWeight.Medium,
                    color = ink,
                )
                Spacer(Modifier.weight(1f))
                if (lane != UpdateLane.Saved) Row(Modifier.padding(start=authoredChromeDp(10f)),
                    horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(10f))) {
                    ReaderControl("Stories", true, openStories) {
                        MirrorLucideIcon("LUpdateHalo", accent, Modifier.size(authoredChromeDp(20f)))
                    }
                    ReaderControl("Feed preferences", !busy && !mutating, { interests = true }) {
                        val strokeWidth=authoredChromeDp(1.4f)
                        Canvas(Modifier.size(authoredChromeDp(19f))) {
                            val side = size.width
                            val weight = strokeWidth.toPx()
                            for ((y, x) in listOf(.31f to .65f, .69f to .35f)) {
                                drawLine(accent, Offset(0f, side * y), Offset(side * (x - .14f), side * y), weight)
                                drawLine(accent, Offset(side * (x + .14f), side * y), Offset(side, side * y), weight)
                                drawCircle(accent, side * .115f, Offset(side * x, side * y), style = Stroke(weight))
                            }
                        }
                    }
                }
            }
            Row(
                Modifier.fillMaxWidth().padding(start = textInset - authoredChromeDp(8f), end = authoredChromeDp(8f)),
                verticalAlignment = Alignment.Top,
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
            ) {
                if (lane == UpdateLane.Saved) {
                    TextButton(onClick = leaveSaved, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) {
                        ReaderChromeLabel("Back to feed", color = accent)
                    }
                } else {
                    Row(
                        modifier = Modifier.weight(1f).horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
                    ) {
                        listOf(UpdateLane.ForYou, UpdateLane.Following).forEach { option ->
                            val active = option == lane
                            Column(
                                Modifier.clip(RoundedCornerShape(authoredChromeDp(12f)))
                                    .clickable(role = Role.Tab) { if (!active) switch(option) }
                                    .semantics { selected = active }
                                    .heightIn(min = 48.dp).padding(horizontal = authoredChromeDp(8f), vertical = authoredChromeDp(7f)),
                                horizontalAlignment = Alignment.Start,
                                verticalArrangement = Arrangement.Center,
                            ) {
                                ReaderChromeLabel(if (option == UpdateLane.ForYou) "For You" else "Following",
                                    style = MaterialTheme.typography.titleSmall,
                                    fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                                    color = if (active) ink else quiet)
                                Spacer(Modifier.padding(top = authoredChromeDp(4f)).size(width = authoredChromeDp(18f), height = authoredChromeDp(2f))
                                    .background(if (active) accent else Color.Transparent, CircleShape))
                            }
                        }
                    }
                }
                ReaderControl("Refresh feed", !busy && !mutating, { load(UpdateWindow(lane), false) }) {
                    MirrorLucideIcon("LRefreshCw", accent, Modifier.size(authoredChromeDp(19f)))
                }
            }
            // The tabs and inline writer share the same canvas; no second toolbar border.
            if(showFreshness && (waiting?.count ?: 0)>0) Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.Center){
                val n=waiting!!.count
                TextButton(onClick={load(UpdateWindow(lane),false)},enabled=!busy&&!mutating){
                    ReaderChromeLabel(if(waiting!!.hasMore) "99+ new posts" else if(n==1) "1 new post" else "$n new posts")
                }
            }
            if (place != null) ReaderHorizontalRail(Modifier.padding(horizontal = textInset),
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f))) {
                TextButton(onClick = { load(place, false) }, enabled = !busy && !mutating) { ReaderChromeLabel("Return to my place") }
                TextButton(onClick = { setPlace(null) }) { ReaderChromeLabel("Clear") }
            }
            message?.let { notice ->
                Column(Modifier.padding(horizontal = textInset, vertical = 10.dp)) {
                    Text(notice, color = quiet, style = MaterialTheme.typography.bodySmall)
                    if (undo != null || lastFailed != null) ReaderHorizontalRail(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f))) {
                        undo?.let { step ->
                            TextButton(onClick = { undoFeedback(step) }, enabled = !busy && !mutating) { ReaderChromeLabel("Undo") }
                        }
                        lastFailed?.let { failed ->
                            TextButton(onClick = { load(failed, rows.isNotEmpty() && failed == next) },
                                enabled = !busy && !mutating) { ReaderChromeLabel("Retry") }
                        }
                    }
                }
            }
            if (busy && rows.isEmpty()) {
                Text("Loading updates…", color = quiet, style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.padding(horizontal = textInset, vertical = 16.dp))
            }
            if (updated && rows.isEmpty() && message == null) Text(
                when (lane) {
                    UpdateLane.Saved -> "No saved updates you can read yet."
                    UpdateLane.Following -> "No posts from people you follow yet."
                    UpdateLane.ForYou -> "No eligible updates yet."
                },
                Modifier.padding(horizontal = textInset, vertical = 24.dp),
                color = quiet,
                style = MaterialTheme.typography.bodyMedium,
            )
            if (lane != UpdateLane.Saved) {
                ReaderInlineComposer(reader,postBuffer,canEditInline,textInset,accent,quiet,
                    open={compose(UpdateTarget())},media=composeMedia)
            }
        }, rows = {
                items(rows,key={it.id}) { note ->
                    ReaderNote(reader,note,textInset,mediaInset,lane=lane,snapshot=snapshot,canAct=!busy && !mutating,accented=place?.anchor == note.id,mark={
                        setPlace(UpdateWindow(lane,snapshot=snapshot,anchor=note.id))
                    },act={s,e->act(note,s,e)},reply={goToThread(ReaderReplyPlace(it))},savedContext={t->goToThread(ReaderReplyPlace(t.root,savedAnchor=t.reply,focusSaved=true))},followedContext={t->goToThread(ReaderReplyPlace(t.root,followed=t,focusFollowed=true))},quote={quoted=it},compose=compose,report={report=ReaderReportTarget(it)},authorAction={authorControl=it},follow={reviewFollow=it},manage={manage=it})
                }
                if (busy && rows.isNotEmpty()) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
        }) {
            FloatingActionButton(
            onClick = { compose(UpdateTarget()) },
            shape = RoundedCornerShape(authoredChromeDp(18f)),
            elevation = FloatingActionButtonDefaults.elevation(defaultElevation = 0.dp),
            containerColor = accent,
            modifier = Modifier.align(Alignment.BottomEnd).padding(end = authoredChromeDp(20f), bottom = authoredChromeDp(6f))
                .semantics { contentDescription = "Write an update" },
        ) {
            MirrorPhosphorIcon("PPencilSimpleBold", tint = app.pulse.ui.pulseInkOnAccent(accent),
                modifier = Modifier.size(authoredChromeDp(22f)))
        }
        }
    }
    LaunchedEffect(published){
        published?.let{message="Published.";onConsumed()}
    }
    quoted?.let{target->UpdatesQuotedOriginal(reader,target){
        quoted=null
        val origin=if(lane!=UpdateLane.ForYou || snapshot!=null)listOf(UpdateWindow(lane,snapshot=snapshot,anchor=target.quote)) else emptyList()
        val hops=(origin+nearby(exclude=target.quote)+UpdateWindow(lane)).distinct()
        ++epoch;busy=false;mutating=false
        load(hops.first(),false,hops.drop(1))
    }}
    if(!editing && manage==null && report==null)discussion?.let { at->
        val anchor=at.followed?.carrier ?: at.savedAnchor
        val done:()->Unit={
            goToThread(null)
            if(anchor!=null && (at.followed!=null || lane==UpdateLane.Saved)){
                val origin=if(lane!=UpdateLane.ForYou || snapshot!=null)listOf(UpdateWindow(lane,snapshot=snapshot,anchor=anchor)) else emptyList()
                val hops=(origin+nearby(exclude=anchor)+UpdateWindow(lane)).distinct()
                ++epoch;busy=false;mutating=false;load(hops.first(),false,hops.drop(1))
            }
        }
        val followed=at.followed
        if(at.focusFollowed && followed!=null)UpdatesFocusedReplyView(reader,UpdateSavedReplyTarget(followed.root,followed.reply),done,{goToThread(at.first())},followed)
        else if(at.focusSaved && anchor!=null)UpdatesFocusedReplyView(reader,UpdateSavedReplyTarget(at.root,anchor),done,{goToThread(at.first())})
        else ReaderDiscussion(reader,at,move=goToThread,onClose=done,onReply={compose(UpdateTarget(UpdatePublicationKind.Reply,at.root))},
            onShare={kind->compose(UpdateTarget(kind,at.root))},onPrivateLike={id,liked->rows=rows.map{if(it.id==id)it.copy(nodded=liked) else it}},
            onManage={item->manage=OwnerTarget(item.id,item.kind,item.audience=="public")},onReport={id->report=ReaderReportTarget(id,at.root)})
    }
    manage?.let { target->
        key(target.id){ReaderOwnerEditor(reader,target){refresh->
            manage=null
            if(refresh){
                ++epoch;busy=false;mutating=false;undo=null;waiting=null;showFreshness=false;setPlace(null)
                load(UpdateWindow(lane),false)
            }
        }}
    }
    fun refreshGraph(){
        invalidateFollows();++epoch;busy=false;mutating=false;undo=null;waiting=null;showFreshness=false
        val position=if(lane==UpdateLane.Saved)place?.takeIf{it.anchor!=null} else null
        load(position ?: UpdateWindow(lane),false)
    }
    reviewFollow?.let{target->key(target){UpdatesFollowDialog(reader,target){refresh->reviewFollow=null;if(refresh)refreshGraph()}}}
    if(search)UpdatesPublicSearch(reader){search=false}
    if(relationships)UpdatesManagedDialog(reader){refresh->relationships=false;if(refresh)refreshGraph()}
    authorControl?.let { c->
        AlertDialog(onDismissRequest={if(!mutating)authorControl=null},
            title={Text((if(c.block)"Block " else "Mute ")+c.author.name+"?")},
            text={Text(if(c.block)"This applies across Anuxeve, not just Updates." else "Their posts and related feed items won’t appear in Updates.")},
            dismissButton={TextButton(onClick={authorControl=null},enabled=!mutating){Text("Cancel")}},
            confirmButton={TextButton(onClick={applyAuthor(c)},enabled=!busy&&!mutating){Text(if(c.block)"Block account" else "Mute author")}})
    }
    report?.let {target->key(reader,target){ReaderReport(reader,target,onClose={report=null},onSent={
        report=null
        if(target.root==null){message="Report received. Its status is in Feed preferences → Reports I filed."}
        else{discussion?.takeIf{it.root==target.root}?.let{goToThread(it.copy(reportSent=true))}}
    })}}
    if(controls)UpdatesRankControlsDialog(reader,onClose={controls=false},onChanged={controls=false;refreshRankingChoices()})
    if(activity)UpdatesActivityDialog(reader,onClose={activity=false})
    if(receiptHistory)UpdatesReportHistoryView(reader,onClose={receiptHistory=false})
    if(cases)UpdatesCaseCenter(reader,onClose={cases=false})
    if (interests) ReaderInterests(reader,onClose={interests=false},openSearch={interests=false;search=true},openActivity={interests=false;activity=true},openCases={interests=false;cases=true},openReports={interests=false;receiptHistory=true},openRelationships={interests=false;relationships=true},openControls={interests=false;controls=true},onSaved={interests=false;refreshRankingChoices()},openSaved={
        val id=list.layoutInfo.visibleItemsInfo.firstOrNull{visible->rows.any{it.id==visible.key}}?.key as? String
        val allowed=id!=null && (lane!=UpdateLane.ForYou || snapshot!=null)
        interests=false;openSaved(if(allowed) UpdateWindow(lane,snapshot=snapshot,anchor=id) else UpdateWindow(lane))
    })
}

@Composable
private fun readerFloor(): Color {
    val surface = MaterialTheme.colorScheme.surface
    return if (app.pulse.ui.LocalPulseUiTheme.current != app.pulse.ui.PulseUiTheme.GLASS ||
        app.pulse.ui.LocalPulseHighContrast.current) surface
        else if (surface.luminance() < 0.35f) MirrorArt.Bg else Color(0xFFF6F1EB)
}

@Composable
private fun Modifier.readerFeedCanvas(): Modifier {
    val floor = readerFloor()
    if (app.pulse.ui.LocalPulseUiTheme.current != app.pulse.ui.PulseUiTheme.GLASS ||
        app.pulse.ui.LocalPulseHighContrast.current) return background(floor)
    // Local to the top edge: long feeds never get an opaque gradient card.
    val top = if (floor.luminance() < .35f) Color(0xFF302624) else Color(0xFFF2E5DB)
    val depthDp=authoredChromeDp(220f)
    val depth = with(androidx.compose.ui.platform.LocalDensity.current) { depthDp.toPx() }
    return background(Brush.verticalGradient(listOf(top, floor), endY = depth))
}

@Composable
private fun ReaderHairline(modifier:Modifier = Modifier) {
    val contrast=app.pulse.ui.LocalPulseHighContrast.current
    val scheme=MaterialTheme.colorScheme
    HorizontalDivider(modifier, thickness=if(contrast) 1.dp else Dp.Hairline,
        color=if(contrast) scheme.outline else scheme.onSurface.copy(alpha=.13f))
}

@Composable
private fun readerAccent(): Color {
    val material = MaterialTheme.colorScheme
    return if (app.pulse.ui.LocalPulseUiTheme.current == app.pulse.ui.PulseUiTheme.GLASS &&
        !app.pulse.ui.LocalPulseHighContrast.current) {
        if (material.surface.luminance() < 0.35f) BotanicalChrome.accent else Color(0xFF743E34)
    } else material.primary
}

@Composable
private fun ReaderControl(label: String, enabled: Boolean, onClick: () -> Unit, content: @Composable () -> Unit) {
    val shape = CircleShape
    val contrast = app.pulse.ui.LocalPulseHighContrast.current
    val opticalSize=authoredChromeDp(48f)
    Box(
        Modifier.size(maxOf(48.dp,opticalSize)).clip(shape)
            .clickable(enabled = enabled, role = Role.Button, onClick = onClick)
            .semantics { contentDescription = label },
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.size(opticalSize)
            .then(if (contrast) Modifier.border(authoredChromeDp(1f), MaterialTheme.colorScheme.outline, shape) else Modifier),
            contentAlignment=Alignment.Center) { content() }
    }
}

/** Text remains in the native semantics tree in full, even if a bounded heading
 * must ellipsize. Use only for structural chrome, not post text, names or drafts. */
@Composable
private fun ReaderChromeLabel(text:String,modifier:Modifier=Modifier,style:TextStyle=LocalTextStyle.current,
    color:Color=Color.Unspecified,fontWeight:FontWeight?=null) {
    Text(text,modifier=modifier,style=authoredChromeTextStyle(style),color=color,fontWeight=fontWeight,
        maxLines=1,softWrap=false,overflow=TextOverflow.Ellipsis)
}

@Composable
private fun ReaderChromeTextButton(onClick:()->Unit,enabled:Boolean=true,horizontalPadding:Float=12f,
    content:@Composable RowScope.()->Unit) {
    TextButton(onClick=onClick,enabled=enabled,
        contentPadding=PaddingValues(horizontal=authoredChromeDp(horizontalPadding),vertical=authoredChromeDp(8f)),
        content=content)
}

/** Native scroll owns the axis and focus if space runs out; the rail never stacks. */
@Composable
private fun ReaderHorizontalRail(modifier:Modifier=Modifier,
    horizontalArrangement:Arrangement.Horizontal=Arrangement.Start, content:@Composable RowScope.()->Unit) {
    BoxWithConstraints(modifier.fillMaxWidth()){
        val laneWidth=maxWidth
        Row(Modifier.horizontalScroll(rememberScrollState()).widthIn(min=laneWidth),
            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=horizontalArrangement,content=content)
    }
}

@Composable
private fun ReaderReachableRail(actions:@Composable ()->Unit,trailing:@Composable ()->Unit){
    ReaderHorizontalRail {
        Row(verticalAlignment=Alignment.CenterVertically){actions()}
        Spacer(Modifier.weight(1f))
        Box(Modifier.padding(start=authoredChromeDp(6f)),contentAlignment=Alignment.CenterEnd){trailing()}
    }
}

@Composable
private fun ReaderPrivateLike(liked:Boolean,enabled:Boolean,change:()->Unit) {
    val scheme=MaterialTheme.colorScheme
    val soft=app.pulse.ui.LocalPulseUiTheme.current==app.pulse.ui.PulseUiTheme.GLASS && !app.pulse.ui.LocalPulseHighContrast.current
    val primary=readerAccent()
    val fill=if(liked)primary else if(soft){if(scheme.surface.luminance()<.35f)Color(0xFF533C38) else Color(0xFFEBD5CB)}else scheme.secondaryContainer
    val tint=if(liked)app.pulse.ui.pulseInkOnAccent(primary) else if(soft)primary else scheme.onSecondaryContainer
    Box(Modifier.heightIn(min=48.dp).clip(CircleShape).clickable(enabled=enabled,role=Role.Button,
        onClickLabel=if(liked)"Remove private like" else "Like privately",onClick=change)
        .semantics { stateDescription=if(liked)"Liked privately" else "Not liked" },contentAlignment=Alignment.Center) {
        Row(Modifier.background(fill,CircleShape)
            .then(if(app.pulse.ui.LocalPulseHighContrast.current)Modifier.border(1.dp,scheme.outline,CircleShape)else Modifier)
            .padding(horizontal=authoredChromeDp(13f),vertical=authoredChromeDp(7f)),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(5f))){
            MirrorLucideIcon("LHeart",tint,Modifier.size(authoredChromeDp(17f)));ReaderChromeLabel(if(liked)"Liked" else "Like",style=MaterialTheme.typography.labelLarge,color=tint)
        }
    }
}
@Composable
private fun ReaderNote(reader:PulseRepository,n:UpdateNote,textInset:Dp,mediaInset:Dp,lane:UpdateLane,snapshot:String?,canAct:Boolean,accented:Boolean,mark:()->Unit,act:(UpdateSignal,Boolean)->Unit,reply:(String)->Unit,savedContext:(UpdateSavedReplyTarget)->Unit,followedContext:(UpdateFollowedReplyTarget)->Unit,quote:(UpdateQuoteTarget)->Unit,compose:(UpdateTarget)->Unit,report:(String)->Unit,authorAction:(AuthorControl)->Unit,follow:(UpdateFollowTarget)->Unit,manage:(OwnerTarget)->Unit) {
    val library=lane==UpdateLane.Saved
    var more by remember(n.id) { mutableStateOf(false) }
    var menu by remember(n.id) { mutableStateOf(false) }
    val quiet=MaterialTheme.colorScheme.onSurfaceVariant
    // Separate posts with a quiet inset rule and whitespace rather than
    // drawing a container around the author, body, media and actions.
    ReaderHairline(Modifier.padding(start=textInset, end=textInset))
    Column(Modifier.fillMaxWidth().padding(top=authoredChromeDp(15f),bottom=authoredChromeDp(9f)),verticalArrangement=Arrangement.spacedBy(authoredChromeDp(7f))) {
        Column(Modifier.fillMaxWidth().padding(horizontal=textInset)) {
        if(accented) Text("Saved reading position",style=MaterialTheme.typography.labelSmall)
        if(n.kind=="repost") Text(n.author.name+" reposted",style=MaterialTheme.typography.labelSmall)
        Row(verticalAlignment=Alignment.CenterVertically) {
            val author=if(n.kind=="repost") n.original?.author ?: n.author else n.author
            ReaderAvatar(reader,author);Spacer(Modifier.width(authoredChromeDp(10f)))
            val authorDate=if(n.kind=="repost")n.original?.createdAt else n.createdAt
            val authorAudience=if(n.kind=="repost")n.original?.audience else n.audience
            val published=remember(authorDate){runCatching { java.time.OffsetDateTime.parse(authorDate).toInstant() }.getOrNull()}
            val time=published?.let { android.text.format.DateUtils.getRelativeTimeSpanString(it.toEpochMilli(),System.currentTimeMillis(),60_000L,android.text.format.DateUtils.FORMAT_ABBREV_RELATIVE).toString()+" · " }.orEmpty()
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(author.name, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.titleSmall.copy(fontSize=15.sp,letterSpacing=(-0.15).sp))
                Text(time + when(authorAudience){"public"->"Public";"connections"->"Connections";else->""},
                    style = MaterialTheme.typography.labelSmall, color = quiet)
            }
            Box { IconButton(onClick={menu=true},enabled=canAct,modifier=Modifier.semantics{contentDescription="More update actions"}){
                MirrorLucideIcon("LEllipsis",quiet,Modifier.size(authoredChromeDp(20f))) }
                DropdownMenu(expanded=menu,onDismissRequest={menu=false}) {
                    DropdownMenuItem(text={Text("Keep my place")},onClick={menu=false;mark()})
                    DropdownMenuItem(text={Text(if(n.saved)"Unsave" else "Save privately")},onClick={menu=false;act(UpdateSignal.Save,!n.saved)})
                    if(!library) DropdownMenuItem(text={Text("Hide post")},onClick={menu=false;act(UpdateSignal.Hide,true)})
                    if(n.kind=="repost" && n.author.id!=author.id && n.author.id!=reader.viewerId){
                        DropdownMenuItem(text={Text("Following options · "+n.author.name+" (reposted)")},onClick={menu=false;follow(UpdateFollowTarget(n.id,n.author.id,"reposter"))})
                    }
                    if(author.id!=reader.viewerId){
                        DropdownMenuItem(text={Text("Following options · "+author.name)},onClick={menu=false;follow(UpdateFollowTarget(n.id,author.id,"author"))})
                        if(!library) DropdownMenuItem(text={Text("Mute "+author.name)},onClick={menu=false;authorAction(AuthorControl(author,false))})
                        DropdownMenuItem(text={Text("Block "+author.name)},onClick={menu=false;authorAction(AuthorControl(author,true))})
                    }
                    if(n.author.id==reader.viewerId) DropdownMenuItem(text={Text(if(n.kind=="repost")"Manage your repost" else "Manage your update")},onClick={menu=false;manage(OwnerTarget(n.id,n.kind,n.audience=="public"))})
                    if(n.author.id != reader.viewerId) DropdownMenuItem(text={Text("Report update")},onClick={menu=false;report(n.id)})
                    if(!library) DropdownMenuItem(text={Text("Not interested")},onClick={menu=false;act(UpdateSignal.NotInterested,true)})
                }
            }
        }
        }
        val media=if(n.kind=="repost") n.original?.media.orEmpty() else n.media
        Column(Modifier.fillMaxWidth().padding(horizontal=textInset)) {
        val body = if(n.kind=="repost") n.original?.body.orEmpty() else n.body
        val end = if(body.codePointCount(0,body.length)>220) body.offsetByCodePoints(0,220) else body.length
        if(body.isNotEmpty()) Text(if(!more && end<body.length) body.substring(0,end)+"…" else body,style=MaterialTheme.typography.bodyLarge.copy(fontSize=16.sp,lineHeight=23.sp,letterSpacing=0.sp))
        if(end<body.length) TextButton(onClick={more=!more}){Text(if(more)"Show less" else "Read more")}
        }
        if(media.isNotEmpty()) Column(Modifier.fillMaxWidth().padding(horizontal=mediaInset),verticalArrangement=Arrangement.spacedBy(4.dp)){ ReaderMedia(reader,media) }
        Column(Modifier.fillMaxWidth().padding(horizontal=textInset)) {
        if(n.kind=="quote") {
            n.original?.let { original->
                Text(original.author.name,fontWeight=FontWeight.Bold)
                if(original.body.isNotEmpty())Text(original.body+if(original.truncated)"…" else "")
                TextButton(onClick={quote(UpdateQuoteTarget(n.id,original.id,library))},enabled=canAct){Text("Open original")}
            }
                ?: Text("Original unavailable",style=MaterialTheme.typography.bodySmall)
        }

        val actions: @Composable () -> Unit = {
        val root=if(n.kind=="repost")n.original?.id else n.id
        var repostMenu by remember(n.id){mutableStateOf(false)}
        if(library && n.saved && n.kind=="reply")n.parentId?.let{UpdateSavedReplyTarget(it,n.id)}?.takeIf{it.valid()}?.let{t->
            ReaderChromeTextButton(onClick={savedContext(t)},enabled=canAct,horizontalPadding=5f){ReaderChromeLabel("View conversation")}
        }
        if(root!=null && n.kind!="reply"){
            ReaderChromeTextButton(onClick={reply(root)},enabled=canAct,horizontalPadding=5f){
                MirrorLucideIcon("LMessageCircle",quiet,Modifier.size(authoredChromeDp(18f)));Spacer(Modifier.width(authoredChromeDp(5f)));ReaderChromeLabel("Reply",color=quiet,style=MaterialTheme.typography.labelMedium)}
            if(n.kind!="quote")Box{
                ReaderChromeTextButton(onClick={repostMenu=true},enabled=canAct,horizontalPadding=5f){
                    MirrorLucideIcon("LRepeat",quiet,Modifier.size(authoredChromeDp(18f)));Spacer(Modifier.width(authoredChromeDp(4f)));ReaderChromeLabel("Repost",color=quiet,style=MaterialTheme.typography.labelMedium)}
                DropdownMenu(expanded=repostMenu,onDismissRequest={repostMenu=false}){
                    DropdownMenuItem(text={Text("Repost")},onClick={repostMenu=false;compose(UpdateTarget(UpdatePublicationKind.Repost,root))})
                    DropdownMenuItem(text={Text("Quote")},onClick={repostMenu=false;compose(UpdateTarget(UpdatePublicationKind.Quote,root))})
                }
            }
        }
        }
        val like:@Composable ()->Unit = {ReaderPrivateLike(n.nodded,canAct){act(UpdateSignal.Nod,!n.nodded)}}
        ReaderReachableRail(actions=actions,trailing=like)
        n.followedTarget(lane,snapshot)?.let { target->n.followedReply?.let{r->
            Row(Modifier.fillMaxWidth().heightIn(min=48.dp).clickable(enabled=canAct,role=Role.Button,onClickLabel="Open followed reply"){followedContext(target)}.padding(vertical=6.dp),verticalAlignment=Alignment.Top){
                MirrorLucideIcon("LCornerDownRight",quiet,Modifier.padding(top=3.dp).size(authoredChromeDp(13f)));Spacer(Modifier.width(7.dp))
                Column {
                    Row{Text(r.name,fontWeight=FontWeight.Bold,style=MaterialTheme.typography.labelMedium); Text(" replied",style=MaterialTheme.typography.labelMedium,color=quiet)}
                    Text(r.body.ifEmpty{if(r.mediaCount>0)"Media reply" else ""}+(if(r.hasMoreText)"…" else ""),style=MaterialTheme.typography.bodyMedium)
                }
            }
        }}
        }
    }
}
@Composable
internal fun ReaderMedia(reader:PulseRepository,items:List<UpdateAttachment>) {
    var selectedID by remember{mutableStateOf<String?>(null)}
    if(items.isEmpty())return
    val index=items.indexOfFirst{it.id==selectedID}.takeIf{it>=0} ?: 0
    val media=items[index]
    LaunchedEffect(media.id){selectedID=media.id}
    val poster=media.mime=="video/mp4"
    var viewing by remember(media.id){mutableStateOf(false)}
    var attempt by remember(media.id){mutableIntStateOf(0)}
    var failed by remember(media.id,attempt){mutableStateOf(false)}
    val picture by produceState<Pair<String,androidx.compose.ui.graphics.ImageBitmap>?>(null,reader,media.id,attempt) {
        value=null
        if(poster && !media.hasPoster){failed=true;return@produceState}
        val bytes=reader.updatePicture(media.id,media.mime,poster).getOrNull()
        val image=bytes?.let { withContext(Dispatchers.Default){ readUpdateBitmap(it,1500) } }
        if(reader.attachmentSessionKey()!=null){value=image?.let { media.id to it };failed=image==null}
    }
    val bitmap=picture?.takeIf{it.first==media.id}?.second
    bitmap?.let { img -> Image(img,contentDescription=media.description.ifBlank{if(poster)"Video preview" else "Photo"},
        modifier=NativePhotoFrameModifier(img.width.toDouble()/img.height).clip(RoundedCornerShape(16.dp))
            .clickable(role=Role.Button,onClickLabel=if(poster)"Play video" else "Open photo"){viewing=true},contentScale=ContentScale.Fit) }
    if(bitmap==null) { if(poster && !media.hasPoster)Text("No video preview",style=MaterialTheme.typography.labelSmall) else if(failed) TextButton(onClick={attempt++}){Text("Picture unavailable · Retry")} else LinearProgressIndicator(Modifier.fillMaxWidth()) }
    if(poster) {
        TextButton(onClick={viewing=true}){Text("Play video")}
        if(viewing) UpdateMovieDialog(reader,media.id,onClose={viewing=false})
    } else if(viewing) ReaderPhotoDialog(reader,items.filter{it.mime=="image/jpeg" || it.mime=="image/png"},media.id){viewing=false}
    if(items.size>1) ReaderHorizontalRail(horizontalArrangement=Arrangement.End) {
        ReaderChromeTextButton(enabled=index>0,onClick={items.getOrNull(index-1)?.let{selectedID=it.id}}){ReaderChromeLabel("Previous",style=MaterialTheme.typography.labelSmall)}
        ReaderChromeLabel("%02d / %02d".format(index+1,items.size),Modifier.clip(RoundedCornerShape(authoredChromeDp(5f)))
            .background(readerAccent().copy(alpha=.16f)).padding(horizontal=authoredChromeDp(7f),vertical=authoredChromeDp(3f)),style=MaterialTheme.typography.labelSmall)
        ReaderChromeTextButton(enabled=index+1<items.size,onClick={items.getOrNull(index+1)?.let{selectedID=it.id}}){ReaderChromeLabel("Next",style=MaterialTheme.typography.labelSmall)}
    }
}

private fun readUpdateBitmap(bytes:ByteArray,maxSide:Int):androidx.compose.ui.graphics.ImageBitmap? {
    val bounds=BitmapFactory.Options().apply{inJustDecodeBounds=true}
    BitmapFactory.decodeByteArray(bytes,0,bytes.size,bounds)
    if(bounds.outWidth !in 1..6000 || bounds.outHeight !in 1..6000 || bounds.outWidth.toLong()*bounds.outHeight>16_000_000L)return null
    var step=1
    while(maxOf(bounds.outWidth,bounds.outHeight)/step>maxSide)step*=2
    return BitmapFactory.decodeByteArray(bytes,0,bytes.size,BitmapFactory.Options().apply{inSampleSize=step})?.asImageBitmap()
}
@Composable
private fun ReaderPhotoDialog(reader:PulseRepository,photos:List<UpdateAttachment>,initial:String,close:()->Unit) {
    var selected by remember(reader,initial){mutableStateOf(initial)}
    var attempt by remember(reader){mutableIntStateOf(0)}
    val life by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
    val active=life.isAtLeast(Lifecycle.State.RESUMED)
    val index=photos.indexOfFirst{it.id==selected}
    val asset=photos.getOrNull(index)
    val signedKey=reader.attachmentSessionKey()
    // Image state is a child of the current account, photo and foreground. A
    // previously decoded bitmap can never cover the next selection or an expiry.
    key(reader,signedKey,selected,active,attempt){
        var bitmap by remember{mutableStateOf<androidx.compose.ui.graphics.ImageBitmap?>(null)}
        var problem by remember{mutableStateOf<String?>(null)}
        LaunchedEffect(Unit) {
            if(!active || asset==null || signedKey==null || asset.mime !in setOf("image/jpeg","image/png"))return@LaunchedEffect
            val data=reader.updatePicture(asset.id,asset.mime,false).getOrNull()
            val image=data?.let{withContext(Dispatchers.Default){readUpdateBitmap(it,2000)}}
            if(reader.attachmentSessionKey()!=signedKey)return@LaunchedEffect
            bitmap=image
            if(image==null){problem="This photo is unavailable.";return@LaunchedEffect}
            delay(60_000);bitmap=null;problem="Photo preview expired."
        }
        if(active)ReaderSocialPage(onDismissRequest=close,title="Photo",dismissButton={ReaderChromeTextButton(onClick=close){ReaderChromeLabel("Close")}},
            confirmButton={},text={inlineHeader->
                BoxWithConstraints(Modifier.fillMaxSize()){
                    val caption=asset?.description?.takeIf{bitmap!=null && it.isNotBlank()}
                    val short=inlineHeader!=null || readerScrollablePhoto(maxHeight,authoredChromeDp(180f))
                    val photoScroll=rememberScrollState()
                    val previewHeight=readerShortPhotoHeight(maxHeight,authoredChromeDp(96f),authoredChromeDp(16f))
                    val bodyModifier=if(short)Modifier.fillMaxSize().verticalScroll(photoScroll) else Modifier.fillMaxSize()
                    Column(bodyModifier) {
                        inlineHeader?.invoke()
                        Column(Modifier.fillMaxWidth().then(if(short)Modifier else Modifier.weight(1f))
                            .padding(horizontal=authoredChromeDp(12f),vertical=authoredChromeDp(8f))){
                            Box(Modifier.fillMaxWidth().then(if(short)Modifier.heightIn(min=previewHeight) else Modifier.weight(1f)),contentAlignment=Alignment.Center){
                                val image=bitmap
                                if(asset==null || signedKey==null)Text("This photo is no longer available.")
                                else if(image!=null)Image(image,contentDescription=asset.description.ifBlank{"Photo"},
                                    modifier=if(short)Modifier.fillMaxWidth().height(previewHeight) else Modifier.fillMaxSize(),contentScale=ContentScale.Fit)
                                else if(problem!=null)Column(horizontalAlignment=Alignment.CenterHorizontally){
                                    Text(problem.orEmpty());TextButton(onClick={attempt++}){Text("Check photo again")}
                                }else CircularProgressIndicator(Modifier.semantics{contentDescription="Opening photo"})
                            }
                            if(caption!=null)Text(caption,modifier=Modifier.fillMaxWidth()
                                .then(if(short)Modifier else Modifier.heightIn(max=authoredChromeDp(84f)).verticalScroll(rememberScrollState()))
                                .clearAndSetSemantics{},style=MaterialTheme.typography.bodyMedium)
                            if(photos.size>1)ReaderHorizontalRail(horizontalArrangement=Arrangement.SpaceBetween){
                                ReaderChromeTextButton(enabled=index>0,onClick={photos.getOrNull(index-1)?.let{selected=it.id}}){ReaderChromeLabel("Previous")}
                                ReaderChromeLabel((index+1).toString()+" of "+photos.size,Modifier.padding(top=authoredChromeDp(12f)))
                                ReaderChromeTextButton(enabled=index>=0 && index+1<photos.size,onClick={photos.getOrNull(index+1)?.let{selected=it.id}}){ReaderChromeLabel("Next")}
                            }
                        }
                    }
                }
            })
    }
}
/** App-private playback files survive only an abnormal exit. Sweep prior processes on the
 * next reader entry; don't disturb another reader or movie open in this process. */
private object UpdateMovieFiles {
    private val session=UUID.randomUUID().toString()
    private val filename=Regex("anuxeve-update-[a-f0-9-]{36}\\.[a-zA-Z0-9-]+\\.mp4")
    private var initialized=false
    @Synchronized fun prepare(dir:java.io.File){
        if(initialized)return
        dir.listFiles()?.forEach { f->if(f.isFile && (filename.matches(f.name) && !f.name.startsWith("anuxeve-update-"+session+"."))) f.delete() }
        initialized=true
    }
    fun create(dir:java.io.File):java.io.File {prepare(dir);return java.io.File.createTempFile("anuxeve-update-"+session+".",".mp4",dir)}
}
@Composable private fun UpdateMovieDialog(reader:PulseRepository,id:String,onClose:()->Unit){
    val context=androidx.compose.ui.platform.LocalContext.current
    var paused by remember(id){mutableStateOf(false)}
    var revoked by remember(id){mutableStateOf(false)}
    LaunchedEffect(reader,id){
        while(!revoked){
            delay(10_000)
            if(reader.attachmentSessionKey()==null || reader.reviewUpdateMovie(id).isFailure) revoked=true
        }
    }
    androidx.compose.ui.window.Dialog(onDismissRequest=onClose){
        Surface(shape=RoundedCornerShape(12.dp)){
            BoxWithConstraints(Modifier.fillMaxWidth().shellDestinationViewport(dockFootprint=null)){
                val edge=authoredChromeDp(12f)
                val short=readerScrollableHeader(maxHeight,authoredChromeDp(146f))
                val controlBand=maxOf(48.dp,authoredChromeDp(48f))
                val preview=readerVideoHeight(maxWidth,maxHeight,edge,controlBand,
                    authoredChromeDp(96f),authoredChromeDp(460f),short)
                val videoScroll=rememberScrollState()
                val body=if(short)Modifier.verticalScroll(videoScroll) else Modifier
                Column(Modifier.fillMaxWidth().then(body).padding(edge)){
                    if(revoked) Text("This video is no longer available.")
                    else Box(Modifier.fillMaxWidth().height(preview)){
                        app.pulse.feature.stories.VerifiedLocalVideoStage(identity="updates:"+id,paused=paused,
                            owns={!revoked && reader.attachmentSessionKey()!=null},load={
                                var temp:java.io.File?=null
                                try{
                                    val bytes=reader.updateMovie(id).getOrThrow()
                                    withContext(Dispatchers.IO){
                                        val file=UpdateMovieFiles.create(context.cacheDir)
                                        temp=file;file.writeBytes(bytes);file.absolutePath
                                    }.also {check(reader.attachmentSessionKey()!=null && !revoked)}
                                }catch(e:Exception){temp?.delete();throw e}
                            },onFinish=onClose)
                    }
                    ReaderHorizontalRail {
                        if(!revoked)ReaderChromeTextButton(onClick={paused=!paused}){ReaderChromeLabel(if(paused)"Resume" else "Pause")}
                        Spacer(Modifier.weight(1f))
                        ReaderChromeTextButton(onClick=onClose){ReaderChromeLabel("Close video")}
                    }
                }
            }
        }
    }
}

@Composable
private fun ReaderAvatar(reader:PulseRepository,a:UpdateAuthor) {
    val mediaKey=a.id+":"+(a.avatar?:"")
    val current by produceState<Pair<String,androidx.compose.ui.graphics.ImageBitmap>?>(null,reader,mediaKey){
        value=null
        val path=a.avatar ?: return@produceState
        val b=reader.readProfileAvatar(a.id,path).getOrNull()?:return@produceState
        val bm=withContext(Dispatchers.Default){
            val bounds=BitmapFactory.Options().apply{inJustDecodeBounds=true};BitmapFactory.decodeByteArray(b,0,b.size,bounds)
            if(bounds.outWidth<1 || bounds.outHeight<1 || bounds.outWidth.toLong()*bounds.outHeight>16_000_000L) null
            else{var sample=1;while(maxOf(bounds.outWidth,bounds.outHeight)/sample>80)sample*=2
                BitmapFactory.decodeByteArray(b,0,b.size,BitmapFactory.Options().apply{inSampleSize=sample})?.asImageBitmap()}
        }
        if(reader.attachmentSessionKey()!=null)value=bm?.let{mediaKey to it}
    }
    Box(Modifier.size(authoredChromeDp(40f)).clip(androidx.compose.foundation.shape.CircleShape).background(MaterialTheme.colorScheme.surfaceVariant),contentAlignment=Alignment.Center){
        current?.takeIf{it.first==mediaKey}?.second?.let{Image(it,null,Modifier.fillMaxSize(),contentScale=ContentScale.Crop)}
            ?: ReaderChromeLabel(a.name.trim().take(1).uppercase(),style=MaterialTheme.typography.labelSmall)
    }
}

@Composable
private fun ReaderDiscussion(reader:PulseRepository,at:ReaderReplyPlace,move:(ReaderReplyPlace)->Unit,onClose:()->Unit,onReply:()->Unit,
    onShare:(UpdatePublicationKind)->Unit,onPrivateLike:(String,Boolean)->Unit,onManage:(UpdateNote)->Unit,onReport:(String)->Unit){
    val root=at.root;val order=at.order;val cursor=at.cursor
    var refresh by remember(root){mutableIntStateOf(0)}
    var saveNotice by remember(reader,root,order,cursor){mutableStateOf<String?>(null)}
    fun changeOrder(to:UpdateReplyOrder){move(at.first(to));refresh++}
    key(reader,root,order,cursor,refresh){
        var page by remember{mutableStateOf<UpdateThreadPage?>(null)}
        var full by remember{mutableStateOf<UpdateNote?>(null)}
        var liking by remember{mutableStateOf(false)}
        val actions=rememberCoroutineScope()
        fun like(){
            val old=full ?: return
            if(liking || page?.parent?.confirms(old)!=true)return
            val sessionKey=reader.attachmentSessionKey() ?: return
            val after = !old.nodded
            liking=true
            actions.launch{
                try {
                    reader.markUpdate(old.id,UpdateSignal.Nod,after).getOrThrow()
                    if(reader.attachmentSessionKey()==sessionKey && full?.id==old.id && page?.parent?.confirms(old)==true){
                        full=old.copy(nodded=after);onPrivateLike(old.id,after)
                    }
                }catch(cancel:kotlinx.coroutines.CancellationException){throw cancel}
                catch(e:Exception){if(reader.attachmentSessionKey()==sessionKey)saveNotice="Your like wasn’t confirmed. Refresh to check the current state."}
                finally{liking=false}
            }
        }
        var busy by remember{mutableStateOf(true)}
        var problem by remember{mutableStateOf<String?>(null)}
        LaunchedEffect(Unit){
            val detail=reader.readDiscussionPost(root).getOrNull()
            if(reader.attachmentSessionKey()==null)return@LaunchedEffect
            val result=reader.readUpdateThread(UpdateThreadWindow(root,order,cursor))
            if(reader.attachmentSessionKey()==null)return@LaunchedEffect
            busy=false
            result.onSuccess{verified->full=detail?.takeIf(verified.parent::confirms);page=verified}.onFailure{cause->
                problem=when((cause as? PulseApiException)?.status){
                    404->"This discussion is no longer available."
                    409->"This reply page changed. Open its first page again."
                    429->"Too many requests. Wait a minute before refreshing."
                    else->"Replies are unavailable. No saved copy is shown."
                }
            }
            if(page!=null){delay(60_000);full=null;page=null;busy=true;refresh++} // Hide prior data before revalidating the same signed page.
        }
        ReaderSocialPage(onDismissRequest=onClose,title="Post",text={inlineHeader->
            BoxWithConstraints(Modifier.fillMaxSize()) {
                val pagerInline=inlineHeader!=null || readerScrollablePager(maxHeight,authoredChromeDp(154f))
                val pager:@Composable ()->Unit={
                    ReaderHorizontalRail(Modifier.padding(horizontal=authoredChromeDp(18f)),horizontalArrangement=Arrangement.SpaceBetween){
                        if(at.hasPrevious)ReaderChromeTextButton(enabled=!busy,onClick={move(at.previous())}){ReaderChromeLabel("Previous")}
                        else if(at.clipped)ReaderChromeTextButton(enabled=!busy,onClick={changeOrder(order)}){ReaderChromeLabel("First page")}
                        ReaderChromeTextButton(enabled=!busy,onClick={refresh++}){ReaderChromeLabel("Refresh")}
                        page?.next?.let{n->ReaderChromeTextButton(onClick={move(at.next(n))}){ReaderChromeLabel("Next")}}
                    }
                }
                val bodyInset=authoredChromeDp(18f)
                val bodyGap=authoredChromeDp(8f)
                Column(Modifier.fillMaxSize()) {
                    LazyColumn(Modifier.fillMaxWidth().weight(1f,fill=false)){
                        if(inlineHeader!=null)item{inlineHeader()}
                        item{
                            Column(Modifier.fillMaxWidth().padding(horizontal=bodyInset).padding(top=bodyGap)){
                                ReaderHorizontalRail(horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(6f))){
                                    UpdateReplyOrder.entries.forEach{o->FilterChip(selected=order==o,onClick={if(order!=o)changeOrder(o)},label={ReaderChromeLabel(o.label)})}
                                }
                                saveNotice?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
                                if(at.reportSent)Text("Reply report received.",style=MaterialTheme.typography.bodySmall)
                                if(at.published)Text(if(page!=null)"Reply published. Showing a fresh "+order.label+" page." else "Reply published.",style=MaterialTheme.typography.bodySmall)
                                if(order==UpdateReplyOrder.Relevant)Text("Thread author first, then people you follow, then your replies. Newest first in each group.",style=MaterialTheme.typography.bodySmall)
                                if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
                                problem?.let{Text(it);ReaderChromeTextButton(onClick={changeOrder(order)}){ReaderChromeLabel("Open first page")}}
                            }
                        }
                        page?.let{p->
                            item{Column(Modifier.fillMaxWidth().padding(horizontal=bodyInset)){
                        Row(Modifier.fillMaxWidth().padding(vertical=10.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(10.dp)){
                            ReaderAvatar(reader,p.parent.author);Text(p.parent.author.name,style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.SemiBold)
                        }
                        val verified=full?.takeIf(p.parent::confirms)
                        if(verified!=null) {
                            if(verified.body.isNotEmpty())Text(verified.body,style=MaterialTheme.typography.bodyLarge)
                            if(verified.media.isNotEmpty())ReaderMedia(reader,verified.media)
                            if(verified.kind=="quote")Text(verified.original?.let{it.author.name+": "+it.body+(if(it.truncated)"…" else "")} ?: "Original unavailable",style=MaterialTheme.typography.bodyMedium)
                            var shareMenu by remember(verified.id){mutableStateOf(false)}
                            ReaderHorizontalRail(horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(8f))){
                                ReaderChromeTextButton(onClick=onReply){MirrorLucideIcon("LMessageCircle",readerAccent(),Modifier.size(authoredChromeDp(18f)));Spacer(Modifier.width(authoredChromeDp(4f)));ReaderChromeLabel("Reply")}
                                if(verified.kind=="post") Box{
                                    ReaderChromeTextButton(onClick={shareMenu=true}){MirrorLucideIcon("LRepeat",readerAccent(),Modifier.size(authoredChromeDp(18f)));Spacer(Modifier.width(authoredChromeDp(4f)));ReaderChromeLabel("Repost")}
                                    DropdownMenu(shareMenu,onDismissRequest={shareMenu=false}){
                                        DropdownMenuItem(text={Text("Repost")},onClick={shareMenu=false;onShare(UpdatePublicationKind.Repost)})
                                        DropdownMenuItem(text={Text("Quote")},onClick={shareMenu=false;onShare(UpdatePublicationKind.Quote)})
                                    }
                                }
                                ReaderPrivateLike(verified.nodded,!liking){like()}
                            }
                        } else {
                            if(p.parent.body.isNotEmpty())Text(p.parent.body+if(p.parent.hasMore)"…" else "")
                            Text("Full post unavailable. Showing the verified preview.",style=MaterialTheme.typography.bodySmall)
                        }
                        ReaderChromeLabel("Replies",Modifier.padding(vertical=authoredChromeDp(12f)).semantics{heading()},style=MaterialTheme.typography.titleMedium)
                        HorizontalDivider()
                    }};if(p.items.isEmpty())item{Text("No replies you can see on this page.",Modifier.padding(horizontal=bodyInset))}
                    items(p.items,key={it.id}){note->Column(Modifier.fillMaxWidth().padding(horizontal=bodyInset,vertical=bodyGap)){
                        Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){ReaderAvatar(reader,note.author);Text(note.author.name,fontWeight=FontWeight.SemiBold)};if(note.body.isNotEmpty())Text(note.body)
                        if(note.media.isNotEmpty())ReaderMedia(reader,note.media)
                        var options by remember(note.id){mutableStateOf(false)}
                        ReaderHorizontalRail {
                            ReaderChromeTextButton(onClick=onReply){MirrorLucideIcon("LReply",readerAccent(),Modifier.size(authoredChromeDp(17f)));Spacer(Modifier.width(authoredChromeDp(6f)));ReaderChromeLabel("Reply to original post")}
                        }
                        ReaderHorizontalRail {
                            ReaderChromeTextButton(onClick={options=!options}){ReaderChromeLabel(if(options)"Hide reply actions" else "Reply actions")}
                        }
                        if(options){
                        Text("Replies go to the original post. Replies to individual replies aren’t supported.",
                            style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                        ReplyLibraryControl(reader,UpdateSavedReplyTarget(root,note.id),note.saved){status->saveNotice=status;refresh++}
                        if(note.author.id==reader.viewerId)TextButton(onClick={onManage(note)}){Text("Manage your reply")}
                        else TextButton(onClick={onReport(note.id)}){Text("Report reply")}}
                        HorizontalDivider()
                    }}
                        }
                        if(pagerInline)item{pager()}
                    }
                    if(!pagerInline)pager()
                }
            }
        },dismissButton={ReaderChromeTextButton(onClick=onClose){ReaderChromeLabel("Close")}},
            confirmButton={ReaderChromeTextButton(enabled=page!=null,onClick=onReply){ReaderChromeLabel("Write a reply")}})
    }
}

/** The editable Material alert and its native focus stay mounted through IME changes.
 * Only compact windows scroll the heading and actions with the editable fields. */
internal fun readerFormScrollsWithControls(availableHeight:Dp,authoredThreshold:Dp):Boolean =
    availableHeight < maxOf(authoredThreshold,190.dp)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ReaderKeyboardForm(onDismissRequest:()->Unit,title:String,fields:@Composable ()->Unit,
    dismissButton:@Composable ()->Unit,confirmButton:@Composable ()->Unit) {
    BasicAlertDialog(onDismissRequest=onDismissRequest,modifier=Modifier.shellDestinationViewport(dockFootprint=null)) {
        Surface(shape=AlertDialogDefaults.shape, color=AlertDialogDefaults.containerColor, tonalElevation=AlertDialogDefaults.TonalElevation) {
            BoxWithConstraints {
                val inline=readerFormScrollsWithControls(maxHeight,authoredChromeDp(224f))
                val padding=authoredChromeDp(24f)
                val formScroll=rememberScrollState()
                val outer=if(inline)Modifier.verticalScroll(formScroll) else Modifier
                Column(outer.padding(padding)){
                    ReaderHorizontalRail(Modifier.padding(bottom=authoredChromeDp(16f))){
                        ReaderChromeLabel(title,Modifier.semantics{heading()},style=MaterialTheme.typography.headlineSmall,
                            color=AlertDialogDefaults.titleContentColor)
                    }
                    val fieldModifier=if(inline)Modifier else Modifier.weight(1f,fill=false).verticalScroll(formScroll)
                    Column(fieldModifier.padding(bottom=padding)){
                        CompositionLocalProvider(LocalContentColor provides AlertDialogDefaults.textContentColor){
                            ProvideTextStyle(MaterialTheme.typography.bodyMedium){fields()}
                        }
                    }
                    ReaderHorizontalRail(horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(8f),Alignment.End)){
                        dismissButton()
                        confirmButton()
                    }
                }
            }
        }
    }
}

@Composable
private fun ReaderOwnerEditor(reader:PulseRepository,target:OwnerTarget,onClose:(Boolean)->Unit){
    val scope=rememberCoroutineScope()
    var state by remember{mutableStateOf<UpdateOwnerEdit?>(null)}
    var body by remember{mutableStateOf("")};var media by remember{mutableStateOf(emptyList<UpdateAttachmentInput>())}
    var busy by remember{mutableStateOf(false)};var touched by remember{mutableStateOf(false)}
    var problem by remember{mutableStateOf<String?>(null)};var confirm by remember{mutableStateOf<OwnerConfirm?>(null)}
    val dirty=state?.let{body!=it.body || media!=it.media}==true
    fun close(){if(dirty)confirm=OwnerConfirm.Discard else onClose(touched)}
    fun reload(){
        if(busy || target.kind=="repost" || reader.attachmentSessionKey()==null)return
        busy=true
        scope.launch {
            val result=reader.readOwnedUpdate(target.id)
            if(reader.attachmentSessionKey()==null)return@launch
            result.onSuccess{state=it;body=it.body;media=it.media;problem=null}
                .onFailure{problem="Couldn’t load the current version. Existing edits were not replaced."}
            busy=false
        }
    }
    fun commit(action:UpdateOwnerAction?){
        val old=state
        if(busy || reader.attachmentSessionKey()==null || (action==null && (old==null || !dirty)))return
        busy=true;touched=true;problem=null
        scope.launch{
            val result=if(action==null)reader.writeOwnedUpdate(target.id,requireNotNull(old).revision,body,media).map{Unit}
                else reader.changeOwnedUpdate(target.id,action)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{onClose(true)}.onFailure{e->
                problem=if((e as? PulseApiException)?.status==409) "This update changed or can’t be edited. Your changes are still here. Load the latest version when you’re ready."
                    else "The action wasn’t confirmed. Reload before retrying; your edits are still here."
            }
        }
    }
    LaunchedEffect(target.id){reload()}
    confirm?.let{c->AlertDialog(onDismissRequest={confirm=null},
        title={Text(when(c){OwnerConfirm.Discard->"Discard unsaved edits?";OwnerConfirm.Reload->"Replace these edits?";OwnerConfirm.Restrict->"Limit your update to Connections?";OwnerConfirm.Delete->if(target.kind=="repost")"Delete your repost?" else "Delete your update?"})},
        text={Text(when(c){OwnerConfirm.Discard->"The unsaved caption and descriptions will not be kept.";OwnerConfirm.Reload->"Your changes are only replaced if the current version loads successfully.";OwnerConfirm.Restrict->"People outside your connections will lose access. This cannot be switched back to Public here."
            OwnerConfirm.Delete->if(target.kind=="repost")"This only removes your repost, not the original." else "Your update and its attachments will be removed. This can’t be undone."})},
        dismissButton={TextButton(onClick={confirm=null}){Text("Cancel")}},confirmButton={TextButton(onClick={
            confirm=null;when(c){OwnerConfirm.Discard->onClose(touched);OwnerConfirm.Reload->reload();OwnerConfirm.Restrict->commit(UpdateOwnerAction.Restrict);OwnerConfirm.Delete->commit(UpdateOwnerAction.Delete)}
        }){Text(when(c){OwnerConfirm.Discard->"Discard";OwnerConfirm.Reload->"Load current version";OwnerConfirm.Restrict->"Limit audience";OwnerConfirm.Delete->"Delete"})}})
        return
    }
    ReaderKeyboardForm(onDismissRequest={if(!busy)close()},title=if(target.kind=="repost")"Your repost" else "Your update",fields={
            if(busy) LinearProgressIndicator()
            if(target.kind!="repost"){
                if(state!=null){
                    OutlinedTextField(value=body,onValueChange={body=it},label={Text("Caption")},enabled=!busy)
                    media.forEachIndexed{i,m->key(m.id){OutlinedTextField(value=m.description,onValueChange={v->media=media.map{if(it.id==m.id)it.copy(description=v) else it}},
                        label={Text("Description · attachment "+(i+1))},enabled=!busy)}}
                }
                TextButton(enabled=!busy,onClick={if(dirty)confirm=OwnerConfirm.Reload else reload()}){Text("Load current version")}
            }
            if(target.isPublic)TextButton(enabled=!busy,onClick={confirm=OwnerConfirm.Restrict}){Text("Limit to Connections")}
            TextButton(enabled=!busy,onClick={confirm=OwnerConfirm.Delete}){Text(if(target.kind=="repost")"Delete repost" else "Delete update")}
            problem?.let{Text(it)}
    },dismissButton={ReaderChromeTextButton(enabled=!busy,onClick={close()}){ReaderChromeLabel("Close")}},
    confirmButton={if(target.kind!="repost")ReaderChromeTextButton(enabled=!busy && dirty && (body.isNotBlank() || media.isNotEmpty()) && UpdateDraftData(body=body,media=media).valid(),onClick={commit(null)}){ReaderChromeLabel("Save changes")}})
}

@Composable
private fun ReaderReport(reader:PulseRepository,target:ReaderReportTarget,onClose:()->Unit,onSent:()->Unit){
    val scope=rememberCoroutineScope()
    var value by remember{mutableStateOf("")};var details by remember{mutableStateOf("")}
    var busy by remember{mutableStateOf(false)};var error by remember{mutableStateOf<String?>(null)}
    val count=details.codePointCount(0,details.length)
    ReaderKeyboardForm(onDismissRequest={if(!busy)onClose()},title=if(target.root==null)"Report update" else "Report reply",fields={
            listOf("spam","harassment","inappropriate","scam","other").forEach{reason->Row(verticalAlignment=Alignment.CenterVertically){
                RadioButton(selected=value==reason,onClick={value=reason},enabled=!busy);Text(reason.replaceFirstChar(Char::uppercase))
            }}
            OutlinedTextField(value=details,onValueChange={details=it},enabled=!busy,maxLines=4,
                label={Text("Details (optional)")},supportingText={Text("$count / 500")},isError=count>500)
            error?.let{Text(it)}
    },dismissButton={ReaderChromeTextButton(onClick=onClose,enabled=!busy){ReaderChromeLabel("Cancel")}},confirmButton={
        ReaderChromeTextButton(enabled=!busy && value.isNotEmpty() && count<=500 && '\u0000' !in details,onClick={
            if(reader.attachmentSessionKey()!=null){
                busy=true
                scope.launch{
                    val result=reader.updateReport(target.id,value,details,target.root)
                    if(reader.attachmentSessionKey()==null)return@launch
                    busy=false;result.onSuccess{onSent()}.onFailure{
                        error=when((it as? PulseApiException)?.status){
                            404->"This item is no longer available to report."
                            409->"You already filed a different report for this item."
                            429->"Your report limit was reached. Try again later."
                            else->"Report was not confirmed. You can retry the same report."
                        }
                    }
                }
            }
        }){ReaderChromeLabel("Send report")}
    })
}

@Composable
private fun ReaderInterests(reader:PulseRepository,onClose:()->Unit,onSaved:()->Unit,openSaved:()->Unit,openControls:()->Unit,openActivity:()->Unit,openCases:()->Unit,openReports:()->Unit,openRelationships:()->Unit,openSearch:()->Unit) {
    val scope=rememberCoroutineScope()
    var loaded by remember(reader){mutableStateOf<UpdateInterests?>(null)}
    var selected by remember(reader){mutableStateOf(emptySet<String>())}
    var problem by remember(reader){mutableStateOf<String?>(null)}
    var busy by remember(reader){mutableStateOf(false)};var stale by remember(reader){mutableStateOf(false)}
    var confirm by remember(reader){mutableStateOf<InterestReviewAction?>(null)}
    val dirty=loaded?.let{it.review.topics.toSet()!=selected}==true
    fun load(){
        if(busy)return
        busy=true
        scope.launch{
            val result=reader.readUpdateInterests()
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{loaded=it;selected=it.review.topics.toSet();stale=false;problem=null}
                .onFailure{problem="Couldn’t load current interests. Your selections haven’t been replaced."}
        }
    }
    fun close(){if(!busy){if(dirty)confirm=InterestReviewAction.Discard else onClose()}}
    fun save(){
        val prior=loaded?.review ?: return
        if(busy || stale || !dirty)return
        busy=true
        scope.launch{
            val result=reader.writeUpdateInterests(prior,selected)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{onSaved()}.onFailure{
                stale=true
                problem=if((it as? PulseApiException)?.status==409)"Interests or ranking settings changed elsewhere. Load the current choices to review them."
                    else "The change wasn’t confirmed. Load current interests before trying again."
            }
        }
    }
    LaunchedEffect(reader){load()}
    AlertDialog(onDismissRequest={close()},title={Text("Feed preferences")},text={
        LazyColumn{
            item(key="settings-header"){Column{
            TextButton(enabled=!busy && !dirty,onClick=openSearch){Text("Search public updates")}
            TextButton(enabled=!busy && !dirty,onClick=openRelationships){Text("Following and muted accounts")}
            TextButton(enabled=!busy && !dirty,onClick=openActivity){Text("Activity on your updates")}
            TextButton(enabled=!busy && !dirty,onClick=openReports){Text("Reports I filed")}
            TextButton(enabled=!busy && !dirty,onClick=openCases){Text("My moderation cases")}
            TextButton(enabled=!busy && !dirty,onClick=openSaved){Text("Open saved updates")}
            TextButton(enabled=!busy && !dirty,onClick=openControls){Text("Ranking and privacy")}
            if(dirty)Text("Save or cancel your interest changes before opening another page.",style=MaterialTheme.typography.bodySmall)
            Text("Your interests",style=MaterialTheme.typography.labelLarge)
            problem?.let{Text(it)}
            if(busy)LinearProgressIndicator()
            if(!busy && (stale || loaded==null))TextButton(onClick={if(dirty)confirm=InterestReviewAction.Reload else load()}){Text("Load current interests")}
            }}
            items(loaded?.catalog.orEmpty(),key={"topic:"+it.id}){t->Row(verticalAlignment=Alignment.CenterVertically){
                Checkbox(checked=t.id in selected,onCheckedChange={yes->selected=if(yes)selected+t.id else selected-t.id},
                    enabled=!busy && !stale && (t.id in selected || selected.size<25));Text(t.label)
            } }
        }
    },dismissButton={TextButton(onClick={close()},enabled=!busy){Text("Close")}},confirmButton={
        TextButton(enabled=!busy && !stale && dirty,onClick={save()}){Text("Save interests")}
    })
    confirm?.let{action->
        val reload=action==InterestReviewAction.Reload
        AlertDialog(onDismissRequest={confirm=null},title={Text(if(reload)"Load current interests?" else "Discard your changes?")},
            text={Text(if(reload)"Local choices are replaced only if current interests load." else "Your unsaved choices won’t be applied.")},
            dismissButton={TextButton(onClick={confirm=null}){Text("Keep editing")}},
            confirmButton={TextButton(onClick={confirm=null;if(reload)load()else onClose()}){Text(if(reload)"Load current" else "Discard changes")}})
    }
}
private enum class InterestReviewAction { Discard, Reload }
private fun readUpdateSelection(context:android.content.Context,uri:Uri):Pair<ByteArray,String>{
    require(uri.scheme=="content")
    val output=java.io.ByteArrayOutputStream()
    context.contentResolver.openInputStream(uri)?.use{input->
        val buffer=ByteArray(32768)
        while(true){val n=input.read(buffer);if(n<0)break;require(n>0 && output.size()+n<=10*1024*1024);output.write(buffer,0,n)}
    }?:error("Selection unavailable.")
    val b=output.toByteArray();require(b.size>=12)
    val declared=context.contentResolver.getType(uri)?.lowercase()
    val mime=when{
        b[0]==0xff.toByte() && b[1]==0xd8.toByte() && b[2]==0xff.toByte()->"image/jpeg"
        b.take(8)==listOf<Byte>(0x89.toByte(),0x50,0x4e,0x47,0xd,0xa,0x1a,0xa)->"image/png"
        String(b,4,4,Charsets.US_ASCII)=="ftyp" && declared?.startsWith("image/")!=true &&
            declared!="video/quicktime"->"video/mp4"
        else->error("Choose JPEG, PNG or MP4.")
    };return b to mime
}
private class ReaderPostBuffer(owner:String?){
    var state by mutableStateOf(UpdatePostDraft(owner))
    var body:String get()=state.text;set(value){state=state.copy(text=value)}
    var client:String get()=state.key;set(value){state=state.copy(key=value)}
    fun handOff(){state=state.handOff()}
    fun reset(){state=UpdatePostDraft(state.owner)}
}
@Composable private fun ReaderInlineComposer(reader:PulseRepository,buffer:ReaderPostBuffer,available:()->Boolean,
    inset:Dp,accent:Color,quiet:Color,open:()->Unit,media:()->Unit){
    val state=buffer.state;val epoch=reader.attachmentSessionKey()
    if(epoch==null || state.owner!=epoch)return
    val visible=available()
    var problem by remember(epoch,state.field){mutableStateOf(false)}
    val scheme=MaterialTheme.colorScheme
    val highContrast=app.pulse.ui.LocalPulseHighContrast.current
    val plane=RoundedCornerShape(authoredChromeDp(19f))
    Column(Modifier.fillMaxWidth().padding(horizontal=inset).padding(top=authoredChromeDp(5f),bottom=authoredChromeDp(12f))){
        Row(Modifier.fillMaxWidth().clip(plane)
            .background(if(highContrast) scheme.surface else scheme.onSurface.copy(alpha=.055f))
            .then(if(highContrast) Modifier.border(1.dp,scheme.outline,plane) else Modifier)
            .padding(horizontal=authoredChromeDp(2f),vertical=authoredChromeDp(3f)),
            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(2f))){
            ReaderControl("Open full update editor",visible,open){MirrorPhosphorIcon("PPencilSimpleBold",accent,Modifier.size(authoredChromeDp(19f)))}
            androidx.compose.foundation.text.BasicTextField(value=if(visible)state.text else "",enabled=visible,onValueChange={input->
                val live=buffer.state
                if(available() && reader.attachmentSessionKey()==epoch && live.key==state.key && live.field==state.field){
                    val edited=live.editInline(input,epoch,state.key,state.field,true);problem=edited==null
                    if(edited!=null)buffer.state=edited
                }
            },modifier=Modifier.weight(1f).heightIn(min=48.dp).semantics{contentDescription="Update draft"},
                textStyle=MaterialTheme.typography.bodyLarge.copy(color=MaterialTheme.colorScheme.onSurface),
                cursorBrush=androidx.compose.ui.graphics.SolidColor(accent),minLines=1,maxLines=5,
                decorationBox={input->Box(Modifier.fillMaxWidth().heightIn(min=48.dp),contentAlignment=Alignment.CenterStart){
                    if(state.text.isEmpty() || !visible)Text("What’s happening?",style=MaterialTheme.typography.bodyLarge,color=quiet,maxLines=1,softWrap=false,overflow=TextOverflow.Ellipsis);input()
                }})
            ReaderControl("Add photos or video to an update",visible,media){MirrorLucideIcon("LImage",quiet,Modifier.size(authoredChromeDp(20f)))}
        }
        if(visible && problem)Text("A post can contain up to 5,000 characters and no null character.",style=MaterialTheme.typography.bodySmall,color=quiet)
        if(visible && state.text.isNotEmpty())ReaderReachableRail(actions={
            ReaderChromeLabel("Not posted.",style=MaterialTheme.typography.bodySmall,color=quiet)
        },trailing={
            Button(onClick=open,shape=CircleShape,contentPadding=PaddingValues(horizontal=authoredChromeDp(24f),vertical=authoredChromeDp(8f)),colors=ButtonDefaults.buttonColors(containerColor=accent,contentColor=app.pulse.ui.pulseInkOnAccent(accent))){
                ReaderChromeLabel("Review post")
            }
        })
    }
}
private data class ReaderComposeEntry(val target:UpdateTarget,val mediaEpoch:String?=null)
private class ReaderMediaOpenIssue(cause:Exception):Exception(cause)
private data class ReaderPickedMedia(val review:UpdateMediaPickReview,val uri:Uri,val key:String=UUID.randomUUID().toString())
private data class ReaderEmojiVisit(val account:String,val draft:String,val part:String?)

/** Make the destination of a reply or quote clear without retaining the original post,
 * borrowing another user's identity, or granting new access to the source. */
@Composable
private fun ReaderCompositionContext(kind: UpdatePublicationKind) {
    val description = when (kind) {
        UpdatePublicationKind.Reply -> "In the original post’s discussion"
        UpdatePublicationKind.Quote -> "A separate update quoting the original"
        else -> return
    }
    Text(description, style = MaterialTheme.typography.bodySmall,
        color = if (app.pulse.ui.LocalPulseHighContrast.current) MaterialTheme.colorScheme.onSurface
            else MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
private fun ReaderAudienceOptions(kind: UpdatePublicationKind, audience: String, enabled: Boolean, choose: (String) -> Unit) {
    val color = MaterialTheme.colorScheme
    val label = when (kind) {
        UpdatePublicationKind.Reply -> "Reply audience"
        UpdatePublicationKind.Repost -> "Repost audience"
        UpdatePublicationKind.Quote -> "Quote audience"
        UpdatePublicationKind.Post -> "Post audience"
    }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(label, style = MaterialTheme.typography.labelLarge, color = color.onSurface,
            modifier = Modifier.semantics { heading() })
        FlowRow(Modifier.selectableGroup(), horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)) {
            listOf("connections" to "Connections", "public" to "Public").forEach { (value, title) ->
                val chosen = value == audience
                Row(Modifier.heightIn(min = 48.dp).clip(RoundedCornerShape(14.dp))
                    .background(if (chosen) color.surfaceContainerHigh else Color.Transparent)
                    .selectable(selected = chosen, enabled = enabled, role = Role.RadioButton, onClick = { choose(value) })
                    .padding(horizontal = 12.dp, vertical = 5.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    RadioButton(selected = chosen, onClick = null, enabled = enabled,
                        colors = RadioButtonDefaults.colors(selectedColor = readerAccent(),
                            unselectedColor = color.onSurfaceVariant))
                    Text(title, style = MaterialTheme.typography.bodyMedium, color = color.onSurface,
                        fontWeight = if (chosen) FontWeight.SemiBold else FontWeight.Normal)
                }
            }
        }
    }
}

@Composable
private fun ReaderComposer(reader:PulseRepository,target:UpdateTarget,foreground:Boolean,mediaEntryEpoch:String?,buffer:ReaderPostBuffer,onClose:()->Unit,onPosted:(String?)->Unit) {
    val scope=rememberCoroutineScope();var body by buffer::body;var audience by remember{mutableStateOf("connections")}
    var frozen by remember{mutableStateOf(false)};var working by remember{mutableStateOf(false)}
    var client by buffer::client;var error by remember{mutableStateOf<String?>(null)}
    val context=androidx.compose.ui.platform.LocalContext.current
    var media by remember{mutableStateOf(emptyList<UpdateAttachmentInput>())}
    var queue by remember(reader,target){mutableStateOf(emptyList<ReaderPickedMedia>())}
    val activeNow by rememberUpdatedState(foreground)
    var stageRetry by remember{mutableIntStateOf(0)}
    var stageFailed by remember{mutableStateOf(false)}
    var draftRevision by remember{mutableStateOf<Long?>(null)}
    var draftLanguage by remember{mutableStateOf<String?>(null)}
    var draftTopics by remember{mutableStateOf(emptyList<String>())}
    var missing by remember{mutableStateOf(emptySet<String>())}
    var confirmRestore by remember{mutableStateOf(false)}
    var reviewingSaved by remember{mutableStateOf(false)}
    var editingLabels by remember{mutableStateOf(false)}
    var confirmClose by remember{mutableStateOf(false)}
    var savedEditor by remember{mutableStateOf<UpdateDraftData?>(null)}
    var durableVisit by remember{mutableStateOf<UpdateDurableDraftVisit?>(null)}
    fun recordDurableCopy(revision:Long){
        val draft=buffer.state
        durableVisit=reader.attachmentSessionKey()?.takeIf{draft.owner==it && target.kind==UpdatePublicationKind.Post}
            ?.let{UpdateDurableDraftVisit(it,draft.key,draft.field,revision)}
    }
    var plan by remember { mutableStateOf(UpdateThreadPlan()) }
    var showDrafts by remember { mutableStateOf(false) }

    var emojiVisit by remember(reader,target){mutableStateOf<ReaderEmojiVisit?>(null)}
    fun openEmoji(part:String?) {
        val epoch=reader.attachmentSessionKey() ?: return
        if(foreground && !working && !frozen && queue.isEmpty())emojiVisit=ReaderEmojiVisit(epoch,client,part)
    }
    val actualTarget=plan.root?.let{UpdateTarget(UpdatePublicationKind.Reply,it)} ?: target
    val editor=UpdateDraftData(body,audience,draftLanguage,media,draftTopics)
    val dirty=plan.active || queue.isNotEmpty() || editor!=(savedEditor ?: UpdateDraftData("","connections",null,emptyList(),emptyList()))
    var receiptKey by remember{mutableStateOf<String?>(null)}
    var receiptState by remember{mutableStateOf<UpdateSendState?>(null)}
    var journalReady by remember{mutableStateOf(false)}
    var probe by remember{mutableIntStateOf(0)}
    var confirmCancelSend by remember{mutableStateOf(false)}
    var receiptNote by remember{mutableStateOf<String?>(null)}
    fun closeEditor(){
        if(working)return
        when(decideUpdateEditorExit(dirty,durableVisit,buffer.state,reader.attachmentSessionKey(),draftRevision,journalReady,receiptKey!=null)){
            UpdateEditorExit.ConfirmDiscard -> confirmClose=true
            UpdateEditorExit.ReviewReceipt -> error=if(receiptKey==null)
                "Check the send receipt before closing this saved draft." else "Review the pending send receipt before closing this saved draft."
            UpdateEditorExit.RetireInline -> {buffer.reset();onClose()}
            UpdateEditorExit.Leave -> onClose()
        }
    }
    LaunchedEffect(reader,foreground,probe){
        journalReady=false
        if(!foreground){reviewingSaved=false;emojiVisit=null;return@LaunchedEffect}
        val receiptEpoch=reader.attachmentSessionKey() ?: return@LaunchedEffect
        val saved=reader.pendingUpdatePublication()
        if(reader.attachmentSessionKey()!=receiptEpoch)return@LaunchedEffect
        if(saved.isFailure){receiptNote="The device’s send receipt couldn’t be read. Nothing new has been submitted.";return@LaunchedEffect}
        val prior=saved.getOrNull();receiptKey=prior;receiptState=null;receiptNote=null
        if(prior!=null){
            val check=reader.checkUpdatePublication(prior)
            if(reader.attachmentSessionKey()!=receiptEpoch)return@LaunchedEffect
            receiptState=check.getOrNull()
            receiptNote=when(receiptState){UpdateSendState.Committed->"The server recorded your earlier publication."
                UpdateSendState.Cancelled->"Your earlier send was cancelled before publication."
                UpdateSendState.NotObserved->"The server hasn’t seen this send yet. Check again or cancel it safely."
                null->"The server couldn’t confirm your earlier publication."}
            if(prior!=client)frozen=false
        }
        journalReady=true
    }
    val canRecoverRoot=receiptKey==client && receiptState==UpdateSendState.Committed && frozen && plan.root==null && plan.waiting.isNotEmpty()
    val canSend=!working && journalReady && (receiptKey==null || (receiptKey==client && receiptState !in setOf(UpdateSendState.Committed,UpdateSendState.Cancelled))) &&
        queue.isEmpty() && media.none{it.id in missing} && (body.isNotBlank() || media.isNotEmpty() || target.kind==UpdatePublicationKind.Repost) &&
        '\u0000' !in body && body.codePointCount(0,body.length)<=5000 && plan.valid
    fun acceptConfirmed(id:String?) {
        when(val step=plan.confirmed(id)) {
            is UpdateThreadPlan.Step.Finished -> onPosted(confirmedUpdateDestination(step.root,id,target.kind==UpdatePublicationKind.Post))
            UpdateThreadPlan.Step.NeedsRoot -> error="Your first part was published. Recover its link before sending another part."
            is UpdateThreadPlan.Step.Next -> {
                plan=step.plan;body=step.body;media=emptyList();missing=emptySet();draftRevision=null;draftLanguage=null;draftTopics=emptyList();savedEditor=null;durableVisit=null
                client=UUID.randomUUID().toString();frozen=false;receiptKey=null;receiptState=null;receiptNote=null;journalReady=false
                error="Part "+plan.sent+" is published. Review and send the next part.";probe++
            }
        }
    }
    fun send(recover:Boolean=false){
        if(if(recover) !canRecoverRoot || working || !journalReady else !canSend)return
        val signedKey=reader.attachmentSessionKey() ?: return
        working=true;frozen=true
        scope.launch {
            try {
                val id=reader.publishTextUpdate(client,body,audience,actualTarget,media,UpdateDraftSettings(draftRevision,draftLanguage,draftTopics)).getOrThrow()
                if(reader.attachmentSessionKey()==signedKey)acceptConfirmed(id)
            } catch(cancel:kotlinx.coroutines.CancellationException) {throw cancel}
            catch(e:Exception) {
                if(reader.attachmentSessionKey()!=signedKey)return@launch
                val status=(e as? PulseApiException)?.status
                error=when {
                    status==409 && e.message?.contains("Draft changed")==true -> "Draft changed on another device. Cancel the unconfirmed send before revising it; your edits are intact."
                    status==400 && e.message?.contains("available interest categories")==true -> "A post topic is no longer available. Cancel the unconfirmed send, then remove or replace it in Post labels."
                    actualTarget.kind==UpdatePublicationKind.Reply && status==404 -> "This discussion is unavailable. Check your send receipt before trying again."
                    else -> "Publication wasn’t confirmed. Retry sends the same update."
                };probe++
            } finally {working=false}
        }
    }
    fun resolveReceipt(cancel:Boolean=false){
        val prior=receiptKey ?: return
        if(working || receiptState==null || (cancel != (receiptState==UpdateSendState.NotObserved)) || reader.attachmentSessionKey()==null)return
        working=true
        scope.launch{
            try{
                val state=reader.checkUpdatePublication(prior,cancel).getOrThrow()
                if(reader.attachmentSessionKey()==null)return@launch
                if(state==UpdateSendState.NotObserved)throw IllegalStateException("Send is still unconfirmed.")
                if(state==UpdateSendState.Committed && receiptState!=UpdateSendState.Committed){receiptState=state;receiptNote="Your earlier publication was recorded before cancellation. It has not been deleted.";return@launch}
                reader.clearUpdatePublication(prior).getOrThrow()
                if(reader.attachmentSessionKey()==null)return@launch
                receiptKey=null;receiptState=null;receiptNote=null;journalReady=true
                if(state==UpdateSendState.Committed && prior==client){acceptConfirmed(null)}else{
                    if(prior==client){client=UUID.randomUUID().toString();frozen=false}
                    error=if(state==UpdateSendState.Committed)"Earlier publication confirmed. This editor hasn’t posted anything." else "The server confirmed cancellation. Nothing new was posted."
                }
            }catch(_:Exception){receiptNote="The receipt could not be resolved. Nothing new was sent."}
            finally{working=false}
        }
    }
    fun restoreDraft(){
        if(working || frozen || queue.isNotEmpty())return
        working=true
        scope.launch{try {
            val window=reader.readUpdateDraft().getOrThrow()
            if(reader.attachmentSessionKey()==null)return@launch
            val d=window.draft
            if(d==null){draftRevision=null;savedEditor=null;durableVisit=null;error="No saved draft. Your current editor is unchanged."}
            else{body=d.body;audience=d.audience.ifEmpty{"connections"};media=d.media.orEmpty()
                draftRevision=window.revision;draftLanguage=d.language?.ifBlank{null};draftTopics=d.topics.orEmpty();missing=window.unavailableMediaIds.toSet()
                savedEditor=UpdateDraftData(body,audience,draftLanguage,media,draftTopics);recordDurableCopy(window.revision)
                error=if(missing.isEmpty())"Saved draft restored." else "Remove or replace the unavailable attachments before saving or publishing."}
        }catch(_:Exception){error="Draft unavailable. Your current editor is unchanged."}finally{working=false}}
    }
    fun saveDraft(){
        if(working || frozen || queue.isNotEmpty())return
        working=true
        val value=UpdateDraftData(body,audience,draftLanguage,media,draftTopics)
        scope.launch{try{
            val latest=reader.readUpdateDraft().getOrThrow()
            if(reader.attachmentSessionKey()==null)return@launch
            if((draftRevision==null && latest.draft!=null) || (draftRevision!=null && latest.revision!=draftRevision)){
                error="Another saved draft exists or changed. Your editor wasn’t overwritten. Load its latest version to replace these edits.";return@launch
            }
            val saved=reader.writeUpdateDraft(latest.revision,value).getOrThrow()
            if(reader.attachmentSessionKey()!=null){draftRevision=saved.revision;savedEditor=value;recordDurableCopy(saved.revision);missing=emptySet();error="Draft saved."}
        }catch(e:Exception){error=if((e as? PulseApiException)?.status==400 && e.message?.contains("available interest categories")==true)
            "A post topic is no longer available. Remove or replace it in Post labels. Your saved draft is unchanged."
            else "Draft wasn’t confirmed. Your local edits are still here."}finally{working=false}}
    }
    var pickerScope by remember(reader,target){mutableStateOf<UpdateMediaPickReview?>(null)}
    var mediaChoices by remember(reader,target){mutableStateOf(false)}
    var dismissedMediaEntry by remember(reader,target){mutableStateOf(false)}
    fun startPick():Boolean {
        val epoch=reader.attachmentSessionKey() ?: return false
        if(!activeNow || !journalReady || receiptKey!=null || working || frozen || queue.isNotEmpty() || media.size>=8)return false
        dismissedMediaEntry=true;pickerScope=UpdateMediaPickReview(epoch,client,8-media.size);return true
    }
    fun acceptSelection(selected:List<Uri>) {
        val scope=pickerScope ?: return;pickerScope=null
        val uris=selected.distinct()
        when(scope.decide(reader.attachmentSessionKey() ?: scope.account.takeIf{!activeNow},client,8-media.size,uris.size,!working && !frozen && receiptKey==null && queue.isEmpty())){
            UpdateMediaPickReview.Result.Accept -> Unit
            UpdateMediaPickReview.Result.Overflow -> {error="Choose no more than "+(8-media.size)+" additional attachments.";return}
            else -> return
        }
        // Some document-provider fallbacks ignore system maxItems. Check them
        // again here; reading and staging still wait for a signed foreground.
        queue=uris.map{ReaderPickedMedia(scope,it)};stageFailed=false;error=null
    }
    val documents=rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments(),::acceptSelection)
    val singlePhoto=rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()){uri->acceptSelection(listOfNotNull(uri))}
    val multiPhotoContract=remember(media.size){ActivityResultContracts.PickMultipleVisualMedia((8-media.size).coerceIn(2,8))}
    val photos=rememberLauncherForActivityResult(multiPhotoContract,::acceptSelection)
    fun choosePhotos() {
        if(!startPick())return
        val request=PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageAndVideo)
        if(media.size==7)singlePhoto.launch(request) else photos.launch(request)
    }
    fun chooseFiles(){if(startPick())documents.launch(arrayOf("image/jpeg","image/png","video/mp4"))}
    val pickerEpoch=reader.attachmentSessionKey()
    val showsFeedMediaEntry=mediaEntryEpoch!=null && mediaEntryEpoch==pickerEpoch && !dismissedMediaEntry && target.kind==UpdatePublicationKind.Post && !plan.active
    LaunchedEffect(reader,pickerEpoch,client,foreground,journalReady,receiptKey,working,frozen,queue.firstOrNull(),stageRetry){
        val picked=queue.firstOrNull() ?: return@LaunchedEffect
        fun decision()=picked.review.stage(reader.attachmentSessionKey(),client,activeNow,journalReady,
            receiptKey!=null,!working && !frozen,8-media.size,queue.size)
        fun owned()=queue.firstOrNull()==picked && decision()==UpdateMediaPickReview.Stage.Ready
        when(decision()){
            UpdateMediaPickReview.Stage.Wait -> return@LaunchedEffect
            UpdateMediaPickReview.Stage.Discard -> {queue=emptyList();stageFailed=false;return@LaunchedEffect}
            UpdateMediaPickReview.Stage.Ready -> Unit
        }
        if(stageFailed)return@LaunchedEffect
        // A separate editor may have reserved the durable publication journal while
        // the picker or the OS provider was open. Check it at both I/O boundaries.
        suspend fun cleared():Boolean {
            if(!owned())return false
            val pending=reader.pendingUpdatePublication()
            if(!owned())return false
            if(pending.isFailure || pending.getOrNull()!=null){
                queue=emptyList();journalReady=false;probe++
                error="Review the send receipt before choosing media again.";return false
            }
            return true
        }
        try {
            stageReviewedUpdateMedia(::cleared,
                read={
                    try {withContext(Dispatchers.IO){readUpdateSelection(context,picked.uri)}}
                    catch(cancel:kotlinx.coroutines.CancellationException){throw cancel}
                    catch(failure:Exception){throw ReaderMediaOpenIssue(failure)}
                },
                upload={mediaBytes->reader.uploadUpdateAttachment(mediaBytes.first,mediaBytes.second,picked.key).getOrThrow()},
                attach={id->if(media.none{it.id==id})media=media+UpdateAttachmentInput(id);queue=queue.drop(1);error=null})
        }catch(e:kotlinx.coroutines.CancellationException){throw e}catch(e:Exception){
            if(owned()){stageFailed=true;error=if(e is ReaderMediaOpenIssue)
                "Couldn’t open this selection as JPEG, PNG, or MP4 up to 10 MiB. Retry or remove this item." else
                "Attachment wasn’t confirmed. Retry uses the same upload identity, or remove it."}
        }
    }
    if(!foreground)return
    emojiVisit?.let{visit->
        UpdateEmojiSheet(close={emojiVisit=null},pick={symbol->
            emojiVisit=null
            if(reader.attachmentSessionKey()==visit.account && visit.draft==client && !working && !frozen && queue.isEmpty()) {
                val before=if(visit.part==null)body else plan.waiting.firstOrNull{it.id==visit.part}?.text
                if(before!=null) {
                    val changed=appendUpdateEmoji(before,symbol)
                    if(changed==null)error="This emoji won’t fit. Each part can contain 5,000 characters."
                    else if(visit.part==null)body=changed
                    else plan=plan.copy(waiting=plan.waiting.map{if(it.id==visit.part)it.copy(text=changed)else it})
                }
            }
        })
        return
    }
    if(reviewingSaved){
        UpdatesSavedCopyReview(reader,onClose={reviewingSaved=false},onAbsent={confirmed->
            reviewingSaved=false;draftRevision=null;savedEditor=null;durableVisit=null
            error=if(confirmed)"The reviewed saved copy is gone. Your current editor is unchanged." else "No saved draft. Your current editor is unchanged."
        });return
    }
    if(editingLabels){
        UpdatesPostLabels(reader,draftLanguage,draftTopics,cancel={editingLabels=false},apply={lang,topics->
            draftLanguage=lang;draftTopics=topics;editingLabels=false
        });return
    }
    if(confirmClose)AlertDialog(onDismissRequest={confirmClose=false},title={Text("Leave the editor?")},
        text={Text("Unsaved text, labels and attachment changes will be discarded. Closing does not cancel a send already submitted.")},
        dismissButton={TextButton(onClick={confirmClose=false}){Text("Keep editing")}},
        confirmButton={TextButton(onClick={confirmClose=false;buffer.reset();onClose()}){Text("Discard unsaved changes")}})
    if(confirmCancelSend)AlertDialog(onDismissRequest={confirmCancelSend=false},title={Text("Cancel the unconfirmed send?")},
        text={Text("If the server already published it, the post stays. Otherwise this prevents that send from publishing later.")},
        dismissButton={TextButton(onClick={confirmCancelSend=false}){Text("Keep receipt")}},
        confirmButton={TextButton(onClick={confirmCancelSend=false;resolveReceipt(true)}){Text("Cancel pending send")}})
    if(confirmRestore)AlertDialog(onDismissRequest={confirmRestore=false},title={Text("Replace your current editor?")},
        text={Text("Your unsaved changes will be replaced only if the saved draft is retrieved successfully.")},
        dismissButton={TextButton(onClick={confirmRestore=false}){Text("Keep editing")}},
        confirmButton={TextButton(onClick={confirmRestore=false;restoreDraft()}){Text("Load saved draft")}})
    ReaderSocialPage(onDismissRequest={closeEditor()},title=if(plan.active)"Write a thread" else when(target.kind){UpdatePublicationKind.Post->"Write an update";UpdatePublicationKind.Reply->"Reply";UpdatePublicationKind.Repost->"Repost";UpdatePublicationKind.Quote->"Quote update"},text={inlineHeader->
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState())) {
            inlineHeader?.invoke()
            Column(Modifier.fillMaxWidth().padding(authoredChromeDp(20f)), verticalArrangement=Arrangement.spacedBy(authoredChromeDp(14f))){
            receiptNote?.let{note->Text(note)
                TextButton(enabled=!working,onClick={probe++}){Text("Check send status")}
                if(canRecoverRoot)TextButton(enabled=!working,onClick={send(true)}){Text("Recover thread link")} else if(receiptKey!=null && receiptState in setOf(UpdateSendState.Committed,UpdateSendState.Cancelled))TextButton(enabled=!working,onClick={resolveReceipt()}){Text("Acknowledge receipt")}
                if(receiptKey!=null && receiptState==UpdateSendState.NotObserved)TextButton(enabled=!working,onClick={confirmCancelSend=true}){Text("Cancel pending send")}
            }
            if(plan.active)Text("Part "+plan.current+" of "+plan.total,style=MaterialTheme.typography.labelLarge,color=readerAccent())
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(12.dp),verticalAlignment=Alignment.Top) {
                Box(Modifier.size(36.dp).background(MaterialTheme.colorScheme.surfaceContainerHigh,CircleShape),contentAlignment=Alignment.Center){
                    MirrorLucideIcon("LUserRound",readerAccent(),Modifier.size(authoredChromeDp(20f)))
                }
                Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)){
                    Text("You",style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.SemiBold)
                    ReaderCompositionContext(actualTarget.kind)
                    if(target.kind==UpdatePublicationKind.Repost)Text("Share the original post with your audience.") else {
                        val prompt=when(actualTarget.kind){UpdatePublicationKind.Reply->"Write your reply…";UpdatePublicationKind.Quote->"Add your thoughts…";else->"What’s happening?"}
                        val fieldClient=client;val fieldOwner=reader.attachmentSessionKey();val fieldLease=buffer.state.field
                        androidx.compose.foundation.text.BasicTextField(value=body,onValueChange={
                            if(fieldOwner!=null && reader.attachmentSessionKey()==fieldOwner && client==fieldClient && buffer.state.field==fieldLease && !working && !frozen)body=it
                        },minLines=3,maxLines=10,enabled=!frozen&&!working,
                            textStyle=MaterialTheme.typography.bodyLarge.copy(color=MaterialTheme.colorScheme.onSurface),
                            cursorBrush=androidx.compose.ui.graphics.SolidColor(readerAccent()),
                            modifier=Modifier.fillMaxWidth().semantics{contentDescription=prompt},decorationBox={input->
                                Box{if(body.isEmpty())Text(prompt,style=MaterialTheme.typography.bodyLarge,color=if(app.pulse.ui.LocalPulseHighContrast.current) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant);input()}
                            })
                        val len=body.codePointCount(0,body.length)
                        if(len>=4500)Text("$len / 5000",style=MaterialTheme.typography.labelSmall)
                    }
                }
            }
            if(target.kind!=UpdatePublicationKind.Repost){
                HorizontalDivider()
                ReaderHorizontalRail(horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(8f))){
                    if(!showsFeedMediaEntry)Box {
                        ReaderControl("Add photos or video",journalReady && receiptKey==null && !working && !frozen && queue.isEmpty() && media.size<8,
                            {mediaChoices=true}){MirrorLucideIcon("LImage",readerAccent(),Modifier.size(authoredChromeDp(21f)))}
                        DropdownMenu(expanded=mediaChoices,onDismissRequest={mediaChoices=false}){
                            Text("Selected items upload privately before you post. JPEG, PNG, or MP4, up to 10 MiB each.",
                                modifier=Modifier.widthIn(max=260.dp).padding(12.dp),style=MaterialTheme.typography.bodySmall)
                            DropdownMenuItem(text={Text("Choose from Photos")},onClick={
                                mediaChoices=false
                                choosePhotos()
                            })
                            DropdownMenuItem(text={Text("Browse Files")},onClick={mediaChoices=false
                                chooseFiles()})
                        }
                    }
                    ReaderControl("Append emoji",!working&&!frozen&&queue.isEmpty(),{openEmoji(null)}){
                        MirrorLucideIcon("LSmile",readerAccent(),Modifier.size(authoredChromeDp(21f)))}
                    ReaderControl("Add language or topics",!working&&!frozen&&queue.isEmpty(),{editingLabels=true}){
                        MirrorLucideIcon("LSettings",readerAccent(),Modifier.size(authoredChromeDp(21f)))}
                    if(target.kind==UpdatePublicationKind.Post && plan.total<8)ReaderChromeTextButton(enabled=!working&&!frozen&&queue.isEmpty(),onClick={plan=plan.add()}){
                        MirrorLucideIcon("LPlus",readerAccent(),Modifier.size(authoredChromeDp(18f)));Spacer(Modifier.width(authoredChromeDp(6f)));ReaderChromeLabel("Add part")}
                }
                if(showsFeedMediaEntry){
                    Column(Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.surfaceContainerHigh,RoundedCornerShape(16.dp)).padding(14.dp),
                        verticalArrangement=Arrangement.spacedBy(6.dp)){
                        Text("Add media",style=MaterialTheme.typography.titleMedium)
                        Text("Choose JPEG, PNG or MP4. Selected files upload privately before you post.",style=MaterialTheme.typography.bodySmall)
                        val selectable=journalReady && receiptKey==null && !working && !frozen && queue.isEmpty() && media.size<8
                        FlowRow{TextButton(enabled=selectable,onClick=::choosePhotos){Text("Choose from Photos")}
                            TextButton(enabled=selectable,onClick=::chooseFiles){Text("Browse Files")}
                            TextButton(onClick={dismissedMediaEntry=true}){Text("Not now")}}
                    }
                }
                if(target.kind==UpdatePublicationKind.Post && plan.active){
                    Text("Each part is a separate reply to the first post. Review and send one at a time.",style=MaterialTheme.typography.bodySmall)
                    plan.waiting.forEachIndexed { index,part -> key(part.id) {
                        Column(Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.surfaceContainerHigh,RoundedCornerShape(16.dp)).padding(12.dp)){
                            val label="Part "+(plan.current+index+1)
                            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                                Text(label,Modifier.weight(1f),fontWeight=FontWeight.SemiBold)
                                ReaderControl("Append emoji to "+label,!working&&!frozen&&queue.isEmpty(),{openEmoji(part.id)}){
                                    MirrorLucideIcon("LSmile",readerAccent(),Modifier.size(authoredChromeDp(19f)))}
                                TextButton(enabled=!working&&!frozen,onClick={plan=plan.copy(waiting=plan.waiting.filterNot{it.id==part.id})}){Text("Remove")}
                            }
                            OutlinedTextField(part.text,{value->plan=plan.copy(waiting=plan.waiting.map{if(it.id==part.id)it.copy(text=value)else it})},
                                modifier=Modifier.fillMaxWidth(),enabled=!working&&!frozen,minLines=2,maxLines=8,label={Text("Continue "+label)})
                        }
                    }}
                }
                if(target.kind==UpdatePublicationKind.Post && !plan.active){
                    TextButton(enabled=!working&&!frozen&&queue.isEmpty(),onClick={showDrafts=!showDrafts}){Text(if(showDrafts)"Hide saved draft options" else "Saved draft")}
                    if(showDrafts)FlowRow{
                        TextButton(enabled=!working&&!frozen&&queue.isEmpty(),onClick={if(dirty)confirmRestore=true else restoreDraft()}){Text("Load saved draft")}
                        TextButton(enabled=!working&&!frozen&&queue.isEmpty() && media.none{it.id in missing},onClick={saveDraft()}){Text("Save draft")}
                        TextButton(enabled=!working && !frozen && queue.isEmpty() && journalReady && receiptKey==null,onClick={reviewingSaved=true}){Text("Manage saved copy")}
                    }
                }
                media.forEachIndexed{i,m->key(m.id){
                    if(m.id in missing)Text("Unavailable attachment",color=MaterialTheme.colorScheme.error)
                    OutlinedTextField(m.description,{v->if(v.codePointCount(0,v.length)<=1000)media=media.map{if(it.id==m.id)it.copy(description=v)else it}},
                        label={Text("Description for attachment "+(i+1))},enabled=!frozen&&!working)
                    Row{TextButton(enabled=!frozen&&!working,onClick={media=media.filterNot{it.id==m.id}}){Text("Remove")}
                        if(i>0)TextButton(enabled=!frozen&&!working,onClick={media=media.toMutableList().apply{add(i-1,removeAt(i))}}){Text("Move earlier")}}
                }}
                if(queue.isNotEmpty()){Text(if(stageFailed)"Upload paused." else "Uploading · "+queue.size+" remaining")
                    if(stageFailed)Row{TextButton(onClick={stageFailed=false;stageRetry++}){Text("Retry attachment")}
                        TextButton(onClick={queue=queue.drop(1);stageFailed=false;error=null}){Text("Remove attachment")}} }
            }
            if(draftLanguage!=null || draftTopics.isNotEmpty())Text("Labels: "+(listOfNotNull(draftLanguage)+draftTopics).joinToString(),style=MaterialTheme.typography.bodySmall)
            ReaderAudienceOptions(actualTarget.kind, audience, enabled=!frozen&&!working&&plan.root==null) { audience=it }
            error?.let{Text(it)}
            }
        }
    },dismissButton={ReaderChromeTextButton(onClick={closeEditor()},enabled=!working){ReaderChromeLabel("Close")}},confirmButton={
        Button(enabled=canSend,onClick={send()},shape=CircleShape,
            contentPadding=PaddingValues(horizontal=authoredChromeDp(24f),vertical=authoredChromeDp(8f))){
            ReaderChromeLabel(if(frozen)"Retry" else if(plan.active)"Post part "+plan.current else when(target.kind){
                UpdatePublicationKind.Repost->"Repost";UpdatePublicationKind.Reply->"Reply";else->"Post"})
        }
    })
}
