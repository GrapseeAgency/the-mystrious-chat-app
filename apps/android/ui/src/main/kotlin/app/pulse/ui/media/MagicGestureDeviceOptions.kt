package app.pulse.ui.media

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

enum class MagicGestureSensitivity(val wire:String,val swipeDp:Int,val shakeG:Float){
    LIGHT("light",30,1.55f),STANDARD("standard",36,1.70f),FIRM("firm",52,1.90f);
    companion object{
        fun from(value:String?)=entries.firstOrNull{it.wire==value} ?: STANDARD
    }
}
data class MagicGestureDeviceOptions(val shake:Boolean,val blow:Boolean,val swipe:Boolean,val sensitivity:MagicGestureSensitivity)

object MagicGestureDeviceSettings {
    private const val PREFS = "anuxeve_magic_gestures"
    private const val SHAKE = "show_shake_reveal"
    private const val BLOW = "show_blow_reveal"
    private const val SWIPE = "swipe_reveal"
    private const val SENSITIVITY="sensitivity"

    private fun prefs(context: Context): SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    private fun read(store: SharedPreferences) =
        MagicGestureDeviceOptions(store.getBoolean(SHAKE,true),store.getBoolean(BLOW,true),store.getBoolean(SWIPE,true),
            MagicGestureSensitivity.from(store.getString(SENSITIVITY,null)))

    @Composable
    fun observe(): State<MagicGestureDeviceOptions> {
        val context = LocalContext.current
        val store = remember(context) { prefs(context) }
        val state = remember(store) { mutableStateOf(read(store)) }
        DisposableEffect(store) {
            val listener = SharedPreferences.OnSharedPreferenceChangeListener { _, key ->
                if (key == SHAKE || key == BLOW || key == SWIPE || key == SENSITIVITY || key == null) state.value = read(store)
            }
            store.registerOnSharedPreferenceChangeListener(listener)
            state.value = read(store)
            onDispose { store.unregisterOnSharedPreferenceChangeListener(listener) }
        }
        return state
    }

    fun setSensitivity(context:Context,value:MagicGestureSensitivity){
        prefs(context).edit().putString(SENSITIVITY,value.wire).apply()
    }

    fun setSwipe(context: Context, enabled: Boolean) {
        prefs(context).edit().putBoolean(SWIPE, enabled).apply()
    }

    fun setShake(context: Context, enabled: Boolean) {
        prefs(context).edit().putBoolean(SHAKE, enabled).apply()
    }

    fun setBlow(context: Context, enabled: Boolean) {
        prefs(context).edit().putBoolean(BLOW, enabled).apply()
    }
}
