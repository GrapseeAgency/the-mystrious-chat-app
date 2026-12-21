package app.pulse.android

import android.content.Context
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.room.Room
import androidx.room.withTransaction
import app.pulse.data.local.AccountStorageKey
import app.pulse.data.local.ConversationEntity
import app.pulse.data.local.MessageEntity
import app.pulse.data.local.PulseDatabase
import app.pulse.ui.pulseAuthoredChromeDp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

internal object OfflineDemoMode {
    fun reviewRepository(context: Context, base: app.pulse.domain.repository.PulseRepository): app.pulse.domain.repository.PulseRepository = if (BuildConfig.PULSE_REFERENCE_QA) ReferenceReview.repository(context, base) else base
    const val enabled = true
    private val account = DemoIdentity("local_anuxeve_demo", "Anuxeve Demo", "emerald")
    private const val ROOM = "c_offline_demo_sample"
    private const val PEER = "offline_demo_sample_contact"
    private const val PEER_NAME = "Demo contact"
    private const val CREATED = "2026-01-01T12:00:00Z"

    suspend fun prepare(context: Context): DemoIdentity = withContext(Dispatchers.IO) {
        check(context.packageName == "app.pulse.chat.demo" || context.packageName == "app.pulse.chat.demo.debug")
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) ==
            android.content.pm.PackageManager.PERMISSION_DENIED) { "Demo cannot have Internet permission" }
        val db = Room.databaseBuilder(context, PulseDatabase::class.java, AccountStorageKey.databaseName("", account.id)).build()
        try {
            db.withTransaction {
                if (BuildConfig.PULSE_REFERENCE_QA) ReferenceReview.seed(db, account)
                else if (db.conversationDao().byId(ROOM) == null) {
                    val samples = listOf(
                        sample("offline_demo_sample_1", "This is a local sample conversation. No messages go to a server.", CREATED),
                        sample("offline_demo_sample_2", "Explore the chat layout, then try Appearance in Settings.", "2026-01-01T12:01:00Z"),
                    )
                    db.conversationDao().upsertAll(listOf(ConversationEntity(
                        id = ROOM, kind = "DM", title = PEER_NAME, lastMessagePreview = samples.last().body,
                        lastMessageAuthorName = PEER_NAME, lastMessageKind = "TEXT", lastActivityAt = samples.last().createdAt,
                        unreadCount = 0, isPinned = false, isMuted = false, isArchived = false,
                        memberIdsCsv = "${account.id},$PEER", memberNamesCsv = "${account.name},$PEER_NAME",
                        accentColor = "emerald", streakCount = 0, myDraft = null, isSelf = false, myManualUnread = false,
                        streakAtRiskCount = 0, streakLost = false, lastMessageMine = false, lastMessageDeleted = false,
                        lastMessageIsReply = false, lastMessageIsImage = false, lastMessageIsAudio = false,
                        lastMessageIsFile = false, lastMessageFileName = null, mutedUntilEpoch = 0, otherUserId = PEER,
                        isChannel = false,
                    )))
                    db.messageDao().upsertAll(samples)
                }
            }
        } finally {
            db.close()
        }
        account
    }

    private fun sample(id: String, body: String, at: String) = MessageEntity(
        id = id, conversationId = ROOM, authorId = PEER, authorName = PEER_NAME, kind = "TEXT", body = body,
        createdAt = at, editedAt = null, deletedAt = null, replyToId = null, threadRootId = null, pinnedAt = null,
        reactionsJson = null, replyToBody = null, replyToAuthor = null, senderColor = "emerald", viaAutomation = false,
        durationMs = null, imagePath = null, audioPath = null, filePath = null, fileName = null, fileSize = null,
    )

    @Composable
    fun LocalStories(close: () -> Unit) = OfflineStoryStudio(close)

    @Composable
    fun LocalProfile(
        active: Boolean,
        openSettings: () -> Unit,
        leaveDemo: () -> Unit,
        editRequested: Boolean,
        onEditRequestConsumed: () -> Unit,
    ) =
        OfflineProfileStudio(active, openSettings, leaveDemo, editRequested, onEditRequestConsumed)
    @Composable
    fun LocalEffects(close: () -> Unit) = OfflineEffectStudio(close)

    @Composable
    fun Entry(session: SessionViewModel) {
        val working by session.demoOpening.collectAsStateWithLifecycle()
        val error by session.demoOpenError.collectAsStateWithLifecycle()
        BoxWithConstraints(
            Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)),
            contentAlignment = Alignment.TopCenter,
        ) {
            val viewportHeight = maxHeight
            val horizontalGutter = minOf(pulseAuthoredChromeDp(24f), maxWidth / 8)
            Column(
                Modifier.widthIn(max = pulseAuthoredChromeDp(440f)).fillMaxWidth()
                    .verticalScroll(rememberScrollState()).heightIn(min = viewportHeight)
                    .padding(horizontal = horizontalGutter, vertical = pulseAuthoredChromeDp(24f)),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(16f), Alignment.CenterVertically),
            ) {
                Text("Anuxeve Offline Demo", style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
                Text("Use the local demo account to explore the app and its settings. Live messaging, calls, posting and discovery need a server.",
                    style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
                Button(onClick = session::enterOfflineDemo, enabled = !working, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(if (working) "Opening demo…" else "Enter demo as Anuxeve Demo")
                }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error, textAlign = TextAlign.Center) }
            }
        }
    }
}
