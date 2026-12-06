package app.pulse.data.repository

import app.pulse.core.result.PulseResult
import app.pulse.data.remote.GoRoomPage
import app.pulse.data.remote.PulseApi
import app.pulse.data.remote.goRoomId
import app.pulse.domain.repository.PulseEvent
import app.pulse.protocol.SpaceStatePayload
import app.pulse.protocol.StageEndedPayload
import app.pulse.protocol.StageStatePayload
import app.pulse.protocol.VoiceChunkPayload
import app.pulse.protocol.VoicePttPayload
import app.pulse.protocol.VoiceRosterPayload
import app.pulse.protocol.VoiceTranscriptPayload
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.selects.select
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.long
import kotlinx.serialization.json.put
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong

/** Durable chat and ephemeral room audio are separate. No audio is replayed
 * on reconnect and no captured frame can cross an admission or PTT gate. */
internal class GoRoomRelay(
    private val api: PulseApi,
    private val owner: String,
    private val current: () -> Boolean,
    private val available: () -> Boolean,
    private val readiness: (Boolean?) -> Unit,
    private val deliver: suspend (PulseEvent) -> Unit,
) {
    private class Seat(val room: String) {
        val attempt = UUID.randomUUID().toString().replace("-", "")
        @Volatile var instance: String? = null
        @Volatile var gate = 0L
        var order = 0L
        var voicePlaneVersion = false
        var confirmedStagePlane = false
        var reviewedStageHost = false
        var mediaSequence = 0L
        var wanted = linkedMapOf<String, JsonObject>()
        var rejoin = 0
    }
    private data class ReviewedStageIntent(val seat: Seat, val acceptedAt: Long)
    private sealed interface Work {
        data class Intent(val room: String, val name: String, val fields: JsonObject, val press: Long? = null,
                          val stage: ReviewedStageIntent? = null) : Work
        data class Recover(val seat: Seat, val status: Int?) : Work
        data class Audio(val seat: Seat, val gate: Long, val event: String, val fields: JsonObject, val lane: Long) : Work
    }
    private val controls = Channel<Work>(32)
    private val audio = Channel<Work.Audio>(3, BufferOverflow.DROP_OLDEST)
    private val motion = Channel<Work.Intent>(Channel.CONFLATED)
    @Volatile private var active: Seat? = null
    private val latestPress = AtomicLong()
    private val audioLane = AtomicLong()

    suspend fun submit(room: String, event: String, fields: JsonObject = JsonObject(emptyMap())) {
        if (!current() || !goRoomId.matches(room)) return
        if (event == "voice:chunk" || event == "voice:transcript") {
            val seat = active ?: return
            val gate = seat.gate
            if (available() && seat.room == room && (gate > 0 || event == "voice:transcript"))
                audio.trySend(Work.Audio(seat, gate, event, fields, audioLane.get()))
            return
        }
        if (!available() && !event.endsWith(":leave") && event != "voice:ptt") return
        if (event == "space:move") { motion.trySend(Work.Intent(room, event, fields)); return }
        if (event in setOf("stage:join", "stage:leave", "stage:end")) audioLane.incrementAndGet()
        val press = if (event == "voice:ptt") latestPress.incrementAndGet() else null
        if (press != null || event == "voice:leave" || event == "stage:leave" || event == "stage:end") {
            active?.takeIf { it.room == room }?.gate = 0
        }
        val stage = if (event in setOf("stage:approve", "stage:mute", "stage:end", "stage:claim")) {
            val seat = active
            val claiming = event == "stage:claim"
            val proof = (fields[if (claiming) "hostReview" else "moderationProof"] as? kotlinx.serialization.json.JsonPrimitive)?.content
            if (seat == null || seat.room != room || seat.instance == null ||
                proof == null || !app.pulse.protocol.validStageModerationProof(proof)) {
                deliver(PulseEvent.StageModerationUnconfirmed(room, ending = event == "stage:end", claiming = claiming))
                return
            }
            ReviewedStageIntent(seat, System.nanoTime())
        } else null
        controls.send(Work.Intent(room, event, fields, press, stage))
    }

    suspend fun run(): Unit = coroutineScope {
        var reader: Job? = null
        var backInForeground = available()
        fun update(value: Boolean?) { if (current()) readiness(value) }
        suspend fun retireStage(seat: Seat) {
            val requestedStage = seat.wanted.remove("stage") != null
            val recoveringStageAudio = seat.wanted["voice"]?.get("plane")?.jsonPrimitive?.content == "stage"
            if (recoveringStageAudio) seat.wanted.remove("voice")
            seat.confirmedStagePlane = false
            seat.gate = 0
            audioLane.incrementAndGet()
            if (requestedStage) deliver(PulseEvent.StageAttendanceUnavailable(seat.room))
        }
        fun startReader(seat: Seat) {
            reader?.cancel()
            reader = launch { read(seat) }
        }
        suspend fun send(seat: Seat, event: String, fields: JsonObject, press: Long? = null): PulseResult<app.pulse.data.remote.GoRoomAck> {
            if (event == "voice:join" &&
                (fields["plane"]?.jsonPrimitive?.content == "stage") != seat.confirmedStagePlane) {
                return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "The live audio plane has not changed yet.")
            }
            val restoringStage = event == "stage:join" && fields["restore"]?.jsonPrimitive?.content == "true"
            if (restoringStage && (seat.instance == null || !seat.confirmedStagePlane)) {
                return PulseResult.Failure(PulseResult.Failure.Kind.NOT_FOUND, "Stage attendance ended. Join it again.", status = 404)
            }
            val order = ++seat.order
            val isPtt = event == "voice:ptt"
            if (isPtt) seat.gate = 0L
            else if (event == "voice:leave" || event == "stage:leave") seat.gate = 0L
            val wireFields = when {
                event == "voice:join" && !seat.voicePlaneVersion -> JsonObject(fields - "plane")
                restoringStage && !seat.reviewedStageHost -> JsonObject(fields - "restore")
                else -> fields
            }
            val result = api.goRoomCommand(seat.room, owner, seat.attempt, seat.instance, event, order, wireFields)
            if (current() && active === seat && result is PulseResult.Success) {
                seat.instance = result.value.instance
                seat.voicePlaneVersion = seat.voicePlaneVersion || result.value.voicePlaneVersion == 1
                seat.reviewedStageHost = seat.reviewedStageHost || result.value.stageHostReviewVersion == 1
                if (event == "stage:join") seat.confirmedStagePlane = !result.value.stageRetired
                if (event == "stage:leave") seat.confirmedStagePlane = false
                if (isPtt && available() && press == latestPress.get() && fields["on"]?.jsonPrimitive?.content == "true") seat.gate = order
            }
            return result
        }
        try {
            while (current()) {
                val shown = available()
                if (shown != backInForeground) {
                    backInForeground = shown
                    val seat = active
                    if (!shown) {
                        latestPress.incrementAndGet()
                        seat?.gate = 0
                        reader?.cancel()
                        update(false)
                    } else if (seat != null && seat.instance != null) {
                        if ("voice" in seat.wanted) send(seat, "voice:ptt", buildJsonObject { put("on", false) })
                        startReader(seat)
                    } else update(null)
                }
                val work = withTimeoutOrNull(300) {
                    select<Work?> {
                        controls.onReceiveCatching { it.getOrNull() }
                        motion.onReceiveCatching { it.getOrNull() }
                        audio.onReceiveCatching { it.getOrNull() }
                    }
                } ?: continue
                if (!current()) break
                when (work) {
                    is Work.Audio -> {
                        val seat = active
                        val instance = seat?.instance
                        if (seat == null || seat !== work.seat || instance == null || !available() || work.lane != audioLane.get() ||
                            (work.event == "voice:chunk" && (seat.gate == 0L || seat.gate != work.gate))) continue
                        val fields = buildJsonObject {
                            for ((key, value) in work.fields) put(key, value)
                            put("gate", work.gate)
                            if (work.event == "voice:chunk") put("seq", ++seat.mediaSequence)
                        }
                        api.goRoomCommand(seat.room, owner, seat.attempt, instance, work.event, 0L, fields)
                    }
                    is Work.Intent -> {
                        val kind = work.name.substringBefore(':')
                        val joining = work.name.endsWith(":join")
                        val leaving = work.name.endsWith(":leave")
                        var seat = active
                        if (seat == null && !joining || seat != null && seat.room != work.room) continue
                        if (seat == null) { seat = Seat(work.room); active = seat }
                        if (!available() && !leaving && work.name != "voice:ptt") continue
                        if (!available() && work.name == "voice:ptt" && work.fields["on"]?.jsonPrimitive?.content == "true") continue
                        if (work.stage != null && (work.stage.seat !== seat ||
                                System.nanoTime() - work.stage.acceptedAt > 4_000_000_000L)) {
                            deliver(PulseEvent.StageModerationUnconfirmed(work.room, ending = work.name == "stage:end", claiming = work.name == "stage:claim"))
                            continue
                        }
                        if (joining) {
                            seat.wanted[kind] = work.fields
                            if (reader?.isActive != true) seat.rejoin = 0
                        }
                        if (leaving) {
                            seat.wanted.remove(kind)
                            if (work.name == "stage:leave") seat.wanted.remove("voice")
                        }
                        val hadInstance = seat.instance != null
                        if (work.name == "voice:ptt" && work.fields["on"]?.jsonPrimitive?.content == "true" &&
                            work.press != latestPress.get()) continue
                        val response = send(seat, work.name, work.fields, work.press)
                        if (active !== seat || !current()) continue
                        when (response) {
                            is PulseResult.Success -> {
                                if (response.value.stageRetired) retireStage(seat)
                                if (!response.value.active) {
                                    seat.gate = 0
                                    active = null
                                    reader?.cancel()
                                    update(null)
                                } else if ((!hadInstance || reader?.isActive != true) && available()) startReader(seat)
                            }
                            is PulseResult.Failure -> {
                                if (work.stage != null) deliver(PulseEvent.StageModerationUnconfirmed(work.room, ending = work.name == "stage:end", claiming = work.name == "stage:claim"))
                                if (work.name == "voice:ptt" && work.fields["on"]?.jsonPrimitive?.content == "true" &&
                                    work.press == latestPress.get()) deliver(PulseEvent.VoiceTransmitDenied(seat.room))
                                if (!hadInstance || response.status in setOf(401, 404, 410)) {
                                    seat.gate = 0
                                    update(false)
                                    controls.trySend(Work.Recover(seat, response.status))
                                }
                            }
                        }
                    }
                    is Work.Recover -> {
                        val old = active
                        if (!available() || old == null || old !== work.seat) continue
                        old.gate = 0
                        if (old.wanted.isEmpty()) { active = null; reader?.cancel(); update(null); continue }
                        if (old.rejoin >= 3 || work.status in setOf(401, 403, 404)) {
                            reader?.cancel()
                            active = null
                            update(false)
                            deliver(PulseEvent.LiveRoomUnavailable(old.room))
                            continue
                        }
                        val seat = if (work.status == 410) {
                            retireStage(old)
                            if (old.wanted.isEmpty()) {
                                active = null; reader?.cancel(); update(null); continue
                            }
                            Seat(old.room).also {
                                it.wanted.putAll(old.wanted); it.rejoin = old.rejoin; active = it
                            }
                        } else old
                        seat.rejoin++
                        // Stage membership is confirmed before opening its audio
                        // receiver. A recovered stage never resumes transmitting.
                        var failure: PulseResult.Failure? = null
                        for (kind in listOf("stage", "voice", "space")) {
                            val wanted = seat.wanted[kind] ?: continue
                            val fields = if (kind == "stage") JsonObject(wanted + ("restore" to kotlinx.serialization.json.JsonPrimitive(true))) else wanted
                            when (val response = send(seat, "$kind:join", fields)) {
                                is PulseResult.Success -> {
                                    if (response.value.stageRetired) {
                                        retireStage(seat)
                                        if (!response.value.active) {
                                            active = null; reader?.cancel(); update(null); break
                                        }
                                    }
                                }
                                is PulseResult.Failure -> { failure = response; break }
                            }
                        }
                        if (failure == null && seat.instance != null && active === seat) startReader(seat)
                        else if (failure != null) {
                            val status = failure.status
                            launch { delay(500L * seat.rejoin); controls.trySend(Work.Recover(seat, status)) }
                        }
                    }
                }
            }
        } finally {
            active = null
            reader?.cancel()
            audio.cancel()
            motion.cancel()
            controls.cancel()
        }
    }

    private suspend fun read(seat: Seat) {
        val instance = seat.instance ?: return
        var after = 0L
        var revision = 0L
        var previous: GoRoomPage? = null
        var misses = 0
        var skipBacklog = true
        while (current() && available() && active === seat) {
            when (val result = api.goRoomFeed(seat.room, owner, seat.attempt, instance, after, revision, skipBacklog)) {
                is PulseResult.Success -> {
                    if (!current() || !available() || active !== seat) return
                    val page = result.value
                    if (misses > 0 || previous == null) readiness(true)
                    if (page.stageEnded && previous?.stageEnded != true) {
                        audioLane.incrementAndGet()
                        controls.send(Work.Intent(seat.room, "stage:leave", JsonObject(emptyMap())))
                        deliver(PulseEvent.StageEnded(StageEndedPayload(seat.room)))
                    }
                    if (page.stage != null && page.stage != previous?.stage)
                        deliver(PulseEvent.StageState(StageStatePayload(seat.room, page.stage)))
                    if (!page.voiceJoined && previous?.voiceJoined == true) {
                        deliver(PulseEvent.VoiceRoster(VoiceRosterPayload(seat.room, emptyList())))
                    }
                    if (page.voiceJoined) {
                        if (page.voice != previous?.voice) {
                            val old = previous?.voice.orEmpty().associateBy { it.userId }
                            val rotated = page.voice.filter { peer ->
                                peer.userId != owner && old[peer.userId]?.let { it.admission != peer.admission } == true
                            }.map { it.userId }.toSet()
                            if (rotated.isNotEmpty()) deliver(PulseEvent.VoiceRoster(VoiceRosterPayload(seat.room,
                                page.voice.filterNot { it.userId in rotated }.map { it.voicePeer() })))
                            deliver(PulseEvent.VoiceRoster(VoiceRosterPayload(seat.room, page.voice.map { it.voicePeer() })))
                        }
                        val before = previous?.talking.orEmpty().toSet()
                        val now = page.talking.toSet()
                        for (id in (before - now)) deliver(PulseEvent.VoicePtt(VoicePttPayload(seat.room, id, false)))
                        for (id in (now - before)) deliver(PulseEvent.VoicePtt(VoicePttPayload(seat.room, id, true)))
                    }
                    if (page.spaceJoined && page.space != previous?.space)
                        deliver(PulseEvent.SpaceState(SpaceStatePayload(seat.room, buildJsonObject {
                            put("conversationId", seat.room); put("players", JsonArray(page.space))
                        })))
                    for (event in page.events) {
                        if (!current() || !available() || active !== seat) return
                        val data = event.payload
                        val user = data.getValue("userId").jsonPrimitive.content
                        if (event.event == "voice:chunk")
                            deliver(PulseEvent.VoiceChunk(VoiceChunkPayload(seat.room, user, data.getValue("seq").jsonPrimitive.long, data.getValue("data").jsonPrimitive.content)))
                        else deliver(PulseEvent.VoiceTranscript(VoiceTranscriptPayload(seat.room, user, data.getValue("text").jsonPrimitive.content)))
                    }
                    after = page.next
                    revision = page.revision
                    previous = page
                    misses = 0
                    skipBacklog = false
                }
                is PulseResult.Failure -> {
                    if (!current() || active !== seat) return
                    if (result.status == 409 && ++misses < 4) { delay(120); continue }
                    latestPress.incrementAndGet()
                    seat.gate = 0
                    readiness(false)
                    previous = null
                    skipBacklog = true
                    if (result.status in setOf(401, 403, 404, 410)) {
                        controls.trySend(Work.Recover(seat, result.status))
                        return
                    }
                    misses++
                    if (misses >= 8) {
                        controls.trySend(Work.Recover(seat, result.status))
                        return
                    }
                    delay((250L * misses).coerceAtMost(2500L))
                }
            }
        }
    }
}
