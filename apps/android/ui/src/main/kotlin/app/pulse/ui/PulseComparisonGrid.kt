package app.pulse.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Display the received groups in protocol order. RTL belongs to the surrounding sheet,
 * not this numeric identifier. An unavailable receipt must never draw a partial code. */
@Composable
fun PulseComparisonGrid(groups: List<String>, ink: Color, panel: Color) {
    if (groups.size != 12 || groups.any { it.length != 5 || it.any { ch -> ch !in '0'..'9' } }) return
    CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Ltr) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val tile = with(LocalDensity.current) { 55.sp.toDp() } + 12.dp
            val columns = ((maxWidth + 6.dp) / (tile + 6.dp)).toInt().coerceIn(1, 3)
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                groups.chunked(columns).forEachIndexed { rowIndex, row ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        row.forEachIndexed { column, group ->
                            val position = rowIndex * columns + column + 1
                            Surface(Modifier.weight(1f).clearAndSetSemantics {
                                contentDescription = "Group $position of 12: " + group.toCharArray().joinToString(" ")
                            }, shape = RoundedCornerShape(10.dp), color = panel, contentColor = ink) {
                                Box(Modifier.heightIn(min = 44.dp).padding(horizontal = 3.dp), contentAlignment = Alignment.Center) {
                                    Text(group, fontSize = 15.sp, fontFamily = FontFamily.Monospace,
                                        fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1)
                                }
                            }
                        }
                        repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
            }
        }
    }
}
