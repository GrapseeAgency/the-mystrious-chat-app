package app.pulse.data.remote

import android.util.Log
import app.pulse.protocol.GroupCallAnswerDto
import app.pulse.protocol.GroupCallEndedPayload
import app.pulse.protocol.GroupCallEvents
import app.pulse.protocol.GroupCallFullPayload
import app.pulse.protocol.GroupCallIceDto
import app.pulse.protocol.GroupCallOfferDto
import app.pulse.protocol.GroupCallRingPayload
import app.pulse.protocol.GroupCallStatePayload
import app.pulse.protocol.groupCallJoinPayload
import app.pulse.protocol.groupCallLeavePayload
import app.pulse.protocol.GroupCallMemberDto
import app.pulse.protocol.CallAnswerDto
import app.pulse.protocol.CallCancelDto
import app.pulse.protocol.CallHangupDto
import app.pulse.protocol.CallIceDto
import app.pulse.protocol.CallOfferDto
import app.pulse.protocol.CallRejectDto
import app.pulse.protocol.toJsonObject
import app.pulse.protocol.CallSignalDto
import app.pulse.protocol.ChatMessageDto
import app.pulse.protocol.ConversationUpdatedPayload
import app.pulse.protocol.JoinedAck
import app.pulse.protocol.PresenceSnapshotPayload
import app.pulse.protocol.PulseJson
import app.pulse.protocol.ReadEventPayload
import app.pulse.protocol.SocketEvents
import app.pulse.protocol.SocketMessageEnvelope
import app.pulse.protocol.PulseVoiceUser
import app.pulse.protocol.SpaceStatePayload
import app.pulse.protocol.TypingPayload
import app.pulse.protocol.spaceJoinPayload
import app.pulse.protocol.spaceLeavePayload
import app.pulse.protocol.spaceMovePayload
import app.pulse.protocol.stageApprovePayload
import app.pulse.protocol.stageEndPayload
import app.pulse.protocol.stageHandPayload
import app.pulse.protocol.stageJoinPayload
import app.pulse.protocol.stageLeavePayload
import app.pulse.protocol.stageMutePayload
import app.pulse.protocol.voiceChunkPayload
import app.pulse.protocol.voiceJoinPayload
import app.pulse.protocol.voiceLeavePayload
import app.pulse.protocol.voicePttPayload
import app.pulse.protocol.voiceTranscriptPayload
import app.pulse.protocol.StageEndedPayload
import app.pulse.protocol.StageStatePayload
import app.pulse.protocol.VoiceChunkPayload
import app.pulse.protocol.VoicePeerDto
import app.pulse.protocol.VoicePttPayload
import app.pulse.protocol.VoiceRosterPayload
import app.pulse.protocol.VoiceTranscriptPayload
import io.socket.client.IO
import io.socket.client.Socket
import kotlinx.serialization.decodeFromString
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import org.json.JSONObject

/**
 * REAL Socket.IO relay client - joins `user:{userId}` rooms exactly like the
 * web client (use-pulse-socket.ts): connect → emit join → receive joined ack
 * + presence snapshots; then the FULL S→C registry from contracts.ts arrives
 * as typed Signals.
 *
 * Wave-0 power-up:
 *  - connects only through the positively identified, signed legacy gateway;
 *  - engine.io reconnection: on, 800ms → 5s cap;
 *  - `join {userId}` re-emits on EVERY (re)connect with the last joined id;
 *  - [Signal.Connection] surfaces connect/disconnect/connect-error;
 *  - every payload decodes through tolerant @Serializable DTOs (PulseJson).
 * A blank base keeps realtime off entirely (offline-first, zero reconnect spam).
 */
