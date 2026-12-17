package app.pulse.ui.media

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Handler
import android.os.Looper
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner

/** Called on the main thread. At most one armed Magic row owns either gesture. */
internal object MagicInputLease {
    private var stopOwner: (() -> Unit)? = null

    fun take(stop: () -> Unit) {
        val previous = stopOwner
        stopOwner = stop
        if (previous !== stop) previous?.invoke()
    }

    fun owns(stop: () -> Unit): Boolean = stopOwner === stop

    fun release(stop: () -> Unit) {
        if (owns(stop)) stopOwner = null
    }
}

@Composable
fun AnuxeveShakeReveal(messageId: String, content: String, color: Color, sensitivity: MagicGestureSensitivity,
                       reveal: () -> Unit, idleLabel: String = "Enable shake reveal",
                       reportProgress: ((Float?) -> Unit)? = null,
                        readerAllowsInput: (() -> Boolean)? = null) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    val manager = remember(context) { context.getSystemService(Context.SENSOR_SERVICE) as? SensorManager }
        ?: return
    val sensor = remember(manager) { manager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER) } ?: return
    val latestReveal by rememberUpdatedState(reveal)
    val report by rememberUpdatedState(reportProgress)
    val readerAllows by rememberUpdatedState(readerAllowsInput)
    fun readerCurrent() = readerAllows?.invoke() != false
    var armed by remember(messageId, content,sensitivity) { mutableStateOf(false) }
    var feedback by remember(messageId, content,sensitivity) { mutableStateOf<String?>(null) }

    LaunchedEffect(focused) { if (!focused && report != null) armed = false }
    if (armed) DisposableEffect(messageId, content, manager, sensor, lifecycle,sensitivity) {
        val handler = Handler(Looper.getMainLooper())
        val started = android.os.SystemClock.elapsedRealtimeNanos()
        var listening = false
        var firstTime = 0L
        var firstX = 0f
        var firstY = 0f
        var firstZ = 0f
        lateinit var stop: () -> Unit
        val timeout = Runnable {
            if (report != null && readerCurrent()) feedback = "No full shake detected. Try again or tap the cover."
            stop()
        }
        val listener = object : SensorEventListener {
            override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit

            override fun onSensorChanged(event: SensorEvent) {
                if (!readerCurrent()) { stop(); return }
                if (!listening || !armed || !MagicInputLease.owns(stop) || event.timestamp - started < 150_000_000L ||
                    (report != null && !window.isWindowFocused) ||
                    !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
                val x = event.values[0] / SensorManager.GRAVITY_EARTH
                val y = event.values[1] / SensorManager.GRAVITY_EARTH
                val z = event.values[2] / SensorManager.GRAVITY_EARTH
                val threshold=sensitivity.shakeG
                if (firstTime != 0L && event.timestamp - firstTime > 700_000_000L) {
                    firstTime = 0L
                    report?.invoke(0f)
                }
                if (x*x+y*y+z*z < threshold*threshold) return
                val gap = event.timestamp - firstTime
                if (firstTime == 0L || gap > 700_000_000L) {
                    firstTime = event.timestamp
                    firstX = x
                    firstY = y
                    firstZ = z
                    report?.invoke(.5f)
                } else if (gap >= 75_000_000L && firstX * x + firstY * y + firstZ * z <= -0.5f) {
                    val reporter = report
                    if (reporter == null) {
                        stop()
                        latestReveal()
                    } else {
                        reporter(1f)
                        latestReveal()
                        stop()
                    }
                }
            }
        }
        stop = {
            if (listening) {
                listening = false
                manager.unregisterListener(listener)
            }
            handler.removeCallbacks(timeout)
            MagicInputLease.release(stop)
            report?.invoke(null)
            armed = false
        }
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_DESTROY) stop()
        }
        if (readerCurrent() && (report == null || window.isWindowFocused) &&
            lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            MagicInputLease.take(stop)
            listening = manager.registerListener(listener, sensor, 25_000, handler)
            if (listening) {
                report?.invoke(0f)
                lifecycle.addObserver(observer)
                handler.postDelayed(timeout, 8_000L)
            } else stop()
        } else stop()
        onDispose {
            lifecycle.removeObserver(observer)
            stop()
        }
    }

    Text(if (armed) "Shake now · Cancel" else idleLabel, color = color, fontSize = 12.sp,
        modifier = Modifier.clickable(enabled = (report == null || focused) && readerCurrent(), role = Role.Button) {
            if (readerCurrent()) { feedback = null; armed = !armed }
        }.padding(vertical = 16.dp))
    feedback?.let { Text(it, color = color, fontSize = 11.sp) }
}
