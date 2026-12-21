package app.pulse.android.mirror

import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.PathFillType
import androidx.compose.ui.graphics.vector.addPathNodes
import androidx.compose.ui.graphics.vector.rememberVectorPainter
import androidx.compose.ui.unit.dp

/** Shared original 24-unit ink for everyday actions. Specialist marks not in the
 * semantic set retain their established geometry rather than becoming a generic icon. */
internal object MirrorIcons {
    private fun nativeVector(name: String, tint: Color, selected: Boolean = false): ImageVector? {
        val mark = PulseInkPaths.find(name, selected) ?: return null
        val builder = ImageVector.Builder("Pulse.Ink.$name", 24.dp, 24.dp, 24f, 24f, autoMirror = mark.followsDirection)
        val verticalOverflow = name == "LKebab"
        // Kebab is the vertical header action; Ellipsis stays horizontal.
        // Reuse the same optical dot spacing and ink without a second path.
        if (verticalOverflow) builder.addGroup(name = "Vertical overflow", rotate = 90f, pivotX = 12f, pivotY = 12f)
        builder.addPath(
            pathData = addPathNodes(mark.d),
            stroke = SolidColor(tint),
            strokeLineWidth = mark.width,
            strokeLineCap = StrokeCap.Round,
            strokeLineJoin = StrokeJoin.Round,
            fill = if (mark.filled) SolidColor(tint) else null,
        )
        if (verticalOverflow) builder.clearGroup()
        return builder.build()
    }

    internal fun phosphorVector(name: String, tint: Color): ImageVector {
        nativeVector(name, tint)?.let { return it }
        val parts = MirrorIconPaths.phosphor[name] ?: return placeholder(tint)
        val builder = ImageVector.Builder(
            name = "Mirror.Phosphor.$name",
            defaultWidth = 24.dp,
            defaultHeight = 24.dp,
            viewportWidth = 256f,
            viewportHeight = 256f,
        )
        for ((alpha, d) in parts) {
            builder.addPath(
                pathData = addPathNodes(d),
                pathFillType = PathFillType.NonZero,
                fill = SolidColor(tint),
                fillAlpha = alpha,
            )
        }
        return builder.build()
    }

    internal fun lucideVector(name: String, tint: Color, strokeWidth: Float = 2f, filled: Boolean = false): ImageVector {
        nativeVector(name, tint, selected = filled)?.let { return it }
        val parts = MirrorIconPaths.lucide[name] ?: return placeholder(tint)
        val builder = ImageVector.Builder(
            name = "Mirror.Lucide.$name",
            defaultWidth = 24.dp,
            defaultHeight = 24.dp,
            viewportWidth = 24f,
            viewportHeight = 24f,
        )
        for (d in parts) {
            builder.addPath(
                pathData = addPathNodes(d),
                stroke = SolidColor(tint),
                strokeLineWidth = strokeWidth,
                strokeLineCap = StrokeCap.Round,
                strokeLineJoin = StrokeJoin.Round,
                // web lucide glyphs sometimes ride `fill-current` (the rotated
                // row pin) - fill + stroke in one vector mirrors that exactly.
                fill = if (filled) SolidColor(tint) else null,
            )
        }
        return builder.build()
    }

    /** Missing glyph fallback: a small filled circle so errors are visible, never crashes. */
    private fun placeholder(tint: Color): ImageVector =
        ImageVector.Builder("Mirror.Placeholder", 24.dp, 24.dp, 24f, 24f)
            .addPath(
                pathData = addPathNodes("M12,4 a8,8 0 1,0 0,16 a8,8 0 1,0 0,-16"),
                fill = SolidColor(tint),
            )
            .build()
}

/**
 * Phosphor glyph (duotone / fill / line) tinted and sized by the caller.
 * Section 15 accessibility: `description` is the TalkBack label for
 * INTERACTIVE icon-only controls; it stays null for decorative glyphs so
 * they are correctly skipped by screen readers. Default null keeps all 300+
 * existing call sites compiling (decorative until proven actionable).
 */
@Composable
internal fun MirrorPhosphorIcon(name: String, tint: Color, modifier: Modifier = Modifier, description: String? = null) {
    val ink = BotanicalChrome.glyph(tint)
    val vector = remember(name, ink) { MirrorIcons.phosphorVector(name, ink) }
    Icon(painter = rememberVectorPainter(vector), contentDescription = description, modifier = modifier, tint = Color.Unspecified)
}

/**
 * Lucide stroke glyph tinted and sized by the caller.
 * Section 15 accessibility: same contract - `description` labels actionable
 * icon-only buttons for TalkBack; decorative icons pass nothing.
 */
@Composable
internal fun MirrorLucideIcon(
    name: String,
    tint: Color,
    modifier: Modifier = Modifier,
    strokeWidth: Float = 2f,
    filled: Boolean = false,
    description: String? = null,
) {
    val ink = BotanicalChrome.glyph(tint)
    val vector = remember(name, ink, strokeWidth, filled) { MirrorIcons.lucideVector(name, ink, strokeWidth, filled) }
    Icon(painter = rememberVectorPainter(vector), contentDescription = description, modifier = modifier, tint = Color.Unspecified)
}
