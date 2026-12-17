package app.pulse.ui.media

import android.os.Build
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.absoluteOffset
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.AbsoluteAlignment
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.zIndex
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.text.BreakIterator
import java.util.Locale
import kotlin.math.abs
import kotlin.math.sin

private const val EXPLOSIVE_PAGE_LENGTH = 12
private const val THREAD_TRAY_PAGE_LENGTH = 2

/** Index only UTF-16 boundaries on opening. No split strings or tile orders for unvisited pages. */
private class ExplosiveGlyphWindow(val text: String, private val breaks: IntArray, private val pageLength: Int) {
    val pageCount = (breaks.size - 1 + pageLength - 1) / pageLength
    fun page(index: Int): List<String> {
        if (index !in 0 until pageCount) return emptyList()
        val from = index * pageLength
        return List(minOf(pageLength, breaks.lastIndex - from)) { i ->
            text.substring(breaks[from + i], breaks[from + i + 1])
        }
    }

    companion object {
        fun open(value: String, pageLength: Int): ExplosiveGlyphWindow {
            val offsets = IntArray(value.length + 1)
            var count = 0
            if (Build.VERSION.SDK_INT >= 24) {
                val iterator = android.icu.text.BreakIterator.getCharacterInstance(Locale.ROOT)
                iterator.setText(value)
                var next = iterator.first()
                while (next != android.icu.text.BreakIterator.DONE) { offsets[count++] = next; next = iterator.next() }
            } else {
                val iterator = BreakIterator.getCharacterInstance(Locale.ROOT)
                iterator.setText(value)
                var next = iterator.first()
                while (next != BreakIterator.DONE) { offsets[count++] = next; next = iterator.next() }
            }
            return ExplosiveGlyphWindow(value, offsets.copyOf(count), pageLength)
        }
    }
}

/** Sattolo shuffle: one cycle, stable when revisiting a page in this explicit opening. */
private fun scatteredSlots(page: List<String>, seed: Int): List<Int> {
    val slots = page.indices.filter { i -> page[i].any { !it.isWhitespace() } }.toMutableList()
    val random = kotlin.random.Random(seed)
    for (i in slots.lastIndex downTo 1) {
        val j = random.nextInt(i)
        val swap = slots[i]; slots[i] = slots[j]; slots[j] = swap
    }
    return slots
}

private data class FlightPose(val progress: Float, val bow: Float, val tilt: Float)

private fun authoredPose(index: Int, fraction: Float): FlightPose {
    val track = ExplosiveFlight.tracks[index % ExplosiveFlight.tracks.size]
    val frame = fraction.coerceIn(0f, 1f) * (ExplosiveFlight.sampleCount - 1)
    val left = frame.toInt()
    val right = (left + 1).coerceAtMost(ExplosiveFlight.sampleCount - 1)
    val mix = frame - left
    fun value(channel: Int): Float = track[left * 3 + channel] * (1 - mix) + track[right * 3 + channel] * mix
    return FlightPose(value(0), value(1), value(2))
}

/** The glyphs themselves fly within the open message, then stay in place until collected. */
@Composable
fun ExplosiveLetters(id: String, content: String, mine: Boolean, color: Color,
                     expiresAtMs: Long? = null, compactThread: Boolean = false,
                     recipientReaderAllowed: (() -> Boolean)? = null, onRoomStage: (Boolean) -> Unit = {}) {
    if (mine || recipientReaderAllowed == null) {
        ExplosiveLetterReader(id, content, mine, color, expiresAtMs, compactThread, { true }, onRoomStage)
    } else {
        val signedReader by rememberUpdatedState(recipientReaderAllowed)
        if (signedReader()) {
            val mounted = remember(id, content, expiresAtMs) { java.util.concurrent.atomic.AtomicBoolean(true) }
            DisposableEffect(mounted) { onDispose { mounted.set(false) } }
            ExplosiveLetterReader(id, content, mine, color, expiresAtMs, compactThread,
                { mounted.get() && signedReader() }, onRoomStage)
        } else {
            // No letter field, completed proof or selectable text survives a covered room.
            Text(if (expiresAtMs?.let { it <= System.currentTimeMillis() } == true)
                "Explosive letters unavailable" else "Explosive letters covered", color = color, fontSize = 12.sp)
        }
    }
}

