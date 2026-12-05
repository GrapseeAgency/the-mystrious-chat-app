package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveSecurityReceipt
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.first

@Composable
internal fun AnuxeveSecurityPanel(repository: PulseRepository, owner: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundAccountSecurity() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val phase by lifecycle.currentStateFlow.collectAsState()
    var data by remember(bound, epoch) { mutableStateOf<AnuxeveSecurityReceipt?>(null) }
    var busy by remember(bound, epoch) { mutableStateOf(false) }
    var confirming by remember(bound, epoch) { mutableStateOf<AnuxeveSecurityReceipt?>(null) }
    var notice by remember(bound, epoch) { mutableStateOf<String?>(null) }
    var foregroundStamp by remember(bound, epoch) { mutableStateOf(0L) }
    fun current() = epoch != null && bound.attachmentSessionKey() == epoch && bound.viewerId == owner
    fun active() = current() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    suspend fun request(reviewed: AnuxeveSecurityReceipt? = null) {
        if (!active() || busy || (reviewed != null &&
                (reviewed != data || reviewed.reviewVersion != 1 || reviewed.review == null || reviewed.otherSessions <= 0))) return
        val stamp = foregroundStamp
        busy = true
        notice = null
        try {
            val result = bound.anuxeveSecurity(revoke = reviewed != null, review = reviewed?.review)
            currentCoroutineContext().ensureActive()
            if (!active() || foregroundStamp != stamp) return
            val receipt = result.getOrNull()?.takeIf { reviewed == null || it.revoked == reviewed.otherSessions }
            data = receipt
            notice = if (receipt == null) {
                val reason = result.exceptionOrNull()?.message.orEmpty()
                if (reason.contains("sessions changed", ignoreCase = true)) {
                    "Other sessions changed. Refresh and review before revoking."
                } else "Session state not confirmed. Refresh to retry."
            } else if (reviewed != null) "Other credentials revoked." else null
        } finally {
            if (current()) busy = false
        }
    }

    LaunchedEffect(bound, epoch, lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            snapshotFlow { busy }.first { !it }
            if (data == null) request()
        }
    }
    DisposableEffect(lifecycle, bound, epoch) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++; confirming = null; data = null; notice = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); confirming = null }
    }
    if (!current() || !phase.isAtLeast(Lifecycle.State.RESUMED)) return
    val shape = RoundedCornerShape(16.dp)
    Column(modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape)
        .padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Account security", color = BotanicalChrome.text, style = MaterialTheme.typography.titleMedium)
        if (busy) {
            LinearProgressIndicator(Modifier.fillMaxWidth(), color = BotanicalChrome.accent, trackColor = BotanicalChrome.field)
            Text("Updating session status…", color = BotanicalChrome.muted)
        } else Text(data?.let { "${it.otherSessions} other sign-in credentials" } ?: "Session count unavailable",
            color = BotanicalChrome.muted)
        Text("Counts sign-in credentials, not unique devices. This device stays signed in.",
            color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
        OutlinedButton(onClick = { scope.launch { request() } }, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
            Text("Refresh")
        }
        val snapshot = data
        if (snapshot != null && snapshot.otherSessions > 0 && snapshot.reviewVersion == 1 && snapshot.review != null) {
            OutlinedButton(onClick = { confirming = snapshot }, enabled = !busy,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error)) {
                Text("Revoke other sessions")
            }
        }
        if (snapshot != null && snapshot.otherSessions > 0 && (snapshot.reviewVersion != 1 || snapshot.review == null)) {
            Text("Reviewed revocation is unavailable on this server.", color = BotanicalChrome.muted)
        }
        notice?.let { Text(it, color = BotanicalChrome.muted) }
    }
    confirming?.let { snapshot ->
        AlertDialog(
            onDismissRequest = { confirming = null },
            title = { Text("Revoke other sessions?") },
            text = {
                Text("Revoke the ${snapshot.otherSessions} reviewed sign-ins. If the list changes, nothing will be revoked.")
            },
            confirmButton = {
                TextButton(onClick = {
                    confirming = null
                    scope.launch { request(snapshot) }
                }) { Text("Revoke", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = { confirming = null }) { Text("Cancel") } },
        )
    }
}
