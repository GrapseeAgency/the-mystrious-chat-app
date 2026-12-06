package app.pulse.ui

import android.os.SystemClock
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer

/** Only a mounted false→true confirmation animates; a history mount doesn't. */
@Composable
fun rememberRoomConfirmationMotion(identity: String, confirmed: Boolean, roomScope: String?): Float {
    val reduced = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle=LocalPulseGentleMotion.current
    val progress = remember(identity) { Animatable(1f) }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val activeScope = roomScope.takeUnless { reduced || !phase.isAtLeast(Lifecycle.State.RESUMED) }
    var previous by remember(identity) { mutableStateOf(activeScope to confirmed) }
    LaunchedEffect(identity, confirmed, activeScope) {
        val transitioned = activeScope != null && previous.first == activeScope && !previous.second && confirmed
        previous = activeScope to confirmed
        if (transitioned) {
            progress.snapTo(0f)
            progress.animateTo(1f, tween(300, easing = FastOutSlowInEasing))
        } else progress.snapTo(1f)
    }
    return if (activeScope == null || !confirmed) 1f else if(gentle)1f-0.42f*(1f-progress.value) else progress.value
}

fun Modifier.roomConfirmationInk(progress: Float): Modifier = graphicsLayer {
    alpha = 0.65f + progress * 0.35f
    scaleX = 0.97f + progress * 0.03f
    scaleY = 0.97f + progress * 0.03f
    translationY = (1f - progress) * 3f
}


class OwnDeleteCue(val id:String,val at:Long) {
    private val used=java.util.concurrent.atomic.AtomicBoolean(false)
    internal fun claim()=SystemClock.elapsedRealtime()-at in 0L..850L && used.compareAndSet(false,true)
}

class OwnDeletePresentation internal constructor(private val lifecycle:Lifecycle) {
    var cue by mutableStateOf<OwnDeleteCue?>(null)
        private set
    private var generation=0L

    internal fun invalidate(){
        generation++
        cue=null
    }

    /** Captured at the deliberate action, not reconstructed from cache changes. */
    fun begin(messageId:String):()->Unit {
        val ticket=generation
        val eligible=lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        return {
            if(eligible && ticket==generation && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))
                cue=OwnDeleteCue(messageId,SystemClock.elapsedRealtime())
        }
    }
}

@Composable
fun rememberOwnDeletePresentation(scope:String):OwnDeletePresentation{
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val presentation=remember(scope,lifecycle){OwnDeletePresentation(lifecycle)}
    DisposableEffect(presentation,lifecycle){
        val observer=LifecycleEventObserver{_,event->
            if(event==Lifecycle.Event.ON_PAUSE || event==Lifecycle.Event.ON_STOP)presentation.invalidate()
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer);presentation.invalidate()}
    }
    return presentation
}

/** Only the tombstone is animated. No deleted text or attachment is captured. */
@Composable
fun Modifier.ownDeleteInk(cue:OwnDeleteCue?, active:Boolean):Modifier {
    val enabled=active && !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val gentle=LocalPulseGentleMotion.current
    val progress=remember{Animatable(1f)}
    LaunchedEffect(cue,enabled){
        if(enabled && cue?.claim()==true){
            progress.snapTo(0f)
            progress.animateTo(1f,tween(420,easing=FastOutSlowInEasing))
        }else progress.snapTo(1f)
    }
    return graphicsLayer{
        if(enabled&&cue!=null){
            val travel=(1f-progress.value)*(if(gentle)0.38f else 1f)
            alpha=1f-0.32f*travel
            scaleX=1f+0.065f*travel
            scaleY=1f-0.075f*travel
            translationY=4f*travel
        }
    }
}
