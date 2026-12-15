package app.pulse.protocol

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/**
 * Wave 7 - pure, UI-free logic kernels (Collaboration & Hub).
 * Ported 1:1 from the web so native behaviour matches bit-for-bit:
 *   parseRelativeReminder   ← src/components/chat/reminders-sheet.tsx:132
 *   durationToMs/endOfDay   ← reminders-sheet.tsx:118-130
 *   tictactoe win display   ← src/app/api/games/[id]/move/route.ts:29-38 (display side only)
 */
object PulseWave7Logic {

    val json: Json = PulseJson

    private const val DURATION_TOKEN = "(s|sec|secs|second|seconds|m|min|mins|minute|minutes|h|hr|hrs|hour|hours|d|day|days|w|week|weeks)"

    /** Minutes→ms etc. - unit is matched on its first char exactly like the web. */
    internal fun durationToMs(value: Long, unit: String): Long? {
        val multiplier = when (unit.firstOrNull()?.lowercaseChar()) {
            's' -> 1_000L
            'm' -> 60_000L
            'h' -> 3_600_000L
            'd' -> 86_400_000L
            'w' -> 604_800_000L
            else -> return null
        }
        if (value <= 0 || value > Long.MAX_VALUE / multiplier) return null
        return value * multiplier
    }

    // Keep generated dates representable by the shared four-digit-year wire format.
    private const val MIN_REMINDER_EPOCH = -62_135_596_800_000L
    private const val MAX_REMINDER_EPOCH = 253_402_300_799_999L

    data class ParsedReminder(val note: String, val remindAtEpochMs: Long)

    /**
     * Parse the tail of a "/remind <note> <time>" draft into {note, remindAt}.
     * Accepted trailing times: "in 30m|2h|1d|2w", bare "30m|2h", "tomorrow"
     * (09:00 local), "tonight" (20:00 local), "next week" (+7d). Case-insensitive.
     * Returns null when no sane future time token is found or the note is empty.
     */
    fun parseRelativeReminder(arg: String, nowEpochMs: Long, zone: java.time.ZoneId): ParsedReminder? {
        val input = arg.trim().replace(Regex("\\s+"), " ")
        if (input.isEmpty() || nowEpochMs !in MIN_REMINDER_EPOCH..MAX_REMINDER_EPOCH) return null

        fun future(delta: Long): Long? =
            if (delta > 0 && delta <= MAX_REMINDER_EPOCH - nowEpochMs) nowEpochMs + delta else null

        fun endOfDayShift(hour: Int, tomorrow: Boolean = false): Long {
            val base = java.time.Instant.ofEpochMilli(nowEpochMs).atZone(zone)
            var target = base.toLocalDate().atTime(hour, 0)
            var result = target.atZone(zone).toInstant().toEpochMilli()
            if (tomorrow || result <= nowEpochMs) {
                target = target.plusDays(1)
                result = target.atZone(zone).toInstant().toEpochMilli()
            }
            return result
        }

        data class Pattern(val regex: Regex, val stripTrailingIn: Boolean = false, val resolve: (MatchResult) -> Long?)

        val patterns = listOf(
            Pattern(Regex("\\s+in\\s+(\\d+)\\s*$DURATION_TOKEN$", RegexOption.IGNORE_CASE)) { m ->
                durationToMs(m.groupValues[1].toLongOrNull() ?: return@Pattern null, m.groupValues[2])?.let(::future)
            },
            Pattern(Regex("\\s+(\\d+)\\s*$DURATION_TOKEN$", RegexOption.IGNORE_CASE), stripTrailingIn = true) { m ->
                durationToMs(m.groupValues[1].toLongOrNull() ?: return@Pattern null, m.groupValues[2])?.let(::future)
            },
            Pattern(Regex("\\s+next\\s+week$", RegexOption.IGNORE_CASE)) { future(604_800_000L) },
            Pattern(Regex("\\s+tomorrow$", RegexOption.IGNORE_CASE)) { endOfDayShift(9, tomorrow = true) },
            Pattern(Regex("\\s+tonight$", RegexOption.IGNORE_CASE)) { endOfDayShift(20) },
        )
        for (p in patterns) {
            val m = p.regex.find(input) ?: continue
            val remindAt = p.resolve(m) ?: return null
            if (remindAt <= nowEpochMs || remindAt > MAX_REMINDER_EPOCH) return null
            var note = input.substring(0, m.range.first).trim()
            if (p.stripTrailingIn) note = note.replace(Regex("\\s+in$", RegexOption.IGNORE_CASE), "").trim()
            if (note.isEmpty() || note.equals("in", ignoreCase = true)) return null
            return ParsedReminder(note, remindAt)
        }
        return null
    }

