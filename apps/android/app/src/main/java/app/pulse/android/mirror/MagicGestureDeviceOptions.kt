package app.pulse.android.mirror

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

internal data class MagicGestureDeviceOptions(val shake: Boolean, val blow: Boolean)

internal object MagicGestureDeviceSettings {
    private const val PREFS = "anuxeve_magic_gestures"
    private const val SHAKE = "show_shake_reveal"
    private const val BLOW = "show_blow_reveal"

    private fun prefs(context: Context): SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    private fun read(store: SharedPreferences) =
        MagicGestureDeviceOptions(store.getBoolean(SHAKE, true), store.getBoolean(BLOW, true))

    @Composable
    fun observe(): State<MagicGestureDeviceOptions> {
        val context = LocalContext.current
        val store = remember(context) { prefs(context) }
        val state = remember(store) { mutableStateOf(read(store)) }
        DisposableEffect(store) {
            val listener = SharedPreferences.OnSharedPreferenceChangeListener { _, key ->
                if (key == SHAKE || key == BLOW || key == null) state.value = read(store)
            }
            store.registerOnSharedPreferenceChangeListener(listener)
            state.value = read(store)
            onDispose { store.unregisterOnSharedPreferenceChangeListener(listener) }
        }
        return state
    }

    fun setShake(context: Context, enabled: Boolean) {
        prefs(context).edit().putBoolean(SHAKE, enabled).apply()
    }

    fun setBlow(context: Context, enabled: Boolean) {
        prefs(context).edit().putBoolean(BLOW, enabled).apply()
    }
}
