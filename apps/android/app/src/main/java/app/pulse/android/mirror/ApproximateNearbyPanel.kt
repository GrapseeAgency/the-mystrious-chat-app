package app.pulse.android.mirror

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.location.LocationManager
import android.os.SystemClock
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedCard
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.location.LocationManagerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NearbyLivePeople
import app.pulse.protocol.NearbyLiveVisit
import app.pulse.protocol.approximateNearbyCell
import java.util.UUID
import kotlin.coroutines.resume
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull

private const val READ_TIMEOUT_MS = 7_500L
private const val READ_INTERVAL_MS = 5_000L
private const val COARSE_PERMISSION = Manifest.permission.ACCESS_COARSE_LOCATION

private fun coarseNearbyGrant(context: Context): Boolean =
    ContextCompat.checkSelfPermission(context, COARSE_PERMISSION) == PackageManager.PERMISSION_GRANTED &&
        ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED

private fun nearbyLocationEnabled(context: Context): Boolean {
    val manager = context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager ?: return false
    return runCatching { LocationManagerCompat.isLocationEnabled(manager) }.getOrDefault(false)
}

/** One cancellable fix. Location lives only in the platform callback; the continuation carries a cell. */
@SuppressLint("MissingPermission")
private suspend fun oneApproximateNearbyCell(context: Context, owns: () -> Boolean): String? {
    if (!owns() || !coarseNearbyGrant(context)) return null
    val manager = context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager ?: return null
    if (!nearbyLocationEnabled(context)) return null
    val provider = listOf(LocationManager.NETWORK_PROVIDER, "fused").firstOrNull {
        runCatching { manager.isProviderEnabled(it) }.getOrDefault(false)
    } ?: return null
    return withTimeoutOrNull(12_000L) {
        suspendCancellableCoroutine<String?> { next ->
            val cancel = android.os.CancellationSignal()
            next.invokeOnCancellation { cancel.cancel() }
            try {
                LocationManagerCompat.getCurrentLocation(manager, provider, cancel, ContextCompat.getMainExecutor(context)) { fix ->
                    if (!next.isActive) return@getCurrentLocation
                    val cell = if (owns() && coarseNearbyGrant(context) && fix != null && fix.hasAccuracy() &&
                        fix.accuracy.isFinite() && fix.accuracy >= 0f && fix.accuracy <= 30_000f &&
                        SystemClock.elapsedRealtimeNanos() - fix.elapsedRealtimeNanos in 0L..10_000_000_000L) {
                        approximateNearbyCell(fix.latitude, fix.longitude)
                    } else null
                    next.resume(cell)
                }
            } catch (_: SecurityException) {
                if (next.isActive) next.resume(null)
            } catch (_: IllegalArgumentException) {
                if (next.isActive) next.resume(null)
            }
        }
    }
}

private data class ConfirmedNearbyVisit(val visit: NearbyLiveVisit, val deadline: Long)
private data class NearbyDirectory(val receipt: NearbyLivePeople, val deadline: Long)

/**
 * Current signed Explore only, separate from the chosen-region list and settings.
 * The enclosing route supplies its existing foreground/window/modal/account gate.
 */
