package app.pulse.feature.calls

import android.os.SystemClock
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull
import org.webrtc.PeerConnection
import org.webrtc.RtpParameters
import org.webrtc.RtpSender
import kotlin.coroutines.resume

/** A local sender-only higher Opus payload ceiling. No codec, SDP, mic or route changes. */
internal class CallVoiceQuality(private val eligibility: CallVideoBoost) {
    private val adaptive = runCatching {
        RtpParameters.Encoding::class.java.getField("adaptiveAudioPacketTime").takeIf { it.type == Boolean::class.javaPrimitiveType }
    }.getOrNull()

    fun observe(scope: CoroutineScope, peer: PeerConnection, sender: RtpSender,
                owned: () -> Boolean, voiceRoute: () -> Boolean): Job = scope.launch {
        val field = adaptive ?: return@launch
        var baseline: Boolean? = null
        var appliedBits: Int? = null
        try {
            val until = SystemClock.elapsedRealtime() + 25_000
            while (owned() && peer.connectionState() != PeerConnection.PeerConnectionState.CONNECTED &&
                SystemClock.elapsedRealtime() < until) delay(600)
            if (!owned() || !voiceRoute() || !eligibility.allowsEnvironment() ||
                peer.connectionState() != PeerConnection.PeerConnectionState.CONNECTED) return@launch
            var proof = eligibility.prime(voice = true) ?: return@launch
            repeat(6) {
                if (appliedBits != null) return@repeat
                if (!owned() || !voiceRoute() || !eligibility.valid(proof)) return@launch
                val first = withTimeoutOrNull(550) { healthyOpus(peer) }
                delay(1_100)
                if (!owned() || !voiceRoute() || !eligibility.valid(proof)) return@launch
                if (first != null && first == withTimeoutOrNull(550) { healthyOpus(peer) }) {
                    if (!owned() || !voiceRoute() || !eligibility.valid(proof)) return@launch
                    val params = sender.parameters
                    val encoding = params.encodings.singleOrNull() ?: return@launch
                    if (encoding.maxBitrateBps != null) return@launch // do not override pre-existing limits
                    val before = runCatching { field.getBoolean(encoding) }.getOrNull() ?: return@launch
                    if (runCatching {
                            field.setBoolean(encoding, true)
                            encoding.maxBitrateBps = first
                            sender.setParameters(params)
                        }.getOrDefault(false)) {
                        baseline = before
                        appliedBits = first
                    }
                }
            }
            val applied = appliedBits ?: return@launch
            while (owned() && voiceRoute() && eligibility.valid(proof)) {
                delay(1_400)
                if (!owned() || !voiceRoute() || !eligibility.valid(proof) ||
                    withTimeoutOrNull(550) { healthyOpus(peer) } != applied) break
                if (proof.deadline - SystemClock.elapsedRealtime() <= 9_000) {
                    proof = eligibility.renewVoice(proof) ?: break
                }
            }
        } finally {
            val before = baseline
            if (owned() && appliedBits != null && before != null) runCatching {
                val params = sender.parameters
                val encoding = params.encodings.singleOrNull() ?: return@runCatching
                if (encoding.maxBitrateBps == appliedBits) {
                    encoding.maxBitrateBps = null
                    if (field.getBoolean(encoding)) field.setBoolean(encoding, before)
                    sender.setParameters(params)
                }
            }
        }
    }

    private suspend fun healthyOpus(peer: PeerConnection): Int? = suspendCancellableCoroutine { done ->
        val sdp = peer.remoteDescription?.description
        if (sdp == null) { done.resume(null); return@suspendCancellableCoroutine }
        try {
            peer.getStats { report ->
                val rows = report.statsMap
                val outbound = rows.values.singleOrNull {
                    it.type == "outbound-rtp" && (it.members["kind"] ?: it.members["mediaType"]) == "audio"
                }
                val codec = (outbound?.members?.get("codecId") as? String)?.let { rows[it] }
                val transport = (outbound?.members?.get("transportId") as? String)?.let { rows[it] }
                val path = (transport?.members?.get("selectedCandidatePairId") as? String)?.let { rows[it] }
                val capacity = (path?.members?.get("availableOutgoingBitrate") as? Number)?.toDouble()
                val rtt = (path?.members?.get("currentRoundTripTime") as? Number)?.toDouble()
                val pt = (codec?.members?.get("payloadType") as? Number)?.toInt()
                val budget = if (codec?.members?.get("mimeType")?.toString()?.equals("audio/opus", ignoreCase = true) == true &&
                    (codec?.members?.get("clockRate") as? Number)?.toInt() == 48_000 && pt != null &&
                    path?.type == "candidate-pair" && capacity != null && capacity.isFinite() && capacity >= 550_000 &&
                    rtt != null && rtt.isFinite() && rtt in 0.001..0.20) remoteBudget(sdp, pt) else null
                if (done.isActive) done.resume(budget)
            }
        } catch (_: Exception) {
            if (done.isActive) done.resume(null)
        }
    }

    private fun remoteBudget(sdp: String, pt: Int): Int? {
        if (pt !in 0..127 || sdp.length > 16_000) return null
        val audio = sdp.replace("\r\n", "\n").split("\nm=").drop(1).filter {
            val line = it.substringBefore('\n').split(' ')
            line.size >= 4 && line.first() == "audio" && line[1] != "0" && pt.toString() in line.drop(3)
        }.singleOrNull() ?: return null
        val rtpmap = audio.lineSequence().map { it.trim().lowercase() }.filter { it.startsWith("a=rtpmap:$pt ") }.toList()
        if (rtpmap.size != 1 || rtpmap.single().substringAfter(' ') !in
            setOf("opus/48000", "opus/48000/1", "opus/48000/2")) return null
        val declared = audio.lineSequence().filter { it.trim().startsWith("a=fmtp:$pt ") }
            .flatMap { it.substringAfter(' ').split(';').asSequence() }.map { it.trim() }
            .filter { it.startsWith("maxaveragebitrate", ignoreCase = true) }.toList()
        if (declared.size > 1) return null
        val peerCap = declared.singleOrNull()?.let { it.substringAfter('=', "").trim().toIntOrNull() ?: return null } ?: 48_000
        return minOf(peerCap, 48_000).takeIf { it >= 40_000 }
    }
}
