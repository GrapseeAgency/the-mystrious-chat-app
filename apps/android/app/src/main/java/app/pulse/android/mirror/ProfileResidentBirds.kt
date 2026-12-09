package app.pulse.android.mirror

import android.view.Choreographer
import androidx.annotation.MainThread
import app.pulse.domain.repository.ProfileTreeAccess
import app.pulse.protocol.TreeStem
import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.abs
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext

internal data class PerchVector(val x: Double, val y: Double, val z: Double) {
    fun dot(b: PerchVector) = x*b.x + y*b.y + z*b.z
    fun advanced(d: PerchVector, s: Double) = PerchVector(x+d.x*s,y+d.y*s,z+d.z*s)
    fun unit() = x.isFinite() && y.isFinite() && z.isFinite() && abs(dot(this)-1) < 1e-5
    fun finite() = x.isFinite() && y.isFinite() && z.isFinite()
}
internal data class DeformedPerch(val center: PerchVector, val tangent: PerchVector, val outward: PerchVector)
internal data class OrdinaryBirdStill(val mark: String, val feetCenter: PerchVector, val xTangent: PerchVector, val yOutward: PerchVector) {
    // Logical roles only. An unreleased/missing ordinary asset is not substituted with another variant.
    val assetRole get() = "anuxeve.avifauna.ordinary.v1"
    val clip get() = "perch_idle"
    val seconds get() = 0.0
}

/** No art is mounted here. A future approved renderer resolves sockets on its currently presented wood;
 * return null unless scene, grant scope and ordered rest wood agree, deformation is current, and the
 * approved ordinary bird fits this radius/tilt/grip. No juvenile fallback or guessed dimensions. */
internal interface ProfileBirdRenderer {
    fun matchesWood(sceneKey: String, scopeKey: String, orderedWood: List<TreeStem>): Boolean
    fun ordinaryGrip(stemKey: String, along: Double, azimuthRad: Double, radiusM: Double): DeformedPerch?
    // Atomic replacement only; no old-only key, retained image, arrival, departure or crossfade.
    // In RH glTF the registered feet-center root has local +X tangent, +Y outward, forward -Z.
    fun replaceOrdinaryStills(birds: List<OrdinaryBirdStill>)
    // Also remove retained instances, pending presentation work, and the last presented bird pixels.
    fun clearImmediately()
}

@MainThread
internal class ProfileResidentBirds(
    private var renderer: ProfileBirdRenderer?, private var permit: (() -> Boolean)?,
    private var audience: (() -> UUID)?,
    private var openAccess: ((revision: () -> UUID?) -> ProfileTreeAccess?)?,
) : AutoCloseable, Choreographer.FrameCallback {
    private val revision = AtomicReference<UUID?>(null)
    private var frameSource: ProfileTreeAccess? = null
    private var request: Job? = null
    private val vsync = Choreographer.getInstance()

    /** Explicit, foreground read only. Never reads or writes enrollment. The existing release gate remains authoritative. */
    suspend fun refresh() = withContext(Dispatchers.Main.immediate) {
        invalidate()
        val epoch = audience?.invoke() ?: return@withContext
        if (permit?.invoke() != true) return@withContext
        val readAudience = audience ?: return@withContext
        val visit = UUID.randomUUID()
        revision.set(visit)
        // The transport may ask for this revision off the main thread. Only atomic/StateFlow reads here.
        val source = openAccess?.invoke { if (readAudience() == epoch) revision.get() else null }
        if (source == null) { invalidate(); return@withContext }
        frameSource = source
        coroutineScope {
            val task = async(start = CoroutineStart.LAZY) { source.refreshFrame() }
            request = task
            try {
                task.await(); currentCoroutineContext().ensureActive()
                if (frameSource === source && revision.get() == visit && readAudience() == epoch && permit?.invoke() == true) draw()
            } catch (e: kotlinx.coroutines.CancellationException) {
                if (frameSource === source) invalidate()
                throw e
            } catch (_: Exception) {
                if (frameSource === source) invalidate()
            } finally { if (request === task) request = null }
        }
    }

    override fun doFrame(frameTimeNanos: Long) = draw()

    private fun draw() {
        vsync.removeFrameCallback(this)
        val sink = renderer ?: return
        val source = frameSource
        val frame = if (permit?.invoke() == true) source?.currentFrame() else null
        if (frame == null) { invalidate(); return }
        if (frame.birds.isEmpty() || !sink.matchesWood(frame.sceneKey,frame.scopeKey,frame.stems)) {
            sink.clearImmediately(); return
        }
        val wood = frame.stems.associateBy { it.key }
        val result = ArrayList<OrdinaryBirdStill>(frame.birds.size)
        for (m in frame.birds) {
            val stem = wood[m.stem]
            if (m.kind != "resident-bird" || stem == null) { sink.clearImmediately(); return }
            val r = stem.baseRadiusM + m.mount.along*(stem.tipRadiusM-stem.baseRadiusM)
            if (!r.isFinite() || r <= 0) { sink.clearImmediately(); return }
            val p = sink.ordinaryGrip(stem.key,m.mount.along,m.mount.azimuthRad,r) ?: continue
            if (!p.center.finite() || !p.tangent.unit() || !p.outward.unit() || abs(p.tangent.dot(p.outward)) > 1e-5) continue
            val feet = p.center.advanced(p.outward,r)
            if (feet.finite()) result.add(OrdinaryBirdStill(m.key,feet,p.tangent,p.outward))
        }
        // Socket resolution does not extend a grant. Never present a result from a replaced frame.
        if (permit?.invoke() != true || source?.currentFrame() !== frame || result.isEmpty()) {
            sink.clearImmediately(); return
        }
        sink.replaceOrdinaryStills(result)
        // A synchronous renderer may dispose this binding while accepting a batch.
        if (frameSource === source && revision.get() != null) vsync.postFrameCallback(this)
    }

    fun invalidate() {
        revision.set(null); vsync.removeFrameCallback(this)
        request?.cancel(); request = null
        frameSource?.close(); frameSource = null
        renderer?.clearImmediately()
    }
    override fun close() { invalidate(); renderer = null; permit = null; audience = null; openAccess = null }
}
