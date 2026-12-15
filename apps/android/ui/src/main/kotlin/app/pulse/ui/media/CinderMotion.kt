package app.pulse.ui.media

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.ImageDecoder
import android.graphics.drawable.Animatable
import android.graphics.drawable.AnimatedImageDrawable
import android.graphics.drawable.BitmapDrawable
import android.graphics.drawable.Drawable
import android.os.Build
import android.widget.ImageView
import androidx.annotation.RequiresApi
import androidx.compose.foundation.Image
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseHighContrast
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

internal enum class CinderCue(val nameOnDisk: String, val loop: Boolean) {
    Impact("cinder-impact", false),
    Afterglow("cinder-afterglow", true),
}

@Composable
internal fun cinderMayAnimate(): Boolean {
    val state by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    return state == Lifecycle.State.RESUMED && LocalWindowInfo.current.isWindowFocused &&
        !LocalPulseReducedMotion.current && !LocalPulseGentleMotion.current &&
        !LocalPulseHighContrast.current && !PulseMotionGate.quiet
}

private object CinderPoster {
    @Volatile private var cached: Bitmap? = null
    fun from(assets: AssetManager): Bitmap? = cached ?: synchronized(this) {
        cached ?: assets.open("cinder-poster.png").use { BitmapFactory.decodeStream(it) }
            ?.also { cached = it }
    }
}

@RequiresApi(Build.VERSION_CODES.P)
private object AnimatedCinderDecode {
    fun read(assets: AssetManager, cue: CinderCue): Drawable? {
        val source = ImageDecoder.createSource(assets, cue.nameOnDisk + ".webp")
        val plate = ImageDecoder.decodeDrawable(source) { _, info, _ ->
            require(info.size.width == 288 && info.size.height == 192)
        } as? AnimatedImageDrawable ?: return null
        plate.repeatCount = if (cue.loop) AnimatedImageDrawable.REPEAT_INFINITE else 0
        return plate
    }
}

/** The raster plate is a non-interactive rear layer. The message's real text,
 * hit targets and optics are still drawn by the native foreground. */
@Composable
internal fun CinderFilm(cue: CinderCue, modifier: Modifier = Modifier) {
    if (!cinderMayAnimate()) return
    val app = LocalContext.current.applicationContext
    val ready by produceState<Drawable?>(null, app, cue) {
        value = withContext(Dispatchers.IO) {
            val animated = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                runCatching { AnimatedCinderDecode.read(app.assets, cue) }.getOrNull()
            } else null
            animated ?: runCatching { CinderPoster.from(app.assets)?.let { BitmapDrawable(app.resources, it) } }.getOrNull()
        }
    }
    val plate = ready ?: return
    AndroidView(
        factory = { context ->
            ImageView(context).apply {
                scaleType = ImageView.ScaleType.FIT_CENTER
                isClickable = false
                isFocusable = false
                importantForAccessibility = android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO
            }
        },
        update = { view ->
            if (view.drawable !== plate) {
                (view.drawable as? Animatable)?.stop()
                view.setImageDrawable(plate)
                (plate as? Animatable)?.start()
            }
        },
        onRelease = { view ->
            (view.drawable as? Animatable)?.stop()
            view.setImageDrawable(null)
        },
        modifier = modifier,
    )
}

/** A still from the same Blender scene, moved only by actual gesture or cue state. */
@Composable
internal fun CinderReflection(amount: Float, modifier: Modifier = Modifier, turn: Float = 0f) {
    if (!cinderMayAnimate() || amount <= 0f) return
    val assets = LocalContext.current.applicationContext.assets
    val art by produceState<androidx.compose.ui.graphics.ImageBitmap?>(null, assets) {
        value = withContext(Dispatchers.IO) { runCatching { CinderPoster.from(assets)?.asImageBitmap() }.getOrNull() }
    }
    val artwork = art ?: return
    val energy = amount.coerceIn(0f, 1f)
    Image(artwork, contentDescription = null, contentScale = ContentScale.Fit, modifier = modifier.graphicsLayer {
        alpha = .24f + .59f * energy
        scaleX = .83f + .24f * energy
        scaleY = scaleX
        rotationZ = turn
    })
}
