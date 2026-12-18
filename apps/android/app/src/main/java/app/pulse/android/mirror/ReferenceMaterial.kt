package app.pulse.android.mirror

import android.graphics.Bitmap
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.roundToInt
import kotlin.math.sin

/** Shared layout contract for the default native surfaces. All measures are logical;
 * system bars and the keyboard are handled by the enclosing native screen. */
internal object ReferenceMeasure {
    val storyWidth = 60.dp
    val storyHeight = 72.dp
    val dockHeight = 60.dp
    val dockGap = 9.dp
    val albumWidth = 248.dp
    val albumHeight = 172.dp
    val composerHeight = 44.dp
    val contactRadius = 14.dp
}

internal enum class ReferenceScene { Inbox, Room, Contact }

/**
 * Original out-of-focus dusk field, not contact cover art or a reproduced photo.
 * A small, immutable color plate scales smoothly without API-level blur support,
 * an animation loop, network traffic or per-frame shader allocation.
 */
private object ReferencePlates {
    private val inbox by lazy { plate(ReferenceScene.Inbox) }
    private val room by lazy { plate(ReferenceScene.Room) }
    private val contact by lazy { plate(ReferenceScene.Contact) }
    fun forScene(s: ReferenceScene) = when(s) { ReferenceScene.Inbox -> inbox; ReferenceScene.Room -> room; ReferenceScene.Contact -> contact }
    private fun plate(s: ReferenceScene): androidx.compose.ui.graphics.ImageBitmap {
        val w=96;val h=192
        val swatches = when(s) {
            ReferenceScene.Inbox -> intArrayOf(0x785C53,0x694F45,0x34261E,0x1A100B,0x080505,0x000000)
            ReferenceScene.Contact -> intArrayOf(0x84675D,0x6A534E,0x453333,0x211817,0x070505,0x000000)
            ReferenceScene.Room -> intArrayOf(0x4D403B,0x7E6D69,0x897873,0x875A44,0x37282A,0x3D2C2E)
        }
        val stops=when(s) {
            ReferenceScene.Inbox -> doubleArrayOf(0.0,.16,.41,.61,.82,1.0)
            ReferenceScene.Contact -> doubleArrayOf(0.0,.14,.27,.40,.49,1.0)
            ReferenceScene.Room -> doubleArrayOf(0.0,.17,.355,.505,.685,1.0)
        }
        val pixels=IntArray(w*h)
        for (j in 0 until h) for (i in 0 until w) {
            val x=i/(w-1.0);val y=j/(h-1.0)
            val bend=sin(5*x+y*3)*.015+sin(13*x+y*4)*.006
            val t=(y+bend).coerceIn(0.0,1.0)
            var k=0;while(k<stops.size-2 && t>stops[k+1]) k++
            val u=((t-stops[k])/(stops[k+1]-stops[k])).coerceIn(0.0,1.0)
            val v=u*u*(3-2*u)
            val dusk=s==ReferenceScene.Room
            val glow=if(dusk) exp(-((x-.57)*(x-.57)*4+(y-.47)*(y-.47)*110)) else 0.0
            val cloud=if(dusk) exp(-((x-.86)*(x-.86)*11+(y-.30)*(y-.30)*130)) else 0.0
            val canopy=if(dusk) exp(-((x-.14)*(x-.14)*8+(y-.57-bend)*(y-.57-bend)*190)) else 0.0
            val edge=-abs(x-.44)*if(dusk) 7.0 else 4.0
            fun channel(shift:Int,warm:Double):Int {
                val a=swatches[k] shr shift and 255;val b=swatches[k+1] shr shift and 255
                return (a+(b-a)*v+glow*warm+cloud*11-canopy*(if (shift==16) 32 else if (shift==8) 23 else 16)+edge).roundToInt().coerceIn(0,255)
            }
            pixels[j*w+i]=android.graphics.Color.rgb(channel(16,22.0),channel(8,11.0),channel(0,2.0))
        }
        return Bitmap.createBitmap(pixels,w,h,Bitmap.Config.ARGB_8888).asImageBitmap()
    }
}

internal fun Modifier.referenceScene(s: ReferenceScene): Modifier {
    val plate=ReferencePlates.forScene(s)
    return drawBehind {
        drawImage(plate, dstSize=IntSize(size.width.roundToInt().coerceAtLeast(1),size.height.roundToInt().coerceAtLeast(1)),
            filterQuality=FilterQuality.Medium)
    }
}

/** Same transparent vector in the pack and the actual message. No tinted icon tile. */
@androidx.compose.runtime.Composable
internal fun ReferencePawStamp(modifier: Modifier) {
    androidx.compose.foundation.Image(
        painter=androidx.compose.ui.res.painterResource(app.pulse.android.R.drawable.chat_paw_stamp),
        contentDescription=null,modifier=modifier,contentScale=androidx.compose.ui.layout.ContentScale.Fit)
}

/** GLASS is the installed default and also has historical Autumn artwork.
 * The messaging reference belongs on this path, not just on themes without art. */
@androidx.compose.runtime.Composable
internal fun referenceMaterialActive(): Boolean =
    app.pulse.ui.LocalPulseUiTheme.current == app.pulse.ui.PulseUiTheme.GLASS &&
        !app.pulse.ui.LocalPulseHighContrast.current