@Composable
internal fun ApproximateNearbyPanel(
    repository: PulseRepository,
    owner: String,
    revision: Long,
    presented: Boolean,
    canUse: () -> Boolean,
    onProfile: (String) -> Unit,
) {
    val context = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val epoch = remember(repository) { repository.attachmentSessionKey() }
    val mayUse by rememberUpdatedState(canUse)
    val openProfile by rememberUpdatedState(onProfile)
    val scope = rememberCoroutineScope()
    var supported by remember { mutableStateOf(false) }
    var attempt by remember { mutableStateOf<String?>(null) }
    var offered by remember { mutableStateOf<NearbyLiveVisit?>(null) }
    var active by remember { mutableStateOf<ConfirmedNearbyVisit?>(null) }
    var directory by remember { mutableStateOf<NearbyDirectory?>(null) }
    var opening by remember { mutableStateOf<String?>(null) }
    var readTicket by remember { mutableLongStateOf(0L) }
    var work by remember { mutableStateOf<Job?>(null) }
    var note by remember { mutableStateOf<String?>(null) }

    fun mayPresent(): Boolean = epoch != null && repository.attachmentSessionKey() == epoch &&
        repository.viewerId == owner && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && mayUse()

    fun owns(id: String): Boolean = attempt == id && mayPresent() &&
        coarseNearbyGrant(context) && nearbyLocationEnabled(context)

    fun isLive(session: ConfirmedNearbyVisit): Boolean = active == session && owns(session.visit.leaseId) &&
        SystemClock.elapsedRealtime() < session.deadline

    fun retire(message: String? = null) {
        // Cancel local collection and remove every row before attempting transport cleanup.
        // Stop the offered id even when the Start acknowledgment never returned.
        val retiring = offered
        offered = null
        readTicket++
        attempt = null
        active = null
        directory = null
        opening = null
        work?.cancel()
        work = null
        note = message
        if (retiring != null) {
            // The bound account still protects this request. This short cleanup may
            // outlive the screen's composition; it never looks up location or people.
            CoroutineScope(Dispatchers.Main.immediate).launch {
                withTimeoutOrNull(5_000L) { repository.nearbyLiveStop(retiring) }
            }
        }
    }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        // Permission callbacks never open a lease. A new explicit Start is required.
        if (mayPresent() && attempt == null) {
            note = if (granted && coarseNearbyGrant(context)) "Ready. Tap Start approximate Nearby when you want to share."
            else "Approximate location wasn’t allowed. You can still use your chosen region."
        }
    }

    DisposableEffect(lifecycle, repository, epoch, revision) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP ||
                event == Lifecycle.Event.ON_DESTROY) {
                supported = false
                retire()
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            retire()
        }
    }

    LaunchedEffect(presented) {
        supported = false
        if (!presented || !mayPresent()) {
            retire()
            return@LaunchedEffect
        }
        val capability = withTimeoutOrNull(READ_TIMEOUT_MS) {
            repository.nearbyLiveCapability(revision).getOrNull()
        }
        if (mayPresent()) supported = capability?.confirms(owner, revision) == true
    }

    LaunchedEffect(attempt) {
        val id = attempt ?: return@LaunchedEffect
        // Covers permission or window changes even before Compose observes a visual state transition.
        while (attempt == id) {
            if (!owns(id)) {
                retire()
                break
            }
            if (active?.deadline?.let { SystemClock.elapsedRealtime() >= it } == true) {
                retire("Approximate Nearby ended. Start again if you want to share.")
                break
            }
            delay(200L)
        }
    }

    LaunchedEffect(directory) {
        val shown = directory ?: return@LaunchedEffect
        delay((shown.deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (directory === shown) directory = null
    }

    suspend fun checkedPeople(session: ConfirmedNearbyVisit): NearbyDirectory? {
        if (!isLive(session)) return null
        val started = SystemClock.elapsedRealtime()
        val receipt = withTimeoutOrNull(minOf(READ_TIMEOUT_MS, session.deadline - started).coerceAtLeast(1L)) {
            repository.nearbyLivePeople(session.visit).getOrNull()
        } ?: return null
        val deadline = minOf(started + receipt.displayForMs, session.deadline)
        if (!isLive(session) || !receipt.confirms(owner, session.visit) ||
            deadline <= SystemClock.elapsedRealtime()) return null
        return NearbyDirectory(receipt, deadline)
    }

    LaunchedEffect(active) {
        val session = active ?: return@LaunchedEffect
        while (isLive(session)) {
            val started = SystemClock.elapsedRealtime()
            if (opening == null) {
                val ticket = ++readTicket
                val latest = checkedPeople(session)
                if (!isLive(session)) break
                if (opening == null && readTicket == ticket) {
                    if (latest == null) {
                        retire("Sharing ended because nearby people couldn’t be confirmed.")
                        break
                    }
                    directory = latest
                }
            }
            delay((started + READ_INTERVAL_MS - SystemClock.elapsedRealtime()).coerceAtLeast(300L))
        }
    }

    fun begin() {
        if (!supported || !mayPresent() || attempt != null) return
        if (!coarseNearbyGrant(context)) {
            if (ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) ==
                PackageManager.PERMISSION_GRANTED) {
                note = "Only approximate location is accepted. You can still use your chosen region."
            } else {
                note = "Allow approximate location, then return here and tap Start."
                permission.launch(COARSE_PERMISSION)
            }
            return
        }
        if (!nearbyLocationEnabled(context)) {
            note = "Device location is off. You can still use your chosen region."
            return
        }
        val id = UUID.randomUUID().toString()
        attempt = id
        note = null
        work = scope.launch {
            try {
                // A second signed preflight binds this deliberate Start to exact current settings.
                val capability = withTimeoutOrNull(READ_TIMEOUT_MS) {
                    repository.nearbyLiveCapability(revision).getOrNull()
                }
                if (!owns(id)) return@launch
                if (capability == null || !capability.confirms(owner, revision)) {
                    retire("Approximate Nearby couldn’t be confirmed. Your chosen region is unchanged.")
                    return@launch
                }
                val cell = oneApproximateNearbyCell(context) { owns(id) }
                if (!owns(id)) return@launch
                if (cell == null) {
                    retire("An approximate area couldn’t be found. You can still use your chosen region.")
                    return@launch
                }
                val visit = NearbyLiveVisit(revision, capability.generation, id)
                if (!visit.isValid()) {
                    retire("Approximate Nearby couldn’t be confirmed. Your chosen region is unchanged.")
                    return@launch
                }
                offered = visit
                val started = SystemClock.elapsedRealtime()
                val receipt = withTimeoutOrNull(READ_TIMEOUT_MS) {
                    repository.nearbyLiveStart(visit, cell) { owns(id) && offered == visit }.getOrNull()
                }
                if (!owns(id) || offered != visit) return@launch
                if (receipt == null || !receipt.confirms(owner, visit) ||
                    started + receipt.validForMs <= SystemClock.elapsedRealtime()) {
                    retire("Sharing couldn’t be confirmed. Your chosen region is unchanged.")
                    return@launch
                }
                active = ConfirmedNearbyVisit(visit, started + receipt.validForMs)
            } finally {
                if (attempt == id && active == null) retire(note)
                else if (attempt == id) work = null
            }
        }
    }

    fun review(peer: String) {
        val session = active ?: return
        val shown = directory ?: return
        if (opening != null || !isLive(session) || SystemClock.elapsedRealtime() >= shown.deadline ||
            shown.receipt.people.none { it.id == peer }) return
        opening = peer
        val ticket = ++readTicket
        note = null
        scope.launch {
            try {
                val reply = checkedPeople(session)
                if (!isLive(session) || opening != peer || readTicket != ticket) return@launch
                if (reply == null) {
                    retire("Sharing ended because this profile couldn’t be confirmed.")
                    return@launch
                }
                directory = reply
                if (reply.deadline <= SystemClock.elapsedRealtime() || reply.receipt.people.none { it.id == peer }) {
                    note = "This profile is no longer in these results."
                    return@launch
                }
                // Retire discovery before invoking the existing signed Explore navigation gate.
                retire()
                if (mayPresent()) openProfile(peer)
            } finally {
                if (active == session && opening == peer && readTicket == ticket) opening = null
            }
        }
    }

    if (!presented || !supported || !mayPresent()) return
    OutlinedCard(Modifier.fillMaxWidth()) {
        Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Approximate Nearby", style = MaterialTheme.typography.titleMedium)
            Text("Share one broad area for up to 90 seconds. Only people who have also started sharing can match. No exact location or distance is shown.",
                style = MaterialTheme.typography.bodySmall)
            val session = active?.takeIf(::isLive)
            if (attempt == null) {
                Button(onClick = ::begin) { Text("Start approximate Nearby") }
            } else {
                Text(if (session == null) "Starting approximate Nearby…" else "Approximate sharing is on.")
                TextButton(onClick = { retire("Sharing stopped on this device. If offline, the session expires on its own.") }) {
                    Text("Stop approximate Nearby")
                }
            }
            val shown = directory?.takeIf { session != null && it.deadline > SystemClock.elapsedRealtime() }
            if (session != null) {
                if (shown == null) Text("Checking nearby people…")
                else if (shown.receipt.people.isEmpty()) Text("No results to show right now.")
                else shown.receipt.people.forEach { person ->
                    TextButton(onClick = { review(person.id) }, enabled = opening == null,
                        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                        Text(person.name + (person.username?.takeIf(String::isNotBlank)?.let { " · @$it" } ?: ""))
                    }
                }
                if (opening != null) Text("Confirming profile…")
            }
            note?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
}
