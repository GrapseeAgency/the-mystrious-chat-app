package app.pulse.ui

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.animateFloat
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.LocalDensity
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.collect

data class RoomMotionRow(val id:String,val createdAtMs:Long,val eligibleIncoming:Boolean)
data class RoomMotionAck(val message:String,val localCreatedAtMs:Long)
enum class RoomMotionDirection { SENT, RECEIVED }
data class RoomMotionCue(val id:String,val direction:RoomMotionDirection,val at:Long)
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
    LaunchedEffect(sent){if(sent!=null){delay(500);sent=null}}
    LaunchedEffect(incoming){if(incoming!=null){delay(500);incoming=null}}
    return RoomMotionCues(sent.takeIf{enabled},incoming.takeIf{enabled})
}

@Composable
fun Modifier.roomDeliveryInk(cue:RoomMotionCue?):Modifier{
    val progress=remember{Animatable(1f)}
    val density=LocalDensity.current
    val gentle=LocalPulseGentleMotion.current
    LaunchedEffect(cue){
        if(cue!=null && SystemClock.elapsedRealtime()-cue.at in 0L..500L){
            progress.snapTo(0f)
            progress.animateTo(1f,tween(320,easing=FastOutSlowInEasing))
        } else progress.snapTo(1f)
    }
    return graphicsLayer{
        if(cue==null)return@graphicsLayer
        val remaining=(1f-progress.value)*(if(gentle)0.42f else 1f)
        when(cue.direction){
            RoomMotionDirection.SENT -> {scaleX=1+0.035f*remaining;scaleY=1-0.045f*remaining}
            RoomMotionDirection.RECEIVED -> {alpha=1-0.20f*remaining;translationY=with(density){6.dp.toPx()}*remaining}
        }
    }
}

/** Decorations are silent and stopped when this small indicator unmounts. */
@Composable
fun RoomTypingBeats(color:androidx.compose.ui.graphics.Color) {
    val reduced=LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle=LocalPulseGentleMotion.current
    androidx.compose.foundation.layout.Row(
        horizontalArrangement=androidx.compose.foundation.layout.Arrangement.spacedBy(3.dp),
        modifier=Modifier.height(11.dp),
        verticalAlignment=androidx.compose.ui.Alignment.CenterVertically,
    ){
        if(reduced){
            repeat(3){TypingDot(color,1f)}
        }else{
            val cycle=androidx.compose.animation.core.rememberInfiniteTransition(label="roomTyping")
            val travel by cycle.animateFloat(0f,1f,androidx.compose.animation.core.infiniteRepeatable(
                animation=tween(1160,easing=androidx.compose.animation.core.LinearEasing)),label="roomTypingBeat")
            repeat(3){index->
                val beat=(kotlin.math.cos((travel-index*0.16)*Math.PI*2)*0.5+0.5).toFloat()
                TypingDot(color,if(gentle)0.4f*beat else beat)
            }
        }
    }
}

@Composable
private fun TypingDot(color:androidx.compose.ui.graphics.Color,beat:Float) {
    val density=LocalDensity.current
    androidx.compose.foundation.Canvas(Modifier.size(4.dp).graphicsLayer{
        alpha=0.55f+beat*0.45f
        translationY=with(density){(-2).dp.toPx()}*beat
    }){drawCircle(color)}
}
