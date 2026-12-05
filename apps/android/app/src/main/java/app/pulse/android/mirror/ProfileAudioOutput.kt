package app.pulse.android.mirror

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioManager
import android.media.AudioTrack
import androidx.core.content.ContextCompat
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