    /** The sheet has separate Note/When fields: the time must not consume or replace the note. */
    fun parseReminderTime(text: String, nowEpochMs: Long, zone: java.time.ZoneId): Long? =
        parseRelativeReminder("reminder-time " + text.trim(), nowEpochMs, zone)
            ?.takeIf { it.note == "reminder-time" }?.remindAtEpochMs

    /** Tolerant decode of a red-packet message payload (raw JSON string). */
    fun redPacketPayload(payload: String?): RedPacketPayloadDto? {
        if (payload.isNullOrBlank()) return null
        return runCatching { PulseJson.decodeFromString(RedPacketPayloadDto.serializer(), payload) }.getOrNull()
    }

    /** Tolerant decode of a game message payload (raw JSON string). */
    fun gamePayload(payload: String?): GamePayloadDto? {
        if (payload.isNullOrBlank()) return null
        return runCatching { PulseJson.decodeFromString(GamePayloadDto.serializer(), payload) }.getOrNull()?.takeIf { it.matchId.isNotBlank() }
    }

    /** Tolerant decode of a tournament message payload (raw JSON string). */
    fun tournamentPayload(payload: String?): TournamentPayloadDto? {
        if (payload.isNullOrBlank()) return null
        return runCatching { PulseJson.decodeFromString(TournamentPayloadDto.serializer(), payload) }.getOrNull()?.takeIf { it.tournamentId.isNotBlank() }
    }

    /** R1-W2A - tolerant decode of a sticker message payload ({emoji,pack}). */
    fun stickerPayload(payload: String?): StickerPayloadDto? {
        if (payload.isNullOrBlank()) return null
        return runCatching { PulseJson.decodeFromString(StickerPayloadDto.serializer(), payload) }
            .getOrNull()
            ?.takeIf { it.emoji.isNotEmpty() }
    }

    /** R1-W2A - tolerant decode of an effect-carried payload ({effect}) - whitelisted names only. */
    fun effectPayload(payload: String?): EffectPayloadDto? {
        if (payload.isNullOrBlank()) return null
        val decoded = runCatching { PulseJson.decodeFromString(EffectPayloadDto.serializer(), payload) }.getOrNull() ?: return null
        return decoded.takeIf { it.effect in EFFECT_NAMES }
    }

    /** A delivery proof must match the same single-field payload accepted by Go. */
    fun isExplosiveLettersPayload(payload: String?): Boolean = receiptBoundEffect(payload) == "explosive"

    fun isReactionObjectPayload(payload: String?): Boolean = receiptBoundEffect(payload) == "emoji_burst"

    data class PollSendDefinition(val question: String, val options: List<String>) {
        fun matches(messageId: String, pollId: String, question: String, options: List<Triple<String, String, Int>>): Boolean =
            pollId == messageId && this.question == question && options.size == this.options.size &&
                options.withIndex().all { (index, option) ->
                    option.first == messageId + "_" + index && option.second == this.options[index] && option.third == index
                }
    }

