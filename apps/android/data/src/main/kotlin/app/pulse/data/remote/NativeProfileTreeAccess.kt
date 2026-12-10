package app.pulse.data.remote

import android.app.Activity
import android.app.Application
import android.os.Bundle
import android.os.SystemClock
import app.pulse.domain.repository.ProfileTreeAccess
import app.pulse.domain.repository.ProfileTreeResidentChange
import app.pulse.protocol.ProfileTreeConsent
import app.pulse.protocol.ProfileTreeFrame
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.util.UUID
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import okhttp3.Call
import okhttp3.Callback
import okhttp3.CookieJar
import okhttp3.HttpUrl
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Response

// Memory only. Withdrawal from Settings fences existing render handles, not just the handle that sent it.
// New handles remain unable to display this subject after a lost ACK until withdrawal is confirmed.
private object TreeProcessFence {
    data class Subject(val gateway: String, val subject: String)
    private var epoch = UUID.randomUUID()
    private val withdrawing = HashMap<Subject,UUID>()
    // Empty unless an explicitly requested, authenticated frame was actually admitted for display.
    private val displays = mutableSetOf<MutableStateFlow<Boolean>>()
    @Synchronized fun arm(ticket: UUID, key: Subject): MutableStateFlow<Boolean>? =
        if (canShow(ticket,key)) MutableStateFlow(true).also { displays.add(it) } else null
    fun retire(watch: MutableStateFlow<Boolean>) {
        synchronized(this) { displays.remove(watch) }
        watch.value = false
    }
    @Synchronized fun stamp() = epoch
    @Synchronized fun canShow(ticket: UUID, key: Subject) = ticket == epoch && key !in withdrawing
    fun withdraw(ticket: UUID, key: Subject): UUID? {
        val (stamp, retired) = synchronized(this) {
            if (ticket != epoch) return null
            epoch = UUID.randomUUID(); withdrawing[key] = epoch
            epoch to displays.toList().also { displays.clear() }
        }
        // The process epoch is already fenced. Do not resume collectors under the process lock.
        retired.forEach { it.value = false }
        return stamp
    }
    @Synchronized fun confirmed(key: Subject, stamp: UUID) {
        if (withdrawing[key] == stamp) withdrawing.remove(key)
    }
}

// Never serialized, journaled, cached, logged or attached to a generic connection result.
internal class NativeResidentPost(val scene: String, val from: String, val proof: String, val kind: String) {
    val id = UUID.randomUUID()
    var directScope: String? = null
        private set
    fun readDirect(raw: String) {
        directScope = if (raw.length <= 8192) app.pulse.protocol.ProfileTreeWire.directResidentScope(raw.encodeToByteArray(),kind,scene,from) else null
    }
    fun body() = buildJsonObject { put("policyVersion",1); put("sceneKey",scene); put("scopeKey",from); put("proof",proof) }
}