class PulseSocketClient(
    /** Published only for a rejection from the current signed relay. */
    private val onAuthInvalid: (String?) -> Unit = {},
) {
    sealed interface Signal {
        /** Relay readiness - true only after joined acknowledgement, false on disconnect/error. */
        data class Connection(val connected: Boolean) : Signal
        data class Joined(val onlineUserIds: List<String>) : Signal
        data class PresenceSnapshot(val onlineUserIds: List<String>) : Signal

        /**
         * The message:* envelope family (message:new/deleted/react/edited/pinned/
         * viewed, poll:voted, link:preview, translation:added) - [event] is the
         * wire event name, [dto] the authoritative (already decoded) row.
         */
        data class MessageEnvelope(val event: String, val conversationId: String, val dto: ChatMessageDto?) : Signal
        data class Read(val conversationId: String, val userId: String, val lastReadAt: String?,
            val messageIds: List<String> = emptyList(), val readerMembershipId: String? = null, val all: Boolean = false) : Signal
        data class PrivateFeedsChanged(val userId: String) : Signal
        data class SavedChanged(val userId: String, val messageId: String) : Signal
        /** Section 13 item 7 - the viewer's settings blob changed (own patch echoed, or another device). */
        data class SettingsChanged(val userId: String, val revision: Long?) : Signal
        data class ConversationUpdated(val conversationId: String) : Signal
        data class Typing(val conversationId: String, val userId: String, val userName: String, val isTyping: Boolean) : Signal
        data class VoiceRoster(val conversationId: String, val roster: List<VoicePeerDto>) : Signal
        data class VoicePtt(val conversationId: String, val userId: String, val active: Boolean) : Signal
        data class VoiceChunk(val conversationId: String, val userId: String, val seq: Long, val data: String) : Signal
        data class VoiceTranscript(val conversationId: String, val speakerId: String, val text: String) : Signal
        data class StageState(val conversationId: String, val state: kotlinx.serialization.json.JsonElement?) : Signal
        data class StageEnded(val conversationId: String) : Signal
        data class SpaceState(val conversationId: String, val state: kotlinx.serialization.json.JsonElement?) : Signal
        /**
         * Typed call:* envelope - the payload type is the OUTER-level union
         * (fully qualified: inside this nested class the bare name
         * `CallSignal` would resolve to the nested class itself).
         */
        data class CallSignal(val signal: app.pulse.data.remote.PulseSocketClient.CallSignal) : Signal

        // R8 Task 3-c - group call (mesh) signals
        /** S→C gcall:state - the join-ordered roster after every join/leave. */
        data class GroupCallState(val payload: GroupCallStatePayload) : Signal
        /** S→C gcall:offer - a member with a smaller id is offering me. */
        data class GroupCallOffer(val dto: GroupCallOfferDto) : Signal
        /** S→C gcall:answer - my offer was answered. */
        data class GroupCallAnswer(val dto: GroupCallAnswerDto) : Signal
        /** S→C gcall:ice - a peer's candidate triple. */
        data class GroupCallIce(val dto: GroupCallIceDto) : Signal
        /** S→C gcall:ring - HTTP-relayed ring (online members). */
        data class GroupCallRing(val payload: GroupCallRingPayload) : Signal
        /** S→C gcall:ended - the call was torn down. */
        data class GroupCallEnded(val payload: GroupCallEndedPayload) : Signal
        /** S→C gcall:full - join rejected (8 max). */
        data class GroupCallFull(val payload: GroupCallFullPayload) : Signal

        /**
         * Wave 8 - the relay refused our join because the PRESENTED token is
         * invalid or has been rotated (server disconnects the socket right
         * after). The app clears the credential and routes to re-login.
         */
        data class SessionRejected(val error: String) : Signal
    }

    /**
     * Typed per-event call:* signal - each payload decodes into its EXACT
     * wire DTO (flat ICE triple, durationSec hangup). Wave-3 engine feed.
     */
    sealed interface CallSignal {
        val callId: String

        data class Offer(val dto: CallOfferDto) : CallSignal {
            override val callId: String get() = dto.callId
        }

        data class Answer(val dto: CallAnswerDto) : CallSignal {
            override val callId: String get() = dto.callId
        }

        data class Ice(val dto: CallIceDto) : CallSignal {
            override val callId: String get() = dto.callId
        }

        data class Reject(val dto: CallRejectDto) : CallSignal {
            override val callId: String get() = dto.callId
        }

        data class Cancel(val dto: CallCancelDto) : CallSignal {
            override val callId: String get() = dto.callId
        }

        data class Hangup(val dto: CallHangupDto) : CallSignal {
            override val callId: String get() = dto.callId
        }
    }

    private val _signals = MutableSharedFlow<Signal>(
        replay = 0,
        extraBufferCapacity = 128,
        onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    val signals: SharedFlow<Signal> = _signals

    @Volatile private var socket: Socket? = null

    @Volatile private var joinedUserId: String? = null
    @Volatile private var joinAcknowledged = false

    @Volatile private var activeCredential: (() -> String?)? = null

    @Synchronized
    internal fun connect(userId: String, signedGateway: String, currentToken: () -> String?) {
        val sameViewer = joinedUserId == userId
        if (!sameViewer) disconnectSocket()
        joinedUserId = userId
        // The proven legacy service exposes its relay through its own gateway.
        // Never send an account bearer to an independently configurable relay.
        val base = runCatching { java.net.URI(signedGateway) }.getOrNull()
        if (base == null || base.scheme != "https" || base.host == null || base.userInfo != null ||
            base.rawQuery != null || base.rawFragment != null || currentToken().isNullOrBlank()) {
            disconnect()
            return
        }
        if (sameViewer && socket?.connected() == true) return
        disconnectSocket() // clean slate - no double handlers across reconnects
        activeCredential = currentToken

        val sock = IO.socket(
            base,
            IO.Options().apply {
                forceNew = true // Do not share a Manager or factories with another account.
                callFactory = signedRelayHttp
                webSocketFactory = signedRelayHttp
                reconnection = true
                reconnectionDelay = 800L
                reconnectionDelayMax = 5_000L
                // Edge-gateway routing: the query route connects where the
                // /socket.io/ path rule 308-redirects and breaks WS upgrades
                // (verified empirically). A direct relay ignores the extra key.
                query = "XTransformPort=3003"
            },
        )

        // EVENT_CONNECT fires on every (re)connection - the join re-emission is
        // what restores the user room after a network blip.
        sock.on(Socket.EVENT_CONNECT) {
            activeSocketEvent(sock) {
                joinAcknowledged = false
                _signals.tryEmit(Signal.Connection(false))
                joinedUserId?.let { id ->
                    val token = currentToken()?.takeIf { it.isNotBlank() }
                    if (token == null) {
                        disconnect()
                    } else {
                        val payload = JSONObject().put("userId", id).put("token", token)
                        sock.emit(SocketEvents.JOIN, payload)
                    }
                }
            }
        }
        sock.on(Socket.EVENT_DISCONNECT) {
            activeSocketEvent(sock) {
                joinAcknowledged = false
                _signals.tryEmit(Signal.Connection(false))
            }
        }
        sock.on(Socket.EVENT_CONNECT_ERROR) { args ->
            activeSocketEvent(sock) {
                joinAcknowledged = false
                Log.w(TAG, "connect error: ${args.firstOrNull()}")
                _signals.tryEmit(Signal.Connection(false))
            }
        }

        sock.on(SocketEvents.JOINED) { args ->
            activeSocketEvent(sock) {
                if (joinedUserId != userId) return@activeSocketEvent
                decode<JoinedAck>(args)?.let {
                    joinAcknowledged = true
                    _signals.tryEmit(Signal.Joined(it.onlineUserIds))
                    _signals.tryEmit(Signal.Connection(true))
                }
            }
        }
        sock.on(SocketEvents.JOIN_ERROR) { args ->
            activeSocketEvent(sock) {
                joinAcknowledged = false
                _signals.tryEmit(Signal.Connection(false))
                val raw = args.firstOrNull()?.toString().orEmpty()
                val message = runCatching {
                    val obj = org.json.JSONObject(raw)
                    obj.optString("error").takeIf { it.isNotEmpty() }
                }.getOrNull() ?: raw.ifBlank { null }
                Log.w(TAG, "join rejected: $message")
                _signals.tryEmit(Signal.SessionRejected(message ?: "Session token is invalid or has been rotated. Log in again."))
                onAuthInvalid(message)
            }
        }
        // Fence payload callbacks as well as lifecycle callbacks. A queued event
        // from a retired connection must not enter the current account's stream.
        fun onCurrent(event: String, listener: (Array<out Any?>) -> Unit) {
            sock.on(event) { args -> activeSocketEvent(sock) { listener(args) } }
        }
        onCurrent(SocketEvents.PRESENCE_SNAPSHOT) { args ->
            decode<PresenceSnapshotPayload>(args)?.let { _signals.tryEmit(Signal.PresenceSnapshot(it.onlineUserIds)) }
        }
        for (event in SocketEvents.MESSAGE_ENVELOPE_EVENTS) {
            onCurrent(event) { args ->
                decode<SocketMessageEnvelope>(args)?.let { envelope ->
                    _signals.tryEmit(
                        Signal.MessageEnvelope(
                            event = event,
                            conversationId = envelope.conversationId ?: envelope.message?.conversationId ?: "",
                            dto = envelope.message,
                        ),
                    )
                }
            }
        }
        onCurrent(SocketEvents.MESSAGE_READ) { args ->
            decode<ReadEventPayload>(args)?.let {
                _signals.tryEmit(Signal.Read(it.conversationId, it.userId, it.lastReadAt, it.messageIds, it.readerMembershipId, it.all))
            }
        }
        onCurrent(SocketEvents.PRIVATE_FEEDS_CHANGED) { args ->
            decode<app.pulse.protocol.PrivateFeedsChangedDto>(args)?.let { _signals.tryEmit(Signal.PrivateFeedsChanged(it.userId)) }
        }
        // Section 13 item 7 - live settings delivery: every accepted settings
        // patch (own or another device's) re-pulls the owner's snapshot.
        onCurrent(SocketEvents.SETTINGS_CHANGED) { args ->
            decode<app.pulse.protocol.SettingsChangedDto>(args)?.let {
                if (it.userId.isNotBlank()) _signals.tryEmit(Signal.SettingsChanged(it.userId, it.revision))
            }
        }
        onCurrent(SocketEvents.SAVED_CHANGED) { args ->
            decode<app.pulse.protocol.SavedChangedDto>(args)?.let {
                if (it.messageId.isNotBlank()) _signals.tryEmit(Signal.SavedChanged(it.userId, it.messageId))
            }
        }
        onCurrent(SocketEvents.CONVERSATION_UPDATED) { args ->
            decode<ConversationUpdatedPayload>(args)?.let {
                _signals.tryEmit(Signal.ConversationUpdated(it.conversationId))
            }
        }
        onCurrent(SocketEvents.TYPING) { args ->
            decode<TypingPayload>(args)?.let {
                _signals.tryEmit(Signal.Typing(it.conversationId, it.userId, it.userName, it.isTyping))
            }
        }
        onCurrent(SocketEvents.VOICE_ROSTER) { args ->
            decode<VoiceRosterPayload>(args)?.let { _signals.tryEmit(Signal.VoiceRoster(it.conversationId, it.roster)) }
        }
        onCurrent(SocketEvents.VOICE_PTT) { args ->
            decode<VoicePttPayload>(args)?.let { _signals.tryEmit(Signal.VoicePtt(it.conversationId, it.userId, it.active)) }
        }
        onCurrent(SocketEvents.VOICE_CHUNK) { args ->
            decode<VoiceChunkPayload>(args)?.let { _signals.tryEmit(Signal.VoiceChunk(it.conversationId, it.userId, it.seq, it.data)) }
        }
        onCurrent(SocketEvents.VOICE_TRANSCRIPT) { args ->
            decode<VoiceTranscriptPayload>(args)?.let { _signals.tryEmit(Signal.VoiceTranscript(it.conversationId, it.userId, it.text)) }
        }
        // Wave 5: stage:state / space:state carry the room object at TOP level
        // (verified against the relay), so the passthrough `state` field of the
        // DTO always decodes null. The Signal therefore carries the WHOLE raw
        // element - parseStageRoomState/parseSpaceBoardState handle both shapes.
        onCurrent(SocketEvents.STAGE_STATE) { args ->
            decode<StageStatePayload>(args)?.let {
                _signals.tryEmit(Signal.StageState(it.conversationId, rawElement(args)))
            }
        }
        onCurrent(SocketEvents.STAGE_ENDED) { args ->
            decode<StageEndedPayload>(args)?.let { _signals.tryEmit(Signal.StageEnded(it.conversationId)) }
        }
        onCurrent(SocketEvents.SPACE_STATE) { args ->
            decode<SpaceStatePayload>(args)?.let {
                _signals.tryEmit(Signal.SpaceState(it.conversationId, rawElement(args)))
            }
        }
        // Typed call:* handlers - decode into the EXACT per-event DTO, wrap
        // into the outer-level union, emit. Inline (the decoder needs the
        // instance `decode` helper - a nested object cannot reach it).
        // R56: offer/answer are ACKNOWLEDGED TRANSACTIONS on the relay (the
        // journaled replay contract, call-journal.ts) - the transport ack is
        // sent only after a successful decode, and a repeated offer for the
        // call already ringing is deduped in CallStateMachine (no-op).
        onCurrent(SocketEvents.CALL_OFFER) { args ->
            val ack = args.lastOrNull() as? io.socket.client.Ack
            val decoded = decode<CallOfferDto>(args)
            decoded?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Offer(it))) }
            if (decoded != null) ack?.call(0)
        }
        onCurrent(SocketEvents.CALL_ANSWER) { args ->
            val ack = args.lastOrNull() as? io.socket.client.Ack
            val decoded = decode<CallAnswerDto>(args)
            decoded?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Answer(it))) }
            if (decoded != null) ack?.call(0)
        }
        onCurrent(SocketEvents.CALL_ICE) { args ->
            decode<CallIceDto>(args)?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Ice(it))) }
        }
        onCurrent(SocketEvents.CALL_REJECT) { args ->
            decode<CallRejectDto>(args)?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Reject(it))) }
        }
        onCurrent(SocketEvents.CALL_CANCEL) { args ->
            decode<CallCancelDto>(args)?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Cancel(it))) }
        }
        onCurrent(SocketEvents.CALL_HANGUP) { args ->
            decode<CallHangupDto>(args)?.let { _signals.tryEmit(Signal.CallSignal(CallSignal.Hangup(it))) }
        }

        // R8 Task 3-c - group call (mesh) S→C handlers
        onCurrent(GroupCallEvents.STATE) { args ->
            decode<GroupCallStatePayload>(args)?.let { _signals.tryEmit(Signal.GroupCallState(it)) }
        }
        onCurrent(GroupCallEvents.OFFER) { args ->
            decode<GroupCallOfferDto>(args)?.let { _signals.tryEmit(Signal.GroupCallOffer(it)) }
        }
        onCurrent(GroupCallEvents.ANSWER) { args ->
            decode<GroupCallAnswerDto>(args)?.let { _signals.tryEmit(Signal.GroupCallAnswer(it)) }
        }
        onCurrent(GroupCallEvents.ICE) { args ->
            decode<GroupCallIceDto>(args)?.let { _signals.tryEmit(Signal.GroupCallIce(it)) }
        }
        onCurrent(GroupCallEvents.RING) { args ->
            decode<GroupCallRingPayload>(args)?.let { _signals.tryEmit(Signal.GroupCallRing(it)) }
        }
        onCurrent(GroupCallEvents.ENDED) { args ->
            decode<GroupCallEndedPayload>(args)?.let { _signals.tryEmit(Signal.GroupCallEnded(it)) }
        }
        onCurrent(GroupCallEvents.FULL) { args ->
            decode<GroupCallFullPayload>(args)?.let { _signals.tryEmit(Signal.GroupCallFull(it)) }
        }

        socket = sock
        sock.connect()
    }

    /** Tolerant DTO decode for the first (only) payload arg of a relay event. */
    private inline fun <reified T> decode(args: Array<out Any?>): T? = runCatching {
        val raw = args.firstOrNull() ?: return@runCatching null
        val json = when (raw) {
            is JSONObject -> raw.toString()
            is String -> raw
            else -> raw.toString()
        }
        PulseJson.decodeFromString<T>(json)
    }.onFailure { Log.w(TAG, "payload decode failed", it) }.getOrNull()

    fun emitTyping(recipients: List<String>, conversationId: String, userId: String, userName: String, isTyping: Boolean) {
        val payload = JSONObject()
            .put("recipients", org.json.JSONArray(recipients))
            .put("conversationId", conversationId)
            .put("userId", userId)
            .put("userName", userName)
            .put("isTyping", isTyping)
        val sock = socket ?: return
        // Typing is ephemeral: never buffer an old indicator across a disconnect.
        io.socket.thread.EventThread.exec {
            activeSocketEvent(sock) {
                if (isJoined && joinedUserId == userId && recipients.isNotEmpty()) {
                    runCatching { sock.emit(SocketEvents.TYPING, payload) }
                        .onFailure { Log.w(TAG, "emit typing failed", it) }
                }
            }
        }
    }

    // Wave-3 call signaling emission (wire-perfect payloads)

    /** call:offer - opens the ring; carries the caller's identity decoration. */
    fun emitCallOffer(payload: CallOfferDto) {
        emitCall(SocketEvents.CALL_OFFER, payload.toJsonObject())
    }

    /** call:answer - callee accepted, SDP answer attached. */
    fun emitCallAnswer(payload: CallAnswerDto) {
        emitCall(SocketEvents.CALL_ANSWER, payload.toJsonObject())
    }

    /** call:ice - flat candidate triple, trickled any time after the offer. */
    fun emitCallIce(payload: CallIceDto) {
        emitCall(SocketEvents.CALL_ICE, payload.toJsonObject())
    }

    /** call:reject - callee declined (busy / explicit). */
    fun emitCallReject(payload: CallRejectDto) {
        emitCall(SocketEvents.CALL_REJECT, payload.toJsonObject())
    }

    /** call:cancel - caller aborts while ringing. */
    fun emitCallCancel(payload: CallCancelDto) {
        emitCall(SocketEvents.CALL_CANCEL, payload.toJsonObject())
    }

    /** call:hangup - either side ends an ACTIVE call (durationSec on the wire). */
    fun emitCallHangup(payload: CallHangupDto) {
        emitCall(SocketEvents.CALL_HANGUP, payload.toJsonObject())
    }

    private fun emitCall(event: String, payload: kotlinx.serialization.json.JsonObject) {
        val sock = socket ?: return
        // Java Socket.IO otherwise buffers disconnected emits: a canceled offer
        // could unexpectedly ring the peer on reconnect. Check on its event queue.
        io.socket.thread.EventThread.exec {
            activeSocketEvent(sock) {
                if (isJoined) runCatching { sock.emit(event, JSONObject(payload.toString())) }
                    .onFailure { Log.w(TAG, "emit $event failed", it) }
            }
        }
    }

    // R8 Task 3-c - group call (mesh) emission
    // Best-effort like every emit: a disconnected socket is a no-op (the
    // engine tears down honestly on disconnect instead).

    /** gcall:join - creates/joins the conversation's ONE live group call. */
    fun emitGroupCallJoin(conversationId: String, kind: String, user: GroupCallMemberDto, expectedCallId: String? = null, joinAttemptId: String? = null) {
        emitCall(GroupCallEvents.JOIN, groupCallJoinPayload(conversationId, kind, user, expectedCallId, joinAttemptId))
    }

    /** gcall:offer - joiner → existing member (targeted relay). */
    fun emitGroupCallOffer(payload: GroupCallOfferDto) {
        emitCall(GroupCallEvents.OFFER, payload.toJsonObject())
    }

    /** gcall:answer - the targeted peer answers. */
    fun emitGroupCallAnswer(payload: GroupCallAnswerDto) {
        emitCall(GroupCallEvents.ANSWER, payload.toJsonObject())
    }

    /** gcall:ice - flat candidate triple, targeted relay. */
    fun emitGroupCallIce(payload: GroupCallIceDto) {
        emitCall(GroupCallEvents.ICE, payload.toJsonObject())
    }

    /** gcall:leave - explicit exit (roster rebroadcast; last member ends the call). */
    fun emitGroupCallLeave(conversationId: String, from: String, callId: String? = null, joinAttemptId: String? = null) {
        emitCall(GroupCallEvents.LEAVE, groupCallLeavePayload(conversationId, from, callId, joinAttemptId))
    }

    // Wave-5 voice/stage/space emission (wire-perfect payloads)
    // Best-effort like every emit: a disconnected socket is a no-op (the
    // engines re-join on the next connect), never a throw.

    private fun emitRoomEvent(event: String, payload: kotlinx.serialization.json.JsonObject) {
        // Voice PCM/captions and stage/space actions are ephemeral too. Raw
        // SDK emit would put them in sendBuffer during a disconnect race.
        emitCall(event, payload)
    }

    /** voice:join - registers this socket's seat; re-emitted on reconnect (VR-8). */
    fun emitVoiceJoin(conversationId: String, user: PulseVoiceUser) {
        emitRoomEvent(SocketEvents.VOICE_JOIN, voiceJoinPayload(conversationId, user))
    }

    fun emitVoiceLeave(conversationId: String) {
        emitRoomEvent(SocketEvents.VOICE_LEAVE, voiceLeavePayload(conversationId))
    }

    fun emitVoicePtt(conversationId: String, userId: String, on: Boolean) {
        emitRoomEvent(SocketEvents.VOICE_PTT, voicePttPayload(conversationId, userId, on))
    }

    fun emitVoiceChunk(conversationId: String, userId: String, seq: Long, data: String) {
        emitRoomEvent(SocketEvents.VOICE_CHUNK, voiceChunkPayload(conversationId, userId, seq, data))
    }

    fun emitVoiceTranscript(conversationId: String, userId: String, text: String) {
        emitRoomEvent(SocketEvents.VOICE_TRANSCRIPT, voiceTranscriptPayload(conversationId, userId, text))
    }

    /** stage:join - asHost:true is ONLY the claim-host path (ST-7). */
    fun emitStageJoin(conversationId: String, user: PulseVoiceUser, asHost: Boolean) {
        emitRoomEvent(SocketEvents.STAGE_JOIN, stageJoinPayload(conversationId, user, asHost))
    }

    fun emitStageHand(conversationId: String, userId: String, raised: Boolean) {
        emitRoomEvent(SocketEvents.STAGE_HAND, stageHandPayload(conversationId, userId, raised))
    }

    fun emitStageApprove(conversationId: String, byUserId: String, targetUserId: String) {
        emitRoomEvent(SocketEvents.STAGE_APPROVE, stageApprovePayload(conversationId, byUserId, targetUserId))
    }

    fun emitStageMute(conversationId: String, byUserId: String, targetUserId: String) {
        emitRoomEvent(SocketEvents.STAGE_MUTE, stageMutePayload(conversationId, byUserId, targetUserId))
    }

    fun emitStageEnd(conversationId: String, byUserId: String) {
        emitRoomEvent(SocketEvents.STAGE_END, stageEndPayload(conversationId, byUserId))
    }

    fun emitStageLeave(conversationId: String) {
        emitRoomEvent(SocketEvents.STAGE_LEAVE, stageLeavePayload(conversationId))
    }

    fun emitSpaceJoin(conversationId: String, user: PulseVoiceUser) {
        emitRoomEvent(SocketEvents.SPACE_JOIN, spaceJoinPayload(conversationId, user))
    }

    fun emitSpaceMove(conversationId: String, x: Double, y: Double) {
        emitRoomEvent(SocketEvents.SPACE_MOVE, spaceMovePayload(conversationId, x, y))
    }

    fun emitSpaceLeave(conversationId: String) {
        emitRoomEvent(SocketEvents.SPACE_LEAVE, spaceLeavePayload(conversationId))
    }

    /** Tolerant raw decode of the first event arg (stage/space room passthroughs). */
    private fun rawElement(args: Array<out Any?>): kotlinx.serialization.json.JsonElement? = runCatching {
        val raw = args.firstOrNull() ?: return@runCatching null
        PulseJson.parseToJsonElement(raw.toString())
    }.getOrNull()

    @Synchronized
    fun disconnect() {
        disconnectSocket()
        joinedUserId = null
    }

    /** Retired transport callbacks cannot flip the new connection's readiness. */
    @Synchronized
    private fun activeSocketEvent(source: Socket, action: () -> Unit) {
        if (socket !== source) return
        if (activeCredential?.invoke().isNullOrBlank()) {
            disconnect()
            return
        }
        action()
    }

    private fun disconnectSocket() {
        activeCredential = null
        joinAcknowledged = false
        _signals.tryEmit(Signal.Connection(false))
        socket?.let {
            it.off()
            it.disconnect()
        }
        socket = null
    }

    val isJoined: Boolean get() = joinAcknowledged && joinedUserId != null &&
        socket?.connected() == true && !activeCredential?.invoke().isNullOrBlank()

    private companion object {
        const val TAG = "PulseSocket"
        val signedRelayHttp = okhttp3.OkHttpClient.Builder()
            .followRedirects(false)
            .followSslRedirects(false)
            .readTimeout(65, java.util.concurrent.TimeUnit.SECONDS)
            .build()
    }
}
