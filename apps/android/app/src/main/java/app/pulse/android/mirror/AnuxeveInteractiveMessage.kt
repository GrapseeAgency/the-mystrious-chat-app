package app.pulse.android.mirror

import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import android.provider.Settings

/** Visual-only reveal; the message still uses ordinary text transport. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun AnuxeveInteractiveMessage(id:String,content:String,magic:Boolean,color:Color){
    var revealed by remember(id,content){mutableStateOf(false)}
    var scattered by remember(id,content){mutableStateOf(false)}
    val context=LocalContext.current
    val motion=remember(context){runCatching{Settings.Global.getFloat(context.contentResolver,Settings.Global.ANIMATOR_DURATION_SCALE,1f)>0f}.getOrDefault(false)}
    Column(verticalArrangement=Arrangement.spacedBy(8.dp)){
        if(magic&&!revealed){
            Column(Modifier.fillMaxWidth().border(1.dp,color.copy(alpha=.25f),RoundedCornerShape(12.dp))
                .clickable{revealed=true}.pointerInput(id){var distance=0f;detectHorizontalDragGestures(onDragStart={distance=0f},onDragEnd={if(kotlin.math.abs(distance)>36f)revealed=true}){change,delta->change.consume();distance+=delta}}
                .padding(12.dp)){
                Text("✧ Magic reveal",color=color,fontSize=14.sp)
                Text("Swipe or tap · visual only",color=color.copy(alpha=.8f),fontSize=11.sp)
            }
            AnuxeveShakeReveal(id,content,color){revealed=true}
        }else{
            Text(content,color=color,fontSize=15.sp,lineHeight=20.sp)
            if(magic){
                Text("Cover again",color=color,fontSize=12.sp,modifier=Modifier.clickable{revealed=false}.padding(vertical=8.dp))
            }else{
                if(scattered){
                    val pieces=remember(content){content.codePoints().filter{!Character.isWhitespace(it)}.limit(36).toArray().map{String(Character.toChars(it))}}
                    FlowRow(Modifier.fillMaxWidth().clipToBounds().padding(8.dp).clearAndSetSemantics{},horizontalArrangement=Arrangement.spacedBy(4.dp),verticalArrangement=Arrangement.spacedBy(4.dp)){
                        pieces.forEachIndexed{index,letter->
                            key(index){
                                var x by remember {mutableFloatStateOf(0f)}
                                var y by remember {mutableFloatStateOf(0f)}
                                Box(Modifier.size(26.dp).graphicsLayer{translationX=x;translationY=y;rotationZ=if(motion)((index*11)%25-12).toFloat() else 0f}
                                    .border(1.dp,color.copy(alpha=.25f),RoundedCornerShape(5.dp))
                                    .pointerInput(motion){if(motion)detectDragGestures{change,amount->change.consume();x=(x+amount.x).coerceIn(-18f,18f);y=(y+amount.y).coerceIn(-15f,15f)}},
                                    contentAlignment=Alignment.Center){Text(letter,color=color,fontSize=14.sp)}
                            }
                        }
                    }
                }
                Text(if(scattered)"Restore letters" else "Scatter letters",color=color,fontSize=12.sp,modifier=Modifier.clickable{scattered=!scattered}.padding(vertical=8.dp))
            }
        }
    }
}
