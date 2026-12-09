package app.pulse.android.mirror

import android.view.Choreographer
import androidx.annotation.MainThread
import app.pulse.domain.repository.ProfileTreeAccess
import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.async
import kotlinx.coroutines.cancel
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.supervisorScope
import kotlinx.coroutines.withContext

@MainThread
internal class ProfileResidentBirds(
    private var renderer: ProfileBirdRenderer?, private var permit: (() -> Boolean)?,
    private var audience: (() -> UUID)?,
    private var openAccess: ((revision: () -> UUID?) -> ProfileTreeAccess?)?,
) : AutoCloseable, Choreographer.FrameCallback {
    private val owner = Any()
    private val revision = AtomicReference<UUID?>(null)
    private var frameSource: ProfileTreeAccess? = null
    private var request: Job? = null
    // Non-immediate dispatch: do not run renderer code inside a transport lock. The read-only lifetime
    // itself becomes false synchronously and every final submission rechecks it, even before dispatch.
    private val ui = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var loss: Job? = null
    private var lifetime: StateFlow<Boolean>? = null
    private val vsync = Choreographer.getInstance()
    private var scheduled = false
    private var geometryDirty = false

    init { renderer?.attach(owner, ::scheduleLocal, ::invalidate) }

    /** Explicit foreground read; never enrolls, implicitly renews, or attempts to fetch for a wood change. */
    suspend fun refresh() = withContext(Dispatchers.Main.immediate) {
        invalidate()
        val epoch = audience?.invoke() ?: return@withContext
        if (renderer?.owns(owner) != true || permit?.invoke() != true) return@withContext
        val readAudience = audience ?: return@withContext
        val visit = UUID.randomUUID(); revision.set(visit)
        val source = openAccess?.invoke { if (readAudience() == epoch) revision.get() else null }
        if (source == null) { invalidate(); return@withContext }
        frameSource = source
        supervisorScope {
            val task = async(start = CoroutineStart.LAZY) { source.refreshFrame() }
            request = task
            try {
                task.await(); currentCoroutineContext().ensureActive()
                if (frameSource !== source || revision.get() != visit) return@supervisorScope
                val life = source.currentFrameLifetime()
                if (readAudience() != epoch || permit?.invoke() != true || renderer?.owns(owner) != true || life?.value != true) {
                    invalidate(); return@supervisorScope
                }
                lifetime = life
                loss = ui.launch {
                    life.first { !it }
                    if (frameSource === source && lifetime === life && revision.get() == visit) invalidate()
                }
                draw()
            } catch (e: kotlinx.coroutines.CancellationException) {
                if (frameSource === source) invalidate()
                throw e
            } catch (_: Exception) {
                if (frameSource === source) invalidate()
            } finally { if (request === task) request = null }
        }
    }

    private fun scheduleLocal() { geometryDirty = true; scheduleTick() }
    private fun scheduleTick() {
        if (!scheduled && lifetime?.value == true && renderer?.owns(owner) == true) {
            scheduled = true; vsync.postFrameCallback(this)
        }
    }
    override fun doFrame(frameTimeNanos: Long) {
        scheduled = false
        if (geometryDirty) { geometryDirty = false; draw() }
        else if (renderer?.retainedIsCurrent(owner) == true) scheduleTick()
    }

    private fun draw() {
        val sink = renderer ?: return
        val source = frameSource; val life = lifetime; val visit = revision.get()
        val frame = if (sink.owns(owner) && life?.value == true && permit?.invoke() == true) source?.currentFrame() else null
        if (frame == null || source == null || life == null || visit == null) { invalidate(); return }
        sink.stage(owner,frame) {
            sink.owns(owner) && revision.get() == visit && lifetime === life && life.value && frameSource === source &&
                permit?.invoke() == true && source.currentFrame() != null && life.value
        }
        // While pixels/work survive, poll only Boolean authorization/wood identity. No geometry pass for
        // a static tree, and no polling at all for hidden/unfitted/unreleased content.
        if (sink.hasPixelsOrWork(owner)) scheduleTick()
    }

    fun invalidate() {
        revision.set(null); vsync.removeFrameCallback(this); scheduled = false; geometryDirty = false
        loss?.cancel(); loss = null; lifetime = null
        request?.cancel(); request = null
        val source = frameSource; frameSource = null
        renderer?.revoke(owner); source?.close()
    }
    override fun close() {
        invalidate(); renderer?.detach(owner); renderer = null; permit = null; audience = null; openAccess = null; ui.cancel()
    }
}
