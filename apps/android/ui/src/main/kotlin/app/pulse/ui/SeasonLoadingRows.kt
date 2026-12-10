package app.pulse.ui

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp

/** One drawing clock per visible list. The marks are never contacts, buttons, or progress percentages. */
@Composable
fun PulseConversationLoadingRows(count:Int, label:String, modifier:Modifier=Modifier, darkSurface:Boolean?=null) {
    val total=count.coerceIn(0,8)
    if(total==0)return
    val theme=LocalPulseUiTheme.current
    val dark=darkSurface ?: (MaterialTheme.colorScheme.background.luminance()<.5f)
    val raised=LocalPulseHighContrast.current
    val inks=theme.seasonControls(dark,raised)
    val move=LocalPulseAmbientMotion.current && !PulseMotionGate.quiet
    val sweep:State<Float>?=if(move) rememberInfiniteTransition(label="conversation-paper").animateFloat(
        initialValue=-.55f,targetValue=1.55f,animationSpec=infiniteRepeatable(tween(2000,easing=LinearEasing),RepeatMode.Restart),
        label="single-reading-sheen") else null
    val ground=if(darkSurface==null)MaterialTheme.colorScheme.surface else theme.pageBase(dark)
    val base=lerp(ground,inks?.alternate ?: MaterialTheme.colorScheme.onSurfaceVariant,if(raised).54f else .24f)
    val gleam=lerp(ground,inks?.detail ?: MaterialTheme.colorScheme.onSurfaceVariant,.38f)
    val unit=(66f*LocalDensity.current.fontScale).coerceIn(66f,94f).dp
    Canvas(modifier.fillMaxWidth().height(unit*total).clearAndSetSemantics {
        contentDescription=label;liveRegion=LiveRegionMode.Polite
    }) {
        if(size.width<=0f||size.height<=0f)return@Canvas
        val row=size.height/total
        val r=minOf(23.dp.toPx(),row*.34f,size.width*.15f)
        val margin=minOf(12.dp.toPx(),size.width*.06f)
        val start=margin+2*r+minOf(12.dp.toPx(),size.width*.04f)
        val room=(size.width-start-margin).coerceAtLeast(0f)
        val rtl=layoutDirection==LayoutDirection.Rtl
        val ink:Brush=sweep?.value?.let { t ->
            val x=(if(rtl)1f-t else t)*size.width
            Brush.linearGradient(listOf(base,gleam,base),Offset(x-.32f*size.width,0f),Offset(x+.32f*size.width,size.height*.22f))
        } ?: SolidColor(base)
        for(index in 0 until total){
            val cy=(index+.5f)*row
            drawCircle(ink,r,Offset(if(rtl)size.width-margin-r else margin+r,cy))
            fun rule(fraction:Float,y:Float,h:Float){
                val w=room*fraction
                if(w<=0f)return
                val x=if(rtl)size.width-start-w else start
                drawRoundRect(ink,Offset(x,y),Size(w,h),CornerRadius(h/2,h/2))
            }
            rule(if(index%3==1).43f else .54f,cy-row*.17f,row*.13f)
            rule(if(index%3==2).61f else .79f,cy+row*.045f,row*.105f)
        }
    }
}