    fun receiptBoundPoll(payload: String?): PollSendDefinition? {
        if (payload.isNullOrEmpty() || payload.length > 4096) return null
        val root = runCatching { PulseJson.parseToJsonElement(payload) as? kotlinx.serialization.json.JsonObject }.getOrNull() ?: return null
        if (root.keys != setOf("question", "options")) return null
        fun literal(value: kotlinx.serialization.json.JsonElement?): String? =
            (value as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { it.isString }?.content?.trim()
        val question = literal(root["question"])?.takeIf { it.isNotEmpty() && it.length <= 140 } ?: return null
        val raw = root["options"] as? kotlinx.serialization.json.JsonArray ?: return null
        if (raw.size !in 2..6) return null
        val choices = raw.map { literal(it)?.takeIf { option -> option.isNotEmpty() && option.length <= 80 } ?: return null }
        return PollSendDefinition(question, choices)
    }

    // Stable body labels from the native reaction-object wire catalogue.
    const val REACTION_PRISM = "Prism"
    const val REACTION_EMBER = "Ember"
    const val REACTION_DRIFT = "Drift"
    fun isReactionObjectBody(body: String): Boolean =
        body == REACTION_PRISM || body == REACTION_EMBER || body == REACTION_DRIFT

    fun receiptBoundEffect(payload: String?): String? {
        if (payload.isNullOrEmpty() || payload.length > 2048) return null
        val objectValue = runCatching { json.parseToJsonElement(payload) as? JsonObject }.getOrNull() ?: return null
        if (objectValue.size != 1) return null
        val value = (objectValue["effect"] as? JsonPrimitive)?.takeIf { it.isString }?.content
        return value?.takeIf { it == "explosive" || it == "soundword" || it == "emoji_pop" || it == "emoji_burst" || it == "magic" || it == "whisperline" }
    }

    /** Reading a label must not enable an interaction. An uninspectable text payload has
     * no right to disclose the body as a plain fallback; ordinary long text has no payload. */
    fun declaredInteraction(kind: String, raw: String?): String? {
        if (raw.isNullOrEmpty()) return null
        // Non-text kinds have their own payload formats. Preserve those unless they positively
        // declare one of our four text-only interactions, in which case the row is contradictory.
        val opaque = if (kind.equals("text", ignoreCase = true)) "unreadable" else null
        if (raw.length > 2048 || raw.toByteArray(Charsets.UTF_8).size > 2048) return opaque
        val root = runCatching { json.parseToJsonElement(raw) as? JsonObject }.getOrNull() ?: return opaque
        val value = root["effect"] ?: return null
        val marker = (value as? JsonPrimitive)?.takeIf { it.isString }?.content ?: return opaque
        return when (marker) { "magic", "whisperline", "explosive", "soundword", "emoji_pop", "emoji_burst" -> marker; else -> null }
    }

    fun hasWhisperlineMarker(kind: String, raw: String?) = declaredInteraction(kind, raw) == "whisperline"

    fun interactionPreview(kind: String, payload: String?): String? = when(declaredInteraction(kind, payload)) {
        "whisperline" -> "Whisperline"
        "magic" -> "Magic message"
        "explosive" -> "Explosive letters"
        "soundword" -> "SoundWord"
        "emoji_pop" -> "Explosive emoji"
        "emoji_burst" -> "Reaction object"
        "unreadable" -> "Message details unavailable"
        else -> null
    }

    fun magicGesturePreview(kind: String, payload: String?): String? =
        "Magic message".takeIf { declaredInteraction(kind, payload) == "magic" }

    /** F-MS-23 whitelist - confetti · lasers · echo · sparkles (web parity). */
    val popEmoji = listOf("❤️", "😂", "🥹", "😍", "🔥", "🥳", "👏", "😮", "💫", "🌸", "🫶", "🌊")

    val EFFECT_NAMES: Set<String> = setOf("confetti", "lasers", "echo", "sparkles", "explosive")

    /** Cell getter over the 9-char board string; out-of-range/short board → ' '. */
    fun cellAt(board: String, index: Int): Char =
        if (index in 0..8 && board.length == 9) board[index] else ' '

    /** The 8 classic tic-tac-toe triples (server move route:29-38). */
    val WIN_LINES: List<List<Int>> = listOf(
        listOf(0, 1, 2), listOf(3, 4, 5), listOf(6, 7, 8),
        listOf(0, 3, 6), listOf(1, 4, 7), listOf(2, 5, 8),
        listOf(0, 4, 8), listOf(2, 4, 6),
    )

    /** Mirror of the server's win scan - used to strike the winning line while polling. */
    fun detectWinLine(board: String): Pair<Char, List<Int>>? {
        if (board.length != 9) return null
        for (line in WIN_LINES) {
            val (a, b, c) = line
            val v = board[a]
            if (v != ' ' && v == board[b] && v == board[c]) return v to line
        }
        return null
    }

    /** True when the viewer can still act on this match (a seated player, active, their turn). */
    fun isMyTurn(match: GameMatchDto, viewerId: String): Boolean {
        if (match.status != "active" || match.playerOId.isNullOrBlank() || match.playerXId == match.playerOId || viewerId.isBlank()) return false
        val side = sideOf(match, viewerId) ?: return false
        return match.turn == side.toString()
    }

    /** 'X' | 'O' for the viewer, or null when spectating. */
    fun sideOf(match: GameMatchDto, viewerId: String): Char? = when {
        match.playerXId == viewerId -> 'X'
        match.playerOId != null && match.playerOId == viewerId -> 'O'
        else -> null
    }

    /** Kanban column order used everywhere (server: todo → doing → done). */
    val KANBAN_COLUMNS = listOf("todo", "doing", "done")

    /** Hub task status values (server-validated). */
    val TASK_STATUSES = listOf("todo", "doing", "done")

    /** RSVP statuses in display order (web events sheet:145-147). */
    /** A local wall-clock input must not be silently relabelled UTC. Reject
     * invalid dates and DST gaps/overlaps; an explicit ISO offset disambiguates. */
    fun parseEventStart(text: String, zone: java.time.ZoneId = java.time.ZoneId.systemDefault()): String? {
        val value = text.trim()
        if (value.isEmpty()) return null
        runCatching { java.time.OffsetDateTime.parse(value).toInstant().toString() }.getOrNull()?.let { return it }
        val local = runCatching {
            if (value.length == 10) java.time.LocalDate.parse(value).atTime(19, 0)
            else java.time.LocalDateTime.parse(value.replace('T', ' '),
                java.time.format.DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm")
                    .withResolverStyle(java.time.format.ResolverStyle.STRICT))
        }.getOrNull() ?: return null
        val offset = zone.rules.getValidOffsets(local).singleOrNull() ?: return null
        return local.toInstant(offset).toString()
    }

    val RSVP_STATUSES = listOf("going", "maybe", "no")

    /** Check-in window: startsAt − 15 min … + 2 h (server checkin route:36-37). */
    fun checkinWindowOpen(startsAtEpochMs: Long, nowEpochMs: Long): Boolean =
        nowEpochMs >= startsAtEpochMs - 15 * 60_000 && nowEpochMs <= startsAtEpochMs + 2 * 3_600_000

    /** Streak bonus display rule: +2/day capped +20 on the 25 PC base (server checkin:44-51). */
    fun checkinReward(streakAfter: Int): Long = 25 + minOf((streakAfter - 1).coerceAtLeast(0) * 2L, 20L)

    // R5-B - hub app-detail relative stamp (web app-detail-sheet.tsx:92-108)

    /** "Jan 15, 2026" - web formatDay (toLocaleDateString month short, day, year). */
    fun formatDay(iso: String): String = runCatching {
        val d = java.time.Instant.parse(iso).atZone(java.time.ZoneId.systemDefault()).toLocalDate()
        val month = d.month.getDisplayName(java.time.format.TextStyle.SHORT, java.util.Locale.getDefault())
        "$month ${d.dayOfMonth}, ${d.year}"
    }.getOrDefault("")

    /**
     * Relative stamp for the viewer's OWN connector row ("3h ago") - web
     * formatRelative verbatim: <1min "just now", <60m "Xm ago", <24h "Xh ago",
     * <7d "Xd ago", else the [formatDay] date. Non-finite/unparsable → "".
     */
    fun relativeStamp(iso: String?, nowEpochMs: Long): String {
        if (iso.isNullOrBlank()) return ""
        val then = runCatching { java.time.Instant.parse(iso).toEpochMilli() }.getOrNull() ?: return ""
        val ms = nowEpochMs - then
        if (ms < 0) return ""
        val mins = ms / 60_000
        if (mins < 1) return "just now"
        if (mins < 60) return "${mins}m ago"
        val hours = mins / 60
        if (hours < 24) return "${hours}h ago"
        val days = hours / 24
        if (days < 7) return "${days}d ago"
        return formatDay(iso)
    }
}