@Composable
private fun ExplosiveLetterReader(id: String, content: String, mine: Boolean, color: Color,
    expiresAtMs: Long?, compactThread: Boolean, readerCurrent: () -> Boolean, onRoomStage: (Boolean) -> Unit) {
    val motion = !LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var resumed by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    val display = LocalWindowInfo.current
    val focused = display.isWindowFocused
    var expired by remember(id, expiresAtMs) { mutableStateOf(false) }
    fun inTime() = expiresAtMs == null || System.currentTimeMillis() < expiresAtMs
    val ownsReader by rememberUpdatedState(readerCurrent)
    val active = resumed && focused && !expired && inTime() && ownsReader()
    fun canAct() = display.isWindowFocused && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        !expired && inTime() && ownsReader()
    var opened by remember(id, content, expiresAtMs) { mutableStateOf(false) }
    var paused by remember(id, content, expiresAtMs) { mutableStateOf(false) }
    var reading by remember(id, content, expiresAtMs, mine) { mutableStateOf(mine) }
    var pageIndex by remember(id, content, expiresAtMs) { mutableStateOf(0) }
    var progress by remember(id, content, expiresAtMs) { mutableStateOf(emptyMap<Int, Set<Int>>()) }
    var completedPages by remember(id, content, expiresAtMs) { mutableStateOf(emptySet<Int>()) }
    var pass by remember(id, content) { mutableStateOf(0) }
    var playback by remember(id, content) { mutableFloatStateOf(1f) }
    var scatterSeed by remember(id, content) { androidx.compose.runtime.mutableIntStateOf(0) }
    fun cover() {
        playback = 1f; pass += 1; opened = false; paused = false; reading = mine
        pageIndex = 0; progress = emptyMap(); completedPages = emptySet()
    }
    val reportStage by rememberUpdatedState(onRoomStage)
    LaunchedEffect(active, opened, reading) { reportStage(active && opened && !reading && ownsReader()) }
    DisposableEffect(id, content) { onDispose { reportStage(false) } }
    // No dependency on incoming traffic, list polling, or the animation clock to withdraw a timed row.
    LaunchedEffect(id, expiresAtMs, resumed, focused, opened, reading, paused) {
        val deadline = expiresAtMs ?: return@LaunchedEffect
        if (!resumed || !focused || (!opened && !reading && !paused)) return@LaunchedEffect
        while (true) {
            val left = deadline - System.currentTimeMillis()
            if (left <= 0L) { expired = true; cover(); break }
            kotlinx.coroutines.delay(left.coerceAtMost(60_000L))
        }
    }
    LaunchedEffect(focused) { if (!focused) cover() }
    DisposableEffect(lifecycle, id, content, mine) {
        val observer = LifecycleEventObserver { _, _ ->
            resumed = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!resumed) cover()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    // Historical, covered, backgrounded and plain-reading rows do not segment text or draw random orders.
    val pageLength = if (compactThread) THREAD_TRAY_PAGE_LENGTH else EXPLOSIVE_PAGE_LENGTH
    val window = remember(id, content, active, opened, reading, pageLength) {
        if (active && opened && !reading) ExplosiveGlyphWindow.open(content, pageLength) else null
    }
    val pageCount = window?.pageCount ?: 0
    val page = remember(window, pageIndex) { window?.page(pageIndex).orEmpty() }
    val activeSlots = remember(window, pageIndex, scatterSeed) {
        if (window == null) emptyList() else scatteredSlots(page, scatterSeed xor (pageIndex * 73_244_475))
    }
    val gathered = progress[pageIndex].orEmpty()
    val assembled = activeSlots.all { it in gathered }
    val ready = !motion || playback >= 1f
    val wholeNote = pageCount > 0 && completedPages.size == pageCount
    val nextUnfinished = if (pageCount > 1 && ready) {
        (1 until pageCount).asSequence().map { (pageIndex + it) % pageCount }
            .firstOrNull { it !in completedPages }
    } else null
    LaunchedEffect(pageIndex, pass, assembled, active && opened && !reading && pageCount > 0) {
        if (assembled && active && opened && !reading && ownsReader() && pageIndex in 0 until pageCount) {
            completedPages = completedPages + pageIndex
        }
    }
    fun gather(index: Int) {
        val prior = progress[pageIndex].orEmpty()
        if (canAct() && opened && !reading && ready && index in activeSlots && index !in prior) {
            progress = progress + (pageIndex to (prior + index))
        }
    }
    fun open() {
        if (!canAct()) return
        pass += 1
        scatterSeed = kotlin.random.Random.nextInt()
        playback = if (motion) 0f else 1f
        opened = true
        paused = false
        reading = false
        pageIndex = 0
        progress = emptyMap(); completedPages = emptySet()
    }
    fun readPlain() {
        if (!canAct()) return
        cover()
        reading = true
    }
    fun pageBy(delta: Int) {
        if (!canAct() || !opened || reading) return
        pageIndex = (pageIndex + delta).coerceIn(0, (pageCount - 1).coerceAtLeast(0))
        // Page navigation reads like turning a page, not replaying the opening.
        playback = 1f
    }
    LaunchedEffect(id, content, pass, opened, reading, pageIndex, motion, gentle, active) {
        if (!motion || !active || !opened || reading) {
            playback = 1f
            return@LaunchedEffect
        }
        if (playback >= 1f) return@LaunchedEffect
        val duration = ExplosiveFlight.durationNanos * (if (gentle) 0.64 else 0.78)
        val start = withFrameNanos { it }
        val from = playback
        while (playback < 1f && ownsReader()) {
            val next = withFrameNanos { now ->
                (from + ((now - start).toDouble() / duration).toFloat()).coerceIn(0f, 1f)
            }
            if (!ownsReader()) break
            playback = next
        }
    }

    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        when {
            !active -> Text(if (expired || !inTime()) "Explosive letters unavailable" else "Explosive letters",
                color = color, fontSize = 13.sp)
            reading -> {
                SelectionContainer { Text(content, color = color, fontSize = 15.sp, lineHeight = 22.sp) }
                ExplosiveAction("Scatter letters", color) { open() }
                if (!mine) ExplosiveAction("Cover note", color) { if (canAct()) { cover(); reading = false } }
            }
            paused -> {
                Text("Letter field covered", color = color, fontSize = 13.sp)
                ExplosiveAction("Resume gathering", color) {
                    if (canAct()) { pass += 1; paused = false; opened = true; playback = 1f }
                }
                ExplosiveAction("Read full message", color) { readPlain() }
            }
            !opened -> {
                if (motion) {
                    ExplosiveAction("Open explosive message", color) { open() }
                    ExplosiveAction("Read without animation", color) { readPlain() }
                } else {
                    ExplosiveAction("Read message", color) { readPlain() }
                    ExplosiveAction("Gather letters without motion", color) { open() }
                }
            }
            else -> {
                Text("EXPLOSIVE LETTERS", color = color, fontSize = 10.sp, letterSpacing = 1.9.sp,
                    fontWeight = FontWeight.SemiBold)
                Text(
                    when {
                        wholeNote -> "Whole note gathered"
                        assembled -> "Page gathered"
                        !ready -> "Letters settling"
                        else -> "${activeSlots.count { it in gathered }} of ${activeSlots.size} gathered"
                    }, color = color, fontSize = 12.sp,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                )
                if (assembled) {
                    ExplosiveProof(page.joinToString(""), true, color)
                } else {
                    val renderedPage = pageIndex
                    val renderedPass = pass
                    androidx.compose.runtime.key(id, content, renderedPage, renderedPass) {
                        ExplosiveLetterField(page, activeSlots, gathered, if (motion) playback else 1f,
                            active && ready, motion, gentle, compactThread, color, { ownsReader() }) { index ->
                            if (pageIndex == renderedPage && pass == renderedPass && !reading) gather(index)
                        }
                    }
                    ExplosiveProof(page.mapIndexed { index, letter ->
                        if (index in gathered || letter.all { it.isWhitespace() }) letter else "·"
                    }.joinToString(""), false, color)
                    if (ready) {
                        Text(if (compactThread) "Tap a letter or slide it into the tray beside it."
                            else "Tap a letter or drag it to the tray.", color = color, fontSize = 12.sp)
                        ExplosiveAction("Gather the rest of this page", color) {
                            if (canAct() && opened && !reading && ready && pageIndex == renderedPage && pass == renderedPass)
                                progress = progress + (renderedPage to activeSlots.toSet())
                        }
                    }
                }
                if (pageCount > 1) {
                    BoxWithConstraints(Modifier.fillMaxWidth()) {
                        val pager: @Composable () -> Unit = {
                            if (pageIndex > 0) ExplosiveAction("Back", color) { pageBy(-1) }
                            Text("${pageIndex + 1} / $pageCount", color = color, fontSize = 12.sp)
                            if (pageIndex + 1 < pageCount) ExplosiveAction("Next", color) { pageBy(1) }
                        }
                        if (maxWidth < 180.dp * LocalDensity.current.fontScale) Column { pager() }
                        else Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) { pager() }
                    }
                }
                nextUnfinished?.let { target ->
                    ExplosiveAction("Next unfinished page", color) { pageBy(target - pageIndex) }
                }
                ExplosiveAction("Read full message", color) { readPlain() }
                if (!mine) ExplosiveAction("Cover and pause gathering", color) {
                    if (canAct() && opened && !reading) {
                        playback = 1f; pass += 1; opened = false; paused = true
                    }
                } else ExplosiveAction("Close letter field", color) { cover() }
            }
        }
    }
}

