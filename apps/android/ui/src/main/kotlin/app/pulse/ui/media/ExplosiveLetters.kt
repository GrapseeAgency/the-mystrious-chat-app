package app.pulse.ui.media

import android.os.Build
import app.pulse.ui.LocalPulseReducedMotion
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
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
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.text.BreakIterator
import java.util.Locale

private const val EXPLOSIVE_PAGE_LENGTH = 12

private fun splitExplosiveText(value: String): List<String> {
    val offsets = mutableListOf<Int>()
    if (Build.VERSION.SDK_INT >= 24) {
        val iterator = android.icu.text.BreakIterator.getCharacterInstance(Locale.ROOT)
        iterator.setText(value)
        offsets += iterator.first()
        while (true) {
            val next = iterator.next()
            if (next == android.icu.text.BreakIterator.DONE) break
            offsets += next
        }
    } else {
        val iterator = BreakIterator.getCharacterInstance(Locale.ROOT)
        iterator.setText(value)
        offsets += iterator.first()
        while (true) {
            val next = iterator.next()
            if (next == BreakIterator.DONE) break
            offsets += next
        }
    }
    return offsets.zipWithNext { start, end -> value.substring(start, end) }
}

/** Sattolo shuffle leaves no grapheme fixed for pages containing more than one. */
private fun scatteredSlots(ordered: List<Int>): List<Int> = ordered.toMutableList().apply {
    for (i in lastIndex downTo 1) {
        val j = kotlin.random.Random.nextInt(i)
        val swap = this[i]
        this[i] = this[j]
        this[j] = swap
    }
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
fun ExplosiveLetters(id: String, content: String, mine: Boolean, color: Color) {
    val motion = !LocalPulseReducedMotion.current
    var opened by remember(id, content) { mutableStateOf(false) }
    var reading by remember(id, content, mine) { mutableStateOf(mine) }
    var pageIndex by remember(id, content) { mutableStateOf(0) }
    var progress by remember(id, content) { mutableStateOf(emptyMap<Int, Set<Int>>()) }
    var pass by remember(id, content) { mutableStateOf(0) }
    var playback by remember(id, content) { mutableFloatStateOf(1f) }
    val pages = remember(id, content) { splitExplosiveText(content).chunked(EXPLOSIVE_PAGE_LENGTH) }
    val order = remember(id, content, pages, pass) {
        pages.map { page -> scatteredSlots(page.indices.filter { i -> page[i].any { !it.isWhitespace() } }) }
    }
    val page = pages.getOrNull(pageIndex).orEmpty()
    val active = order.getOrNull(pageIndex).orEmpty()
    val gathered = progress[pageIndex].orEmpty()
    val assembled = active.all { it in gathered }
    val ready = !motion || playback >= 1f
    fun gather(index: Int) {
        if (ready) progress = progress + (pageIndex to (progress[pageIndex].orEmpty() + index))
    }
    fun open() {
        pass += 1
        playback = if (motion) 0f else 1f
        opened = true
        reading = false
        pageIndex = 0
        progress = emptyMap()
    }
    fun pageBy(delta: Int) {
        pageIndex = (pageIndex + delta).coerceIn(0, pages.lastIndex.coerceAtLeast(0))
        playback = if (motion && progress[pageIndex].isNullOrEmpty()) 0f else 1f
    }
    LaunchedEffect(id, content, pass, opened, reading, pageIndex, motion) {
        if (!motion || !opened || reading) {
            playback = 1f
            return@LaunchedEffect
        }
        if (playback >= 1f) return@LaunchedEffect
        val start = withFrameNanos { it }
        while (playback < 1f) playback = withFrameNanos { now ->
            ((now - start).toDouble() / ExplosiveFlight.durationNanos).toFloat().coerceIn(0f, 1f)
        }
    }

    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        when {
            reading -> {
                Text(content, color = color, fontSize = 15.sp, lineHeight = 20.sp)
                ExplosiveAction("Scatter letters", color) { open() }
            }
            !opened -> {
                ExplosiveAction("Open explosive message", color) { open() }
                ExplosiveAction("Read without animation", color) { reading = true }
            }
            else -> {
                Text(
                    when {
                        assembled -> "Letters gathered"
                        !ready -> "Letters in flight"
                        else -> "Drag letters to the tray or tap to gather them"
                    }, color = color, fontSize = 12.sp,
                )
                if (assembled) {
                    Text(page.joinToString(""), color = color, fontSize = 15.sp)
                } else {
                    val renderedPage = pageIndex
                    val renderedPass = pass
                    androidx.compose.runtime.key(id, content, renderedPage, renderedPass) {
                        ExplosiveLetterField(page, active, gathered, if (motion) playback else 1f, ready, color) { index ->
                            if (pageIndex == renderedPage && pass == renderedPass && !reading) gather(index)
                        }
                    }
                    Text(page.mapIndexed { index, letter ->
                        if (index in gathered || letter.all { it.isWhitespace() }) letter else "·"
                    }.joinToString(""), color = color, fontSize = 15.sp)
                }
                if (pages.size > 1) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        if (pageIndex > 0) ExplosiveAction("Back", color) { pageBy(-1) }
                        Text("${pageIndex + 1} / ${pages.size}", color = color, fontSize = 12.sp)
                        if (pageIndex + 1 < pages.size) ExplosiveAction("Next", color) { pageBy(1) }
                    }
                }
                ExplosiveAction("Read full message", color) { reading = true }
            }
        }
    }
}

