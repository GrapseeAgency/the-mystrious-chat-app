package app.pulse.ui

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.TextUnit
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle

/** The only animation source is the current server-confirmed profile receipt. */
@Composable
fun ScopedPremiumHandle(text: String, color: Color, highlight: Color, size: TextUnit, weight: FontWeight,
    enabled: Boolean, fontFamily: FontFamily? = null){
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val state by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val reduced=app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle=app.pulse.ui.LocalPulseGentleMotion.current
    val lighting=remember(text){Animatable(0f)}
    var played by remember(text){mutableStateOf(false)}
    LaunchedEffect(text,state,enabled,reduced){
        if(!enabled)played=false
        if(!enabled||reduced||!state.isAtLeast(Lifecycle.State.RESUMED)){
            lighting.snapTo(0f);return@LaunchedEffect
        }
        if(played){lighting.snapTo(0f);return@LaunchedEffect}
        played=true
        lighting.snapTo(0f)
        lighting.animateTo(0.52f,tween(300,easing=FastOutSlowInEasing))
        lighting.animateTo(0f,tween(700,easing=FastOutSlowInEasing))
    }
    val base=if(enabled&&!reduced&&state.isAtLeast(Lifecycle.State.RESUMED))lighting.value*(if(gentle)0.45f else 1f) else 0f
    Text(text,color=androidx.compose.ui.graphics.lerp(color, highlight, base),
        fontSize=size,fontWeight=weight,fontFamily=fontFamily,maxLines=1,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
}
