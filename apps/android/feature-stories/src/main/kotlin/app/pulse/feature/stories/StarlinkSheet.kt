package app.pulse.feature.stories

import android.graphics.Paint
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.protocol.StarlinkGraph
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.currentCoroutineContext
import kotlin.math.cos
import kotlin.math.sin

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun StarlinkSheet(storyId:String,authorId:String,session:StoriesViewModel.ComposerSession,storiesVm:StoriesViewModel,available:Set<String>,onClose:()->Unit,onOpen:(String,app.pulse.domain.model.StoryItem?)->Unit){
    StoryConstellationSheet(storyId, authorId, session.account, session.owner, available,
        owns = { storiesVm.acceptsComposer(session) }, onClose = onClose, onOpen = onOpen)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StoryConstellationSheet(
    storyId: String, authorId: String, account: app.pulse.domain.repository.PulseRepository, ownerFence: String,
    available: Set<String>, owns: () -> Boolean, onClose: () -> Unit, onOpen: (String, app.pulse.domain.model.StoryItem?) -> Unit,
) {
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val isOwner by androidx.compose.runtime.rememberUpdatedState(owns)
    val signed = remember(account, ownerFence) { account.boundStoryComposer() }
    fun signedCurrent() = signed?.attachmentSessionKey() == ownerFence && isOwner()
    var graph by remember(storyId,ownerFence){mutableStateOf<StarlinkGraph?>(null)}
    var graphDeadline by remember(storyId,ownerFence){mutableLongStateOf(0L)}
    var error by remember(storyId,ownerFence){mutableStateOf<String?>(null)}
    var actionError by remember(storyId,ownerFence){mutableStateOf<String?>(null)}
    var busy by remember(storyId,ownerFence){mutableStateOf(false)}
    var graphGeneration by remember(storyId,ownerFence) { mutableStateOf(0L) }
    var retry by remember(storyId,ownerFence){mutableStateOf(0)}
    var candidateCursor by remember(storyId,ownerFence){mutableStateOf<String?>(null)}
    var opening by remember(storyId,ownerFence){mutableStateOf<String?>(null)}
    var retryOpen by remember(storyId,ownerFence){mutableStateOf<String?>(null)}
    val opened by rememberUpdatedState(onOpen)
    val scope=rememberCoroutineScope()
    fun current() = signedCurrent() && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    fun monotonic()=android.os.SystemClock.elapsedRealtime()
    fun freshGraph()=graph?.takeIf{current()&&graphDeadline>monotonic()}
    fun adopt(next:StarlinkGraph?,started:Long) {
        val deadline=started+(next?.displayForMs?:22_000L)
        graph=next?.takeIf{deadline>monotonic()}?.visitorView()
        graphDeadline=if(graph==null)0L else deadline
    }
    LaunchedEffect(graphDeadline){
        val deadline=graphDeadline
        if(deadline==0L)return@LaunchedEffect
        delay((deadline-monotonic()).coerceAtLeast(0L))
        if(graphDeadline==deadline){graph=null;graphDeadline=0L;retryOpen=null}
    }
    suspend fun refresh(){
        if(!current())return
        val requested=candidateCursor
        val fence = graphGeneration
        val started=monotonic()
        val response=(signed ?: return).starlinkGraph(storyId,requested)
        currentCoroutineContext().ensureActive()
        if(!current()||requested!=candidateCursor||fence!=graphGeneration)return
        response.fold(onSuccess={g->
            adopt(g?.takeIf{it.authorId==authorId},started)
            error=if(graph==null)"Starlink needs a fresh confirmation." else null
        },onFailure={graph=null;error=it.message?:"Could not load Starlink."})
    }
    LaunchedEffect(storyId, ownerFence, busy, retry, lifecycle,candidateCursor) {
        if(busy)return@LaunchedEffect
        lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.RESUMED) {
            try { while(current()){refresh();delay(15000)} }
            finally{
                if(!lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)){
                    graph=null;error=null;actionError=null
                }
            }
        }
    }
    LaunchedEffect(phase){
        if(!phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)){
            opening=null;retryOpen=null;graph=null;error=null;actionError=null
        }
    }
    LaunchedEffect(storyId,authorId,ownerFence,phase,opening){
        val id=opening ?: return@LaunchedEffect
        if(!current())return@LaunchedEffect
        try{
            val result=(signed ?: return@LaunchedEffect).openLinkedStory(storyId,id,authorId)
            currentCoroutineContext().ensureActive()
            if(!current()||opening!=id)return@LaunchedEffect
            result.fold(onSuccess={opened(id,it)},onFailure={
                retryOpen=id
                actionError="Could not open this linked story."
            })
        }finally{if(opening==id)opening=null}
    }
    fun open(id:String){
        val reviewed=freshGraph() ?: return
        if(!current()||busy||opening!=null||id==storyId||reviewed.nodes.none{it.id==id})return
        actionError=null;retryOpen=null
        if(reviewed.linked(storyId,id))opening=id
        else if(id in available)opened(id,null)
    }
    fun change(target:String,linked:Boolean,expected:Boolean){
        val reviewed=freshGraph()?:return
        if(busy||opening!=null||!current()||!reviewed.canEdit||reviewed.nodes.none{it.id==target}||
            target==storyId||reviewed.linked(storyId,target)!=expected)return
        busy=true;graphGeneration++;actionError=null
        scope.launch{
            try{
                val shown=freshGraph() ?: return@launch
                if(!shown.canEdit||shown.editRevision!=reviewed.editRevision||shown.nodes.none{it.id==target}||
                    shown.linked(storyId,target)!=expected)return@launch
                val started=monotonic()
                val result=(signed ?: return@launch).starlinkChange(storyId,target,linked,expected,reviewed.editRevision){current()}
                currentCoroutineContext().ensureActive()
                if(!current())return@launch
                result.fold(onSuccess={next->
                    if(next.authorId==authorId){candidateCursor=null;adopt(next,started);error=null}
                    else{graph=null;error="Story changed."}
                },onFailure={actionError=it.message?:"Link not confirmed. Refresh and retry."})
            }finally{busy=false}
        }
    }
    ModalBottomSheet(onDismissRequest=onClose){
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                Text("Starlink",style=MaterialTheme.typography.headlineSmall,modifier=Modifier.weight(1f))
                TextButton(onClick=onClose){Text("Close")}
            }
            if(candidateCursor!=null&&current())TextButton(enabled=!busy&&opening==null,onClick={
                graph=null;error=null;actionError=null;candidateCursor=null
            }){Text("Most recent stories")}
            val g=freshGraph().takeIf{current()&&phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)&&it?.candidateCursor==candidateCursor}
            if (!signedCurrent()) Text("Close Starlink and reopen it from the original signed-in story.")
            else if(!current()||!phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED))Text("Starlink refreshes when you return.")
            else if(error!=null){Text(error.orEmpty());TextButton(onClick={retry++}){Text("Retry")}}
            else if(g==null)CircularProgressIndicator()
            else{
                Text(if(g.canEdit)"Connect your active stories into a constellation. Up to three links per story." else "The author’s active story constellation.")
                val destinations=g.nodes.filter{it.id!=storyId && (it.id in available || g.linked(storyId,it.id))}.map{it.id}.toSet()
                StarlinkCanvas(g, available = destinations, enabled = !busy && opening==null, onOpen = { open(it) })
                if(g.hasMore)Text("Showing the selected story, linked stories, and a limited page of active stories.",style=MaterialTheme.typography.bodySmall)
                g.nextCandidatesCursor?.let{next->
                    TextButton(enabled=!busy&&opening==null,onClick={
                        if(freshGraph()?.nextCandidatesCursor==next){graph=null;error=null;actionError=null;candidateCursor=next}
                    }){Text("Older active stories")}
                }
                if(g.nodes.size==1)Text(if(candidateCursor==null)(if(g.canEdit)"Post another story to begin a constellation." else "No linked stories are currently visible.") else "No older active stories on this page.")
                g.nodes.forEachIndexed{index,node->
                    val active=node.id==storyId
                    val linked=g.linked(storyId,node.id)
                    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
                        Column(Modifier.weight(1f)){
                            Text("${index+1}. ${node.label}",maxLines=2,style=MaterialTheme.typography.bodyMedium)
                            Text(if(active)"Current story" else if(linked)"Linked" else "Unlinked",style=MaterialTheme.typography.bodySmall)
                        }
                        if(!active && node.id in destinations)TextButton(
                            onClick={open(node.id)},
                            enabled=!busy&&opening==null,
                            modifier=Modifier.semantics { contentDescription = "Open story ${index + 1}, ${node.label}" },
                        ){Text("Open")}
                        if(!active && g.canEdit)TextButton(onClick={change(node.id,!linked,linked)},enabled=!busy&&opening==null){Text(if(linked)"Unlink" else "Link")}
                    }
                    HorizontalDivider()
                }
                if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
                if(opening!=null){Text("Opening story…");LinearProgressIndicator(Modifier.fillMaxWidth())}
                retryOpen?.takeIf{g.linked(storyId,it)}?.let{id->
                    TextButton(enabled=!busy&&opening==null,onClick={open(id)}){Text("Retry opening")}
                }
                actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
            }
            Spacer(Modifier.height(12.dp))
        }
    }
}