/** The proof shows only already collected graphemes, in their original reading order. */
@Composable
private fun ExplosiveProof(text: String, complete: Boolean, ink: Color) {
    Column(Modifier.fillMaxWidth().border(1.dp, ink.copy(alpha = .27f), RoundedCornerShape(7.dp))
        .background(ink.copy(alpha = .06f), RoundedCornerShape(7.dp)).padding(horizontal = 11.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(if (complete) "SET TYPE · PAGE READABLE" else "PAGE PROOF", color = ink, fontSize = 10.sp,
            letterSpacing = 1.25.sp, fontWeight = FontWeight.SemiBold)
        if (complete) SelectionContainer { Text(text, color = ink, fontSize = 17.sp, lineHeight = 23.sp) }
        else Text(text, color = ink, fontSize = 17.sp, lineHeight = 23.sp)
    }
}

@Composable
private fun ExplosiveLetterField(
    page: List<String>, order: List<Int>, gathered: Set<Int>, playback: Float,
    ready: Boolean, motion: Boolean, gentle: Boolean, compactThread: Boolean, color: Color,
    readerCurrent: () -> Boolean, gather: (Int) -> Unit,
) = BoxWithConstraints(Modifier.fillMaxWidth()) {
    val ownsReader by rememberUpdatedState(readerCurrent)
    val scale = LocalDensity.current.fontScale.coerceAtLeast(1f)
    val columns = if (compactThread) THREAD_TRAY_PAGE_LENGTH else (maxWidth.value / (48f * scale)).toInt().coerceIn(1, 4)
    val width = maxWidth / (columns + (if (compactThread) 1 else 0))
    val cell = 48.dp * scale
    val rows = (order.size + columns - 1) / columns
    val sourceOrder = order.sorted()
    // A thread has a short, independently scrolling viewport. Put its tray
    // beside the tiles so one native drag can start and finish in the same row.
    val trayLeft = if (compactThread) width * columns else 0.dp
    val trayTop = if (compactThread) 0.dp else cell * rows + 8.dp
    val trayHeight = if (compactThread) cell else 48.dp
    val trayWidth = maxWidth - trayLeft
    val density = LocalDensity.current
    val widthPx = with(density) { width.toPx() }
    val cellPx = with(density) { cell.toPx() }
    val trayLeftPx = with(density) { trayLeft.toPx() }
    val trayTopPx = with(density) { trayTop.toPx() }
    val trayBottomPx = with(density) { (trayTop + trayHeight).toPx() }
    val fieldWidthPx = with(density) { maxWidth.toPx() }
    val raised = app.pulse.ui.LocalPulseHighContrast.current
    val currentGather by rememberUpdatedState(gather)
    // The native hit area stays fixed. Only the artwork follows the finger.
    var pointerOwner by remember { mutableStateOf<Int?>(null) }
    var dropX by remember { mutableStateOf<Float?>(null) }
    var impression by remember { mutableStateOf<LetterImpression?>(null) }
    var impressionAge by remember { mutableFloatStateOf(1f) }
    val overTray = dropX != null
    LaunchedEffect(impression, motion, gentle) {
        if (impression == null || !motion) { impressionAge = 1f; return@LaunchedEffect }
        impressionAge = 0f
        val start = withFrameNanos { it }
        val length = if (gentle) 170_000_000f else 300_000_000f
        while (impressionAge < 1f) impressionAge = withFrameNanos {
            ((it - start) / length).coerceIn(0f, 1f)
        }
    }
    Box(Modifier.fillMaxWidth().height(trayTop + trayHeight),
        contentAlignment = if (compactThread) AbsoluteAlignment.TopLeft else Alignment.TopStart) {
        Box(Modifier.absoluteOffset(x = trayLeft, y = trayTop).width(trayWidth).height(trayHeight)
            .border(if (raised || overTray) 2.dp else 1.dp, color.copy(alpha = if (raised || overTray) 1f else .28f), RoundedCornerShape(10.dp))
            .background(color.copy(alpha = if (overTray) .13f else .055f), RoundedCornerShape(10.dp)),
            contentAlignment = Alignment.Center) {
            Canvas(Modifier.matchParentSize()) {
                val rail = size.height * .80f
                drawLine(color.copy(alpha = .34f), Offset(8.dp.toPx(), rail), Offset(size.width - 8.dp.toPx(), rail))
                val marks = if (compactThread) 4 else 12
                for (slot in 1 until marks) {
                    val x = size.width * slot / marks
                    drawLine(color.copy(alpha = .24f), Offset(x, rail), Offset(x, rail + 3.dp.toPx()))
                }
                if (!raised) impression?.takeIf { impressionAge < 1f }?.let { print ->
                    val gap = (2.dp.toPx() + print.impact * 4.dp.toPx()) * impressionAge
                    val span = (6.dp.toPx() + print.impact * 8.dp.toPx()) * (.55f + .45f * impressionAge)
                    val alpha = (1f - impressionAge) * .73f
                    val x = print.x.coerceIn(0f, size.width)
                    val from = (x - span).coerceAtLeast(0f)
                    val to = (x + span).coerceAtMost(size.width)
                    drawLine(color.copy(alpha = alpha), Offset(from, rail - gap), Offset(to, rail - gap),
                        strokeWidth = 1.15.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round)
                    drawLine(color.copy(alpha = alpha * .25f), Offset(from, rail + gap), Offset(to, rail + gap),
                        strokeWidth = .85.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round)
                }
                dropX?.let { x ->
                    val mark = Offset(x.coerceIn(0f, size.width), rail)
                    drawLine(color, mark - Offset(0f, 5.dp.toPx()), mark + Offset(0f, 6.dp.toPx()),
                        strokeWidth = 2.dp.toPx())
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                val label = if (compactThread) { if (overTray) "DROP" else "TRAY" }
                    else if (overTray) "RELEASE TO GATHER" else "LETTER TRAY"
                Text(label, color = color.copy(alpha = if (raised) 1f else .9f), fontSize = 10.sp,
                    letterSpacing = 1.3.sp, fontWeight = FontWeight.SemiBold)
            }
        }
        for ((destination, index) in order.withIndex()) if (index !in gathered) {
            androidx.compose.runtime.key(index) {
                val source = sourceOrder.indexOf(index)
                val x = destination % columns
                val y = destination / columns
                val pose = authoredPose(index, playback)
                val accentMotion = if (gentle) .32f else .74f
                val flight = sin(Math.PI * playback.coerceIn(0f, 1f)).toFloat() * accentMotion
                val bowSize = minOf(widthPx, cellPx) * accentMotion
                // The slip opens on a single typeset line, then the actual letters fan
                // across the available room. On Gentle, travel stays close to each tile.
                val tileRailWidth = if (compactThread) trayLeftPx else fieldWidthPx
                val firstX = (tileRailWidth - widthPx) * (.14f + .72f * ((source + .5f) / sourceOrder.size))
                val firstY = ((rows - 1) * cellPx) * .44f
                val travel = (1f - pose.progress) * if (gentle) .28f else 1f
                val dx = (firstX - x * widthPx) * travel
                val dy = (firstY - y * cellPx) * travel + pose.bow * bowSize
                var drag by remember(widthPx, cellPx) { mutableStateOf(Offset.Zero) }
                var carrySpeed by remember(widthPx, cellPx) { mutableStateOf(Offset.Zero) }
                var latestMotion by remember(widthPx, cellPx) { mutableStateOf<Pair<Offset, Long>?>(null) }
                var ignoreTiltTapUntil by remember(widthPx, cellPx) { mutableStateOf(0L) }
                LaunchedEffect(pointerOwner == index) {
                    while (pointerOwner == index && ownsReader()) {
                        withFrameNanos {
                            if (pointerOwner == index && ownsReader()) {
                                val sample = latestMotion
                                val elapsed = android.os.SystemClock.uptimeMillis() - (sample?.second ?: 0)
                                carrySpeed = if (sample == null || elapsed > 220)
                                    Offset.Zero else sample.first * kotlin.math.exp(-elapsed.coerceAtLeast(0) / 57f)
                            }
                        }
                    }
                }
                var spring by remember(widthPx, cellPx) { mutableStateOf<ContactReturn?>(null) }
                LaunchedEffect(spring, motion, gentle) {
                    val state = spring ?: return@LaunchedEffect
                    if (!motion) { drag = Offset.Zero; carrySpeed = Offset.Zero; spring = null; return@LaunchedEffect }
                    val start = withFrameNanos { it }
                    var seconds = 0f
                    while (seconds < .43f && spring === state && ownsReader()) {
                        withFrameNanos { frame ->
                            if (!ownsReader()) return@withFrameNanos
                            seconds = (frame - start) / 1_000_000_000f
                            drag = state.displacement(seconds)
                            carrySpeed = state.velocity * kotlin.math.exp(-state.rate * seconds)
                        }
                    }
                    if (spring === state) { drag = Offset.Zero; carrySpeed = Offset.Zero; spring = null }
                }
                val dragModifier = if (!ready) Modifier else Modifier.pointerInput(index, x, y, widthPx, cellPx,
                    trayLeftPx, trayTopPx, trayBottomPx, fieldWidthPx, motion, gentle, compactThread) {
                    val origin = Offset(x * widthPx, y * cellPx)
                    fun clipped(delta: Offset): Offset = Offset(
                        delta.x.coerceIn(-origin.x, fieldWidthPx - origin.x - widthPx),
                        delta.y.coerceIn(-origin.y, trayBottomPx - origin.y - cellPx),
                    )
                    fun trayHit(point: Offset): Float? {
                        val hit = origin + point
                        return (hit.x - trayLeftPx).takeIf {
                            hit.x >= trayLeftPx && hit.x < fieldWidthPx && hit.y >= trayTopPx && hit.y < trayBottomPx
                        }
                    }
                    awaitEachGesture {
                        val down = awaitFirstDown(requireUnconsumed = false)
                        if (!ownsReader()) return@awaitEachGesture
                        if (compactThread) ignoreTiltTapUntil = 0L
                        val kinetics = TouchKinetics(down.position, down.uptimeMillis)
                        var yieldedToScroll = false
                        var carriedFrom = Offset.Zero
                        var claimed = false
                        var accepted = false
                        var release = Offset.Zero
                        try {
                            while (true) {
                                val change = awaitPointerEvent().changes.singleOrNull()?.takeIf { it.id == down.id } ?: break
                                if (!ownsReader() || change.isConsumed) break
                                if (yieldedToScroll) {
                                    if (!change.pressed) break
                                    continue
                                }
                                val travel = change.position - down.position
                                if (!claimed) {
                                    if (!change.pressed) break // Native click and accessibility action stay independent.
                                    if (travel.getDistance() < viewConfiguration.touchSlop) continue
                                    if (compactThread && abs(travel.x) <= 1.18f * abs(travel.y)) {
                                        // Leave it unconsumed for the thread. If the list
                                        // cannot scroll, the same press is still not a tap.
                                        yieldedToScroll = true
                                        ignoreTiltTapUntil = Long.MAX_VALUE
                                        continue
                                    }
                                    if (pointerOwner != null) break
                                    pointerOwner = index
                                    claimed = true
                                    carriedFrom = drag
                                    spring = null
                                    latestMotion = null
                                }
                                if (pointerOwner != index) break
                                change.consume()
                                drag = clipped(carriedFrom + travel)
                                if (change.pressed) {
                                    carrySpeed = kinetics.move(change.position, change.uptimeMillis, cellPx * 22f)
                                    latestMotion = carrySpeed to change.uptimeMillis
                                }
                                val hit = trayHit(change.position)
                                dropX = hit
                                if (!change.pressed) {
                                    release = kinetics.release(change.uptimeMillis)
                                    if (hit != null) {
                                        accepted = true
                                        if (motion && !raised) impression = LetterImpression(hit, (release.getDistance() / (cellPx * 13f)).coerceIn(0f, 1f))
                                        currentGather(index)
                                    }
                                    break
                                }
                            }
                        } finally {
                            if (yieldedToScroll) ignoreTiltTapUntil = android.os.SystemClock.uptimeMillis() + 160L
                            if (claimed && pointerOwner == index) {
                                pointerOwner = null; dropX = null; latestMotion = null
                                if (ownsReader() && motion && !accepted && drag.getDistance() > 1f) {
                                    spring = ContactReturn(drag, release, if (gentle) 24f else 18f)
                                } else {
                                    drag = Offset.Zero; carrySpeed = Offset.Zero; spring = null
                                }
                            }
                        }
                    }
                }
                Box(Modifier.zIndex(if (pointerOwner == index) 1f else 0f)
                    .absoluteOffset(x = width * x, y = cell * y).width(width).height(cell)
                    .clickable(enabled = ready, role = Role.Button) {
                        if (ownsReader() && pointerOwner == null && spring == null &&
                            (!compactThread || android.os.SystemClock.uptimeMillis() >= ignoreTiltTapUntil)) currentGather(index)
                    }
                    .then(dragModifier)
                    .semantics { contentDescription = "Gather ${page[index]}" }
                    .graphicsLayer {
                        translationX = (dx + drag.x).coerceIn(-x * widthPx, fieldWidthPx - (x + 1) * widthPx)
                        translationY = (dy + drag.y).coerceIn(-y * cellPx, trayBottomPx - (y + 1) * cellPx)
                        val held = pointerOwner == index
                        val liveTurn = (carrySpeed.x / (cellPx * 1.9f)).coerceIn(-10f, 10f)
                        rotationZ = pose.tilt * 44f * accentMotion + if (motion) liveTurn * (if (gentle) .42f else 1f) else 0f
                        val lift = if (motion && held) (if (gentle) .035f else .075f) else 0f
                        scaleX = 1f + .06f * flight + lift
                        scaleY = scaleX
                    },
                    contentAlignment = Alignment.Center) {
                    Box(Modifier.padding(2.dp).widthIn(min = 34.dp).heightIn(min = 32.dp)
                        .background(Brush.verticalGradient(listOf(color.copy(alpha = .15f + .08f * flight),
                            color.copy(alpha = .05f))), RoundedCornerShape(8.dp))
                        .border(1.dp, color.copy(alpha = .26f + .18f * flight), RoundedCornerShape(8.dp))
                        .padding(horizontal = 4.dp), contentAlignment = Alignment.Center) {
                        if (pointerOwner == index && !raised) {
                            Canvas(Modifier.matchParentSize()) {
                                val travel = (carrySpeed.x / (cellPx * 18f)).coerceIn(-.37f, .37f)
                                val x = size.width * (.5f + travel)
                                val margin = size.width * .18f
                                val line = size.height - 3.dp.toPx()
                                drawLine(color.copy(alpha = .48f), Offset(x - margin, line), Offset(x + margin, line),
                                    strokeWidth = 1.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round)
                            }
                        }
                        Text(page[index], color = color, fontSize = 18.sp, fontFamily = FontFamily.Serif,
                            fontWeight = FontWeight.Medium, maxLines = 1)
                    }
                }
            }
        }
    }
}

private data class LetterImpression(val x: Float, val impact: Float, val id: Any = Any())

@Composable
private fun ExplosiveAction(title: String, color: Color, activate: () -> Unit) {
    Box(Modifier.heightIn(min = 48.dp).clickable(role = Role.Button, onClick = activate).padding(horizontal = 4.dp),
        contentAlignment = Alignment.CenterStart) {
        Text(title, color = color, fontSize = 13.sp)
    }
}
