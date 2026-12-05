package app.pulse.ui.media

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.location.LocationManager
import android.os.CancellationSignal
import android.os.SystemClock
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat
import androidx.core.location.LocationManagerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.io.File
import kotlin.coroutines.resume
import kotlin.math.round
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull

/** Opt-in is never restored from an Android backup or written into an account. */
object ChatLocationPrivacy {
    private val enabled = MutableStateFlow(false)
    private fun consent(context: Context) = File(context.applicationContext.noBackupFilesDir, "chat_location_allowed_v1")
    fun isAllowed(context: Context): Boolean = runCatching { consent(context).isFile }.getOrDefault(false)

    fun state(context: Context): kotlinx.coroutines.flow.StateFlow<Boolean> {
        enabled.value = isAllowed(context)
        return enabled
    }

    fun setAllowed(context: Context, allowed: Boolean): Boolean {
        val saved = runCatching {
            val file = consent(context)
            if (allowed) file.isFile || file.createNewFile()
            else !file.exists() || file.delete()
        }.getOrDefault(false)
        enabled.value = isAllowed(context)
        return saved && enabled.value == allowed
    }
}

data class ReviewedLocationPin(val lat: Double, val lng: Double, private val receivedAtMs: Long) {
    fun stillFresh(): Boolean = SystemClock.elapsedRealtime() - receivedAtMs in 0..60_000L
}

class ChatLocationRequest internal constructor() {
    enum class Status { IDLE, LOCATING, READY, DENIED, FAILED }
    var status by mutableStateOf(Status.IDLE)
        internal set
    var pin by mutableStateOf<ReviewedLocationPin?>(null)
        internal set
    internal var attempt by mutableStateOf(0)
    internal var waitingPermission = false
    internal var begin: () -> Unit = {}
    fun request() = begin()
    fun clear() {
        waitingPermission = false
        attempt = 0
        pin = null
        status = Status.IDLE
    }

    fun confirmedPin(context: Context): ReviewedLocationPin? =
        pin?.takeIf { it.stillFresh() && ChatLocationPrivacy.isAllowed(context) && hasLocationPermission(context) }
}

private fun hasLocationPermission(context: Context): Boolean =
    ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED

@Composable
fun rememberChatLocationRequest(): ChatLocationRequest {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val allowed = remember(context) { ChatLocationPrivacy.state(context) }
    val enabled by allowed.collectAsState()
    val request = remember(context, lifecycle) { ChatLocationRequest() }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!request.waitingPermission) return@rememberLauncherForActivityResult
        request.waitingPermission = false
        if (!ChatLocationPrivacy.isAllowed(context) || !lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) {
            request.clear()
        } else if (granted) {
            request.attempt = 1
            request.status = ChatLocationRequest.Status.LOCATING
        } else {
            request.status = ChatLocationRequest.Status.DENIED
        }
    }
    request.begin = {
        if (ChatLocationPrivacy.isAllowed(context) && lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) {
            request.clear()
            if (hasLocationPermission(context)) {
                request.attempt = 1
                request.status = ChatLocationRequest.Status.LOCATING
            } else {
                request.waitingPermission = true
                runCatching { permission.launch(Manifest.permission.ACCESS_COARSE_LOCATION) }.onFailure {
                    request.waitingPermission = false
                    request.status = ChatLocationRequest.Status.DENIED
                }
            }
        }
    }
    DisposableEffect(lifecycle, request) {
        val listener = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_STOP) request.clear()
        }
        lifecycle.addObserver(listener)
        onDispose { lifecycle.removeObserver(listener); request.clear(); request.begin = {} }
    }
    LaunchedEffect(enabled, request.attempt) {
        if (!enabled) request.clear()
        else if (request.attempt != 0) {
            val pin = locateCoarse(context)
            if (!ChatLocationPrivacy.isAllowed(context) || !lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) request.clear()
            else {
                request.pin = pin
                request.attempt = 0
                request.status = if (pin == null) ChatLocationRequest.Status.FAILED else ChatLocationRequest.Status.READY
            }
        }
    }
    return request
}

@SuppressLint("MissingPermission")
private suspend fun locateCoarse(context: Context): ReviewedLocationPin? {
    if (!hasLocationPermission(context) || !ChatLocationPrivacy.isAllowed(context)) return null
    val manager = context.getSystemService(Context.LOCATION_SERVICE) as? LocationManager ?: return null
    val provider = listOf("fused", LocationManager.NETWORK_PROVIDER).firstOrNull {
        runCatching { manager.isProviderEnabled(it) }.getOrDefault(false)
    } ?: return null
    return withTimeoutOrNull(12_000) {
        suspendCancellableCoroutine { continuation ->
            val signal = CancellationSignal()
            continuation.invokeOnCancellation { signal.cancel() }
            try {
                LocationManagerCompat.getCurrentLocation(manager, provider, signal, ContextCompat.getMainExecutor(context)) { fix ->
                    if (!continuation.isActive) return@getCurrentLocation
                    val locationAge = fix?.let {
                        SystemClock.elapsedRealtime() - it.elapsedRealtimeNanos / 1_000_000L
                    } ?: Long.MAX_VALUE
                    if (fix == null || locationAge !in 0..30_000L || !hasLocationPermission(context) ||
                        !ChatLocationPrivacy.isAllowed(context) || fix.latitude !in -90.0..90.0 ||
                        fix.longitude !in -180.0..180.0) {
                        continuation.resume(null)
                    } else {
                        continuation.resume(ReviewedLocationPin(round(fix.latitude * 100) / 100,
                            round(fix.longitude * 100) / 100, SystemClock.elapsedRealtime()))
                    }
                }
            } catch (_: IllegalArgumentException) {
                if (continuation.isActive) continuation.resume(null)
            } catch (_: SecurityException) {
                if (continuation.isActive) continuation.resume(null)
            }
        }
    }
}
