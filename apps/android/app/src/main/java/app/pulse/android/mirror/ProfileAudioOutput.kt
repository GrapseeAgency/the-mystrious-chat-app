package app.pulse.android.mirror

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioManager
import android.media.AudioTrack
import androidx.core.content.ContextCompat
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.widthIn
import androidx.compose.material3.LinearProgressIndicator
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
            Text("Now playing · " + shown.title, style = MaterialTheme.typography.labelMedium, color = BotanicalChrome.text)
            LinearProgressIndicator(progress = { shown.progress }, modifier = Modifier.fillMaxWidth(),
                color = BotanicalChrome.accent, trackColor = BotanicalChrome.field)
            TextButton(onClick = {
                if (entry?.output === shown.output && shown.output.playing && shown.stillVisible()) {
                    clear(shown.output)
                    shown.output.interrupt()
                }
            }) { Text("Stop profile audio", color = BotanicalChrome.accent) }
        }
    }
}
