package app.pulse.feature.chat

import app.pulse.ui.PulseIcons
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.protocol.GameDetailDto
import app.pulse.protocol.GameMatchDto
import app.pulse.protocol.PulseWave7Logic
import app.pulse.protocol.RedPacketDetailDto
import app.pulse.protocol.TournamentSummaryDto
import app.pulse.ui.PulsePalette
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * Wave 7 in-bubble rich-object cards (F-RO-02 red packet, F-RO-07 tic-tac-toe,
 * F-RO-08 tournament). Poll transports mirror the web exactly: game card
 * 1500 ms while status == active (game-tictactoe-card.tsx:33), red packet
 * bubble 20 s (redpacket-bubble.tsx:79). Games/tournaments own their requests,
 * gate writes and reconcile foreground snapshots without discarding known data.
 */

// ── Red packet (F-RO-02) ─────────────────────────────────────────────────

@Composable
fun RedPacketCard(
    packetId: String,
    total: Long,
    count: Int,
    note: String?,
    isMine: Boolean,
    viewerId: String,
    load: suspend () -> RedPacketDetailDto?,
    onGrab: () -> Unit,
    onOpenDetail: (RedPacketDetailDto) -> Unit,
) {
    var detail by remember(packetId) { mutableStateOf<RedPacketDetailDto?>(null) }
    var grabbed by remember(packetId) { mutableStateOf(0) }

    // 20 s poll - web redpacket-bubble.tsx:79.
    LaunchedEffect(packetId) {
        while (true) {
            detail?.let { d -> grabbed = d.packet?.grabbed ?: 0 }
            load()?.let { detail = it }
            delay(20_000)
        }
    }

    val status = detail?.packet?.status
    val myGrab = detail?.myGrab
    val grabbedNow: Int = detail?.packet?.grabbed ?: 0
    val exhausted = status == "exhausted" || status == "expired"
    val canGrab = !isMine && !exhausted && myGrab == null

    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(Brush.linearGradient(listOf(Color(0xFFB4453A), Color(0xFF8C2F28))))
            .clickable(enabled = detail != null) { detail?.let(onOpenDetail) }
            .padding(12.dp),
    ) {
        Box(
            contentAlignment = Alignment.Center,
            modifier = Modifier
                .size(40.dp)
                .clip(RoundedCornerShape(10.dp))
                .background(Color(0x33FFFFFF)),
        ) {
            Icon(
                PulseIcons.Gift,
                contentDescription = null,
                tint = Color.White,
                modifier = Modifier.size(22.dp),
            )
        }
        Spacer(Modifier.width(10.dp))
        Column(Modifier.weight(1f)) {
            Text(
                note?.ifBlank { null } ?: "Red packet",
                color = Color.White,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            val meta = when {
                myGrab != null && myGrab > 0 -> "You grabbed ${myGrab} PC"
                isMine -> "$grabbedNow/$count claimed · $total PC"
                exhausted -> when (status) {
                    "expired" -> "Expired - unclaimed PC refunded"
                    else -> "Fully grabbed"
                }
                else -> "$total PC · $count grabs"
            }
            Text(meta, color = Color(0xCCFFFFFF), fontSize = 12.sp)
        }
        if (canGrab) {
            Button(
                onClick = onGrab,
                colors = ButtonDefaults.buttonColors(containerColor = Color.White, contentColor = Color(0xFF8C2F28)),
                contentPadding = androidx.compose.foundation.layout.PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                modifier = Modifier.height(32.dp),
            ) { Text("Open", fontSize = 13.sp) }
        }
    }
}

