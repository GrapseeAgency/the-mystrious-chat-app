package app.pulse.android.mirror

import android.os.Build
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.text.BreakIterator
import java.util.Locale

private const val EXPLOSIVE_PAGE_LENGTH = 24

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

/** A visual interaction only; the underlying message keeps its normal transport. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun AnuxeveExplosiveReveal(id: String, content: String, mine: Boolean, motion: Boolean, color: Color) {
    var opened by remember(id, content) { mutableStateOf(false) }
    var reading by remember(id, content, mine) { mutableStateOf(mine) }
    var pageIndex by remember(id, content) { mutableStateOf(0) }
    var gathered by remember(id, content) { mutableStateOf(emptySet<Int>()) }
    val pages = remember(id, content, opened) {
        if (opened) splitExplosiveText(content).chunked(EXPLOSIVE_PAGE_LENGTH) else emptyList()
    }
    val page = pages.getOrNull(pageIndex).orEmpty()
    val active = page.indices.filter { index -> page[index].any { !it.isWhitespace() } }
    val assembled = active.all { it in gathered }
    val arrival = remember(id, content) { Animatable(1f) }
    LaunchedEffect(opened, reading, pageIndex, motion) {
        if (opened && !reading && motion) {
            arrival.snapTo(0f)
            arrival.animateTo(1f, tween(240))
        } else arrival.snapTo(1f)
    }

    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        when {
            reading -> {
                Text(content, color = color, fontSize = 15.sp, lineHeight = 20.sp)
                ExplosiveAction("Scatter letters", color) { opened = true; reading = false; pageIndex = 0; gathered = emptySet() }
            }
            !opened -> {
                ExplosiveAction("Open explosive message", color) {
                    opened = true
                    pageIndex = 0
                    gathered = emptySet()
                }
                ExplosiveAction("Read without animation", color) { reading = true }
            }
            else -> {
                Text(if (assembled) "Letters gathered" else "Drag down or tap each letter to gather it", color = color, fontSize = 12.sp)
                if (assembled) {
                    Text(page.joinToString(""), color = color, fontSize = 15.sp)
                } else {
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        for (index in active) if (index !in gathered) {
                            androidx.compose.runtime.key(pageIndex, index) {
                                var drag by remember { mutableFloatStateOf(0f) }
                                val char = page[index]
                                Box(Modifier.widthIn(min = 40.dp).heightIn(min = 44.dp)
                                    .graphicsLayer {
                                        val fraction = 1f - arrival.value
                                        translationY = drag + (if (index % 2 == 0) -15.dp.toPx() else 15.dp.toPx()) * fraction
                                        rotationZ = if (motion) ((index % 5) - 2) * 9f * fraction else 0f
                                        alpha = 0.45f + 0.55f * arrival.value
                                    }
                                    .border(1.dp, color.copy(alpha = 0.25f), RoundedCornerShape(7.dp))
                                    .clickable(role = Role.Button) { gathered = gathered + index }
                                    .pointerInput(index) {
                                        val drop = 22.dp.toPx()
                                        detectDragGestures(onDragEnd = {
                                            if (drag >= drop) gathered = gathered + index
                                            drag = 0f
                                        }, onDragCancel = { drag = 0f }) { change, delta ->
                                            change.consume()
                                            drag = (drag + delta.y).coerceIn(0f, 32.dp.toPx())
                                        }
                                    }
                                    .semantics { contentDescription = "Gather $char" }
                                    .padding(horizontal = 5.dp),
                                    contentAlignment = Alignment.Center) {
                                    Text(char, color = color, fontSize = 14.sp)
                                }
                            }
                        }
                    }
                }
                if (pages.size > 1) {
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                        if (pageIndex > 0) ExplosiveAction("Back", color) { pageIndex--; gathered = emptySet() }
                        Text("${pageIndex + 1} / ${pages.size}", color = color, fontSize = 12.sp)
                        if (pageIndex + 1 < pages.size) ExplosiveAction("Next", color) { pageIndex++; gathered = emptySet() }
                    }
                }
                ExplosiveAction("Read full message", color) { reading = true }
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
