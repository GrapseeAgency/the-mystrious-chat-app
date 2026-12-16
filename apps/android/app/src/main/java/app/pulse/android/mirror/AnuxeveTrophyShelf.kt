package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.foundation.Canvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import app.pulse.ui.PulseMotionGate
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.TrophyShelfState
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

private fun trophyName(id: String) = when (id) {
    "connections-100" -> "100 Connections"
    "loyalty-6-months" -> "Six-month loyalty"
    else -> "None"
}

@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
@Composable
internal fun AnuxeveTrophyShelf(repository: PulseRepository, subject: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val account = remember(epoch, repository, subject) { repository.boundToCurrentAccount() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    var view by remember(epoch, subject) { mutableStateOf<TrophyShelfState?>(null) }
    var draft by remember(epoch, subject) { mutableStateOf<TrophyShelfState?>(null) }
    var failure by remember(epoch, subject) { mutableStateOf<String?>(null) }
    var loadFailed by remember(epoch, subject) { mutableStateOf(false) }
    var tilt by remember(epoch, subject) { mutableFloatStateOf(0f) }
    var saving by remember(epoch, subject) { mutableStateOf(false) }
    var refresh by remember(epoch, subject) { mutableIntStateOf(0) }
    var foreground by remember(epoch, subject, lifecycle) { mutableStateOf(Any()) }
    fun current() = epoch != null && account.attachmentSessionKey() == epoch &&
        repository.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    DisposableEffect(lifecycle, epoch, subject) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                foreground = Any()
                view = null
                draft = null
                failure = null
                loadFailed = false
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }

    LaunchedEffect(epoch, account, lifecycle, subject, refresh, saving, foreground) {
        if (saving || epoch == null || subject.isBlank()) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            val stamp = foreground
            while (current() && foreground === stamp) {
                val result = account.trophyShelf(subject)
                currentCoroutineContext().ensureActive()
                if (!current() || foreground !== stamp || saving) break
                result.fold(onSuccess = { loaded ->
                    view = loaded
                    loadFailed = false
                    val proposed = draft
                    if (failure != null && loaded != null && proposed != null &&
                        loaded.revision > proposed.revision && loaded.visibility == proposed.visibility && loaded.featured == proposed.featured) {
                        draft = null
                        failure = "The saved arrangement matches your review."
                    } else if (loaded == null || !loaded.canEdit) draft = null
                }, onFailure = {
                    loadFailed = true
                    view = null
                })
                delay(30_000)
            }
        }
    }
    if (!current()) return
    val model = view
    if (model == null) {
        if (repository.viewerId == subject && (loadFailed || failure != null)) {
            Column {
                Text(failure ?: "Trophy shelf unavailable.", color = BotanicalChrome.muted)
                TextButton(enabled = !saving, onClick = { refresh++ }) { Text("Refresh trophy shelf") }
            }
        }
        return
    }
    if(model.dormant){
        if(repository.viewerId!=subject||!current())return
        Column(modifier.fillMaxWidth().clipProfileShelf(RoundedCornerShape(18.dp)).padding(12.dp),
            verticalArrangement=Arrangement.spacedBy(8.dp)){
            Text("Trophy shelf",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
            Text("Your shelf is saved but inactive. Connections cannot see it.",color=BotanicalChrome.muted)
            if(model.visibility=="connections"){
                TextButton(enabled=!saving,onClick={
                    if(!current()||saving||repository.viewerId!=subject||view!=model)return@TextButton
                    val stamp=foreground
                    saving=true;failure=null
                    scope.launch{
                        try{
                            if(!current()||foreground!==stamp||repository.viewerId!=subject||view!=model)return@launch
                            val saved=account.makeTrophyShelfPrivate(subject,model.revision).getOrThrow()
                            currentCoroutineContext().ensureActive()
                            if(current()&&foreground===stamp){view=saved;draft=null}
                        }catch(cancelled:CancellationException){throw cancelled}
                        catch(_:Exception){
                            if(current()&&foreground===stamp){
                                view=null
                                failure="Privacy change wasn’t confirmed. Review the latest shelf before retrying."
                            }
                        }
                        finally{saving=false}
                    }
                }){Text(if(saving)"Updating privacy…" else "Keep shelf, make private")}
            }else Text("Sharing is set to Only me.",color=BotanicalChrome.muted)
            failure?.let{Text(it,color=MaterialTheme.colorScheme.error)}
        }
        return
    }
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val shape = RoundedCornerShape(18.dp)
    Column(modifier.fillMaxWidth().clipProfileShelf(shape).padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Trophy shelf", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
        if (model.earned.isEmpty()) Text("No trophies unlocked yet.", color = BotanicalChrome.muted)
        val order = model.earned.sortedBy { it != model.featured }
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            order.forEach { id ->
                val selected = model.featured == id
                val tile = RoundedCornerShape(14.dp)
                Column(Modifier.background(if (selected) BotanicalChrome.selectionLow else BotanicalChrome.field, tile)
                    .border(1.dp, if (selected) BotanicalChrome.accent else BotanicalChrome.border, tile)
                    .padding(10.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    TrophyMedallion(id, if (reduced) 0f else tilt)
                    Text(trophyName(id), color = BotanicalChrome.text)
                    if (selected) Text("Featured", color = BotanicalChrome.muted, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        if (!reduced && model.earned.isNotEmpty()) {
            Text("Turn the medals", style = MaterialTheme.typography.labelSmall, color = BotanicalChrome.muted)
            Slider(value = tilt, onValueChange = { tilt = it }, valueRange = -48f..48f,
                modifier = Modifier.semantics { contentDescription = "Turn the trophy medals" })
            if (tilt != 0f) TextButton(onClick = { tilt = 0f }) { Text("Face forward") }
        }
        if (model.canEdit) {
            Text(if (model.visibility == "connections") "Visible to your accepted connections." else "Only you can see this shelf.",
                color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            TextButton(enabled = !saving, onClick = { draft = if (draft == null) model else null; failure = null }) {
                Text(if (draft == null) "Arrange shelf" else "Cancel arrangement")
            }
            draft?.let { proposed ->
                val currentReview = proposed.revision == model.revision &&
                    (proposed.featured.isEmpty() || proposed.featured in model.earned)
                Text("Audience", color = BotanicalChrome.text)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("private" to "Only me", "connections" to "Connections").forEach { (key, label) ->
                        FilterChip(selected = proposed.visibility == key, onClick = { draft = proposed.copy(visibility = key) },
                            enabled = !saving && currentReview, label = { Text(label) })
                    }
                }
                Text("Featured trophy", color = BotanicalChrome.text)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    (listOf("") + model.earned).forEach { id ->
                        FilterChip(selected = proposed.featured == id, onClick = { draft = proposed.copy(featured = id) },
                            enabled = !saving && currentReview, label = { Text(trophyName(id)) })
                    }
                }
                Button(enabled = !saving && currentReview &&
                    (proposed.featured != model.featured || proposed.visibility != model.visibility),
                    onClick = {
                        if (!current() || saving || !currentReview || repository.viewerId != subject || view != model || draft != proposed) return@Button
                        val stamp = foreground
                        saving = true; failure = null
                        scope.launch {
                            try {
                                if (!current() || foreground !== stamp || repository.viewerId != subject || view != model || draft != proposed) return@launch
                                val saved = account.saveTrophyShelf(subject, proposed.revision, proposed.visibility, proposed.featured).getOrThrow()
                                currentCoroutineContext().ensureActive()
                                if (current() && foreground === stamp) { view = saved; draft = null }
                            } catch (cancelled: CancellationException) { throw cancelled }
                            catch (_: Exception) {
                                if (current() && foreground === stamp) {
                                    view = null
                                    failure = "Shelf save wasn’t confirmed. Review the latest arrangement before retrying."
                                }
                            } finally { saving = false }
                        }
                    }) { Text(if (saving) "Saving…" else "Save arrangement") }
                if (!currentReview) Text("The shelf changed. Cancel and review the latest arrangement.",
                    style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
            }
        }
        failure?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
}

@Composable
private fun Modifier.clipProfileShelf(shape: RoundedCornerShape): Modifier =
    background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape)

/**
 * The shelf controls spin a real projected disc, not its card or label.
 * Front, back and rim geometry are independent; a fixed lamp gives the bevel depth.
 */
@Composable
private fun TrophyMedallion(id: String, degrees: Float) {
    val connected = id == "connections-100"
    Canvas(Modifier.size(70.dp)) {
        val a = degrees * PI / 180
        val sa = sin(a)
        val ca = cos(a)
        val u = size.minDimension * .32f
        val focal = 4.8
        val tau = 2 * PI
        val count = 42
        val face = .13
        val back = -.18
        val bright = if (connected) Color(0xFFFFDEAA) else Color(0xFFE9EBCB)
        val body = if (connected) Color(0xFFAA6B36) else Color(0xFF71866A)
        val dark = if (connected) Color(0xFF472713) else Color(0xFF233B34)

        fun project(x: Double, y: Double, z: Double): Offset {
            val zView = -x * sa + z * ca
            val scale = focal / (focal - zView)
            return center + Offset(((x * ca + z * sa) * scale).toFloat() * u, (y * scale).toFloat() * u)
        }
        fun point(angle: Double, radius: Double, z: Double) = project(cos(angle) * radius, sin(angle) * radius, z)
        fun polygon(points: List<Offset>, closed: Boolean = true) = Path().apply {
            points.firstOrNull()?.let { moveTo(it.x, it.y) }
            points.drop(1).forEach { lineTo(it.x, it.y) }
            if (closed) close()
        }
        fun circle(steps: Int, radius: Double, z: Double) =
            polygon(List(steps) { index -> point(index * tau / steps, radius, z) })
        fun ridge(x: Double, y: Double, radius: Double) =
            polygon(List(30) { step ->
                val t = step * tau / 30
                project(x + cos(t) * radius, y + sin(t) * radius, face + .016)
            })
        val base = circle(count, 1.0, back)
        drawPath(base, dark)
        for (index in 0 until count) {
            val start = index * tau / count
            val end = (index + 1) * tau / count
            val mid = (start + end) / 2
            if (-sa * cos(mid) <= 0) continue
            val lamp = (.27 + .32 * (1 - sin(mid)) / 2 + (index % 3) * .067).toFloat()
            val section = polygon(listOf(point(start, 1.0, back), point(end, 1.0, back),
                point(end, 1.0, face), point(start, 1.0, face)))
            drawPath(section, androidx.compose.ui.graphics.lerp(dark, bright, lamp))
        }
        drawPath(circle(count, 1.0, face),
            Brush.linearGradient(listOf(bright, body, dark, bright),
                project(-1.1, -.9, face), project(.88, 1.05, face)))
        drawPath(circle(count, .86, face + .008),
            Brush.linearGradient(listOf(body, dark, body),
                project(-.72, -.8, face), project(.87, .92, face)))
        drawPath(circle(count, .76, face + .010), bright.copy(alpha = .57f), style = Stroke(u * .028f))

        // Embossed in the coordinate space of the face, so even the engraving turns.
        if (connected) {
            for (x in listOf(-.20, .20)) {
                val cut = ridge(x, 0.0, .30)
                drawPath(cut, dark, style = Stroke(u * .090f))
                drawPath(cut, bright, style = Stroke(u * .046f))
            }
        } else {
            val rosette = polygon(List(24) { index ->
                point(index * tau / 24, if (index % 4 == 0) .56 else if (index % 2 == 0) .20 else .30, face + .016)
            })
            drawPath(rosette, dark, style = Stroke(u * .078f))
            drawPath(rosette, bright, style = Stroke(u * .042f))
            drawPath(circle(24, .12, face + .02), bright.copy(alpha = .74f))
        }
    }
}