@Composable
fun RedPacketDetailSheetBody(
    detail: RedPacketDetailDto,
) {
    val p = detail.packet
    val myGrab = detail.myGrab ?: 0
    Column(Modifier.padding(horizontal = 18.dp)) {
        Text(
            when (p?.status) {
                "expired" -> "Expired - unclaimed PC refunded to the sender"
                "exhausted" -> "Fully grabbed"
                else -> "${p?.grabbed ?: 0}/${p?.count ?: 0} claimed"
            },
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.height(6.dp))
        Text("From ${detail.senderName} · ${p?.total ?: 0} PC in ${p?.count ?: 0} grabs", fontWeight = FontWeight.SemiBold)
        if (myGrab > 0) {
            Spacer(Modifier.height(4.dp))
            Text("You grabbed $myGrab PC", color = PulsePalette.Emerald, fontWeight = FontWeight.SemiBold)
        }
        Spacer(Modifier.height(12.dp))
        if (detail.grabs.isEmpty()) {
            Text("No grabs yet.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        } else {
            detail.grabs.forEach { g ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(vertical = 5.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        Modifier
                            .size(26.dp)
                            .clip(CircleShape)
                            .background(PulsePalette.Emerald.copy(alpha = 0.18f)),
                        contentAlignment = Alignment.Center,
                    ) { Text(g.name.take(1).uppercase(), fontSize = 12.sp, color = PulsePalette.Emerald) }
                    Spacer(Modifier.width(8.dp))
                    Text(g.name, Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
                    Text("${g.amount} PC", fontWeight = FontWeight.SemiBold, color = PulsePalette.Emerald)
                }
            }
        }
        Spacer(Modifier.height(18.dp))
    }
}

/** Preserve structured cancellation, including callbacks returning after cancellation. */
internal suspend fun <T> gameRequest(operation: suspend () -> T): Result<T> {
    currentCoroutineContext().ensureActive()
    val result: Result<T> = try {
        Result.success(operation())
    } catch (cancelled: kotlinx.coroutines.CancellationException) {
        throw cancelled
    } catch (error: Exception) {
        Result.failure(error)
    }
    currentCoroutineContext().ensureActive()
    return result
}

// ── Tic-tac-toe (F-RO-07) ────────────────────────────────────────────────

@Composable
fun TicTacToeCard(
    matchId: String,
    viewerId: String,
    initial: GameDetailDto?,
    load: suspend () -> GameDetailDto?,
    onMove: suspend (Int, Long?) -> GameDetailDto?,
    onJoin: suspend (Long?) -> GameDetailDto?,
    // R7 item 3 - rematch (web game-tictactoe-card.tsx:213-236 + 452-476):
    // posts a fresh challenge against the ORIGINAL opponent; the new invite
    // message arrives via the normal message stream.
    onRematch: suspend (GameMatchDto) -> Boolean = { false },
) {
    if (matchId.isBlank()) { Text("Game link unavailable"); return }
    androidx.compose.runtime.key(matchId, viewerId) {
        TicTacToeContent(matchId, viewerId, initial, load, onMove, onJoin, onRematch)
    }
}

@Composable
private fun TicTacToeContent(
    matchId: String,
    viewerId: String,
    initial: GameDetailDto?,
    load: suspend () -> GameDetailDto?,
    onMove: suspend (Int, Long?) -> GameDetailDto?,
    onJoin: suspend (Long?) -> GameDetailDto?,
    // R7 item 3 - rematch (web game-tictactoe-card.tsx:213-236 + 452-476):
    // posts a fresh challenge against the ORIGINAL opponent; the new invite
    // message arrives via the normal message stream.
    onRematch: suspend (GameMatchDto) -> Boolean = { false },
) {
    var detail by remember { mutableStateOf(initial) }
    var failed by remember { mutableStateOf(false) }
    var pending by remember { mutableStateOf(false) }
    var actionError by remember { mutableStateOf<String?>(null) }
    val gate = remember { app.pulse.domain.sync.RoomRefreshGate() }
    val scope = rememberCoroutineScope()
    val lifecycle = androidx.compose.ui.platform.LocalLifecycleOwner.current
    suspend fun refresh() {
        val ticket = gate.beginRead() ?: return
        val outcome = gameRequest { load() }
        if (!gate.accepts(ticket)) return
        val result = outcome.getOrNull()
        if (result != null) { detail = result; failed = false } else {
            failed = true
            if (outcome.exceptionOrNull() is app.pulse.domain.sync.PrivateGameUnavailableException) detail = null
        }
    }
    fun mutate(operation: suspend () -> GameDetailDto?) {
        if (pending) return
        pending = true; actionError = null; gate.beginWrite()
        scope.launch {
            try {
                val result = gameRequest { operation() }.getOrNull()
                if (result != null) { detail = result; failed = false }
                else { actionError = "Action was not confirmed. Refreshing the board." }
            } finally { pending = false; gate.endWrite() }
            refresh()
        }
    }
    LaunchedEffect(matchId, lifecycle) {
        lifecycle.lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.STARTED) {
            while (true) {
                refresh()
                if (!failed && detail != null && detail?.match?.status != "active") break
                delay(1_500)
            }
        }
    }

    val m = detail?.match ?: GameMatchDto(id = matchId)
    val mySide = PulseWave7Logic.sideOf(m, viewerId)
    val myTurn = !pending && !failed && detail != null && PulseWave7Logic.isMyTurn(m, viewerId)
    val openSeat = detail != null && m.status == "active" && m.playerOId == null && mySide == null

    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
            .padding(12.dp),
    ) {
        Text(
            when {
                detail == null -> if (failed) "Game unavailable - retrying…" else "Loading game…"
                pending -> "Confirming…"
                m.status == "x_won" -> "X wins - ${detail?.playerX?.name ?: "X"}"
                m.status == "o_won" -> "O wins - ${detail?.playerO?.name ?: "O"}"
                m.status == "draw" -> "Draw"
                m.playerOId == null -> "Open challenge - tap a seat to join"
                myTurn -> "Your turn ($mySide)"
                else -> "Turn: ${m.turn}"
            },
            fontWeight = FontWeight.SemiBold,
        )
        Spacer(Modifier.height(8.dp))
        Box(
            Modifier
                .align(Alignment.CenterHorizontally)
                .size(168.dp),
        ) {
            androidx.compose.foundation.Canvas(Modifier.size(168.dp)) {
                val cell = size.width / 3f
                val line = Stroke(width = 2.dp.toPx(), cap = StrokeCap.Round)
                val grid = listOf(1, 2)
                grid.forEach { i ->
                    drawLine(Color.Gray.copy(alpha = 0.4f), androidx.compose.ui.geometry.Offset(cell * i, 8f), androidx.compose.ui.geometry.Offset(cell * i, size.height - 8f), line.width)
                    drawLine(Color.Gray.copy(alpha = 0.4f), androidx.compose.ui.geometry.Offset(8f, cell * i), androidx.compose.ui.geometry.Offset(size.width - 8f, cell * i), line.width)
                }
                // winning strike
                m.winLine?.takeIf { it.size == 3 }?.let { l ->
                    val (a, c) = l.first() to l.last()
                    val ax = (a % 3) * cell + cell / 2; val ay = (a / 3) * cell + cell / 2
                    val cx = (c % 3) * cell + cell / 2; val cy = (c / 3) * cell + cell / 2
                    drawLine(
                        PulsePalette.Emerald,
                        androidx.compose.ui.geometry.Offset(ax, ay),
                        androidx.compose.ui.geometry.Offset(cx, cy),
                        Stroke(width = 5.dp.toPx(), cap = StrokeCap.Round).width,
                    )
                }
            }
            Column(Modifier.size(168.dp)) {
                repeat(3) { r ->
                    Row(Modifier.weight(1f)) {
                        repeat(3) { c ->
                            val idx = r * 3 + c
                            val mark = PulseWave7Logic.cellAt(m.board, idx)
                            Box(
                                Modifier
                                    .weight(1f)
                                    .fillMaxWidth()
                                    .height(56.dp)
                                    .clickable(enabled = myTurn && mark == ' ' && m.status == "active") { mutate { onMove(idx, m.revision) } },
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(
                                    // R35 Neo - plain X/O letters (web/iOS parity;
                                    // the mark VALUE stays the wire "x"/"o").
                                    when (mark) {
                                        'X' -> "X"
                                        'O' -> "O"
                                        else -> ""
                                    },
                                    fontSize = 30.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = if (mark == 'X') PulsePalette.Emerald else Color(0xFFF59E0B),
                                )
                            }
                        }
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                "X ${detail?.playerX?.name ?: "Player"}",
                Modifier.weight(1f),
                maxLines = 1, overflow = TextOverflow.Ellipsis,
                color = PulsePalette.Emerald,
                fontSize = 13.sp,
            )
            Text("vs", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
            Text(
                detail?.playerO?.name ?: "waiting…",
                Modifier.weight(1f),
                textAlign = androidx.compose.ui.text.style.TextAlign.End,
                maxLines = 1, overflow = TextOverflow.Ellipsis,
                color = Color(0xFFF59E0B),
                fontSize = 13.sp,
            )
        }
        if (openSeat) {
            Spacer(Modifier.height(8.dp))
            OutlinedButton(onClick = { mutate { onJoin(m.revision) } }, enabled = !pending && !failed, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                Text("Take the O seat")
            }
        }
        // R7 item 3 - "Rematch" (web verbatim): finished match + I'm a player
        // + both seats filled. Emerald tinted pill (border-emerald-500/30 on
        // bg-emerald-500/10), spinner + disabled while the POST is in flight.
        val finished = m.status != "active"
        if (finished && mySide != null && m.playerOId != null) {
            // R7 item 3 - web rematch() fires haptic(6) before the POST
            // (game-tictactoe-card.tsx:217); the native TextHandleMove tick
            // rides the SAME tap the in-flight disable arms on.
            val haptics = app.pulse.ui.rememberGatedHaptics()
            Spacer(Modifier.height(8.dp))
            Button(
                onClick = {
                    if (pending) return@Button
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    pending = true; actionError = null
                    scope.launch {
                        try {
                            if (gameRequest { onRematch(m) }.getOrNull() != true) actionError = "Rematch was not confirmed. Check the chat before retrying."
                        } finally { pending = false }
                    }
                },
                enabled = !pending,
                shape = RoundedCornerShape(999.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = PulsePalette.Emerald.copy(alpha = 0.10f),
                    contentColor = PulsePalette.Emerald,
                ),
                border = androidx.compose.foundation.BorderStroke(1.dp, PulsePalette.Emerald.copy(alpha = 0.30f)),
                modifier = Modifier.fillMaxWidth(),
            ) {
                if (pending) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(16.dp),
                        strokeWidth = 2.dp,
                        color = PulsePalette.Emerald,
                    )
                } else {
                    Icon(PulseIcons.Refresh, contentDescription = null, modifier = Modifier.size(16.dp))
                }
                Spacer(Modifier.width(8.dp))
                Text("Rematch", fontSize = 13.sp, fontWeight = FontWeight.Bold)
            }
        }
        if (failed && detail != null) Text("Connection interrupted. Last confirmed board shown.", fontSize = 12.sp)
        actionError?.let { Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp) }
    }
}

