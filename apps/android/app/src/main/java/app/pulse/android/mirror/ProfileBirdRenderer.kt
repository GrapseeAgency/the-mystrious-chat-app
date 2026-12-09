package app.pulse.android.mirror

import androidx.annotation.MainThread
import app.pulse.protocol.ProfileTreeFrame
import app.pulse.protocol.TreeStem
import java.lang.ref.WeakReference
import kotlin.math.abs
import kotlin.math.sqrt

internal data class PerchVector(val x: Double, val y: Double, val z: Double) {
    fun dot(b: PerchVector) = x*b.x + y*b.y + z*b.z
    fun advanced(d: PerchVector, s: Double) = PerchVector(x+d.x*s, y+d.y*s, z+d.z*s)
    fun scaled(s: Double) = PerchVector(x*s,y*s,z*s)
    fun normalized() = scaled(1.0/sqrt(dot(this)))
    fun cross(b: PerchVector) = PerchVector(y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x)
    fun floatSafe() = x.toFloat().isFinite() && y.toFloat().isFinite() && z.toFloat().isFinite()
    fun unit() = finite() && abs(dot(this)-1.0) < 1e-5
    fun finite() = x.isFinite() && y.isFinite() && z.isFinite()
}

internal data class DeformedPerch(val center: PerchVector, val tangent: PerchVector, val outward: PerchVector)
internal data class OrdinaryFootPair(
    val stem: String, val along: Double, val azimuthRad: Double, val radiusM: Double,
    val leftContact: PerchVector, val rightContact: PerchVector, val narrow: Double, val wide: Double,
)
internal data class OrdinaryPerchProof(
    val leftFits: Boolean, val rightFits: Boolean, val bodyClear: Boolean, val loadVerified: Boolean,
) { val usable get() = leftFits && rightFits && bodyClear && loadVerified }

// Immutable for ONE actual deformation/camera/visibility/asset revision; no accepted art => no wood.
// Never substitute an authored preview socket or rest pose. Contact is in root-collar, RH +Y-up metres.
@MainThread internal interface ProfilePerchWood {
    val sceneKey: String
    val scopeKey: String
    val orderedWood: List<TreeStem>
    fun sampleVisibleSocket(stem: String, along: Double, azimuthRad: Double): DeformedPerch?
    // Both requested footprints at ONE shared morph, with local curvature/taper/clearance and independently
    // established bearing capacity. A radius, two points or a social mark does not constitute that proof.
    fun certifyOrdinaryPair(pair: OrdinaryFootPair, avoiding: List<OrdinaryFootPair>): OrdinaryPerchProof?
}

internal data class OrdinaryBirdStill(
    val mark: String, val feetCenter: PerchVector, val xTangent: PerchVector, val yOutward: PerchVector,
    val gripNarrow: Double, val gripWide: Double,
) {
    val assetRole get() = "anuxeve.avifauna.ordinary.v1"
    val clip get() = "perch_idle"
    val seconds get() = 0.0
    val rootNode get() = "Mount"
    // RH column-major transform in metres, +X twig / +Y bark normal / -Z beak. Fill a caller-owned
    // transient buffer at final presentation, never a screen projection or a second wind animation.
    fun writeRootTransform(out: FloatArray, offset: Int = 0) {
        require(offset >= 0 && offset <= out.size-16)
        fun column(i: Int, v: PerchVector, w: Float) {
            out[i] = v.x.toFloat(); out[i+1] = v.y.toFloat(); out[i+2] = v.z.toFloat(); out[i+3] = w
        }
        column(offset,xTangent,0f); column(offset+4,yOutward,0f)
        column(offset+8,xTangent.cross(yOutward),0f); column(offset+12,feetCenter,1f)
    }
    // Absolute grip_narrow / grip_wide AFTER sampling perch_idle(0), never additive on last frame's weights.
}

/** One slot per physical bird layer. queuePaint gets only an opaque ticket, never old models to cache.
 * The final paint must use this slot's presentIfCurrent, not a delayed write of previously read matrices.
 * maskAndDiscard must hide the layer and drop all queued/native instances and compositor buffers.
 * A GPU completion must never unmask it independently. No slot or platform surface is installed by default. */
