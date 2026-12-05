package app.pulse.ui

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.State
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

enum class DockIconStyle(val value: String, val label: String) {
    CLASSIC("classic", "Classic"), OUTLINE("outline", "Outline"), SOLID("solid", "Solid");

    companion object {
        fun from(value: String?) = entries.firstOrNull { it.value == value } ?: CLASSIC
    }
}

object DockIconSettings {
    private const val PREFS = "pulse.device.appearance"
    private const val KEY = "navigation_icon_style"

    private fun store(context: Context) = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun choose(context: Context, value: DockIconStyle) {
        store(context).edit().putString(KEY, value.value).apply()
    }

    @Composable
    fun observe(): State<DockIconStyle> {
        val context = LocalContext.current
        val prefs = remember(context) { store(context) }
        val state = remember(prefs) { mutableStateOf(DockIconStyle.from(prefs.getString(KEY, null))) }
        DisposableEffect(prefs) {
            val listener = SharedPreferences.OnSharedPreferenceChangeListener { _, key ->
                if (key == KEY || key == null) state.value = DockIconStyle.from(prefs.getString(KEY, null))
            }
            prefs.registerOnSharedPreferenceChangeListener(listener)
            state.value = DockIconStyle.from(prefs.getString(KEY, null))
            onDispose { prefs.unregisterOnSharedPreferenceChangeListener(listener) }
        }
        return state
    }
}
