package app.pulse.ui

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.animateFloat
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.collect

data class RoomMotionRow(val id:String,val createdAtMs:Long,val eligibleIncoming:Boolean)
data class RoomMotionAck(val message:String,val localCreatedAtMs:Long)
enum class RoomMotionDirection { SENT, RECEIVED }
class RoomMotionCue(val id:String,val direction:RoomMotionDirection,val at:Long) {
    private val claimed = java.util.concurrent.atomic.AtomicBoolean(false)
    internal fun claim() = SystemClock.elapsedRealtime() - at in 0L..190L && claimed.compareAndSet(false, true)
}
data class RoomMotionCues(val sent:RoomMotionCue?,val received:RoomMotionCue?) {
    fun forMessage(id:String)=sent?.takeIf{it.id==id} ?: received?.takeIf{it.id==id}
}

/** Require a continuous canonical tail, not a newly opened page, scroll jump, or edit. */
private class RoomTailWitness {
    private var tail:RoomMotionRow?=null
    private var observedAt=0L
    fun observe(rows:List<RoomMotionRow>,now:Long):String? {
        val prior=tail
        val before=observedAt
        tail=rows.lastOrNull();observedAt=now
        if(prior==null||before==0L||now<before)return null
        val index=rows.indexOfLast{it.id==prior.id}
        if(index<0||index==rows.lastIndex||rows.lastIndex-index>12)return null
        return rows.drop(index+1).lastOrNull{
            it.eligibleIncoming && it.createdAtMs>=prior.createdAtMs &&
                it.createdAtMs in maxOf(before-1500,now-7500)..(now+1500)
        }?.id
    }
}

@Composable
fun rememberRoomDeliveryMotion(
    key:String, active:Boolean, rows:List<RoomMotionRow>, receipts:Flow<RoomMotionAck>,
):RoomMotionCues {
    val enabled=active && !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val witness=remember(key,enabled){RoomTailWitness()}
    val seen=remember(key){LinkedHashSet<String>()}
    val opened=remember(key,enabled){System.currentTimeMillis()}
    var sent by remember(key,enabled){mutableStateOf<RoomMotionCue?>(null)}
    var incoming by remember(key,enabled){mutableStateOf<RoomMotionCue?>(null)}
    fun record(id:String,direction:RoomMotionDirection) {
        if(!seen.add(id))return
        if(seen.size>128)seen.remove(seen.first())
        val cue=RoomMotionCue(id,direction,SystemClock.elapsedRealtime())
        if(direction==RoomMotionDirection.SENT)sent=cue else incoming=cue
    }
    LaunchedEffect(key,enabled,rows) {
        if(enabled) witness.observe(rows,System.currentTimeMillis())?.let{record(it,RoomMotionDirection.RECEIVED)}
    }
    LaunchedEffect(key,enabled,receipts){
        if(enabled)receipts.collect{
            val now=System.currentTimeMillis()
            if(it.localCreatedAtMs in maxOf(opened,now-12_000)..(now+1500))record(it.message,RoomMotionDirection.SENT)
        }
    }
    LaunchedEffect(sent){if(sent!=null){delay(680);sent=null}}
    LaunchedEffect(incoming){if(incoming!=null){delay(680);incoming=null}}
    return RoomMotionCues(sent.takeIf{enabled},incoming.takeIf{enabled})
}

/** An exact fresh receipt or a continuous incoming tail receives one short
 * ease-out settle. Motion never changes sizing, alignment, or touch bounds. */
@Composable
fun Modifier.roomDeliveryInk(cue: RoomMotionCue?): Modifier {
    val progress = remember { Animatable(1f) }
    val gentle = LocalPulseGentleMotion.current
    val rtl = androidx.compose.ui.platform.LocalLayoutDirection.current == androidx.compose.ui.unit.LayoutDirection.Rtl
    LaunchedEffect(cue) {
        if (cue?.claim() == true) {
            progress.snapTo(0f)
            progress.animateTo(1f, tween(if (gentle) 150 else 230, easing = FastOutSlowInEasing))
        } else progress.snapTo(1f)
    }
    return graphicsLayer {
        if (cue == null) return@graphicsLayer
        val amount = (1f - progress.value) * if (gentle) .38f else 1f
        val outgoing = cue.direction == RoomMotionDirection.SENT
        transformOrigin = androidx.compose.ui.graphics.TransformOrigin(
            pivotFractionX = if (outgoing != rtl) 1f else 0f,
            pivotFractionY = 1f,
        )
        scaleX = 1f - .024f * amount
        scaleY = 1f - .024f * amount
        alpha = if (outgoing) 1f else 1f - .17f * amount
        translationY = ((if (outgoing) 2 else 5).dp).toPx() * amount
    }
}

/** Three ink impressions, a short pen-travel beat, then a rest. Presence is owned by the caller. */
@Composable
fun RoomTypingBeats(color: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val still = lifecycleState != Lifecycle.State.RESUMED ||
        LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    if (still) {
        TypingInk(color, 0f) { 0f }
    } else {
        val cycle = androidx.compose.animation.core.rememberInfiniteTransition(label = "typingInk")
        val phase = cycle.animateFloat(
            initialValue = 0f,
            targetValue = 1380f,
            animationSpec = androidx.compose.animation.core.infiniteRepeatable(
                animation = tween(1380, easing = androidx.compose.animation.core.LinearEasing),
            ),
            label = "typingFilm",
        )
        TypingInk(color, if (gentle) .36f else 1f) { phase.value }
    }
}

@Composable
private fun TypingInk(color: Color, amplitude: Float, frame: () -> Float) {
    val ink = remember { Path() }
    Canvas(Modifier.size(width = 22.dp, height = 11.dp)) {
        val u = size.width / 22f
        val time = frame()
        val baseline = size.height * .56f
        val travel = ((time - 125f) / 600f).coerceIn(0f, 1f)
        val trail = 4f * travel * (1f - travel)
        if (amplitude > 0f && trail > 0f) {
            val head = (4.5f + 13f * travel) * u
            drawLine(
                color = color,
                start = Offset(head - 2.5f * u, baseline + 2.1f * u),
                end = Offset(head, baseline + 2.1f * u),
                strokeWidth = .64f * u,
                cap = StrokeCap.Round,
                alpha = .55f * amplitude * trail,
            )
        }
        repeat(3) { index ->
            val elapsed = time - index * 188f
            val lift = amplitude *
                typingEase(elapsed / 116f) * (1f - typingEase((elapsed - 116f) / 342f))
            val x = (4.5f + 6.5f * index) * u
            val y = baseline - 1.5f * u * lift
            val w = (1.38f + .58f * lift) * u
            val h = (1.3f + .27f * lift) * u
            ink.reset()
            ink.moveTo(x - w, y + .26f * h)
            ink.cubicTo(x - w, y - .5f * h, x + .14f * w, y - h, x + .68f * w, y - h)
            ink.cubicTo(x + 1.3f * w, y - h, x + w, y + .55f * h, x + .1f * w, y + h)
            ink.cubicTo(x - .5f * w, y + 1.24f * h, x - w, y + .9f * h, x - w, y + .26f * h)
            ink.close()
            drawPath(ink, color, alpha = .74f + .26f * lift)
        }
    }
}

private fun typingEase(value: Float): Float {
    val t = value.coerceIn(0f, 1f)
    return t * t * (3f - 2f * t)
}
