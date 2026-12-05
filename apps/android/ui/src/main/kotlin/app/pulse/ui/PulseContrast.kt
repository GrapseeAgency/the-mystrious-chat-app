package app.pulse.ui

import android.app.UiModeManager
import android.content.Context
import android.os.Build
import androidx.annotation.RequiresApi
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext

val LocalPulseHighContrast=staticCompositionLocalOf{false}
val LocalPulseSystemHighContrast=staticCompositionLocalOf{false}

@Composable
internal fun rememberPulseSystemHighContrast():Boolean =
    if(Build.VERSION.SDK_INT>=34)SystemContrast34() else false

@RequiresApi(34)
@Composable
private fun SystemContrast34():Boolean{
    val context=LocalContext.current
    val manager=remember(context){context.getSystemService(Context.UI_MODE_SERVICE) as? UiModeManager}
    var enabled by remember(manager){mutableStateOf(runCatching{(manager?.contrast ?: 0f)>0f}.getOrDefault(false))}
    DisposableEffect(manager,context){
        val listener=UiModeManager.ContrastChangeListener{value->enabled=value>0f}
        val registered=runCatching{manager?.addContrastChangeListener(context.mainExecutor,listener)}.isSuccess
        enabled=runCatching{(manager?.contrast ?: 0f)>0f}.getOrDefault(false)
        onDispose{if(registered)runCatching{manager?.removeContrastChangeListener(listener)}}
    }
    return enabled
}
