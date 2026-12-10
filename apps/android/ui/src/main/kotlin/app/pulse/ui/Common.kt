package app.pulse.ui

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.StartOffset
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.abs

/**
 * CI quiet-animations gate. The release smoke drives the app through
 * uiautomator, whose accessibility dumps only settle when the UI stops
 * invalidating; infinite Compose animations never do. When the
 * PULSE_QUIET_ANIMS build flag is on (CI smoke artifacts only), infinite
 * animations render their initial frame and stay silent. Shipping builds
 * default the flag to false and are untouched.
 */
object PulseMotionGate {
    @Volatile
    var quiet: Boolean = false
}

/** Frozen-able infinite float - the one primitive every looping animation rides. */
@Composable
fun pulseInfiniteFloat(
    initialValue: Float,
    targetValue: Float,
    durationMillis: Int,
    repeatMode: RepeatMode = RepeatMode.Restart,
    startOffsetMillis: Int = 0,
    label: String,
): Float {
    if (PulseMotionGate.quiet || !LocalPulseAmbientMotion.current) return initialValue
    val transition = rememberInfiniteTransition(label = label)
    val value by transition.animateFloat(
        initialValue = initialValue,
        targetValue = targetValue,
        animationSpec = infiniteRepeatable(
            tween(durationMillis, easing = LinearEasing),
            repeatMode,
            initialStartOffset = StartOffset(startOffsetMillis),
        ),
        label = label,
    )
    return value
}

/** The web palette - one source of truth for accents (ui-theme tokens). */
object PulsePalette {
    // EMB-B: the "Emerald" accent slots carry the ember pair now - every
    // icon/tint call site that named the old green rides the sunset language.
    // Deep is darkened for light-mode text contrast (4.2:1 on white).
    val Emerald = Color(0xFFF2A65A)
    val EmeraldDeep = Color(0xFFC9762B)
    val Teal = Color(0xFF14B8A6)
    val TealLight = Color(0xFF2DD4BF)
    val Violet = Color(0xFF8B5CF6)
    val Rose = Color(0xFFFB7185)
    val Amber = Color(0xFFF59E0B)

    val fallbacks = listOf(Emerald, Teal, Violet, Amber, Rose)

    // R35 Neo carbon tokens (locked spec; web globals.css .dark)
    /** Page carbon background. */
    val NeoCarbon = Color(0xFF07090B)
    /** Elevated surface (cards, panels). */
    val NeoSurface = Color(0xFF0D1211)
    /** Secondary surface. */
    val NeoSurface2 = Color(0xFF161C1A)
    /** Primary text on carbon. */
    val NeoText = Color(0xFFECF4EF)
    /** Secondary text on carbon. */
    val NeoTextDim = Color(0xFF8CA398)
    /** Neon ember signal accent (EMB-B: was neon mint). */
    val NeonMint = Color(0xFFFFB86B)
    /** Ink to place on top of the ember accent. */
    val OnNeonMint = Color(0xFF24140A)
    /** Neon magenta - sparing secondary accent. */
    val NeonMagenta = Color(0xFFFF5CA8)
    /** Neo destructive. */
    val NeoDestructive = Color(0xFFFF5C6C)
    /** The locked hairline border (rgba(255,255,255,0.08)). */
    val Hairline = Color.White.copy(alpha = 0.08f)

    fun parse(hex: String?): Color? {
        if (hex.isNullOrBlank()) return null
        val cleaned = hex.removePrefix("#")
        return when (cleaned.length) {
            6 -> runCatching { Color(android.graphics.Color.parseColor("#$cleaned")) }.getOrNull()
            8 -> runCatching { Color(android.graphics.Color.parseColor("#$cleaned")) }.getOrNull()
            else -> null
        }
    }

    fun gradientFor(name: String, colorHex: String?): List<Color> {
        val canonical = colorHex?.let { app.pulse.protocol.ProfileAvatarPalette.choices[it] }
        val base = parse(canonical ?: colorHex) ?: fallbacks[(name.hashCode() and Int.MAX_VALUE) % fallbacks.size]
        return listOf(base.copy(alpha = 0.95f), base.darken(0.35f))
    }

    private fun Color.darken(f: Float): Color = Color(
        red = red * (1f - f),
        green = green * (1f - f),
        blue = blue * (1f - f),
        alpha = alpha,
    )
}

// Unicode White_Space, matching the scalar split on iOS, including NBSP and NEL.
// Do not feed a display-only monogram back into a handle, name, mask or archive.
private val avatarWord = java.util.regex.Pattern.compile(
    """[^\u0009-\u000D\u0020\u0085\u00A0\u1680\u2000-\u200A\u2028\u2029\u202F\u205F\u3000]+"""
)
private val avatarCluster = java.util.regex.Pattern.compile("""\X""")
private fun Int.avatarDirectionControl() =
    this == 0x061C || this in 0x200E..0x200F || this in 0x202A..0x202E || this in 0x2066..0x2069

