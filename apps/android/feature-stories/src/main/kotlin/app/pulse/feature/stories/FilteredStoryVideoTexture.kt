package app.pulse.feature.stories

import android.content.Context
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.SurfaceTexture
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.MediaPlayer
import android.view.Surface
import android.view.TextureView
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun VideoStoryFilterSelector(selected: String, enabled: Boolean, onSelect: (String) -> Unit) {
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        listOf("original", "warm", "cool", "mono").forEach { style ->
            FilterChip(selected = selected == style, enabled = enabled, onClick = { onSelect(style) },
                label = { Text(style.replaceFirstChar { it.uppercase() }) })
        }
    }
}

/** Local-file playback. The compositor filters decoded pixels, not a tint laid over the UI. */
internal class FilteredStoryVideoTexture(
    context: Context,
    private val localPath: String,
    filter: String,
    private val needsAudioFocus:Boolean,
    private val onPrepared: (MediaPlayer?, Float?) -> Unit,
    private val onFrame: (MediaPlayer) -> Unit,
    private val onFailure: () -> Unit,
    private val onComplete: () -> Unit,
    private val onAudioFocusLost: (() -> Unit)? = null,
) : TextureView(context), TextureView.SurfaceTextureListener {
    private val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build()
    private val focus = StoryAudioFocus(context, attributes, AudioManager.AUDIOFOCUS_GAIN) { lostAudioFocus() }
    private var focusHeld = false
    private var player: MediaPlayer? = null
    private var surface: Surface? = null
    private var prepared = false
    private var frameOffered = false
    private var destroyed = false
    private var position = 0
    private var videoWidth = 0
    private var videoHeight = 0
    val durationMs: Int get() = if (prepared) player?.duration ?: 0 else 0
    val positionMs: Int get() = if (prepared) player?.currentPosition ?: 0 else 0
    val isPlayingVideo: Boolean get() = prepared && player?.isPlaying == true

    init {
        isFocusable = false
        contentDescription = "Filtered video story"
        surfaceTextureListener = this
        val matrix = when (filter) {
            "original" -> null
            "warm" -> ColorMatrix(floatArrayOf(1.06f,0f,0f,0f,5f, 0f,1.01f,0f,0f,1f, 0f,0f,0.91f,0f,0f, 0f,0f,0f,1f,0f))
            "cool" -> ColorMatrix(floatArrayOf(0.92f,0f,0f,0f,0f, 0f,1.01f,0f,0f,1f, 0f,0f,1.08f,0f,5f, 0f,0f,0f,1f,0f))
            "mono" -> ColorMatrix().apply { setSaturation(0f) }
            else -> error("Unsupported video filter")
        }
        matrix?.let { setLayerPaint(Paint().apply { colorFilter = ColorMatrixColorFilter(it) }) }
    }

    fun play(): Boolean {
        val active = player ?: return false
        if (!prepared || destroyed) return false
        if (needsAudioFocus && !focusHeld) {
            focusHeld = focus.acquire()
            if (!focusHeld) return false
        }
        return runCatching { active.start(); true }.getOrElse { fail(); false }
    }

    private fun lostAudioFocus() {
        val hadFocus = focusHeld && !destroyed
        pause()
        if (hadFocus) onAudioFocusLost?.invoke()
    }

    fun pause() {
        if (prepared) runCatching { player?.pause() }
        if (focusHeld) {
            focusHeld = false
            focus.release()
        }
    }

    fun close() {
        destroyed = true
        surfaceTextureListener = null
        releaseVideo(keepPosition = false)
    }

    override fun onSurfaceTextureAvailable(texture: SurfaceTexture, width: Int, height: Int) {
        if (destroyed) return
        releaseVideo(keepPosition = true)
        val target = Surface(texture)
        surface = target
        try {
            val active = MediaPlayer()
            player = active
            active.setAudioAttributes(attributes)
            active.setSurface(target)
            active.setDataSource(localPath)
            active.isLooping = false
            active.setOnPreparedListener { preparedPlayer ->
                if (player !== preparedPlayer || destroyed) return@setOnPreparedListener
                prepared = true
                if (position > 0) preparedPlayer.seekTo(position)
                updateSize(preparedPlayer.videoWidth, preparedPlayer.videoHeight)
                onPrepared(preparedPlayer, videoRatio())
            }
            active.setOnVideoSizeChangedListener { candidate, w, h ->
                if (player === candidate && prepared && !destroyed) {
                    updateSize(w, h)
                    onPrepared(candidate, videoRatio())
                }
            }
            active.setOnCompletionListener { if (player === it && !destroyed) onComplete() }
            active.setOnErrorListener { candidate, _, _ ->
                if (player === candidate) fail()
                true
            }
            active.prepareAsync()
        } catch (_: Exception) {
            fail()
        }
    }

    override fun onSurfaceTextureSizeChanged(texture: SurfaceTexture, width: Int, height: Int) = applyFit()
    override fun onSurfaceTextureUpdated(texture: SurfaceTexture) {
        val active = player ?: return
        if (destroyed || !prepared || frameOffered || this.surfaceTexture !== texture ||
            !isAttachedToWindow || !isShown || width <= 0 || height <= 0) return
        frameOffered = true
        onFrame(active)
    }
    override fun onSurfaceTextureDestroyed(texture: SurfaceTexture): Boolean {
        releaseVideo(keepPosition = true)
        return true
    }

    private fun videoRatio(): Float? =
        if (videoWidth > 0 && videoHeight > 0) videoWidth.toFloat() / videoHeight else null

    private fun updateSize(w: Int, h: Int) {
        if (w > 0 && h > 0) {
            videoWidth = w
            videoHeight = h
            applyFit()
        }
    }

    private fun applyFit() {
        val ratio = videoRatio() ?: return
        if (width <= 0 || height <= 0) return
        val viewRatio = width.toFloat() / height
        val sx = minOf(1f, ratio / viewRatio)
        val sy = minOf(1f, viewRatio / ratio)
        setTransform(Matrix().apply { setScale(sx, sy, width / 2f, height / 2f) })
    }

    private fun releaseVideo(keepPosition: Boolean) {
        if (keepPosition && prepared) position = runCatching { positionMs }.getOrDefault(0)
        pause()
        prepared = false
        frameOffered = false
        player?.release()
        player = null
        surface?.release()
        surface = null
        if (!destroyed) onPrepared(null, null)
    }

    private fun fail() {
        releaseVideo(keepPosition = false)
        if (!destroyed) onFailure()
    }
}
