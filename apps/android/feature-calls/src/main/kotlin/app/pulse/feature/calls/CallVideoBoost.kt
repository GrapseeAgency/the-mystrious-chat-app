package app.pulse.feature.calls

import android.app.ActivityManager
import android.content.Context
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Build
import android.os.PowerManager
import android.os.SystemClock
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlin.coroutines.resume
import org.webrtc.Camera2Enumerator
import org.webrtc.CameraVideoCapturer
import org.webrtc.RtpSender
import org.webrtc.PeerConnection

/** Extra capture headroom, never a minimum send rate or a way to start media. */
internal class CallVideoBoost(private val context: Context, private val repository: PulseRepository) {
    data class Proof(val binding: PulseRepository, val epoch: String, val owner: String, val deadline: Long)

    fun allowsEnvironment(): Boolean = runCatching {
        if (Build.VERSION.SDK_INT < 29) return false
        val process = ActivityManager.RunningAppProcessInfo()
        ActivityManager.getMyMemoryState(process)
        if (process.importance != ActivityManager.RunningAppProcessInfo.IMPORTANCE_FOREGROUND) return false
        val power = context.getSystemService(PowerManager::class.java) ?: return false
        if (!power.isInteractive || power.isPowerSaveMode || power.currentThermalStatus >= PowerManager.THERMAL_STATUS_MODERATE) return false
        val net = context.getSystemService(ConnectivityManager::class.java) ?: return false
        if (net.isActiveNetworkMetered ||
            net.restrictBackgroundStatus == ConnectivityManager.RESTRICT_BACKGROUND_STATUS_ENABLED) return false
        val caps = net.getNetworkCapabilities(net.activeNetwork ?: return false) ?: return false
        caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED) &&
            caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) &&
            (caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) || caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET))
    }.getOrDefault(false)

    private fun owns(binding: PulseRepository, epoch: String, owner: String): Boolean =
        repository.viewerId == owner && repository.attachmentSessionKey() == epoch &&
            binding.viewerId == owner && binding.attachmentSessionKey() == epoch

    suspend fun prime(voice: Boolean = false): Proof? {
        if (!allowsEnvironment()) return null
        val bound = repository.boundMembership() ?: return null
        val epoch = bound.attachmentSessionKey() ?: return null
        val owner = bound.viewerId ?: return null
        return fetch(bound, epoch, owner, voice)
    }

    suspend fun renewVoice(proof: Proof): Proof? = fetch(proof.binding, proof.epoch, proof.owner, true)

    private suspend fun fetch(bound: PulseRepository, epoch: String, owner: String, voice: Boolean = false): Proof? {
        if (!owns(bound, epoch, owner) || !allowsEnvironment()) return null
        val started = SystemClock.elapsedRealtime()
        val life = withTimeoutOrNull(800) {
            (if (voice) bound.nativeVoiceQualityLeaseMillis() else bound.nativeVideoQualityLeaseMillis()).getOrNull()
        } ?: return null
        val deadline = started + life
        if (life !in 1L..25_000L || deadline <= SystemClock.elapsedRealtime() ||
            !owns(bound, epoch, owner) || !allowsEnvironment()) return null
        return Proof(bound, epoch, owner, deadline)
    }

    fun canStart(proof: Proof?, camera: Camera2Enumerator, name: String): Boolean =
        proof != null && valid(proof) && runCatching {
            camera.getSupportedFormats(name).orEmpty().any {
                it.width == WIDTH && it.height == HEIGHT && it.framerate.max >= FPS * 1000
            }
        }.getOrDefault(false)

    fun fallbackOnCameraFailure(scope: CoroutineScope, fallback: () -> Unit): CameraVideoCapturer.CameraEventsHandler =
        object : CameraVideoCapturer.CameraEventsHandler {
            override fun onCameraError(description: String?) { scope.launch { fallback() } }
            override fun onCameraDisconnected() { scope.launch { fallback() } }
            override fun onCameraFreezed(description: String?) { scope.launch { fallback() } }
            override fun onCameraOpening(cameraName: String?) = Unit
            override fun onFirstFrameAvailable() = Unit
            override fun onCameraClosed() = Unit
        }

    fun valid(proof: Proof): Boolean =
        SystemClock.elapsedRealtime() < proof.deadline && owns(proof.binding, proof.epoch, proof.owner) && allowsEnvironment()

    fun observe(scope: CoroutineScope, initial: Proof, stillOwned: () -> Boolean, withinGroupBudget: () -> Boolean,
                videoPeers: () -> List<PeerConnection>, downshift: () -> Unit): Job = scope.launch {
        var proof = initial
        var nextSample = 0L
        var lowSamples = 0
        while (stillOwned()) {
            if (!valid(proof) || !withinGroupBudget()) break
            if (proof.deadline - SystemClock.elapsedRealtime() <= 10_000L) {
                val latest = fetch(proof.binding, proof.epoch, proof.owner) ?: break
                if (!valid(proof)) break
                proof = latest
            }
            if (!stillOwned() || !valid(proof) || !withinGroupBudget()) break
            val now = SystemClock.elapsedRealtime()
            if (now >= nextSample && proof.deadline - now > 2_000) {
                val peers = videoPeers().take(2)
                var congested = false
                for (peer in peers) {
                    if (!stillOwned() || !valid(proof)) break
                    val constrained = withTimeoutOrNull(500) { readLinkPressure(peer) } == true
                    if (constrained && videoPeers().any { it === peer }) congested = true
                }
                lowSamples = if (congested) lowSamples + 1 else 0
                nextSample = now + 3_000L
                if (lowSamples >= 2 || !valid(proof)) break
            }
            delay(minOf(1_500L, (proof.deadline - SystemClock.elapsedRealtime()).coerceAtLeast(1L)))
        }
        if (stillOwned()) downshift()
    }

    private suspend fun readLinkPressure(peer: PeerConnection): Boolean = suspendCancellableCoroutine { ready ->
        try {
            peer.getStats { report ->
                val samples = report.statsMap
                val pressure = samples.values.asSequence().filter { it.type == "transport" }
                    .mapNotNull { it.members["selectedCandidatePairId"] as? String }
                    .mapNotNull { samples[it] }.filter { it.type == "candidate-pair" }
                    .any { pair ->
                        val rate = (pair.members["availableOutgoingBitrate"] as? Number)?.toDouble()
                        val rtt = (pair.members["currentRoundTripTime"] as? Number)?.toDouble()
                        rate?.let { it.isFinite() && it > 0 && it < 950_000 } == true ||
                            rtt?.let { it.isFinite() && it >= 0.45 } == true
                    }
                if (ready.isActive) ready.resume(pressure)
            }
        } catch (_: Exception) {
            if (ready.isActive) ready.resume(false)
        }
    }

    companion object {
        const val WIDTH = 1920
        const val HEIGHT = 1080
        const val FPS = 24

        // Keep WebRTC's congestion adaptation in charge. Cap only the added video path.
        fun cap(sender: RtpSender?, maxBits: Int): (() -> Unit)? {
            if (sender == null) return null
            val previous = runCatching {
                val params = sender.parameters
                if (params.encodings.isEmpty()) return null
                val before = params.encodings.map { it.maxBitrateBps }
                params.encodings.forEach { e -> e.maxBitrateBps = minOf(e.maxBitrateBps ?: maxBits, maxBits) }
                before.takeIf { sender.setParameters(params) }
            }.getOrNull() ?: return null
            return {
                runCatching {
                    val current = sender.parameters
                    if (current.encodings.size == previous.size) {
                        current.encodings.forEachIndexed { i, e ->
                            if (e.maxBitrateBps == minOf(previous[i] ?: maxBits, maxBits)) e.maxBitrateBps = previous[i]
                        }
                        sender.setParameters(current)
                    }
                }
            }
        }
    }
}
