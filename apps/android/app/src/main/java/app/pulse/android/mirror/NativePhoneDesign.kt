package app.pulse.android.mirror

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.size
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.MeasurePolicy
import androidx.compose.ui.layout.LayoutModifier
import androidx.compose.ui.layout.Measurable
import androidx.compose.ui.layout.MeasureResult
import androidx.compose.ui.layout.MeasureScope
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.TextUnitType
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.constrainWidth
import androidx.compose.ui.unit.dp
import kotlin.math.roundToInt

/** Native density and type stay native; phones share one editorial content stage. */
internal object NativePhoneDesign {
    val stageMax = 440.dp
    val updatesGutter = 20.dp
    val minTarget = 48.dp
    const val albumCoverHeightAtFullSize = 151f
    const val albumCornerAtFullSize = 13f
    fun albumCoverHeight(actualWidth: Dp, boardWidth: Dp): Dp = minOf(albumCoverHeightAtFullSize, boardWidth.value * .68f).dp * (actualWidth / boardWidth)
    fun albumCorner(actualWidth: Dp, boardWidth: Dp): Dp = albumCornerAtFullSize.dp * (actualWidth / boardWidth)
}

/** Host module aliases; use on optical paint, not on actual interaction or content. */
@Composable
internal fun authoredChromeDp(authored: Float): Dp = app.pulse.ui.pulseAuthoredChromeDp(authored)

@Composable
internal fun authoredChromeSp(authored: Float): TextUnit = app.pulse.ui.pulseAuthoredChromeSp(authored)

@Composable
internal fun authoredChromeTextStyle(style: TextStyle): TextStyle = app.pulse.ui.pulseAuthoredChromeStyle(style)

@Composable
internal fun authoredChromeLineHeight(style: TextStyle): TextUnit =
    if (style.lineHeight.type == TextUnitType.Sp) authoredChromeSp(style.lineHeight.value) else style.lineHeight

/** A stable visible plate inside its real Android tap target. Modifiers paint only the inner box. */
@Composable
internal fun PhoneOpticalIconTarget(
    authoredSize: Float,
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    paint: Modifier = Modifier,
    enabled: Boolean = true,
    content: @Composable BoxScope.() -> Unit,
) {
    val inkSize = authoredChromeDp(authoredSize)
    Box(
        modifier.size(maxOf(48.dp, inkSize))
            .clickable(enabled = enabled, role = Role.Button, onClick = onClick)
            .semantics { contentDescription = label },
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.size(inkSize).then(paint), contentAlignment = Alignment.Center, content = content)
    }
}

/** The outer measured width and its background stay edge-to-edge. Only the content is centred. */
internal data class NativePhoneStageModifier(val authoredCap: Dp) : LayoutModifier {
    override fun MeasureScope.measure(measurable: Measurable, constraints: Constraints): MeasureResult {
        val stage = minOf(constraints.maxWidth, authoredCap.roundToPx())
        val child = measurable.measure(
            constraints.copy(minWidth = if (constraints.hasBoundedWidth) stage else minOf(constraints.minWidth, stage),
                maxWidth = stage),
        )
        val width = constraints.constrainWidth(if (constraints.hasBoundedWidth) constraints.maxWidth else child.width)
        val height = constraints.constrainHeight(child.height)
        return layout(width, height) { child.placeRelative((width - child.width) / 2, 0) }
    }
}

@Composable
internal fun Modifier.nativePhoneStage(): Modifier =
    then(NativePhoneStageModifier(authoredChromeDp(NativePhoneDesign.stageMax.value)))

/** ContentScale.Fit uses this true bounding frame; even an extreme crop gets a real target.
 * No forced width before aspect math, so the child never measures past the available height. */
internal data class NativePhotoFrameModifier(val aspect: Double, val maxHeight: Dp = 480.dp) : LayoutModifier {
    override fun MeasureScope.measure(measurable: Measurable, constraints: Constraints): MeasureResult {
        val maxW = if (constraints.hasBoundedWidth) constraints.maxWidth else NativePhoneDesign.stageMax.roundToPx()
        val maxH = minOf(constraints.maxHeight, maxHeight.roundToPx()).coerceAtLeast(0)
        val ratio = aspect.takeIf { it.isFinite() && it > 0 } ?: 1.0
        val minTouch = NativePhoneDesign.minTarget.roundToPx()
        val usableW = minOf(maxW.toDouble(), maxH * ratio).roundToInt()
        val usableH = minOf(maxH.toDouble(), maxW / ratio).roundToInt()
        val w = maxOf(usableW, minTouch).coerceIn(0, maxW)
        val h = maxOf(usableH, minTouch).coerceIn(0, maxH)
        val child = measurable.measure(Constraints.fixed(w, h))
        val width = constraints.constrainWidth(maxW)
        val height = constraints.constrainHeight(h)
        return layout(width, height) { child.placeRelative((width - child.width) / 2, (height - child.height) / 2) }
    }
}

/** The original quiet action group and isolated warm reaction keep the same edges on every phone. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun NativeUpdatesActionRail(actions: @Composable () -> Unit, reaction: @Composable () -> Unit) {
    Layout(
        modifier = Modifier.fillMaxWidth(),
        content = {
            FlowRow(verticalArrangement = Arrangement.spacedBy(4.dp)) { actions() }
            Box { reaction() }
        },
        measurePolicy = NativeUpdatesActionMeasurePolicy,
    )
}

internal val NativeUpdatesActionMeasurePolicy = MeasurePolicy { nodes, constraints ->
    val width = if (constraints.hasBoundedWidth) constraints.maxWidth else NativePhoneDesign.stageMax.roundToPx()
    val room = Constraints(maxWidth = width, maxHeight = constraints.maxHeight)
    val actions = nodes[0].measure(room)
    val reaction = nodes[1].measure(room)
    val gap = 6.dp.roundToPx()
    val wrap = actions.width > 0 && reaction.width > 0 && actions.width + reaction.width + gap > width
    if (wrap) {
        val below = actions.height + 4.dp.roundToPx()
        layout(constraints.constrainWidth(width), constraints.constrainHeight(below + reaction.height)) {
            actions.placeRelative(0, 0)
            reaction.placeRelative(width - reaction.width, below)
        }
    } else {
        val height = maxOf(actions.height, reaction.height)
        layout(constraints.constrainWidth(width), constraints.constrainHeight(height)) {
            actions.placeRelative(0, (height - actions.height) / 2)
            reaction.placeRelative(width - reaction.width, (height - reaction.height) / 2)
        }
    }
}
