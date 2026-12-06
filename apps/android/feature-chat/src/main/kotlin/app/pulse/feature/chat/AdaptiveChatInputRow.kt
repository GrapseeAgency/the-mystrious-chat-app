package app.pulse.feature.chat

import androidx.compose.foundation.layout.Box
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.constrainWidth
import androidx.compose.ui.unit.dp

/** Places the same mounted editor inline or above its actions. */
@Composable
internal fun AdaptiveChatInputRow(
    modifier: Modifier = Modifier,
    leading: @Composable () -> Unit,
    editor: @Composable () -> Unit,
    trailing: @Composable () -> Unit,
) {
    Layout(
        modifier = modifier,
        content = {
            Box { leading() }
            Box { editor() }
            Box { trailing() }
        },
    ) { children, limits ->
        val width = if (limits.hasBoundedWidth) limits.maxWidth else limits.constrainWidth(264.dp.roundToPx())
        val gap = 4.dp.roundToPx()
        val actionLimits = Constraints(maxWidth = width / 2, maxHeight = limits.maxHeight)
        val start = children[0].measure(actionLimits)
        val end = children[2].measure(actionLimits)
        val railHeight = maxOf(start.height, end.height)
        val inlineWidth = (width - start.width - end.width - 2 * gap).coerceAtLeast(0)
        val below = inlineWidth < (110f * fontScale.coerceAtLeast(1f)).dp.roundToPx()
        val inputWidth = if (below) width else inlineWidth
        val inputMaxHeight = if (below && limits.hasBoundedHeight) {
            (limits.maxHeight - railHeight - gap).coerceAtLeast(0)
        } else limits.maxHeight
        val input = children[1].measure(Constraints(minWidth = inputWidth, maxWidth = inputWidth, maxHeight = inputMaxHeight))
        val height = limits.constrainHeight(if (below) input.height + gap + railHeight else maxOf(input.height, railHeight))
        layout(width, height) {
            start.placeRelative(0, height - start.height)
            end.placeRelative(width - end.width, height - end.height)
            input.placeRelative(if (below) 0 else start.width + gap, if (below) 0 else height - input.height)
        }
    }
}
