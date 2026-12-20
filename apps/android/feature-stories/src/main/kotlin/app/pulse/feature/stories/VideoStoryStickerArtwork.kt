package app.pulse.feature.stories

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Text
import androidx.compose.ui.unit.dp
import app.pulse.protocol.StoryVideoSticker
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/** The same bounded vector mark is used for selection and playback. */
@Composable
fun VideoStoryStickerArtwork(sticker: String, modifier: Modifier = Modifier) {
    val tint = when (sticker) {
        "star" -> Color(0xFFFFD37E)
        "heart" -> Color(0xFFF0A0AE)
        "moon" -> Color(0xFFF0E8CB)
        else -> return
    }
    Canvas(modifier.semantics { contentDescription = "$sticker sticker" }) {
        val unit = size.minDimension / 2f
        drawCircle(Color(0xDE172638), radius = unit)
        val c = center
        fun x(p: Float) = c.x + p
        fun y(p: Float) = c.y + p
        val path = Path()
        fun start(a: Float, b: Float) = path.moveTo(x(a), y(b))
        fun cubic(a: Float, b: Float, c: Float, d: Float, e: Float, f: Float) =
            path.cubicTo(x(a), y(b), x(c), y(d), x(e), y(f))
        when (sticker) {
            "star" -> repeat(10) { i ->
                val theta = 2 * PI * i / 10 - PI / 2
                val r = if (i % 2 == 0) 0.73 else 0.32
                val a = (cos(theta) * r).toFloat()
                val b = (sin(theta) * r).toFloat()
                if (i == 0) start(a, b) else path.lineTo(x(a), y(b))
            }
            "heart" -> {
                start(0f, 0.65f)
                cubic(-0.90f, -0.05f, -0.87f, -0.75f, -0.34f, -0.58f)
                cubic(-0.18f, -0.56f, -0.08f, -0.4f, 0f, -0.28f)
                cubic(0.08f, -0.4f, 0.18f, -0.56f, 0.34f, -0.58f)
                cubic(0.87f, -0.75f, 0.9f, -0.05f, 0f, 0.65f)
            }
            "moon" -> {
                start(0.25f, -0.74f)
                cubic(-0.77f, -0.83f, -0.95f, 0.48f, -0.12f, 0.72f)
                cubic(0.28f, 0.83f, 0.59f, 0.57f, 0.7f, 0.26f)
                cubic(-0.04f, 0.53f, -0.4f, -0.24f, 0.25f, -0.74f)
            }
        }
        path.close()
        scale(unit, unit, pivot = center) { drawPath(path, tint) }
    }
}

/** Direct controls for the real video preview; the selected position is sent with the publication. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun StoryVideoStickerPositions(style: String, supported: Boolean, enabled: Boolean, onChange: (String) -> Unit) {
    val sticker = StoryVideoSticker.design(style)
    if (sticker == "none") return
    val position = StoryVideoSticker.placement(style)
    if (!supported) {
        if (position != "top-right") {
            Text("Positioning isn't available here. Choose upper right or remove the sticker to post.")
            androidx.compose.material3.TextButton(enabled = enabled, onClick = { onChange(sticker) }) {
                Text("Use upper right")
            }
        }
        return
    }
    Text("Sticker position")
    FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)) {
        StoryVideoSticker.placements.forEach { option ->
            FilterChip(selected = position == option, enabled = enabled,
                onClick = { onChange(StoryVideoSticker.style(sticker, option)) },
                label = { Text(when (option) {
                    "top-left" -> "Upper left"
                    "top-right" -> "Upper right"
                    "bottom-left" -> "Lower left"
                    "bottom-right" -> "Lower right"
                    else -> "Center"
                }) })
        }
    }
}
