package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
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
import app.pulse.protocol.AnuxeveSignIn
import app.pulse.protocol.AnuxeveSignIns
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
        ReviewedSignIns(bound, epoch, data?.review, current = ::active, onChanged = { scope.launch { request() } })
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


/** The old bulk action remains separate. No row can grant authority to revoke
 * any other credential or the credential reviewing this page. */
@Composable
private fun ReviewedSignIns(account: PulseRepository, sessionEpoch: String?, bulkReview: String?,
    current: () -> Boolean, onChanged: () -> Unit) {
    val jobs = rememberCoroutineScope()
    var open by remember(account, sessionEpoch) { mutableStateOf(false) }
    var page by remember(account, sessionEpoch) { mutableStateOf<AnuxeveSignIns?>(null) }
    var cursor by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    var previous by remember(account, sessionEpoch) { mutableStateOf(emptyList<String?>()) }
    var revision by remember(account, sessionEpoch) { mutableStateOf(0) }
    var loading by remember(account, sessionEpoch) { mutableStateOf(false) }
    var revoking by remember(account, sessionEpoch) { mutableStateOf(false) }
    var selection by remember(account, sessionEpoch) { mutableStateOf<AnuxeveSignIn?>(null) }
    var notice by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    var error by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    val ready = !loading && !revoking

    fun firstPage() {
        cursor = null; previous = emptyList(); page = null; selection = null; revision++
    }

    LaunchedEffect(account, sessionEpoch, open, cursor, revision, bulkReview, revoking) {
        if (!open || !current() || revoking) return@LaunchedEffect
        val requested = cursor
        loading = true
        error = null
        try {
            val result = account.anuxeveSignIns(requested)
            currentCoroutineContext().ensureActive()
            if (!open || !current() || requested != cursor) return@LaunchedEffect
            page = result.getOrNull()
            if (page == null) error = "Sign-ins couldn't be confirmed. Refresh to retry."
            val target = selection
            if (target != null && page?.sessions?.contains(target) != true) selection = null
        } finally {
            loading = false
        }
    }

    OutlinedButton(onClick = {
        open = !open
        if (!open) { firstPage(); notice = null; error = null }
    }, enabled = !revoking, modifier = Modifier.fillMaxWidth()) {
        Text(if (open) "Hide individual sign-ins" else "Review individual sign-ins")
    }
    if (open) {
        if (loading) Text("Loading sign-ins…", color = BotanicalChrome.muted)
        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            TextButton(onClick = { revision++ }, enabled = ready) { Text("Refresh sign-ins") }
            if (cursor != null) TextButton(onClick = { firstPage() }, enabled = ready) { Text("Back to first page") }
        }
        notice?.let { Text(it, color = BotanicalChrome.muted) }
        page?.let { signed ->
            Text("The app reports its platform. This doesn’t identify a specific device.",
                color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            if (signed.sessions.none { !it.current } && cursor == null) {
                Text("No other active sign-ins.", color = BotanicalChrome.muted)
            }
            for (slot in signed.sessions) {
                val title = when {
                    slot.current -> "Current sign-in"
                    slot.platform == "android" -> "Android sign-in"
                    slot.platform == "ios" -> "iOS sign-in"
                    else -> "Other sign-in"
                }
                Text(title, color = BotanicalChrome.text, style = MaterialTheme.typography.titleSmall)
                val platform = if (slot.current) when (slot.platform) {
                    "android" -> " · Android"
                    "ios" -> " · iOS"
                    else -> ""
                } else ""
                Text("Signed in ${signInDate(slot.openedAt)}$platform", color = BotanicalChrome.muted,
                    style = MaterialTheme.typography.bodySmall)
                if (!slot.current) {
                    TextButton(onClick = { selection = slot }, enabled = ready) { Text("Review revocation") }
                }
            }
            if (previous.isNotEmpty() || signed.nextCursor != null) Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                if (previous.isNotEmpty()) TextButton(onClick = {
                    selection = null; page = null; cursor = previous.last(); previous = previous.dropLast(1)
                }, enabled = ready) { Text("Previous") }
                signed.nextCursor?.let { next ->
                    TextButton(onClick = {
                        selection = null; page = null; previous = (previous + listOf(cursor)).takeLast(100); cursor = next
                    }, enabled = ready) { Text("Next") }
                }
            }
        }
    }
    selection?.let { reviewed ->
        AlertDialog(onDismissRequest = { selection = null },
            title = { Text("Revoke this sign-in?") },
            text = { Text("This signs out only the reviewed credential created ${signInDate(reviewed.openedAt)}. Your current sign-in stays active.") },
            confirmButton = {
                TextButton(enabled = ready, onClick = {
                    if (!open || !current() || page?.sessions?.contains(reviewed) != true) { selection = null; return@TextButton }
                    selection = null; revoking = true; notice = null; error = null
                    jobs.launch {
                        try {
                            if (!current()) return@launch
                            val result = account.revokeReviewedSignIn(reviewed).getOrNull()
                            currentCoroutineContext().ensureActive()
                            if (!current() || !open) return@launch
                            when (result?.state) {
                                "revoked" -> { notice = "That sign-in is no longer active."; firstPage(); onChanged() }
                                "expired" -> { notice = "That sign-in had already expired."; firstPage(); onChanged() }
                                else -> {
                                    page = null
                                    notice = "The sign-out wasn't confirmed. Review its current status before retrying."
                                }
                            }
                        } finally { revoking = false }
                    }
                }) { Text("Revoke this sign-in", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = { selection = null }) { Text("Cancel") } },
        )
    }
}

private fun signInDate(value: String): String =
    runCatching { java.time.format.DateTimeFormatter.ofLocalizedDateTime(java.time.format.FormatStyle.MEDIUM)
        .withZone(java.time.ZoneId.systemDefault()).format(java.time.Instant.parse(value)) }.getOrDefault("at an unavailable time")
