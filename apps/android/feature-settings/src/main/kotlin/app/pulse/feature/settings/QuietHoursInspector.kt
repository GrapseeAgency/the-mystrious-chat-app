package app.pulse.feature.settings

import android.app.TimePickerDialog
import android.content.Context
import android.text.format.DateFormat
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.protocol.PulseWave8Logic
import java.util.Calendar
import java.util.Locale
import java.util.TimeZone

private val clockText = Regex("(?:[01]?[0-9]|2[0-3]):[0-5][0-9]")

private fun localMinute(): Int = Calendar.getInstance().let { it.get(Calendar.HOUR_OF_DAY) * 60 + it.get(Calendar.MINUTE) }
private fun wireMinute(minute: Int) = String.format(Locale.ROOT, "%02d:%02d", minute / 60, minute % 60)

// A recurring wall time, not today's instant: even a minute skipped by today's DST is selectable.
private fun formattedMinute(context: Context, minute: Int): String {
    val utc = TimeZone.getTimeZone("UTC")
    val face = Calendar.getInstance(utc).apply { clear(); set(2001, Calendar.JANUARY, 1, minute / 60, minute % 60) }
    return DateFormat.getTimeFormat(context).apply { timeZone = utc }.format(face.time)
}

@Composable
internal fun QuietHoursClockEditor(label: String, value: String, modifier: Modifier = Modifier, onChange: (String) -> Unit) {
    ClockButton(label, PulseWave8Logic.minutesOf(value), value, modifier) { onChange(wireMinute(it)) }
}

@Composable
private fun ClockButton(label: String, minute: Int, revision: String, modifier: Modifier = Modifier, select: (Int) -> Unit) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val latestSelect by rememberUpdatedState(select)
    val latestRevision by rememberUpdatedState(revision)
    var dialog by remember(context, lifecycle) { mutableStateOf<TimePickerDialog?>(null) }
    DisposableEffect(context, lifecycle, revision) {
        fun close() { val active = dialog; dialog = null; active?.dismiss() }
        val observer = LifecycleEventObserver { _, e ->
            if (e == Lifecycle.Event.ON_PAUSE || e == Lifecycle.Event.ON_STOP) close()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); close() }
    }
    OutlinedButton(onClick = {
        if (dialog != null || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@OutlinedButton
        lateinit var picker: TimePickerDialog
        picker = TimePickerDialog(context, { _, hour, m ->
            if (dialog === picker && latestRevision == revision && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                hour in 0..23 && m in 0..59) {
                latestSelect(hour * 60 + m)
            }
        }, minute / 60, minute % 60, DateFormat.is24HourFormat(context))
        picker.setTitle(label)
        picker.setOnDismissListener { if (dialog === picker) dialog = null }
        dialog = picker
        picker.show()
    }, modifier = modifier.heightIn(min = 48.dp)) {
        Text(stringResource(R.string.quiet_clock_value, label, formattedMinute(context, minute)))
    }
}

/** This exposes no setting setter or alert hook. Its chosen minute exists only while this panel is open. */
@Composable
fun QuietHoursInspector(enabled: Boolean, start: String, end: String, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var sample by remember(lifecycle, enabled, start, end) { mutableStateOf<Int?>(null) }
    DisposableEffect(lifecycle, enabled, start, end) {
        val observer = LifecycleEventObserver { _, e ->
            if (e == Lifecycle.Event.ON_PAUSE || e == Lifecycle.Event.ON_STOP) sample = null
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    val from = PulseWave8Logic.minutesOf(start)
    val until = PulseWave8Logic.minutesOf(end)
    val written = stringResource(R.string.quiet_saved_range, formattedMinute(context, from), formattedMinute(context, until))
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(3.dp)) {
        if (!clockText.matches(start) || !clockText.matches(end)) {
            Text(stringResource(R.string.quiet_invalid_saved, formattedMinute(context, from), formattedMinute(context, until)), style = MaterialTheme.typography.bodySmall)
        } else if (from == until) {
            Text(stringResource(R.string.quiet_empty_window), style = MaterialTheme.typography.bodySmall)
        }
        val mark = sample
        if (mark == null) {
            TextButton(onClick = { if (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) sample = localMinute() }) {
                Text(stringResource(R.string.quiet_check_time))
            }
        } else {
            Text(written, style = MaterialTheme.typography.titleSmall)
            Text(stringResource(if (enabled) R.string.quiet_silent_check else R.string.quiet_disabled_check),
                style = MaterialTheme.typography.bodySmall)
            val inside = PulseWave8Logic.isQuietHoursNow(true, start, end, mark)
            QuietDayRail(from, until, mark)
            ClockButton(stringResource(R.string.quiet_sample_clock), mark, "$enabled/$start/$end/$mark") { if (sample != null) sample = it }
            Text(stringResource(if (inside) R.string.quiet_inside else R.string.quiet_outside, formattedMinute(context, mark)),
                style = MaterialTheme.typography.bodyMedium, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TextButton(onClick = { if (sample != null && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) sample = from }, modifier = Modifier.weight(1f)) {
                    Text(stringResource(R.string.quiet_at_start))
                }
                TextButton(onClick = { if (sample != null && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) sample = until }, modifier = Modifier.weight(1f)) {
                    Text(stringResource(R.string.quiet_at_end))
                }
            }
            TextButton(onClick = { sample = null }) { Text(stringResource(R.string.quiet_close_check)) }
        }
    }
}

/** Width represents a whole clock day, not elapsed hours on a particular date. No gesture or playback is attached. */
@Composable
private fun QuietDayRail(start: Int, end: Int, minute: Int) {
    val ink = MaterialTheme.colorScheme.onSurface
    val tint = MaterialTheme.colorScheme.primary
    Canvas(Modifier.fillMaxWidth().height(24.dp)) {
        val pad = 5.dp.toPx()
        val rtl = layoutDirection == androidx.compose.ui.unit.LayoutDirection.Rtl
        fun x(m: Int): Float {
            val t = m / 1440f
            return pad + (if (rtl) 1f - t else t) * (size.width - 2 * pad).coerceAtLeast(0f)
        }
        val y = size.height * .54f
        drawLine(ink.copy(alpha = .45f), Offset(x(0), y), Offset(x(1440), y), 1.dp.toPx())
        for (h in 0..24 step 6) {
            drawLine(ink.copy(alpha = .65f), Offset(x(h*60), y-3.dp.toPx()), Offset(x(h*60), y+3.dp.toPx()), 1.dp.toPx())
        }
        fun band(a: Int, b: Int) { if (a < b) drawLine(tint, Offset(x(a), y), Offset(x(b), y), 4.dp.toPx()) }
        if (start < end) band(start, end) else if (start > end) { band(start,1440); band(0,end) }
        drawLine(ink, Offset(x(minute), y-8.dp.toPx()), Offset(x(minute), y+8.dp.toPx()), 2.dp.toPx())
    }
}