@MainThread internal class ProfileBirdSurface(
    private val readWood: () -> ProfilePerchWood?,
    private val queuePaint: (ProfileBirdSubmission) -> Unit,
    private val maskAndDiscard: () -> Unit,
) {
    private var owner: WeakReference<ProfileBirdRenderer>? = null
    private var pending: ProfileBirdSubmission? = null
    private var generation = 0L
    init { maskAndDiscard() }

    internal val presentedWood get() = readWood()
    internal fun belongsTo(renderer: ProfileBirdRenderer) = owner?.get() === renderer
    internal fun claim(renderer: ProfileBirdRenderer) {
        val old = owner?.get()
        generation++; owner = WeakReference(renderer); pending = null
        if (old !== renderer) old?.lostSurface()
        if (belongsTo(renderer)) maskAndDiscard()
    }
    internal fun queue(renderer: ProfileBirdRenderer, ticket: ProfileBirdSubmission) {
        if (!belongsTo(renderer)) return
        pending = ticket; queuePaint(ticket)
    }
    internal fun erase(renderer: ProfileBirdRenderer) {
        if (!belongsTo(renderer)) return
        generation++; pending = null; maskAndDiscard()
    }
    internal fun release(renderer: ProfileBirdRenderer) {
        if (!belongsTo(renderer)) return
        generation++; pending = null; owner = null; maskAndDiscard()
    }
    fun presentIfCurrent(ticket: ProfileBirdSubmission, present: (List<OrdinaryBirdStill>) -> Unit): Boolean {
        if (pending !== ticket) return false
        pending = null
        val before = generation
        var began = false
        try {
            return owner?.get()?.consume(ticket) { rows -> began = true; present(rows) } == true && generation == before
        } finally {
            // If external paint synchronously replaced/retired a surface, mask once more AFTER it returned.
            // Stale tickets rejected before entering paint never erase a newer owner's valid pixels.
            if (began && generation != before) { pending = null; owner?.get()?.woodChanged(); maskAndDiscard() }
        }
    }
    // Signal cull, loss, and every camera/deformation/asset revision BEFORE presenting changed wood.
    fun woodChanged() { owner?.get()?.woodChanged() }
}

// A deferred platform callback may outlive a view. Its ticket carries no pose, mark, wood or owner.
internal class ProfileBirdSubmission internal constructor()

/** Unmounted renderer adapter. Inactive geometry or an absent fit is an empty layer, not a decorative bird. */
@MainThread internal class ProfileBirdRenderer(private val surface: ProfileBirdSurface) {
    private var session: Any? = null
    private var wake: (() -> Unit)? = null
    private var queued: ProfileBirdSubmission? = null
    private var stills: List<OrdinaryBirdStill>? = null
    private var wood: ProfilePerchWood? = null
    private var permit: (() -> Boolean)? = null
    private var presented = false
    private var serial = 0L

    private var displaced: (() -> Unit)? = null
    internal fun attach(key: Any, requestLocalFrame: () -> Unit, onDisplaced: () -> Unit) {
        val old = displaced
        session = key; wake = requestLocalFrame; displaced = onDisplaced; clear()
        old?.invoke()
        if (session === key) surface.claim(this)
    }
    internal fun owns(key: Any) = session === key && surface.belongsTo(this)
    internal fun detach(key: Any) {
        if (session !== key) return
        session = null; wake = null; displaced = null; clear(); surface.release(this)
    }
    internal fun lostSurface() {
        val notify = displaced
        session = null; wake = null; displaced = null; clear(); notify?.invoke()
    }
    internal fun revoke(key: Any) { if (owns(key)) clear() }
    internal fun woodChanged() { clear(); wake?.invoke() }
    internal fun hasPixelsOrWork(key: Any) = owns(key) && (presented || queued != null)
    internal fun retainedIsCurrent(key: Any): Boolean {
        if (!hasPixelsOrWork(key)) return false
        val generation = serial
        val here = surface.presentedWood
        if (permit?.invoke() != true) { if (serial == generation) clear(); return false }
        if (serial != generation) return false
        if (here !== wood) { woodChanged(); return false }
        return true
    }

    private fun clear() {
        val dirty = queued != null || presented
        serial++; queued = null; stills = null; wood = null; permit = null; presented = false
        if (dirty) surface.erase(this)
    }