@Composable
private fun ExplosiveLetterField(
    page: List<String>, order: List<Int>, gathered: Set<Int>, playback: Float,
    ready: Boolean, color: Color, gather: (Int) -> Unit,
) = BoxWithConstraints(Modifier.fillMaxWidth()) {
    val columns = (maxWidth.value / 44f).toInt().coerceIn(1, 4)
    val width = maxWidth / columns
    val cell = 46.dp
    val rows = (order.size + columns - 1) / columns
    val sourceOrder = order.sorted()
    val trayTop = cell * rows + 8.dp
    val density = LocalDensity.current
    val widthPx = with(density) { width.toPx() }
    val cellPx = with(density) { cell.toPx() }
    val trayTopPx = with(density) { trayTop.toPx() }
    val trayBottomPx = with(density) { (trayTop + 48.dp).toPx() }
    val fieldWidthPx = widthPx * columns
    Box(Modifier.fillMaxWidth().height(trayTop + 48.dp)) {
        Box(Modifier.absoluteOffset(y = trayTop).fillMaxWidth().height(48.dp)
            .border(1.dp, color.copy(alpha = .28f), RoundedCornerShape(10.dp))
            .background(color.copy(alpha = .055f), RoundedCornerShape(10.dp)),
            contentAlignment = Alignment.Center) {
            Text("Gather letters here", color = color.copy(alpha = .82f), fontSize = 11.sp)
        }
        for ((destination, index) in order.withIndex()) if (index !in gathered) {
            androidx.compose.runtime.key(index) {
                val source = sourceOrder.indexOf(index)
                val x = destination % columns
                val y = destination / columns
                val pose = authoredPose(index, playback)
                val bowSize = minOf(widthPx, cellPx)
                val dx = (source % columns - x) * widthPx * (1f - pose.progress)
                val dy = (source / columns - y) * cellPx * (1f - pose.progress) + pose.bow * bowSize
                var drag by remember { mutableStateOf(Offset.Zero) }
                var start by remember { mutableStateOf(Offset.Zero) }
                val dragModifier = if (!ready) Modifier else Modifier.pointerInput(index, columns, widthPx, trayTopPx, gathered.size) {
                    detectDragGestures(
                        onDragStart = { start = it; drag = Offset.Zero },
                        onDragCancel = { drag = Offset.Zero },
                        onDragEnd = {
                            val end = Offset(x * widthPx, y * cellPx) + start + drag
                            if (end.x in 0f..fieldWidthPx && end.y in trayTopPx..trayBottomPx) gather(index)
                            drag = Offset.Zero
                        },
                    ) { change, delta -> change.consume(); drag += delta }
                }
                Box(Modifier.absoluteOffset(x = width * x, y = cell * y).width(width).height(cell)
                    .graphicsLayer {
                        translationX = (dx + drag.x).coerceIn(-x * widthPx, fieldWidthPx - (x + 1) * widthPx)
                        translationY = (dy + drag.y).coerceIn(-y * cellPx, trayBottomPx - (y + 1) * cellPx)
                        rotationZ = pose.tilt * 35f
                    }.then(dragModifier)
                    .clickable(enabled = ready, role = Role.Button) { gather(index) }
                    .semantics { contentDescription = "Gather ${page[index]}" },
                    contentAlignment = Alignment.Center) {
                    Box(Modifier.padding(2.dp).widthIn(min = 34.dp).heightIn(min = 32.dp)
                        .background(color.copy(alpha = .085f), RoundedCornerShape(8.dp))
                        .border(1.dp, color.copy(alpha = .18f), RoundedCornerShape(8.dp))
                        .padding(horizontal = 4.dp), contentAlignment = Alignment.Center) {
                        Text(page[index], color = color, fontSize = 16.sp)
                    }
                }
            }
        }
    }
}

@Composable
private fun ExplosiveAction(title: String, color: Color, activate: () -> Unit) {
    Box(Modifier.heightIn(min = 44.dp).clickable(role = Role.Button, onClick = activate).padding(horizontal = 4.dp),
        contentAlignment = Alignment.CenterStart) {
        Text(title, color = color, fontSize = 13.sp)
    }
}
