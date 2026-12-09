package app.pulse.android.mirror

import android.os.SystemClock
import androidx.annotation.MainThread
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.ProfilePostPage
import app.pulse.protocol.ProfilePostSection
import app.pulse.protocol.ProfilePostWindow
import app.pulse.protocol.UpdateNote
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.async
import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

internal enum class FullProfileEntry { Owner, Visitor }

/** One explicitly supplied visit to the topmost full Profile (never the chat contact preview).
 * The owner retires it before another navigation, overlay or permission transition. No global route. */
@MainThread
internal class FullProfileVisit(
    val viewer: String, val subject: String, val entry: FullProfileEntry,
    private val topmost: () -> Boolean,
) {
    private var retired = false
    private var attached by mutableStateOf<FullProfileNativeAccess?>(null)
    val navigation: FullProfileNativeAccess? get() = attached?.takeIf { it.isCurrent() }
    internal fun visible() = !retired && topmost()
    internal fun attach(value: FullProfileNativeAccess) {
        attached?.close()
        if (visible()) attached = value else { value.close(); attached = null }
    }
    internal fun detach(value: FullProfileNativeAccess) {
        value.close()
        if (attached === value) attached = null
    }
    fun retire() { retired = true; attached?.close(); attached = null }
}

// No caller installs this value until a Profile entry is approved. Even installation performs no request.
internal val LocalFullProfileVisit = staticCompositionLocalOf<FullProfileVisit?> { null }

@Composable
internal fun BindFullProfileNativeAccess(
    repository: PulseRepository, viewer: String, subject: String, entry: FullProfileEntry, authorized: () -> Boolean,
) {
    val visit = LocalFullProfileVisit.current ?: return
    if (visit.viewer != viewer || visit.subject != subject || visit.entry != entry) return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val readWindow = LocalWindowInfo.current
    val epoch = repository.attachmentSessionKey()
    val latest = rememberUpdatedState(authorized)
    val eligible = readWindow.isWindowFocused && authorized()
    DisposableEffect(visit, lifecycle, repository, epoch, viewer, subject, entry, eligible) {
        var binding: FullProfileNativeAccess? = null
        var listening: Job? = null
        fun detach() { listening?.cancel(); listening = null; binding?.let(visit::detach); binding = null }
        fun attach() {
            if (!eligible || !readWindow.isWindowFocused || epoch == null || binding != null || !visit.visible() || !latest.value() ||
                lifecycle.currentState != Lifecycle.State.RESUMED || repository.attachmentSessionKey() != epoch ||
                repository.viewerId != viewer) return
            val signed = repository.boundProfilePresentation()?.takeIf { it.attachmentSessionKey() == epoch } ?: return
            val fence = signed.profileAudienceFence() ?: return
            val reader = repository.boundUpdateReader()?.takeIf { it.attachmentSessionKey() == epoch }
            val route = FullProfileNativeAccess(subject, reader, { fence.value }, { revision ->
                repository.boundProfileTree(subject, revision)
            }) {
                visit.visible() && latest.value() && readWindow.isWindowFocused && lifecycle.currentState == Lifecycle.State.RESUMED &&
                    repository.attachmentSessionKey() == epoch && repository.viewerId == viewer && signed.attachmentSessionKey() == epoch
            }
            binding = route; visit.attach(route)
            listening = CoroutineScope(Dispatchers.Main.immediate).launch {
                fence.collect { route.audienceChanged(it) }
            }
        }
        val observer = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_RESUME -> attach()
                Lifecycle.Event.ON_PAUSE, Lifecycle.Event.ON_STOP, Lifecycle.Event.ON_DESTROY -> detach()
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        attach()
        onDispose { lifecycle.removeObserver(observer); detach() }
    }
}

/** Foreground, in-memory page and selection. A post tap re-reads its actual authored timeline page:
 * the direct-by-ID endpoint alone does not honor an exact hide on that timeline. */