// ── Tournament (F-RO-08) ─────────────────────────────────────────────────

@Composable
fun TournamentCard(
    tournamentId: String,
    name: String,
    viewerId: String,
    isAdmin: Boolean,
    load: suspend () -> TournamentSummaryDto?,
    onJoin: suspend (Long?) -> Boolean,
    onFinish: suspend (Long?) -> Boolean,
) {
    if (tournamentId.isBlank()) { Text("Tournament link unavailable"); return }
    androidx.compose.runtime.key(tournamentId, viewerId) {
        TournamentContent(tournamentId, name, viewerId, isAdmin, load, onJoin, onFinish)
    }
}

@Composable
private fun TournamentContent(
    tournamentId: String,
    name: String,
    viewerId: String,
    isAdmin: Boolean,
    load: suspend () -> TournamentSummaryDto?,
    onJoin: suspend (Long?) -> Boolean,
    onFinish: suspend (Long?) -> Boolean,
) {
    var t by remember { mutableStateOf<TournamentSummaryDto?>(null) }
    var failed by remember { mutableStateOf(false) }
    var pending by remember { mutableStateOf(false) }
    var actionError by remember { mutableStateOf<String?>(null) }
    val gate = remember { app.pulse.domain.sync.RoomRefreshGate() }
    val scope = rememberCoroutineScope()
    val lifecycle = androidx.compose.ui.platform.LocalLifecycleOwner.current
    suspend fun refresh() {
        val ticket = gate.beginRead() ?: return
        val outcome = gameRequest { load() }
        if (!gate.accepts(ticket)) return
        val result = outcome.getOrNull()
        if (result != null) { t = result; failed = false } else {
            failed = true
            if (outcome.exceptionOrNull() is app.pulse.domain.sync.PrivateGameUnavailableException) t = null
        }
    }
    fun mutate(operation: suspend () -> Boolean) {
        if (pending) return
        pending = true; actionError = null; gate.beginWrite()
        scope.launch {
            try {
                if (gameRequest { operation() }.getOrNull() != true) actionError = "Action was not confirmed. Refreshing standings."
            } finally { pending = false; gate.endWrite() }
            refresh()
        }
    }
    LaunchedEffect(tournamentId, lifecycle) {
        lifecycle.lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.STARTED) {
            while (true) {
                refresh()
                if (!failed && t?.status == "finished") break
                delay(5_000)
            }
        }
    }

    val joined = t?.joined ?: (t?.entries?.any { it.userId == viewerId } == true)
    val reviewedSeason = t
    val running = reviewedSeason?.status == "running"
    var finishReview by remember(tournamentId) { mutableStateOf<TournamentSummaryDto?>(null) }
    finishReview?.let { reviewed ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { finishReview = null },
            title = { Text("Finish this season?") },
            text = { Text("Standings will stop changing. The final results stay in this room.") },
            confirmButton = { androidx.compose.material3.TextButton(enabled = !pending && t == reviewed, onClick = {
                finishReview = null
                mutate { onFinish(reviewed.revision) }
            }) { Text("Finish season") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { finishReview = null }) { Text("Cancel") } },
        )
    }
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(Brush.linearGradient(listOf(Color(0xFF2A2118), Color(0xFF1F1A12))))
            .padding(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                PulseIcons.Trophy,
                contentDescription = null,
                tint = Color(0xFFF5D90A),
                modifier = Modifier.size(18.dp),
            )
            Spacer(Modifier.width(8.dp))
            Text(name.ifBlank { "Tournament" }, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                if (t == null) "Loading…" else if (running) "${t?.playerCount ?: t?.entries?.size ?: 0} players" else "finished",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        // R7 item 9 - ALL standings entries (web tournament-card.tsx:183 maps
        // every entry), scrollable like the web's max-h-56 list, with the
        // podium colors on the top-3 rank (web MEDALS: 1 amber / 2 zinc /
        // 3 orange) and the emerald "· you" marker on the viewer's row.
        val entries = t?.entries.orEmpty()
        if (t != null && entries.isEmpty()) {
            Spacer(Modifier.height(6.dp))
            Text(
                "No players yet - be the first",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Column(
            Modifier
                .fillMaxWidth()
                .heightIn(max = 224.dp)
                .verticalScroll(rememberScrollState()),
        ) {
            entries.forEachIndexed { i, e ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(vertical = 3.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        "${i + 1}.",
                        color = when (i) {
                            0 -> Color(0xFFF59E0B) // amber-500
                            1 -> Color(0xFF9CA3AF) // zinc-400
                            2 -> Color(0xFFFB923C) // orange-400
                            else -> MaterialTheme.colorScheme.onSurfaceVariant
                        },
                        fontWeight = FontWeight.Bold,
                        fontSize = 13.sp,
                    )
                    Spacer(Modifier.width(6.dp))
                    Text(
                        e.name + if (e.userId == viewerId) "  · you" else "",
                        Modifier.weight(1f),
                        fontSize = 13.sp,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        color = if (e.userId == viewerId) PulsePalette.Emerald else Color.Unspecified,
                    )
                    Text(
                        "${e.points} pts · ${e.wins}W ${e.losses}L ${e.draws}D",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row {
            if (running && !joined) {
                Button(onClick = { if (t == reviewedSeason) mutate { onJoin(reviewedSeason?.revision) } }, enabled = !pending && !failed, modifier = Modifier.weight(1f)) { Text("Join") }
                Spacer(Modifier.width(8.dp))
            }
            if (running && (reviewedSeason?.canFinish ?: isAdmin)) {
                OutlinedButton(onClick = { if (t == reviewedSeason) finishReview = reviewedSeason }, enabled = !pending && !failed, modifier = Modifier.weight(1f)) { Text("Finish season") }
            }
        }
        if (pending) CircularProgressIndicator(Modifier.size(18.dp))
        if (failed) Text("Could not refresh standings. Retrying…", fontSize = 12.sp)
        actionError?.let { Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp) }
    }
}
