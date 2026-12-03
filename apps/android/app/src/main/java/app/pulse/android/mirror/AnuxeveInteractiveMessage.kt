package app.pulse.android.mirror

import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import android.provider.Settings
import app.pulse.domain.model.Message
import app.pulse.protocol.EffectPayloadDto
import kotlinx.serialization.json.Json

/** Visual-only reveal; the message still uses ordinary text transport. */
@Composable
internal fun AnuxeveInteractiveMessage(id:String,content:String,magic:Boolean,color:Color,mine:Boolean){
    var revealed by remember(id,content){mutableStateOf(false)}
    val context=LocalContext.current
    val motion=remember(context){runCatching{Settings.Global.getFloat(context.contentResolver,Settings.Global.ANIMATOR_DURATION_SCALE,1f)>0f}.getOrDefault(false)}
    if (!magic) {
        AnuxeveExplosiveReveal(id, content, mine, motion, color)
        return
    }
    val gestures by MagicGestureDeviceSettings.observe()
    Column(verticalArrangement=Arrangement.spacedBy(8.dp)){
        if(!revealed){
            Column(Modifier.fillMaxWidth().border(1.dp,color.copy(alpha=.25f),RoundedCornerShape(12.dp))
                .clickable{revealed=true}.pointerInput(id){var distance=0f;detectHorizontalDragGestures(onDragStart={distance=0f},onDragEnd={if(kotlin.math.abs(distance)>36f)revealed=true}){change,delta->change.consume();distance+=delta}}
                .padding(12.dp)){
                Text("✧ Magic reveal",color=color,fontSize=14.sp)
                Text("Swipe or tap · visual only",color=color.copy(alpha=.8f),fontSize=11.sp)
            }
            if (gestures.shake) AnuxeveShakeReveal(id,content,color){revealed=true}
            if (gestures.blow) AnuxeveBlowReveal(id,content,color){revealed=true}
        }else{
            Text(content,color=color,fontSize=15.sp,lineHeight=20.sp)
            Text("Cover again",color=color,fontSize=12.sp,modifier=Modifier.clickable{revealed=false}.padding(vertical=8.dp))
        }
    }
}

internal fun interactiveMessageEffect(message: Message): String? {
    if (message.kind != Message.Kind.TEXT || message.isDeleted || message.viewOnce ||
        (message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) return null
    val raw = message.payload ?: return null
    return runCatching { Json.decodeFromString(EffectPayloadDto.serializer(), raw).effect }
        .getOrNull()?.takeIf { it == "magic" || it == "explosive" }
}