    internal fun stage(key: Any, frame: ProfileTreeFrame, current: () -> Boolean) {
        if (!owns(key)) return
        clear()
        val generation = serial
        if (!owns(key) || frame.birds.size !in 1..32 || frame.stems.size !in 1..384 || !current()) return
        val tree = surface.presentedWood ?: return
        if (tree.sceneKey != frame.sceneKey || tree.scopeKey != frame.scopeKey || tree.orderedWood != frame.stems) return
        val stems = frame.stems.associateBy { it.key }
        if (stems.size != frame.stems.size) return
        val used = HashSet<String>()
        val accepted = ArrayList<OrdinaryBirdStill>(frame.birds.size)
        val occupied = ArrayList<OrdinaryFootPair>(frame.birds.size)
        for (mark in frame.birds) {
            if (mark.kind != "resident-bird" || !used.add(mark.key)) return
            val stem = stems[mark.stem] ?: return
            val along = mark.mount.along
            val angle = mark.mount.azimuthRad
            val r = stem.baseRadiusM + along*(stem.tipRadiusM - stem.baseRadiusM)
            if (!r.isFinite() || r !in MIN_RADIUS..MAX_RADIUS) continue
            val p = tree.sampleVisibleSocket(stem.key, along, angle) ?: continue
            if (!p.center.finite() || !p.tangent.unit() || !p.outward.unit() || abs(p.tangent.dot(p.outward)) > 1e-5) continue
            // |T·up| <= sin(25°); outward·normalize(up - (up·T)T) >= cos(20°).
            val tangent = p.tangent.normalized()
            val outward = p.outward.advanced(tangent,-p.outward.dot(tangent)).normalized()
            val rise = tangent.y
            if (abs(rise) > MAX_RISE) continue
            val upDot = (outward.y - rise*outward.dot(tangent)) / sqrt(1.0-rise*rise)
            if (!upDot.isFinite() || upDot < MIN_UP) continue
            val feet = p.center.advanced(outward,r)
            val left = feet.advanced(tangent,-HALF_SPAN); val right = feet.advanced(tangent,HALF_SPAN)
            if (!feet.floatSafe() || !left.floatSafe() || !right.floatSafe() || left == right) continue
            val narrow = ((NOMINAL-r)/(NOMINAL-MIN_RADIUS)).coerceIn(0.0,1.0)
            val wide = ((r-NOMINAL)/(MAX_RADIUS-NOMINAL)).coerceIn(0.0,1.0)
            val pair = OrdinaryFootPair(stem.key,along,angle,r,left,right,narrow,wide)
            if (tree.certifyOrdinaryPair(pair, occupied.toList())?.usable != true) continue
            occupied.add(pair)
            accepted.add(OrdinaryBirdStill(mark.key,feet,tangent,outward,narrow,wide))
        }
        if (accepted.isEmpty() || surface.presentedWood !== tree || !current() || serial != generation || !owns(key)) return
        val submission = ProfileBirdSubmission()
        wood = tree; permit = current; stills = accepted.toList(); queued = submission
        surface.queue(this,submission)
    }

    internal fun consume(ticket: ProfileBirdSubmission, present: (List<OrdinaryBirdStill>) -> Unit): Boolean {
        if (queued !== ticket) return false // cancelled/replayed/another visit: do not clear its replacement
        val generation = serial
        if (surface.presentedWood !== wood || permit?.invoke() != true || serial != generation) {
            if (queued === ticket) clear(); return false
        }
        val batch = stills ?: return false
        queued = null; stills = null; presented = true // one-shot; the adapter does not retain last-frame matrices
        try { present(batch) } catch (e: Exception) { if (serial == generation) clear(); throw e }
        if (serial != generation) return false
        if (surface.presentedWood !== wood || permit?.invoke() != true || serial != generation) {
            if (serial == generation) clear(); return false
        }
        return true
    }

    private companion object {
        // Validated ordinary straight-cylinder art envelope (metres); NEVER an art release or strength rule.
        const val MIN_RADIUS = 0.00287663
        const val NOMINAL = 0.00394058
        const val MAX_RADIUS = 0.00500454
        const val HALF_SPAN = 0.00961966
        const val MAX_RISE = 0.42261826174069944
        const val MIN_UP = 0.9396926207859084
    }
}