@MainThread
internal class FullProfileNativeAccess(
    private val subject: String, reader: PulseRepository?, private var audience: (() -> java.util.UUID)?,
    private var treeAccess: ((() -> java.util.UUID?) -> app.pulse.domain.repository.ProfileTreeAccess?)?, authorized: () -> Boolean,
) : AutoCloseable {
    private var access: PulseRepository? = reader
    private var permission: (() -> Boolean)? = authorized
    private var generation = audience?.invoke()
    private var birds: ProfileResidentBirds? = null

    /** Separate from reading posts. No request or artwork is created on attach. */
    fun prepareBirds(renderer: ProfileBirdRenderer): ProfileResidentBirds? {
        birds?.close(); birds = null
        val grant = audience ?: return null
        val bind = treeAccess ?: return null
        return if (isCurrent()) ProfileResidentBirds(renderer, ::isCurrent, grant, bind).also { birds = it } else null
    }
    internal fun audienceChanged(stamp: java.util.UUID) {
        if (closed || generation == stamp) return
        generation = stamp
        request?.cancel(); request = null; forget(); birds?.invalidate()
    }
    private val timers = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var request: Job? = null
    private var expiry: Job? = null
    private var closed = false
    private var window: ProfilePostWindow? = null
    private var shown by mutableStateOf<ProfilePostPage?>(null)
    private var selection by mutableStateOf<String?>(null)
    private var until = 0L

    internal fun isCurrent(): Boolean {
        if (!closed && permission?.invoke() == true) {
            audience?.invoke()?.let(::audienceChanged)
            return true
        }
        close(); return false
    }
    private fun forget() { expiry?.cancel(); expiry = null; window = null; shown = null; selection = null; until = 0 }
    private fun fresh(): Boolean {
        if (!isCurrent() || SystemClock.elapsedRealtime() >= until) { forget(); return false }
        return true
    }
    val page: ProfilePostPage? get() = if (fresh()) shown else null
    val opened: UpdateNote? get() = page?.items?.firstOrNull { it.id == selection }

    suspend fun first(section: ProfilePostSection) = replace(ProfilePostWindow(subject, section), null)

    suspend fun next() {
        val next = page?.nextBefore ?: unavailable()
        replace((window ?: unavailable()).copy(before = next), null)
    }

    suspend fun open(postId: String) {
        if (page?.items?.none { it.id == postId } != false) unavailable()
        replace(window ?: unavailable(), postId)
    }

    private suspend fun replace(target: ProfilePostWindow, post: String?) = withContext(Dispatchers.Main.immediate) {
        coroutineScope {
            if (!isCurrent()) unavailable()
            val reader = access ?: unavailable()
            val stamp = generation
            val old = request
            forget()
            val began = SystemClock.elapsedRealtime()
            val task = async(start = CoroutineStart.LAZY) { reader.readProfilePosts(target) }
            request = task
            old?.cancel()
            try {
                val value = task.await().getOrElse { error ->
                    if (error is kotlinx.coroutines.CancellationException) throw error
                    unavailable()
                }.checked(target)
                currentCoroutineContext().ensureActive()
                val end = began + 30_000L
                if (!isCurrent() || generation != stamp || request !== task || SystemClock.elapsedRealtime() >= end ||
                    (post != null && value.items.none { it.id == post })) unavailable()
                window = target; shown = value; selection = post; until = end
                expiry = timers.launch { delay((end - SystemClock.elapsedRealtime()).coerceAtLeast(0)); forget() }
            } finally { if (request === task) request = null }
        }
    }
    private fun unavailable(): Nothing = throw IllegalStateException("Refresh the original profile to view this post.")
    override fun close() {
        if (closed) return
        closed = true; request?.cancel(); request = null; forget(); timers.cancel(); access = null; permission = null
        birds?.close(); birds = null; treeAccess = null; audience = null
    }
}
