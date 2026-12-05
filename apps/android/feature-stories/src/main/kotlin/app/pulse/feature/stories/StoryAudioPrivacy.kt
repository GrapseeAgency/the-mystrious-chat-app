package app.pulse.feature.stories

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioManager
import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.core.audio.AudioOwnership
import java.util.UUID

/** Session-local audio latch; multiple audio tracks in one viewer share a passive lease. */
class StoryAudioPrivacy internal constructor() {
    var videoSilenced by mutableStateOf(false)
        private set
    var watching by mutableStateOf(false)
        private set
    private val token = UUID.randomUUID().toString()
    private val main = Handler(Looper.getMainLooper())
    private val active = LinkedHashMap<Any, () -> Unit>()

    internal fun watch(activeNow:Boolean) { watching=activeNow }
    internal fun allowVideo(){ if(watching)videoSilenced=false }

    internal fun claim(stop: () -> Unit): (() -> Unit)? {
        if(!watching)return null
        if(active.isEmpty() && !AudioOwnership.shared.acquirePlayback(token) {
            if(Looper.myLooper()==Looper.getMainLooper()) silence()
            else main.post{silence()}
        })return null
        val key = Any()
        active[key] = stop
        return {
            if(active.remove(key)!=null && active.isEmpty())AudioOwnership.shared.release(token)
        }
    }

    fun stopPreview() { silence() }

    internal fun silence() {
        videoSilenced=true
        val stops=active.values.toList()
        active.clear()
        stops.forEach { runCatching { it() } }
        if(stops.isNotEmpty())AudioOwnership.shared.release(token)
    }

    internal fun leaveForeground(){
        watching=false
        if(active.isNotEmpty())silence()
    }
}

/** Register before allowing audio; no listener or lease survives this presentation. */
@Composable
fun rememberStoryAudioPrivacy():StoryAudioPrivacy {
    val context=LocalContext.current.applicationContext
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val guard=remember(context,lifecycle){StoryAudioPrivacy()}
    DisposableEffect(guard){
        val receiver=object:BroadcastReceiver(){
            override fun onReceive(context:Context,intent:Intent){
                if(intent.action==AudioManager.ACTION_AUDIO_BECOMING_NOISY)guard.silence()
            }
        }
        val installed=runCatching{
            ContextCompat.registerReceiver(context,receiver,IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
                ContextCompat.RECEIVER_NOT_EXPORTED)
            true
        }.getOrDefault(false)
        val observer=LifecycleEventObserver{_,event->
            when(event){
                Lifecycle.Event.ON_RESUME -> guard.watch(installed)
                Lifecycle.Event.ON_PAUSE,Lifecycle.Event.ON_STOP -> guard.leaveForeground()
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        guard.watch(installed && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))
        onDispose {
            lifecycle.removeObserver(observer)
            guard.leaveForeground()
            if(installed)runCatching{context.unregisterReceiver(receiver)}
        }
    }
    return guard
}
