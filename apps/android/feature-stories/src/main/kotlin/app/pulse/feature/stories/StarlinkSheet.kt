package app.pulse.feature.stories

import android.graphics.Paint
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseHighContrast
import app.pulse.ui.LocalPulseUiTheme
import app.pulse.ui.pulseTabBackdrop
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
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.protocol.StarlinkGraph
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.currentCoroutineContext

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun StarlinkSheet(storyId:String,authorId:String,session:StoriesViewModel.ComposerSession,storiesVm:StoriesViewModel,available:Set<String>,onClose:()->Unit,
    ownsCross: () -> Boolean,
    onCrossOpen:(app.pulse.domain.repository.PulseRepository.SignedCrossStarlinkStory)->Unit,
    onOpen:(String,app.pulse.domain.model.StoryItem?)->Unit){
    StoryConstellationSheet(storyId, authorId, session.account, session.owner, available,
        owns = { storiesVm.acceptsComposer(session) }, onClose = onClose, ownsCross = ownsCross,
        onCrossOpen = onCrossOpen, onOpen = onOpen)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StoryConstellationSheet(
    storyId: String, authorId: String, account: app.pulse.domain.repository.PulseRepository, ownerFence: String,
    available: Set<String>, owns: () -> Boolean, onClose: () -> Unit,
    ownsCross: () -> Boolean,
    onCrossOpen: (app.pulse.domain.repository.PulseRepository.SignedCrossStarlinkStory) -> Unit,
    onOpen: (String, app.pulse.domain.model.StoryItem?) -> Unit,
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
    var foregroundStamp by remember(lifecycle, storyId, ownerFence) { mutableLongStateOf(0L) }
    androidx.compose.runtime.DisposableEffect(lifecycle, storyId, ownerFence) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++
                graphGeneration++
                opening=null;retryOpen=null;graph=null;graphDeadline=0L;error=null;actionError=null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    fun monotonic()=android.os.SystemClock.elapsedRealtime()
    fun freshGraph()=graph?.takeIf{current()&&graphDeadline>monotonic()}
    fun adopt(next:StarlinkGraph?,started:Long) {
        val deadline=started+(next?.displayForMs?:22_000L)
        graph=next?.takeIf{deadline>monotonic()}?.visitorView()
        graphDeadline=if(graph==null)0L else deadline
        retryOpen?.let { id ->
            graph?.let { updated ->
                if(updated.nodes.none{it.id==id} || !updated.linked(storyId,id)){
                    retryOpen=null
                    actionError="This linked story is no longer available here."
                }else actionError="Could not open this story. You can try again."
            }
        }
    }
    fun refreshAfterOpenFailure(id:String) {
        graphGeneration++
        graph=null;graphDeadline=0L
        retryOpen=id;error=null
        actionError="Could not open this linked story. Rechecking the constellation."
        retry++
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
    LaunchedEffect(storyId, ownerFence, busy, retry, lifecycle,candidateCursor,foregroundStamp) {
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
    LaunchedEffect(storyId,authorId,ownerFence,phase,opening,foregroundStamp){
        val id=opening ?: return@LaunchedEffect
        val stamp=foregroundStamp
        try{
            if(!current())return@LaunchedEffect
            val result=(signed ?: return@LaunchedEffect).openLinkedStory(storyId,id,authorId)
            currentCoroutineContext().ensureActive()
            if(!current()||opening!=id||stamp!=foregroundStamp)return@LaunchedEffect
            result.fold(onSuccess={
                val latest=freshGraph()
                if(latest!=null && latest.linked(storyId,id) && latest.nodes.any{node->node.id==id}) opened(id,it)
                else refreshAfterOpenFailure(id)
            },onFailure={refreshAfterOpenFailure(id)})
        }finally{if(stamp==foregroundStamp&&opening==id)opening=null}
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
            target==storyId||reviewed.linked(storyId,target)!=expected||
            (linked && reviewed.nodes.count{reviewed.linked(storyId,it.id)}>=3))return
        busy=true;graphGeneration++;actionError=null
        val stamp=foregroundStamp
        fun ownsEdit()=current()&&foregroundStamp==stamp
        scope.launch{
            try{
                if(!ownsEdit())return@launch
                val shown=freshGraph() ?: return@launch
                if(!shown.canEdit||shown.editRevision!=reviewed.editRevision||shown.nodes.none{it.id==target}||
                    shown.linked(storyId,target)!=expected)return@launch
                val started=monotonic()
                val result=(signed ?: return@launch).starlinkChange(storyId,target,linked,expected,reviewed.editRevision){ownsEdit()}
                currentCoroutineContext().ensureActive()
                if(!ownsEdit())return@launch
                result.fold(onSuccess={next->
                    if(next.authorId==authorId){candidateCursor=null;adopt(next,started);error=null}
                    else{graph=null;error="Story changed."}
                },onFailure={
                    graphGeneration++;graph=null;graphDeadline=0L
                    actionError="Link change wasn’t confirmed. Review the refreshed constellation."
                    retry++
                })
            }finally{busy=false}
        }
    }
    ModalBottomSheet(onDismissRequest=onClose){
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                Column(Modifier.weight(1f)) {
                    Text("Story constellation", style=MaterialTheme.typography.labelMedium, color=MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("Starlink",style=MaterialTheme.typography.headlineMedium)
                }
                TextButton(onClick=onClose){Text("Close")}
            }
            if (signed != null && current() && ownsCross()) {
                CrossAuthorStarlinkPanel(storyId, authorId, signed, ownerFence,
                    enabled = !busy && opening == null, owns = { current() && ownsCross() }, onOpen = onCrossOpen)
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
                val full = g.canEdit && g.nodes.count{g.linked(storyId,it.id)}>=3
                Text(when {
                    full -> "Three active links are shown. Unlink one to add another."
                    g.canEdit -> "Connect your active stories. Up to three links per story."
                    else -> "The author’s visible story links."
                })
                val destinations=g.nodes.filter{it.id!=storyId && (it.id in available || g.linked(storyId,it.id))}.map{it.id}.toSet()
                val topology = g.nodes.map { it.id } to g.edges.toSet()
                androidx.compose.runtime.key(g.storyId, ownerFence, g.canEdit, candidateCursor, topology) {
                    var trace by remember { androidx.compose.runtime.mutableIntStateOf(0) }
                    val reduced = LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
                    val chart = remember { StarMapLayout.place(g.storyId, topology.first, g.edges) }
                    var selected by remember { mutableStateOf<String?>(null) }
                    var sightAt by remember { mutableStateOf<Long?>(null) }
                    val enabled = !busy && opening == null
                    val raised = LocalPulseHighContrast.current
                    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
                    val focus = selected?.takeIf { enabled && it in chart.points }
                    val route = remember(chart, focus) { focus?.let { StarMapLayout.route(chart, g.storyId, it) }.orEmpty() }
                    val controls = focus == null && !reduced && enabled && g.edges.isNotEmpty()
                    val gestures by app.pulse.ui.media.MagicGestureDeviceSettings.observe()
                    fun samePage(): Boolean {
                        val fresh = freshGraph() ?: return false
                        return !busy && opening == null && fresh.storyId == g.storyId && fresh.viewerId == g.viewerId &&
                            fresh.canEdit == g.canEdit && fresh.candidateCursor == candidateCursor &&
                            fresh.nodes.map { it.id } == topology.first && fresh.edges.toSet() == topology.second
                    }
                    fun mayTrace() = controls && samePage()
                    fun inspect(id: String) {
                        if (!samePage() || id !in chart.points || selected == id) return
                        trace = 0
                        selected = id
                        sightAt = if (reduced || raised) null else monotonic()
                    }
                    // A grant, page or topology change disposes the enclosing key. Quiet mode never
                    // replays an old selection when it is switched off again.
                    LaunchedEffect(enabled, reduced, raised, gentle) {
                        if (!enabled) selected = null
                        if (!enabled || reduced || raised) sightAt = null
                    }
                    if (chart.points.size > 1) TextButton(enabled = enabled, onClick = {
                        if (focus != null) { selected = null; sightAt = null }
                        else {
                            val first = topology.first.firstOrNull { it != g.storyId && g.linked(g.storyId, it) }
                                ?: topology.first.firstOrNull { it != g.storyId }
                            if (first != null) inspect(first)
                        }
                    }) { Text(if (focus == null) "Inspect links" else "Close inspection") }
                    StarlinkCanvas(g, chart = chart, available = destinations, pending = opening, enabled = enabled,
                        traceRequest = if (controls) trace else 0, focus = focus, route = route,
                        sightAt = if (reduced || raised) null else sightAt, onInspect = { inspect(it) }, onOpen = { open(it) })
                    if (focus != null) {
                        val n = g.nodes.indexOfFirst { it.id == focus }
                        val node = g.nodes[n]
                        val title = "Star ${n + 1} of ${g.nodes.size}: ${node.label}"
                        val ordinals = route.map { topology.first.indexOf(it) + 1 }
                        fun summary(spoken: Boolean) = when {
                            focus == g.storyId -> "This is the current story."
                            route.isEmpty() -> "No visible path from the current story on this page."
                            spoken -> "Route on this page: " + ordinals.joinToString(", ") { "star $it" }
                            else -> "Route on this page: " + ordinals.joinToString(" → ")
                        }
                        Column(Modifier.clearAndSetSemantics {
                            liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite
                            contentDescription = "$title. ${summary(true)}"
                        }) {
                            Text(title, style = MaterialTheme.typography.titleSmall)
                            Text(summary(false), style = MaterialTheme.typography.bodyMedium)
                        }
                        Text("Tap a star or use the controls to inspect it without opening it.", style = MaterialTheme.typography.bodySmall)
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            OutlinedButton(onClick = { g.nodes.getOrNull(n - 1)?.let { inspect(it.id) } },
                                enabled = n > 0, modifier = Modifier.weight(1f)) { Text("Previous star") }
                            OutlinedButton(onClick = { g.nodes.getOrNull(n + 1)?.let { inspect(it.id) } },
                                enabled = n + 1 < g.nodes.size, modifier = Modifier.weight(1f)) { Text("Next star") }
                        }
                        if (focus in destinations) TextButton(onClick = {
                            if (samePage()) { selected = null; sightAt = null; open(focus) }
                        }) { Text("Open selected story") }
                    }
                    if (g.nodes.any { node -> node.id != g.storyId && g.edges.none { it.lowId == node.id || it.highId == node.id } }) {
                        Text("Outlined stars have no visible links on this page.", style = MaterialTheme.typography.bodySmall)
                    }
                    if (controls) {
                        TextButton(onClick = { if (mayTrace()) trace++ }) { Text("Trace connections") }
                        if (gestures.shake) androidx.compose.runtime.key(trace) {
                            app.pulse.ui.media.AnuxeveShakeReveal(g.storyId, ownerFence,
                                MaterialTheme.colorScheme.onSurfaceVariant, gestures.sensitivity,
                                reveal = { if (mayTrace()) trace++ }, idleLabel = "Enable shake to trace")
                        }
                    } else {
                        androidx.compose.runtime.LaunchedEffect(Unit) { trace = 0 }
                    }
                }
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
                            Text("${index+1}. ${node.label}",style=MaterialTheme.typography.titleSmall)
                            Text(if(active)"Current story" else if(linked)"Linked" else "Unlinked",
                                style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        if(!active && node.id in destinations)TextButton(
                            onClick={open(node.id)},
                            enabled=!busy&&opening==null,
                            modifier=Modifier.semantics { contentDescription = "Open story ${index + 1}, ${node.label}" },
                        ){Text("Open")}
                        if(!active && g.canEdit)TextButton(onClick={change(node.id,!linked,linked)},
                            enabled=!busy&&opening==null&&(linked||!full)){Text(if(linked)"Unlink" else "Link")}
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

private fun revealPhase(frame: Float, start: Float, span: Float): Float {
    val t = ((frame - start) / span).coerceIn(0f, 1f)
    return t * t * (3 - 2 * t)
}

private fun starFacet(center: Offset, radius: Float) = Path().apply {
    val x = center.x
    val y = center.y
    val waist = radius * .26f
    moveTo(x, y - radius)
    quadraticBezierTo(x + waist, y - waist, x + radius, y)
    quadraticBezierTo(x + waist, y + waist, x, y + radius)
    quadraticBezierTo(x - waist, y + waist, x - radius, y)
    quadraticBezierTo(x - waist, y - waist, x, y - radius)
    close()
}

@Composable
private fun StarlinkCanvas(g: StarlinkGraph, chart: StarMapLayout.Chart, available: Set<String>, pending: String?,
                           enabled: Boolean, traceRequest: Int, focus: String?, route: List<String>, sightAt: Long?,
                           onInspect: (String) -> Unit, onOpen: (String) -> Unit) {
    val inspectStar by rememberUpdatedState(onInspect)
    val openStory by rememberUpdatedState(onOpen)
    val reduced = LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val topology = g.nodes.map { it.id } to g.edges.toSet()
    val connected = remember(chart) { chart.strokes.flatMap { listOf(it.from, it.to) }.toSet() }
    val theme = LocalPulseUiTheme.current
    val raised = LocalPulseHighContrast.current
    val seasonal = theme.isSeasonal
    val chartSurface = if (seasonal) Modifier.pulseTabBackdrop(theme, dark = true) else Modifier
    val brass = when { raised -> Color.White; seasonal -> theme.accentDark; else -> Color(0xFFE3B77E) }
    val lineInk = if (raised || seasonal) Color(0xFFFAFAF7) else Color(0xFFCFDFF6)
    val indexInk = if (raised || seasonal) Color.White else Color(0xFFF7E8C7)
    // A network refresh may alter the data, but never starts a fresh performance.
    val time = remember(g.storyId, topology, traceRequest, reduced) {
        Animatable(if (traceRequest == 0 || reduced) 1f else 0f)
    }
    LaunchedEffect(time, gentle) {
        if (time.value < 1f) time.animateTo(1f, tween(if (gentle) 520 else 860, easing = LinearEasing))
    }
    val numeral = remember(indexInk) {
        Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = indexInk.toArgb()
            textAlign = Paint.Align.CENTER
            isFakeBoldText = true
        }
    }
    Box(
        Modifier.fillMaxWidth().height(if (g.nodes.size > 12) 308.dp else 248.dp).clip(RoundedCornerShape(20.dp)).then(chartSurface)
            .semantics { contentDescription = "Constellation of ${g.nodes.size} stories. Accessible story actions are listed below." }
            .pointerInput(chart, available, enabled, time, focus) {
                if (!enabled || (available.isEmpty() && focus == null)) return@pointerInput
                detectTapGestures { hit ->
                    val nodes = starPositions(chart, Size(size.width.toFloat(), size.height.toFloat()))
                    val hits = nodes.map { (id, point) -> id to (point - hit).getDistance() }.sortedBy { it.second }
                    val first = hits.firstOrNull() ?: return@detectTapGestures
                    // An ambiguous overlap never opens a neighboring story. Numbered controls do not guess.
                    if (first.second > 24.dp.toPx() || hits.getOrNull(1)?.let { it.second - first.second < 2.dp.toPx() } == true)
                        return@detectTapGestures
                    if (focus != null) inspectStar(first.first)
                    else if (first.first in available && time.value >= .55f) openStory(first.first)
                }
            },
    ) {
      Canvas(Modifier.matchParentSize()) {
        val t = time.value
        val center = Offset(size.width * .5f, size.height * .5f)
        when {
            raised -> drawRect(Color(0xFF080C13))
            seasonal -> drawRect(Color.Black.copy(alpha = .18f))
            else -> drawRect(Brush.radialGradient(listOf(Color(0xFF273047), Color(0xFF121A2A), Color(0xFF0B101C)),
                center = center, radius = maxOf(size.width, size.height) * .67f))
        }
        val positions = starPositions(chart, size)
        chart.strokes.forEachIndexed { i, edge ->
            val a = positions[edge.from] ?: return@forEachIndexed
            val b = positions[edge.to] ?: return@forEachIndexed
            val draw = revealPhase(t, .14f + .26f * i / maxOf(1, chart.strokes.size - 1), .53f)
            if (draw <= 0f) return@forEachIndexed
            val end = a + (b - a) * draw
            if (!raised) drawLine(brass.copy(alpha = .16f * draw), a, end, 4.dp.toPx(), StrokeCap.Round)
            drawLine(Brush.linearGradient(listOf(brass, lineInk), a, b), a, end, (if (raised) 2.dp else 1.1.dp).toPx(),
                StrokeCap.Round, alpha = draw * .9f)
        }
        engraveSightRoute(route, positions, raised)
        g.nodes.forEachIndexed { i, node ->
            val p = positions[node.id] ?: return@forEachIndexed
            val anchor = node.id == g.storyId
            val linked = g.linked(g.storyId, node.id)
            val joined = node.id in connected
            val light = when {
                raised -> Color.White
                anchor || linked -> brass
                seasonal && node.id in available -> lineInk
                seasonal -> Color(0xFFCAD1D1)
                node.id in available -> Color(0xFFBED6F1)
                else -> Color(0xFF859AB2)
            }
            val reveal = if (gentle) 1f else revealPhase(t, if (anchor) 0f else .36f, .40f)
            if (reveal <= 0f) return@forEachIndexed
            val r = if (anchor) 11.dp.toPx() else 7.dp.toPx()
            if (anchor || pending == node.id) {
                drawCircle(light.copy(alpha = (if (raised) 1f else .56f) * reveal), r * 1.73f, p,
                    style = Stroke((if (raised) 1.8.dp else .85.dp).toPx()))
            }
            val facet = starFacet(p, r * (.65f + .35f * reveal))
            if (anchor || joined) {
                if (!raised) drawCircle(light.copy(alpha = .11f * reveal), r * 1.48f, p)
                drawPath(facet, light.copy(alpha = reveal))
                if (!raised) drawCircle(lineInk.copy(alpha = reveal), 1.5.dp.toPx(), p)
            } else {
                // Being on the author's editing page does not make this candidate a linked star.
                drawPath(facet, light.copy(alpha = reveal), style = Stroke((if (raised) 2.dp else 1.3.dp).toPx()))
            }
            drawIntoCanvas { canvas ->
                numeral.textSize = 11.dp.toPx()
                numeral.alpha = (255 * reveal).toInt()
                canvas.nativeCanvas.drawText((i + 1).toString(), p.x, p.y + r + 12.dp.toPx(), numeral)
            }
        }
      }
      if (focus != null) StarlinkSightPlate(chart, focus, route, sightAt, gentle, raised, Modifier.matchParentSize())
    }
}