internal class NativeProfileTreeAccess private constructor(
    private val application: Application, private val origin: HttpUrl, private val owner: String, private val subject: String,
    private val credential: String, private val identityAndSurfaceCurrent: () -> Boolean,
    private val releaseEnabled: Boolean, private val now: () -> Long,
) : ProfileTreeAccess {
    companion object {
        // No renderer/consent surface is enabled by this integration. Withdrawal is deliberately independent.
        private const val SURFACE_RELEASED = false
        private const val RESIDENT_REVIEW_RELEASED = false
        private val proofFormat = Regex("[1-9][0-9]{0,18}[.][0-9a-f]{24}")
        private val identifier = Regex("[A-Za-z0-9_-]{1,128}")
        private val credentialFormat = Regex("[0-9a-f]{64}")
        private val ttlFormat = Regex("[1-9][0-9]{0,3}")
        private val transport = OkHttpClient.Builder().cache(null).cookieJar(CookieJar.NO_COOKIES)
            .followRedirects(false).followSslRedirects(false).retryOnConnectionFailure(false)
            .callTimeout(5,TimeUnit.SECONDS).build()
        fun open(application: Application, base: String, owner: String, subject: String, token: String, stillCurrent: () -> Boolean): ProfileTreeAccess? {
            val origin=base.toHttpUrlOrNull() ?: return null
            if (!origin.isHttps || origin.username.isNotEmpty() || origin.password.isNotEmpty() ||
                origin.query!=null || origin.fragment!=null || !identifier.matches(owner) ||
                !identifier.matches(subject) || !credentialFormat.matches(token) || !stillCurrent()) return null
            val handle = NativeProfileTreeAccess(application, origin, owner, subject, token, stillCurrent,
                SURFACE_RELEASED, SystemClock::elapsedRealtime)
            application.registerActivityLifecycleCallbacks(handle.lifecycle)
            if (!stillCurrent()) { handle.close(); return null }
            return handle
        }
    }

    private class Rejected: IOException("Profile Tree could not be confirmed.")
    private class Payload(val bytes: ByteArray, val ttl: Long?, val review: String?)
    private val timers=CoroutineScope(SupervisorJob()+Dispatchers.Default)
    private var expiry: Job?=null
    private val displaySubject = TreeProcessFence.Subject(origin.toString().trimEnd('/'), subject)
    private var processEpoch = TreeProcessFence.stamp()
    private var closed=false
    private var withdrawn=false
    private var ticket=UUID.randomUUID()
    private var reviewTicket=UUID.randomUUID()
    private var reviewed: ProfileTreeConsent?=null
    private var frame: ProfileTreeFrame?=null
    private var deadline=0L
    private var lifetime: MutableStateFlow<Boolean>? = null
    private var residentProof: String? = null
    private class Pending(val id: UUID, val scene: String, val kind: String, val end: Long, var to: String? = null, var read: UUID? = null)
    private var pending: Pending? = null
    private var pendingExpiry: Job? = null

    // Strict by design: even a transient pause (including a different activity) retires this handle.
    // The next foreground appearance must request a new binding and a new review.
    private val lifecycle = object : Application.ActivityLifecycleCallbacks {
        override fun onActivityPaused(activity: Activity) = close()
        override fun onActivityStopped(activity: Activity) = close()
        override fun onActivityDestroyed(activity: Activity) = close()
        override fun onActivityCreated(activity: Activity, state: Bundle?) = Unit
        override fun onActivityStarted(activity: Activity) = Unit
        override fun onActivityResumed(activity: Activity) = Unit
        override fun onActivitySaveInstanceState(activity: Activity, state: Bundle) = Unit
    }

    private fun current(): Boolean = try { !closed && processEpoch == TreeProcessFence.stamp() && identityAndSurfaceCurrent() } catch (_:Exception){ false }
    private fun retireLifetime() {
        val previous = lifetime; lifetime = null
        if (previous != null) TreeProcessFence.retire(previous)
    }
    private fun clearFrame() { expiry?.cancel(); expiry=null; frame=null; deadline=0; residentProof=null; retireLifetime() }
    private fun forgetResident() { pendingExpiry?.cancel(); pendingExpiry=null; pending=null }
    @Synchronized override fun currentFrameLifetime(): StateFlow<Boolean>? {
        if (currentFrame() == null) return null
        val watch = lifetime ?: TreeProcessFence.arm(processEpoch, displaySubject)?.also { lifetime = it } ?: return null
        return if (watch.value) watch.asStateFlow() else null
    }
    private fun retireFor(stamp: UUID) {
        ticket=stamp; reviewTicket=UUID.randomUUID(); reviewed=null; forgetResident(); clearFrame()
    }
    @Synchronized override fun invalidate() = retireFor(UUID.randomUUID())
    @Synchronized override fun close() {
        if (closed) return
        closed=true; invalidate(); timers.cancel()
        application.unregisterActivityLifecycleCallbacks(lifecycle)
    }
    @Synchronized override fun currentFrame(): ProfileTreeFrame? {
        if (!releaseEnabled || withdrawn || !current() || !TreeProcessFence.canShow(processEpoch,displaySubject)) {
            forgetResident(); clearFrame(); return null
        }
        if (now()>=deadline) { clearFrame(); return null }
        return frame
    }

    @Synchronized internal fun beginResidentPost(base: String, actor: String, token: String,
        action: String, prior: String): NativeResidentPost? {
        if (!RESIDENT_REVIEW_RELEASED || actor != owner || subject != owner || token != credential ||
            base.toHttpUrlOrNull()?.toString()?.trimEnd('/') != displaySubject.gateway) return null
        val kind = when { action == "accept" && prior == "incoming" -> "accepted"
            action == "remove" && prior == "connected" -> "removed"; else -> return null }
        val admitted = currentFrame() ?: return null
        val post = NativeResidentPost(admitted.sceneKey, admitted.scopeKey, residentProof ?: return null, kind)
        val end = deadline
        // Retire old geometry and invalidate in-flight reads BEFORE the relationship changes.
        val stamp = UUID.randomUUID()
        retireFor(stamp)
        // Retirement observers can synchronously close, invalidate or start another read.
        if (!current() || ticket!=stamp || withdrawn || !TreeProcessFence.canShow(processEpoch,displaySubject) || now()>=end) return null
        val id = post.id
        pending = Pending(id,post.scene,kind,end)
        pendingExpiry = timers.launch { delay((end-now()).coerceAtLeast(0))
            synchronized(this@NativeProfileTreeAccess) { if (pending?.id == id) forgetResident() }
        }
        return post
    }
    @Synchronized internal fun settleResidentPost(post: NativeResidentPost) {
        val p = pending ?: return
        if (p.id != post.id) return
        if (p.to != null || !current() || withdrawn || !TreeProcessFence.canShow(processEpoch,displaySubject) ||
            now()>=p.end || post.directScope == null) { forgetResident(); return }
        p.to = post.directScope
    }
    @Synchronized override fun takeResidentChange(): ProfileTreeResidentChange? {
        val p = pending ?: return null
        forgetResident()
        val fresh = currentFrame() ?: return null
        if (p.read != ticket || now()>=p.end || fresh.sceneKey != p.scene || fresh.scopeKey != p.to) return null
        return when (p.kind) { "accepted" -> ProfileTreeResidentChange.Accepted
            "removed" -> ProfileTreeResidentChange.Removed; else -> null }
    }

    private fun address(frameRead:Boolean, residentReview:Boolean):HttpUrl {
        val b=origin.newBuilder()
        if (origin.encodedPath.endsWith("/")) b.removePathSegment(origin.pathSize-1)
        b.addPathSegments("api/anuxeve/profile-tree")
        if (frameRead) b.addPathSegment("v1").addPathSegment(subject) else b.addPathSegment("enrollment")
        b.addQueryParameter("ownerId",owner)
        if (residentReview) b.addQueryParameter("residentReview","1")
        return b.build()
    }

    private suspend fun exchange(frameRead:Boolean, body:String?=null, residentReview:Boolean=false):Payload {
        if (!synchronized(this){current()}) throw Rejected()
        val target=address(frameRead,residentReview)
        val builder=Request.Builder().url(target).header("Authorization","Bearer "+credential)
            .header("Accept","application/json").header("Cache-Control","no-cache, no-store")
        if(body!=null) builder.put(body.toRequestBody("application/json".toMediaType()))
        val call=transport.newCall(builder.build())
        return suspendCancellableCoroutine { continuation ->
            continuation.invokeOnCancellation {call.cancel()}
            call.enqueue(object: Callback {
                override fun onFailure(call:Call,e:IOException) {continuation.resumeWith(Result.failure(Rejected()))}
                override fun onResponse(call:Call,response:Response) {
                    val result=try {response.use { r ->
                        val media=r.body?.contentType()
                        val controls=r.headers.values("Cache-Control").flatMap {it.split(',')}.map{it.trim().lowercase()}
                        val vary=r.headers.values("Vary").flatMap {it.split(',')}.map{it.trim().lowercase()}
                        val content=r.body ?: throw Rejected()
                        val cap=if(frameRead) 512*1024 else 4096
                        if(r.code!=200 || r.request.url!=target || media?.type!="application" || media?.subtype!="json" ||
                            "no-store" !in controls || "private" !in controls || "authorization" !in vary ||
                            content.contentLength()>cap) throw Rejected()
                        val ttl=if(frameRead) r.headers.values("X-Tree-Display-For-Ms").singleOrNull()?.takeIf(ttlFormat::matches)
                            ?.toLongOrNull()?.takeIf{it in 1L..5000L} ?: throw Rejected() else null
                        val out=ByteArrayOutputStream();val buffer=ByteArray(8192)
                        content.byteStream().use { input -> while(true){
                            val n=input.read(buffer);if(n<0)break
                            if(n==0 || n>cap-out.size())throw Rejected()
                            out.write(buffer,0,n)
                        }}
                        val proof=if (residentReview) r.headers.values("X-Tree-Resident-Review").singleOrNull()?.takeIf(proofFormat::matches) else null
                        Result.success(Payload(out.toByteArray(),ttl,proof))
                    }}catch (_:Exception){ Result.failure(Rejected()) }
                    continuation.resumeWith(result)
                }
            })
        }
    }

    private suspend fun readConsent(body: String? = null): ProfileTreeConsent {
        val bytes = exchange(false,body).bytes
        return try { app.pulse.protocol.ProfileTreeWire.consent(bytes) } catch (_:Exception) { throw Rejected() }
    }

    override suspend fun reviewConsent():ProfileTreeConsent {
        val id=synchronized(this){if(subject!=owner || !current())throw Rejected();reviewed=null;UUID.randomUUID().also{reviewTicket=it}}
        val result=readConsent()
        return synchronized(this){if(!current() || reviewTicket!=id)throw Rejected(); reviewed=result; result}
    }
    override suspend fun applyUserChoice(review:ProfileTreeConsent,active:Boolean):ProfileTreeConsent {
        val id=synchronized(this){
            if(subject!=owner || !current() || reviewed!==review || active&&(!releaseEnabled||!review.canEnroll||withdrawn||!TreeProcessFence.canShow(processEpoch,displaySubject)))throw Rejected()
            invalidate()
            // Do not resurrect even on a lost response or a conflicting revision. Reopen after an explicit fresh review.
            if(!active) {
                processEpoch = TreeProcessFence.withdraw(processEpoch,displaySubject) ?: throw Rejected()
                withdrawn = true
            }
            reviewTicket
        }
        val body=buildJsonObject {put("active",active);put("expectedRevision",review.revision);put("policyVersion",1)}.toString()
        val proof=readConsent(body)
        val expected=review.revision + if(review.active==active) 0L else 1L
        synchronized(this){
            if(!current() || reviewTicket!=id || proof.active!=active || proof.revision!=expected)throw Rejected()
            if (!active) TreeProcessFence.confirmed(displaySubject,processEpoch)
        }
        return proof
    }
    override suspend fun refreshFrame() = refresh(false)
    override suspend fun reviewResidentChange(): Boolean {
        if (!RESIDENT_REVIEW_RELEASED || !releaseEnabled || subject != owner) return false
        refresh(true)
        return synchronized(this) { currentFrame() != null && residentProof != null }
    }
    private suspend fun refresh(askResident: Boolean) {
        val id=synchronized(this) {
            if(!releaseEnabled || withdrawn || !current() || !TreeProcessFence.canShow(processEpoch,displaySubject)){invalidate();throw Rejected()}
            // A read started before the POST is confirmed can never be its replacement grant.
            val p = pending
            if (p != null && p.to == null) throw Rejected()
            val id = UUID.randomUUID()
            if (askResident || p?.read != null) forgetResident() else p?.read = id
            residentProof=null
            id.also{ticket=it}
        }
        val start=now()
        try {
            val packet=exchange(true,residentReview=askResident)
            val candidate = withContext(Dispatchers.Default) {
                app.pulse.protocol.ProfileTreeWire.frame(packet.bytes, visitor = subject != owner)
            }
            val until=start+(packet.ttl ?: throw Rejected())
            synchronized(this){
                if(ticket!=id || !current() || withdrawn || !TreeProcessFence.canShow(processEpoch,displaySubject) || now()>=until)throw Rejected()
                if(frame?.let(candidate::canInterpolateFrom)!=true)clearFrame() else retireLifetime()
                if(ticket!=id || !current() || withdrawn || !TreeProcessFence.canShow(processEpoch,displaySubject) || now()>=until)throw Rejected()
                if (pending?.let { it.read != id || it.scene != candidate.sceneKey || it.to != candidate.scopeKey || now()>=it.end } == true) forgetResident()
                expiry?.cancel();frame=candidate;deadline=until;residentProof=packet.review
                expiry=timers.launch{delay((until-now()).coerceAtLeast(0));synchronized(this@NativeProfileTreeAccess){
                    if(deadline==until && frame===candidate)clearFrame()
                }}
            }
        }catch(e:Exception){
            synchronized(this){if(ticket==id){forgetResident();clearFrame()}}
            if(e is CancellationException)throw e
            throw Rejected()
        }
    }
}
