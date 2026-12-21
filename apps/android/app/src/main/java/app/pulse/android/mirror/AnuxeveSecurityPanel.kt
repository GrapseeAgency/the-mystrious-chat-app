package app.pulse.android.mirror

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.widthIn
import androidx.compose.material3.AlertDialogDefaults
import androidx.compose.material3.BasicAlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.ProvideTextStyle
import androidx.compose.material3.Surface
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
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
import androidx.compose.material3.OutlinedTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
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
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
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
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.first

private const val SECURITY_REVIEW_MS = 30_000L
private fun securityClock() = android.os.SystemClock.elapsedRealtime()

@Composable
internal fun AnuxeveSecurityPanel(repository: PulseRepository, owner: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundAccountSecurity() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val phase by lifecycle.currentStateFlow.collectAsState()
    var data by remember(bound, epoch) { mutableStateOf<AnuxeveSecurityReceipt?>(null) }
    var bulkUntil by remember(bound, epoch) { mutableStateOf(0L) }
    var busy by remember(bound, epoch) { mutableStateOf(false) }
    var confirming by remember(bound, epoch) { mutableStateOf<AnuxeveSecurityReceipt?>(null) }
    var notice by remember(bound, epoch) { mutableStateOf<String?>(null) }
    var foregroundStamp by remember(bound, epoch) { mutableStateOf(0L) }
    var pendingPasswordChange by remember(bound, epoch) { mutableStateOf<String?>(null) }
    fun current() = epoch != null && bound.attachmentSessionKey() == epoch && bound.viewerId == owner
    fun active() = current() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    suspend fun request(reviewed: AnuxeveSecurityReceipt? = null) {
        if (!active() || busy || (reviewed != null &&
                (reviewed != data || securityClock() >= bulkUntil || reviewed.reviewVersion != 1 ||
                    reviewed.review == null || reviewed.otherSessions <= 0))) return
        val stamp = foregroundStamp
        val expires = securityClock() + SECURITY_REVIEW_MS
        busy = true
        notice = null
        try {
            val result = bound.anuxeveSecurity(revoke = reviewed != null, review = reviewed?.review)
            currentCoroutineContext().ensureActive()
            if (!active() || foregroundStamp != stamp) return
            val receipt = result.getOrNull()?.takeIf { reviewed == null || it.revoked == reviewed.otherSessions }
            val fresh = receipt != null && securityClock() < expires
            data = receipt.takeIf { fresh }
            bulkUntil = if (fresh) expires else 0L
            notice = if (receipt == null) {
                val reason = result.exceptionOrNull()?.message.orEmpty()
                if (reason.contains("sessions changed", ignoreCase = true)) {
                    "Other sessions changed. Refresh and review before revoking."
                } else "Session state not confirmed. Refresh to retry."
            } else if (reviewed != null) "Other sign-ins revoked."
            else if (!fresh) "Session review expired. Refresh to see the current count." else null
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
    LaunchedEffect(bulkUntil, busy) {
        val expiry = bulkUntil
        if (expiry == 0L || busy) return@LaunchedEffect
        delay((expiry - securityClock()).coerceAtLeast(0L))
        if (bulkUntil == expiry && active()) {
            data = null; confirming = null; bulkUntil = 0L
            notice = "Session review expired. Refresh to see the current count."
        }
    }
    DisposableEffect(lifecycle, bound, epoch) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++; confirming = null; data = null; bulkUntil = 0L; notice = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); confirming = null }
    }
    if (!current() || !phase.isAtLeast(Lifecycle.State.RESUMED)) return
    val shape = RoundedCornerShape(authoredChromeDp(16f))
    Column(modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape)
        .padding(authoredChromeDp(12f)), verticalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
        Text("Account security", color = BotanicalChrome.text, style = authoredChromeTextStyle(MaterialTheme.typography.titleMedium),
            modifier = Modifier.semantics { heading() }, maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis)
        if (busy) {
            LinearProgressIndicator(Modifier.fillMaxWidth(), color = BotanicalChrome.accent, trackColor = BotanicalChrome.field)
            Text("Updating session status…", color = BotanicalChrome.muted)
        } else Text(data?.takeIf { securityClock() < bulkUntil }?.let {
            when (it.otherSessions) {
                0 -> "No other sign-ins"
                1 -> "1 other sign-in"
                else -> "${it.otherSessions} other sign-ins"
            }
        } ?: "Session count unavailable",
            color = BotanicalChrome.muted)
        Text("Counts sign-in credentials, not unique devices. This device stays signed in.",
            color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
        OutlinedButton(onClick = { scope.launch { request() } }, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
            Text("Refresh")
        }
        val snapshot = data?.takeIf { securityClock() < bulkUntil }
        if (snapshot != null && snapshot.otherSessions > 0 && snapshot.reviewVersion == 1 && snapshot.review != null) {
            OutlinedButton(onClick = { if (active() && securityClock() < bulkUntil) confirming = snapshot }, enabled = !busy,
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error)) {
                Text("Revoke other sessions")
            }
        }
        if (snapshot != null && snapshot.otherSessions > 0 && (snapshot.reviewVersion != 1 || snapshot.review == null)) {
            Text("Reviewed revocation is unavailable on this server.", color = BotanicalChrome.muted)
        }
        notice?.let { Text(it, color = BotanicalChrome.muted,
            modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
        ReviewedSignIns(bound, epoch, snapshot?.review, current = ::active, onChanged = { scope.launch { request() } })
        NativeDeletionRequestPanel(bound, epoch, current = ::active)
        NativePasswordChangePanel(bound, epoch, pendingPasswordChange, { pendingPasswordChange = it },
            current = ::active, onChanged = { scope.launch { request() } })
    }
    confirming?.takeIf { securityClock() < bulkUntil }?.let { snapshot ->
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


@Composable
private fun NativePasswordChangePanel(
    account: PulseRepository, epoch: String?, pending: String?, setPending: (String?) -> Unit,
    current: () -> Boolean, onChanged: () -> Unit,
) {
    val jobs = rememberCoroutineScope()
    var available by remember(account, epoch) { mutableStateOf<Boolean?>(null) }
    var loading by remember(account, epoch) { mutableStateOf(false) }
    var open by remember(account, epoch) { mutableStateOf(false) }
    var request by remember(account, epoch) { mutableStateOf(0) }
    var currentPassword by remember(account, epoch) { mutableStateOf("") }
    var nextPassword by remember(account, epoch) { mutableStateOf("") }
    var repeatedPassword by remember(account, epoch) { mutableStateOf("") }
    var notice by remember(account, epoch) { mutableStateOf<String?>(null) }
    fun clearFields() { currentPassword = ""; nextPassword = ""; repeatedPassword = "" }
    fun confirmChanged(result: app.pulse.protocol.AnuxevePasswordChangeReceipt) {
        setPending(null)
        open = false
        val count = result.revokedOtherSessions ?: 0L
        notice = if (count > 0) "Password changed. Other sign-ins were revoked."
            else "Password changed. This sign-in stays active."
        onChanged()
    }

    LaunchedEffect(account, epoch, request) {
        if (!current()) return@LaunchedEffect
        val memento = account.pendingPasswordChangeOperation()
        val status = account.anuxevePasswordChangeState().getOrNull()
        currentCoroutineContext().ensureActive()
        if (!current()) return@LaunchedEffect
        if (memento.isSuccess) setPending(memento.getOrNull())
        available = memento.isSuccess && status?.state == "available"
    }

    Text("Password", style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text)
    if (available == null) Text("Checking password options…", color = BotanicalChrome.muted)
    if (available == false) {
        Text("Password changes are unavailable on this gateway.", color = BotanicalChrome.muted)
        TextButton(onClick = { available = null; request++ }) { Text("Refresh password options") }
    }
    if (available == true && pending != null) {
        Text("This password change may have reached the server.", color = BotanicalChrome.muted)
        TextButton(onClick = {
            if (!current() || loading) return@TextButton
            loading = true
            jobs.launch {
                try {
                    val proof = account.anuxevePasswordChangeState(pending).getOrNull()
                    currentCoroutineContext().ensureActive()
                    if (current()) {
                        if (proof?.state == "changed") confirmChanged(proof)
                        else notice = "Not confirmed yet. Nothing was resent."
                    }
                } finally { loading = false }
            }
        }, enabled = !loading) { Text("Check password change") }
        TextButton(onClick = {
            if (!current() || loading) return@TextButton
            loading = true
            jobs.launch {
                try {
                    val forgotten = account.forgetPasswordChangeObservation(pending)
                    if (current()) {
                        if (forgotten.isSuccess) { setPending(null); notice = null; clearFields() }
                        else notice = "Couldn’t clear this observation. Check again."
                    }
                } finally { loading = false }
            }
        }, enabled = !loading) { Text("Stop checking") }
    } else if (available == true && !open) {
        OutlinedButton(onClick = { if (current()) { open = true; notice = null } }, enabled = !loading,
            modifier = Modifier.fillMaxWidth()) { Text("Change password") }
    } else if (available == true) {
        Text("Changing your password signs out your other sessions. This sign-in stays active.",
            color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
        val fields = listOf("Current password" to currentPassword, "New password" to nextPassword,
            "Confirm new password" to repeatedPassword)
        fields.forEachIndexed { index, field ->
            OutlinedTextField(field.second, onValueChange = {
                if (it.length <= 256) when (index) {
                    0 -> currentPassword = it
                    1 -> nextPassword = it
                    else -> repeatedPassword = it
                }
            }, label = { Text(field.first) }, modifier = Modifier.fillMaxWidth(),
                singleLine = true, visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), enabled = !loading)
        }
        Text("Use at least 15 characters.", color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
        val canSubmit = currentPassword.isNotEmpty() && nextPassword != currentPassword &&
            nextPassword == repeatedPassword && Character.codePointCount(nextPassword, 0, nextPassword.length) >= 15 &&
            nextPassword.toByteArray(Charsets.UTF_8).size <= 256
        SecurityControlBand(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
            TextButton(onClick = { clearFields(); open = false }, enabled = !loading) { SecurityActionLabel("Cancel") }
            TextButton(onClick = {
                if (!current() || !canSubmit || loading) return@TextButton
                val old = currentPassword
                val replacement = nextPassword
                val operation = java.util.UUID.randomUUID().toString()
                clearFields()
                setPending(operation)
                notice = null
                loading = true
                jobs.launch {
                    try {
                        val result = account.anuxeveChangePassword(old, replacement, operation)
                        currentCoroutineContext().ensureActive()
                        if (!current()) return@launch
                        val accepted = result.getOrNull()
                        if (accepted?.state == "changed") confirmChanged(accepted)
                        else {
                            val refusal = result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException
                            if ((refusal?.status ?: 0) in setOf(400, 401, 403, 404, 429)) {
                                setPending(null)
                                notice = when (refusal?.status) {
                                    403 -> "The current password wasn’t accepted."
                                    429 -> "Too many attempts. Try again later."
                                    else -> "Password change was refused."
                                }
                            } else notice = "Password change not confirmed. Check its status before starting another."
                        }
                    } finally { loading = false }
                }
            }, enabled = canSubmit && !loading) { SecurityActionLabel("Change password and sign out others") }
        }
    }
    notice?.let { Text(it, color = BotanicalChrome.muted) }
}

/** The old bulk action remains separate. No row can grant authority to revoke
 * any other credential or the credential reviewing this page. */
@Composable
private fun ReviewedSignIns(account: PulseRepository, sessionEpoch: String?, bulkReview: String?,
    current: () -> Boolean, onChanged: () -> Unit) {
    val jobs = rememberCoroutineScope()
    var open by remember(account, sessionEpoch) { mutableStateOf(false) }
    var page by remember(account, sessionEpoch) { mutableStateOf<AnuxeveSignIns?>(null) }
    var pageUntil by remember(account, sessionEpoch) { mutableStateOf(0L) }
    var cursor by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    var previous by remember(account, sessionEpoch) { mutableStateOf(emptyList<String?>()) }
    var revision by remember(account, sessionEpoch) { mutableStateOf(0) }
    var loading by remember(account, sessionEpoch) { mutableStateOf(false) }
    var revoking by remember(account, sessionEpoch) { mutableStateOf(false) }
    var selection by remember(account, sessionEpoch) { mutableStateOf<AnuxeveSignIn?>(null) }
    var notice by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    var error by remember(account, sessionEpoch) { mutableStateOf<String?>(null) }
    val ready = !loading && !revoking
    fun freshPage() = page?.takeIf { open && current() && pageUntil > securityClock() }
    fun retirePage() { page = null; pageUntil = 0L; selection = null }

    fun firstPage() {
        cursor = null; previous = emptyList(); retirePage(); revision++
    }

    LaunchedEffect(account, sessionEpoch, open, cursor, revision, bulkReview, revoking) {
        if (!open || !current() || revoking) return@LaunchedEffect
        val requested = cursor
        loading = true
        error = null
        retirePage()
        val expiry = securityClock() + SECURITY_REVIEW_MS
        try {
            val result = account.anuxeveSignIns(requested)
            currentCoroutineContext().ensureActive()
            if (!open || !current() || requested != cursor) return@LaunchedEffect
            page = result.getOrNull()?.takeIf { securityClock() < expiry }
            pageUntil = if (page == null) 0L else expiry
            if (page == null) error = if (result.isSuccess) "Sign-in review expired. Refresh sign-ins."
                else "Sign-ins couldn't be confirmed. Refresh to retry."
        } finally {
            loading = false
        }
    }

    LaunchedEffect(pageUntil, revoking) {
        val expiry = pageUntil
        if (expiry == 0L || revoking) return@LaunchedEffect
        delay((expiry - securityClock()).coerceAtLeast(0L))
        if (pageUntil == expiry && open && current()) {
            retirePage()
            error = "Sign-in review expired. Refresh sign-ins."
        }
    }

    OutlinedButton(onClick = {
        open = !open
        if (!open) { firstPage(); notice = null; error = null }
    }, enabled = !revoking, modifier = Modifier.fillMaxWidth()) {
        Text(if (open) "Hide individual sign-ins" else "Review individual sign-ins")
    }
    if (open) {
        if (loading || revoking) Text(if (revoking) "Revoking reviewed sign-in…" else "Loading sign-ins…",
            color = BotanicalChrome.muted, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            TextButton(onClick = { revision++ }, enabled = ready) { Text("Refresh sign-ins") }
            if (cursor != null) TextButton(onClick = { firstPage() }, enabled = ready) { Text("Back to first page") }
        }
        notice?.let { Text(it, color = BotanicalChrome.muted) }
        freshPage()?.let { signed ->
            Text("The app reports its platform. This doesn’t identify a specific device.",
                color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            if (signed.sessions.none { !it.current } && cursor == null) {
                Text("No other active sign-ins.", color = BotanicalChrome.muted)
            }
            Text("Page ${previous.size + 1}", style = MaterialTheme.typography.labelMedium, color = BotanicalChrome.muted)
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
                Text("Expires ${signInDate(slot.expiresAt)}", color = BotanicalChrome.muted,
                    style = MaterialTheme.typography.bodySmall)
                if (!slot.current) {
                    TextButton(onClick = { if (freshPage()?.sessions?.contains(slot) == true) selection = slot },
                        enabled = ready) { Text("Review revocation") }
                }
            }
            if (previous.isNotEmpty() || signed.nextCursor != null) SecurityControlBand(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(10f))) {
                if (previous.isNotEmpty()) TextButton(onClick = {
                    retirePage(); cursor = previous.last(); previous = previous.dropLast(1)
                }, enabled = ready) { SecurityActionLabel("Previous") }
                signed.nextCursor?.let { next ->
                    TextButton(onClick = {
                        retirePage(); previous = (previous + listOf(cursor)).takeLast(100); cursor = next
                    }, enabled = ready) { SecurityActionLabel("Next") }
                }
            }
        }
    }
    selection?.takeIf { freshPage()?.sessions?.contains(it) == true }?.let { reviewed ->
        AlertDialog(onDismissRequest = { selection = null },
            title = { Text("Revoke this sign-in?") },
            text = { Text("This signs out only the reviewed credential created ${signInDate(reviewed.openedAt)}. Your current sign-in stays active.") },
            confirmButton = {
                TextButton(enabled = ready, onClick = {
                    if (!open || !current() || freshPage()?.sessions?.contains(reviewed) != true) { selection = null; return@TextButton }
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
                                    retirePage()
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

@Composable
private fun NativeDeletionRequestPanel(account: PulseRepository, epoch: String?, current: () -> Boolean) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val jobs = rememberCoroutineScope()
    var receipt by remember(account, epoch) {
        mutableStateOf<app.pulse.protocol.AnuxeveDeletionRequestReceipt?>(null)
    }
    var open by remember(account, epoch) { mutableStateOf(false) }
    var password by remember(account, epoch) { mutableStateOf("") }
    var busy by remember(account, epoch) { mutableStateOf(false) }
    var failedRead by remember(account, epoch) { mutableStateOf(false) }
    var notice by remember(account, epoch) { mutableStateOf<String?>(null) }

    suspend fun refresh() {
        if (!current() || busy) return
        busy = true
        failedRead = false
        notice = null
        try {
            val result = account.anuxeveDeletionRequestState().getOrNull()
            currentCoroutineContext().ensureActive()
            if (current()) {
                receipt = result
                failedRead = result == null
            }
        } finally { busy = false }
    }

    LaunchedEffect(account, epoch) { refresh() }
    DisposableEffect(lifecycle, account, epoch) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                password = ""
                open = false
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    Text("Account deletion", color = BotanicalChrome.text, style = MaterialTheme.typography.titleSmall)
    when (receipt?.state) {
        "pending" -> Text("A deletion request is pending. Your account has not been deleted.", color = BotanicalChrome.muted)
        "available" -> TextButton(onClick = { open = true; notice = null }, enabled = !busy, modifier = Modifier.fillMaxWidth()) {
            Text("Request account deletion")
        }
        "unavailable" -> Text("Deletion requests are unavailable on this gateway.", color = BotanicalChrome.muted)
        else -> if (failedRead) Text("Couldn’t confirm deletion request status.", color = BotanicalChrome.muted)
    }
    if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
    else TextButton(onClick = { jobs.launch { refresh() } }) { Text("Check deletion request status") }
    notice?.let { Text(it, color = BotanicalChrome.muted) }

    if (open && receipt?.state == "available") SecurityInputDialog(
        onDismissRequest = { open = false; password = "" },
        title = "Request account deletion?",
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("This submits a request. It does not immediately delete your account or cancel a store subscription.")
                OutlinedTextField(
                    value = password, onValueChange = { if (it.encodeToByteArray().size <= 256) password = it },
                    label = { Text("Current password") }, singleLine = true,
                    visualTransformation = PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                )
            }
        },
        confirmButton = {
            TextButton(enabled = password.isNotEmpty() && !busy, onClick = {
                if (!current() || busy || password.isEmpty() || receipt?.state != "available") return@TextButton
                val credential = password
                val operation = java.util.UUID.randomUUID().toString()
                password = ""; open = false; busy = true
                jobs.launch {
                    try {
                        if (!current()) return@launch
                        val submitted = account.anuxeveRequestDeletion(credential, operation)
                        currentCoroutineContext().ensureActive()
                        if (!current()) return@launch
                        val confirmed = submitted.getOrNull()
                            ?: account.anuxeveDeletionRequestState().getOrNull()
                        currentCoroutineContext().ensureActive()
                        if (!current()) return@launch
                        receipt = confirmed
                        failedRead = receipt == null
                        notice = when {
                            confirmed?.state == "pending" && confirmed.operationId == operation -> "This deletion request was received."
                            confirmed?.state == "pending" -> "A request is already pending. This submission wasn’t confirmed as the source."
                            else -> "Request not confirmed. Check status before trying again."
                        }
                    } finally { busy = false }
                }
            }) { SecurityActionLabel("Submit deletion request", color = MaterialTheme.colorScheme.error) }
        },
        dismissButton = { TextButton(onClick = { open = false; password = "" }) { SecurityActionLabel("Cancel") } },
    )
}

/** Optics are authored, while Material interaction sizes and native field text stay live. */
@Composable
private fun SecurityActionLabel(text: String, color: Color = Color.Unspecified) {
    Text(text, color = color, style = authoredChromeTextStyle(MaterialTheme.typography.labelLarge),
        maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis)
}

@Composable
private fun SecurityControlBand(modifier: Modifier = Modifier,
    horizontalArrangement: Arrangement.Horizontal = Arrangement.Start, content: @Composable () -> Unit) {
    BoxWithConstraints(modifier.fillMaxWidth()) {
        val width = maxWidth
        Row(Modifier.horizontalScroll(rememberScrollState()).widthIn(min = width),
            horizontalArrangement = horizontalArrangement, verticalAlignment = Alignment.CenterVertically) { content() }
    }
}

internal fun securityInputScrollsWithActions(usableWidth: Dp, usableHeight: Dp,
    authoredWidthThreshold: Dp, authoredHeightThreshold: Dp): Boolean =
    usableWidth < authoredWidthThreshold || usableHeight < maxOf(224.dp, authoredHeightThreshold)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SecurityInputDialog(onDismissRequest: () -> Unit, title: String, text: @Composable () -> Unit,
    dismissButton: @Composable () -> Unit, confirmButton: @Composable () -> Unit) {
    BasicAlertDialog(onDismissRequest = onDismissRequest, modifier = Modifier.shellDestinationViewport(dockFootprint = null)) {
        Surface(shape = AlertDialogDefaults.shape, color = AlertDialogDefaults.containerColor,
            tonalElevation = AlertDialogDefaults.TonalElevation) {
            BoxWithConstraints {
                val whole = securityInputScrollsWithActions(maxWidth, maxHeight, authoredChromeDp(240f), authoredChromeDp(284f))
                val scroll = rememberScrollState()
                val margin = authoredChromeDp(24f)
                Column((if (whole) Modifier.verticalScroll(scroll) else Modifier).padding(margin)) {
                    Text(title, color = AlertDialogDefaults.titleContentColor,
                        modifier = Modifier.semantics { heading() }.padding(bottom = authoredChromeDp(16f)),
                        style = authoredChromeTextStyle(MaterialTheme.typography.headlineSmall))
                    val fields = if (whole) Modifier else Modifier.weight(1f, fill = false).verticalScroll(scroll)
                    Column(fields.padding(bottom = margin)) {
                        CompositionLocalProvider(LocalContentColor provides AlertDialogDefaults.textContentColor) {
                            ProvideTextStyle(MaterialTheme.typography.bodyMedium, text)
                        }
                    }
                    SecurityControlBand(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f), Alignment.End)) {
                        dismissButton()
                        confirmButton()
                    }
                }
            }
        }
    }
}
