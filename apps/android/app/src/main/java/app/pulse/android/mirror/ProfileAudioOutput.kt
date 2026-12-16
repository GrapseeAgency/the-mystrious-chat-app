package app.pulse.android.mirror

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioManager
import android.media.AudioTrack
import androidx.core.content.ContextCompat
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.height
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.TextButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.runtime.collectAsState
import app.pulse.core.audio.AudioOwnership
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job

/** One playback request, including its preparation and signed media fetch. */
internal class ProfileAudioOutput private constructor(
    private val context:Context,
    private val job:Job,
) {
    private val token=UUID.randomUUID().toString()
    private val guard=Any()
    private var track:AudioTrack?=null
    private var stopped=false
    private var registered=false
    private val receiver=object:BroadcastReceiver(){
        override fun onReceive(context:Context,intent:Intent){
            if(intent.action==AudioManager.ACTION_AUDIO_BECOMING_NOISY)interrupt()
        }
    }

    private fun attach(){
        ContextCompat.registerReceiver(context,receiver,IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
            ContextCompat.RECEIVER_NOT_EXPORTED)
        registered=true
        synchronized(guard){
            if(stopped||!job.isActive)throw CancellationException("Profile playback stopped")
            check(AudioOwnership.shared.acquirePlayback(token,::interrupt)){"Audio is in use."}
        }
    }

    /** Serialize the final play against route loss; prepare media outside this lock. */
    fun start(output:AudioTrack, activitySession:String?=null) {
        synchronized(guard){
            if(stopped||!job.isActive)throw CancellationException("Profile playback stopped")
            track=output
            output.play()
            check(output.playState==AudioTrack.PLAYSTATE_PLAYING)
            if(activitySession!=null)AudioOwnership.shared.noteProfileAudioPlaying(token,activitySession)
        }
    }

    val playing: Boolean
        get() = synchronized(guard) { !stopped && job.isActive && track?.playState == AudioTrack.PLAYSTATE_PLAYING }

    fun interrupt(){
        hush()
        job.cancel(CancellationException("Audio output changed"))
    }

    private fun hush(){
        synchronized(guard){
            if(stopped)return
            stopped=true
            track?.let{ active->runCatching{active.setVolume(0f)};runCatching{active.pause()} }
            track=null
        }
        AudioOwnership.shared.release(token)
    }

    fun close(){
        hush()
        if(registered){registered=false;runCatching{context.unregisterReceiver(receiver)}}
    }

    companion object {
        fun open(context:Context,job:Job):ProfileAudioOutput=
            ProfileAudioOutput(context.applicationContext,job).also{lease->
                try{lease.attach()}catch(failure:Exception){lease.close();throw failure}
            }
    }
}

internal suspend fun <T> withProfileAudioOutput(context:Context,work:suspend (ProfileAudioOutput)->T):T {
    val lease=ProfileAudioOutput.open(context,checkNotNull(kotlinx.coroutines.currentCoroutineContext()[Job]))
    return try{work(lease)}finally{lease.close()}
}

/** A presentation-local playback projection. Never submitted to a server. */
internal class ProfileHeaderAudio {
    private data class Entry(val output: ProfileAudioOutput, val title: String, val progress: Float, val stillVisible: () -> Boolean)
    private var entry by mutableStateOf<Entry?>(null)

    fun publish(output: ProfileAudioOutput, title: String, progress: Float, stillVisible: () -> Boolean) {
        if (output.playing && stillVisible() && progress.isFinite()) {
            entry = Entry(output, title, progress.coerceIn(0f, 1f), stillVisible)
        }
    }
    fun clear(output: ProfileAudioOutput) {
        if (entry?.output === output) entry = null
    }

    @Composable
    fun Bar(modifier: Modifier = Modifier) {
        val phase by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
        val shown = entry?.takeIf { it.output.playing && it.stillVisible() } ?: return
        if (!phase.isAtLeast(Lifecycle.State.RESUMED)) return
        Column(modifier.widthIn(max = 220.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("Now playing", style = MaterialTheme.typography.labelSmall, color = BotanicalChrome.muted)
            Text(shown.title, style = MaterialTheme.typography.labelMedium, color = BotanicalChrome.text)
            ProfilePlaybackRail(shown.progress)
            TextButton(onClick = {
                if (entry?.output === shown.output && shown.output.playing && shown.stillVisible()) {
                    clear(shown.output)
                    shown.output.interrupt()
                }
            }) { Text("Stop profile audio", color = BotanicalChrome.accent) }
        }
    }
}

/** A listening position, not decorative waveform or inferred beat. */
@Composable
private fun ProfilePlaybackRail(position: Float) {
    val still = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val ink = BotanicalChrome.accent
    val quietInk = BotanicalChrome.muted
    Canvas(Modifier.fillMaxWidth().height(22.dp).semantics {
        contentDescription = "Playback position"
        progressBarRangeInfo = ProgressBarRangeInfo(position, 0f..1f)
    }) {
        val inset = 8.dp.toPx()
        if (size.width <= inset * 2) return@Canvas
        val y = center.y
        fun x(fraction: Float) = inset + (size.width - inset * 2) * (if (rtl) 1f - fraction else fraction)
        fun point(fraction: Float) = Offset(x(fraction), y)
        drawLine(quietInk.copy(alpha = .35f), point(0f), point(1f), strokeWidth = 1.dp.toPx(), cap = StrokeCap.Round)
        if (position > 0f) drawLine(ink, point(0f), point(position), strokeWidth = 1.3.dp.toPx(), cap = StrokeCap.Round)
        for (mark in 0..16) {
            val fraction = mark / 16f
            val tick = if (mark % 4 == 0) 5.dp.toPx() else 2.5.dp.toPx()
            val px = x(fraction)
            val tint = if (fraction <= position) ink else quietInk.copy(alpha = .46f)
            drawLine(tint, Offset(px, y + 2.dp.toPx()), Offset(px, y + 2.dp.toPx() + tick),
                strokeWidth = 1.dp.toPx(), cap = StrokeCap.Round)
        }
        val head = point(position)
        if (!still) {
            drawCircle(ink.copy(alpha = .16f), 6.dp.toPx(), head)
            drawCircle(ink.copy(alpha = .60f), 4.1.dp.toPx(), head, style = Stroke(1.dp.toPx()))
        }
        drawCircle(ink, 2.1.dp.toPx(), head)
    }
}