private fun starPositions(graph: StarlinkGraph, size: Size): Map<String, Offset> {
    val center = Offset(size.width / 2, size.height / 2)
    val nodeCount = graph.nodes.size
    if (nodeCount <= 1) return graph.nodes.associate { it.id to center }
    val ringRadius = minOf(size.width, size.height) * .39f
    val outerCount = if (nodeCount <= 12) nodeCount else minOf(16, (nodeCount * 2 + 2) / 3)
    return graph.nodes.mapIndexed { index, node ->
        val outer = index < outerCount
        val count = if (outer) outerCount else nodeCount - outerCount
        val slot = if (outer) index.toDouble() else index - outerCount + .5
        val angle = 2.0 * Math.PI * slot / count - Math.PI / 2
        val r = if (outer) ringRadius else ringRadius * .53f
        node.id to Offset(center.x + cos(angle).toFloat() * r, center.y + sin(angle).toFloat() * r)
    }.toMap()
}

@Composable
private fun StarlinkCanvas(g: StarlinkGraph, available: Set<String>, enabled: Boolean, onOpen: (String) -> Unit) {
    val openStory by rememberUpdatedState(onOpen)
    Canvas(
        Modifier.fillMaxWidth().height(230.dp)
            .semantics { contentDescription = "Constellation of ${g.nodes.size} stories. Accessible story actions are listed below." }
            .pointerInput(g, available, enabled) {
                if (!enabled || available.isEmpty()) return@pointerInput
                detectTapGestures { hit ->
                    val nodes = starPositions(g, Size(size.width.toFloat(), size.height.toFloat()))
                    val nearest = nodes.minByOrNull { (_, center) -> (center - hit).getDistanceSquared() }
                    val touchRadius = 24.dp.toPx()
                    // Choose among all drawn stars first: tapping an unavailable
                    // star must not open a different nearby story.
                    if (nearest != null && nearest.key != g.storyId && nearest.key in available &&
                        (nearest.value - hit).getDistanceSquared() <= touchRadius * touchRadius) {
                        openStory(nearest.key)
                    }
                }
            },
    ){
        drawRect(Color(0xFF111D2C))
        val positions = starPositions(g, size)
        g.edges.forEach{edge->
            val a=positions[edge.lowId];val b=positions[edge.highId]
            if(a!=null&&b!=null)drawLine(Color(0xFFCAA66D),a,b,strokeWidth=1.5.dp.toPx())
        }
        g.nodes.forEachIndexed{index,node->
            val p=positions.getValue(node.id)
            val r=if(node.id==g.storyId)13.dp.toPx() else 10.dp.toPx()
            drawCircle(Color(0x44F4DDA8),r*1.35f,p)
            drawCircle(if(node.id==g.storyId)Color(0xFFF4DDA8) else Color(0xFF7897B7),r,p)
            drawIntoCanvas{canvas->
                val paint=Paint(Paint.ANTI_ALIAS_FLAG).apply{color=android.graphics.Color.rgb(17,29,44);textSize=10.dp.toPx();textAlign=Paint.Align.CENTER;isFakeBoldText=true}
                canvas.nativeCanvas.drawText((index+1).toString(),p.x,p.y-(paint.ascent()+paint.descent())/2,paint)
            }
        }
    }
}