private fun avatarInk(text: String, limit: Int): List<String> {
    val ink = ArrayList<String>(limit)
    val native = avatarCluster.matcher(text)
    fun extendsEmoji(cp: Int) =
        cp in 0x1F3FB..0x1F3FF || cp in 0xFE00..0xFE0F || cp in 0xE0100..0xE01EF || cp in 0xE0020..0xE007F
    fun pictograph(cp: Int) = Character.getType(cp) == Character.OTHER_SYMBOL.toInt() ||
        cp in 0x1F000..0x1FAFF || cp in 0x2600..0x27BF
    fun regional(cp: Int) = cp in 0x1F1E6..0x1F1FF
    var at = 0
    while (at < text.length && ink.size < limit) {
        val first = Character.codePointAt(text,at)
        var end: Int
        if (regional(first)) {
            // Older ICU paired every regional indicator on the line. One flag uses two.
            end = at + Character.charCount(first)
            if (end < text.length && regional(Character.codePointAt(text,end))) {
                end += Character.charCount(Character.codePointAt(text,end))
            }
        } else {
            native.region(at,text.length)
            if (!native.lookingAt()) break
            end = native.end()
        }
        // Before modern emoji break rules some supported releases put a cursor at an emoji
        // modifier or ZWJ. Preserve the authored symbol chain without joining Arabic letters.
        val hasPicture = pictograph(first)
        while (end < text.length) {
            val next = Character.codePointAt(text,end)
            val previous = Character.codePointBefore(text,end)
            if (extendsEmoji(next) || (next == 0x200D && hasPicture)) {
                end += Character.charCount(next)
            } else if (previous == 0x200D && hasPicture && pictograph(next)) {
                native.region(end,text.length)
                if (!native.lookingAt()) break
                end = native.end()
            } else break
        }
        if (!first.avatarDirectionControl() && first !in 0xD800..0xDFFF) ink += text.substring(at,end)
        at = end
    }
    return ink
}

fun initialsOf(name: String): String {
    val words = avatarWord.matcher(name)
    var first: List<String>? = null
    var last: String? = null
    while (words.find()) {
        val marks = avatarInk(words.group(),if (first == null) 2 else 1)
        if (marks.isEmpty()) continue
        if (first == null) first = marks else last = marks[0]
    }
    val head = first ?: return "?"
    val tail = last
    return (if (tail == null) head else listOf(head[0],tail)).joinToString("") { mark ->
        val upper = mark.uppercase(java.util.Locale.ROOT)
        // Case expansions such as ß → SS would crowd out another person's last initial.
        if (avatarInk(upper,2).size == 1) upper else mark
    }
}

/** Avatar with the web's gradient-initials fallback and a live presence dot. */
@Composable
fun PulseAvatar(
    name: String,
    colorHex: String?,
    modifier: Modifier = Modifier,
    size: Dp = 48.dp,
    online: Boolean = false,
    isGroup: Boolean = false,
    avatarPath: String? = null,
    avatarSubject: String? = null,
) {
    Box(modifier = modifier.size(size)) {
        Box(
            Modifier
                .size(size)
                .clip(if (isGroup) RoundedCornerShape(size / 2.6f) else CircleShape)
                .background(Brush.linearGradient(PulsePalette.gradientFor(name, colorHex))),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                initialsOf(name),
                color = Color.White,
                fontSize = (size.value * 0.34f).sp,
                fontWeight = FontWeight.SemiBold,
                textAlign = TextAlign.Center,
            )
            if (!isGroup) app.pulse.ui.media.ReviewedProfileAvatarPhoto(
                avatarPath, avatarSubject, null, Modifier.matchParentSize(),
            )
        }
        if (online) {
            Box(
                Modifier
                    .align(Alignment.BottomEnd)
                    .size(size * 0.26f)
                    .clip(CircleShape)
                    .background(MaterialTheme.colorScheme.background)
                    .padding(2.dp)
                    .clip(CircleShape)
                    .background(PulsePalette.Emerald),
            )
        }
    }
}

/** Shimmer placeholder - the web's skeleton sheen, animated via a moving brush. */
fun Modifier.shimmer(): Modifier = composed {
    val progress = pulseInfiniteFloat(
        initialValue = -1f,
        targetValue = 2f,
        durationMillis = 1100,
        label = "shimmer",
    )
    val base = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f)
    val sheen = MaterialTheme.colorScheme.surface.copy(alpha = 0.9f)
    background(
        Brush.linearGradient(
            0f to base,
            0.5f to sheen,
            1f to base,
            start = androidx.compose.ui.geometry.Offset(progress * 600f, 0f),
            end = androidx.compose.ui.geometry.Offset((progress + 1f) * 600f, 220f),
        ),
    )
}

// N10 glass recipe
// Compose has no backdrop blur; the established native recipe is a
// translucent panel fill + 1dp hairline border (+ a brighter top edge when
// a deep panel asks for the specular rim). Same recipe as ChatsScreen rows.

/** True when the active Pulse theme is dark (background luminance test). */
@Composable
fun isPulseDarkTheme(): Boolean = MaterialTheme.colorScheme.background.luminance() < 0.5f

object PulseGlass {
    val LightFill = Color.White.copy(alpha = 0.78f)
    val LightBorder = Color(0xFFE4E4E7).copy(alpha = 0.70f)
    val LightDeepFill = Color.White.copy(alpha = 0.88f)
    // R35 Neo - panels are elevated carbon with the locked 8% hairline.
    val DarkFill = Color(0xFF0D1211).copy(alpha = 0.72f)
    val DarkBorder = Color.White.copy(alpha = 0.08f)
    val DarkDeepFill = Color(0xFF0D1211).copy(alpha = 0.88f)

    fun fill(dark: Boolean, deep: Boolean = false): Color = when {
        deep && dark -> DarkDeepFill
        deep -> LightDeepFill
        dark -> DarkFill
        else -> LightFill
    }

    fun border(dark: Boolean): Color = if (dark) DarkBorder else LightBorder
}

/** Translucent panel + 1dp hairline - the fake-glass baseline for rows and pills. */
fun Modifier.pulseGlass(dark: Boolean, shape: Shape, deep: Boolean = false): Modifier = this
    .clip(shape)
    .background(PulseGlass.fill(dark, deep), shape)
    .border(1.dp, PulseGlass.border(dark), shape)
