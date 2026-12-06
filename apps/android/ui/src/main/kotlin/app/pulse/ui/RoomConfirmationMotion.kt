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
import androidx.compose.ui.unit.dp
import kotlin.math.sin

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
            progress.animateTo(.68f, tween(130, easing = FastOutSlowInEasing))
            progress.animateTo(1f, tween(250, easing = FastOutSlowInEasing))
        } else progress.snapTo(1f)
    }
    return if (activeScope == null || !confirmed) 1f else if(gentle)1f-0.42f*(1f-progress.value) else progress.value
}

fun Modifier.roomConfirmationInk(progress: Float, tombstone: Boolean = false): Modifier = graphicsLayer {
    val t = progress.coerceIn(0f, 1f)
    val settle = (1f - t) * (1f - t)
    val returnStroke = sin(Math.PI * t).toFloat()
    if (tombstone) {
        alpha = 1f - .26f * settle
        scaleX = 1f - .035f * settle
        scaleY = 1f - .075f * settle
        translationY = 4.dp.toPx() * settle
    } else {
        alpha = 1f - .20f * settle
        scaleX = 1f - .13f * settle + .07f * returnStroke
        scaleY = 1f - .13f * settle + .07f * returnStroke
        translationY = -2.dp.toPx() * returnStroke
    }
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
            progress.animateTo(.67f,tween(150,easing=FastOutSlowInEasing))
            progress.animateTo(1f,tween(290,easing=FastOutSlowInEasing))
        }else progress.snapTo(1f)
    }
    return graphicsLayer{
        if(enabled&&cue!=null){
            val t = progress.value
            val amplitude = if(gentle) .35f else 1f
            val settle = (1f-t)*(1f-t)*amplitude
            val fold = sin(Math.PI*t).toFloat()*amplitude
            alpha = 1f-.27f*settle
            scaleX = 1f+.05f*settle-.025f*fold
            scaleY = 1f-.14f*settle+.015f*fold
            translationY = 5.dp.toPx()*settle
        }
    }
}
