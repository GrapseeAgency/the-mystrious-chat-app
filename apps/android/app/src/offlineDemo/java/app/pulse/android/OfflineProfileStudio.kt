package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.util.AtomicFile
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.Color
import app.pulse.android.mirror.MirrorAccountCard
import app.pulse.android.mirror.MirrorAccountRow
import app.pulse.android.mirror.MirrorArt
import app.pulse.android.mirror.MirrorCoverHeader
import app.pulse.android.mirror.MirrorProfileActions
import app.pulse.android.mirror.MirrorProfileIdentity
import app.pulse.android.mirror.MirrorProfileSurface
import app.pulse.android.mirror.MirrorSectionLabel
import app.pulse.feature.stories.StoryMusicPreview
import app.pulse.feature.stories.rememberStoryAudioPrivacy
import app.pulse.feature.stories.storySoundtrackChoices
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.File
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

private const val LOCAL_PROFILE_V1 = 0x4c503031
private const val MAX_PROFILE_NAME = 40
private const val MAX_PROFILE_BIO = 280
private val localProfileDisk = Mutex()

private val localScenes = listOf("classic" to "Classic", "forest" to "Forest", "ocean" to "Ocean", "city" to "City")
private val localTypefaces = listOf("modern" to "Modern", "minimal" to "Minimal", "pixel" to "Pixel", "calligraphy" to "Calligraphy")
private val localLayouts = listOf("classic" to "Classic", "dynamic" to "Dynamic Card", "immersive" to "Immersive")
private val localTracks = storySoundtrackChoices(2)
private fun String.trackTitle() = if (this == "none") "No music" else replaceFirstChar { it.uppercase() }

private data class DeviceProfile(
    val name: String = "",
    val bio: String = "",
    val scene: String = "classic",
    val font: String = "modern",
    val gradient: Boolean = false,
    val animateInk: Boolean = false,
    val layout: String = "classic",
    val track: String = "none",
)

private fun DeviceProfile.checkFields(): DeviceProfile {
    require(name.length <= MAX_PROFILE_NAME && name == name.trim() && name.none { it.isISOControl() })
    require(bio.length <= MAX_PROFILE_BIO && bio.none { it.isISOControl() && it != '\n' && it != '\t' })
    require(localScenes.any { it.first == scene } && localTypefaces.any { it.first == font } &&
        localLayouts.any { it.first == layout } && track in localTracks)
    return this
}

/** Device-private authoring. No signed account, visitor capability, audience, or cloud save. */
private class DeviceProfileStore(context: Context) {
    private val file = File(context.noBackupFilesDir, "offline-profile-v1.card")
    init {
        check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
    }

    private fun readNow(): DeviceProfile {
        if (!file.exists() && !File(file.path + ".bak").exists()) return DeviceProfile()
        return DataInputStream(AtomicFile(file).openRead().buffered()).use { input ->
            require(input.available() in 14..1_200)
            check(input.readInt() == LOCAL_PROFILE_V1)
            val value = DeviceProfile(input.readUTF(), input.readUTF(), input.readUTF(), input.readUTF(),
                input.readBoolean(), input.readBoolean(), input.readUTF(), input.readUTF()).checkFields()
            check(input.read() == -1)
            value
        }
    }

    suspend fun load(): DeviceProfile = withContext(Dispatchers.IO) {
        localProfileDisk.withLock { ensureActive(); readNow() }
    }

    suspend fun save(reviewed: DeviceProfile, expected: DeviceProfile): DeviceProfile =
        withContext(Dispatchers.IO) {
            localProfileDisk.withLock {
                ensureActive()
                reviewed.checkFields()
                check(readNow() == expected)
                val target = AtomicFile(file)
                val stream = target.startWrite()
                try {
                    val output = DataOutputStream(stream)
                    output.writeInt(LOCAL_PROFILE_V1)
                    output.writeUTF(reviewed.name)
                    output.writeUTF(reviewed.bio)
                    output.writeUTF(reviewed.scene)
                    output.writeUTF(reviewed.font)
                    output.writeBoolean(reviewed.gradient)
                    output.writeBoolean(reviewed.animateInk)
                    output.writeUTF(reviewed.layout)
                    output.writeUTF(reviewed.track)
                    output.flush()
                    target.finishWrite(stream)
                } catch (failure: Exception) {
                    target.failWrite(stream)
                    throw failure
                }
                val committed = readNow()
                check(committed == reviewed)
                committed
            }
        }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun OfflineProfileStudio(
    active: Boolean,
    openSettings: () -> Unit,
    leaveDemo: () -> Unit,
    editRequested: Boolean,
    onEditRequestConsumed: () -> Unit,
) {
    val context = LocalContext.current.applicationContext
    val store = remember(context) { DeviceProfileStore(context) }
    val scope = rememberCoroutineScope()
    val audio = rememberStoryAudioPrivacy()
    val currentVisit by rememberUpdatedState(active)
    var saved by remember(store) { mutableStateOf<DeviceProfile?>(null) }
    var draft by remember(store) { mutableStateOf<DeviceProfile?>(null) }
    var working by remember { mutableStateOf(false) }
    var notice by remember { mutableStateOf<String?>(null) }
    var treeGallery by remember { mutableStateOf(false) }
    var exitReview by remember { mutableStateOf(false) }
    var discardReview by remember { mutableStateOf<DeviceProfile?>(null) }
    var interaction by remember { mutableStateOf(0) }

    fun refresh() {
        if (working) return
        working = true; notice = null
        scope.launch {
            try { saved = store.load() }
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { notice = "Couldn’t read the profile on this device." }
            finally { working = false }
        }
    }

    LaunchedEffect(store) { refresh() }
    LaunchedEffect(active) {
        if (!active) {
            audio.stopPreview()
            treeGallery = false
            discardReview = null
            exitReview = false
        }
    }

    fun replaceDraft(expected: DeviceProfile, next: DeviceProfile) {
        if (!currentVisit || working || draft !== expected || discardReview != null) return
        if (expected.track != next.track || expected.layout != next.layout) {
            audio.stopPreview()
            interaction++
        }
        draft = next
    }

    fun canEnterCover() = currentVisit && saved != null && draft == null && !working &&
        discardReview == null && !exitReview && !treeGallery
    val cover = rememberOfflineProfileCover(eligible = active && canEnterCover(), onEnterCover = {
        canEnterCover().also { if (it) audio.stopPreview() }
    })

    if (treeGallery && active) {
        OfflineTreeGallery(onClose = { treeGallery = false })
        return
    }

    val original = saved
    val editing = draft
    val profile = if (editing == null) original else editing.copy(name = editing.name.trim())

    val safeToListen = active && !working && discardReview == null && !exitReview && !cover.blocksOtherActions
    val readyToInteract = active && !working && discardReview == null && !exitReview && !cover.blocksOtherActions
    val visualActive = active && discardReview == null && !exitReview
    fun beginEdit() {
        val reviewed = saved ?: return
        if (!currentVisit || working || draft != null || discardReview != null || exitReview ||
            treeGallery || !cover.otherActionsAllowed()) return
        audio.stopPreview()
        notice = null
        draft = reviewed.copy()
    }
    fun cancelEdit() {
        val current = draft ?: return
        if (!currentVisit || working || discardReview != null || exitReview || treeGallery) return
        audio.stopPreview()
        if (current.copy(name = current.name.trim()) == saved) draft = null else discardReview = current
    }
    BackHandler(enabled = active && editing != null && readyToInteract) { cancelEdit() }
    LaunchedEffect(editRequested, readyToInteract, original) {
        if (editRequested && readyToInteract && original != null) {
            beginEdit()
            onEditRequestConsumed()
        }
    }
    MirrorProfileSurface(content = { scroll ->
        // The same production cover, avatar ring, identity order, bio ink and edit pill.
        // Device-owned fields are never promoted into a UserProfile or signed viewer.
        val coverBitmap = cover.bitmap
        MirrorCoverHeader(
            hasCover = coverBitmap != null,
            coverPhoto = if (coverBitmap == null) null else ({
                Image(
                    bitmap = coverBitmap,
                    contentDescription = if (cover.preview) "Unsaved cover preview" else "Profile cover picture",
                    modifier = Modifier.fillMaxSize(),
                    contentScale = ContentScale.Crop,
                )
            }),
            onAddCover = cover.pick,
            onRemoveCover = cover.remove,
            removeCoverLabel = "Remove cover",
            sceneTheme = profile?.scene ?: "classic",
            layoutStyle = profile?.layout,
            scrollOffset = { scroll.value },
            allowsSceneMotion = visualActive,
            onKebab = if (readyToInteract && editing == null) ({
                if (currentVisit && !working && draft == null && !exitReview && discardReview == null &&
                    cover.otherActionsAllowed()) {
                    audio.stopPreview()
                    openSettings()
                }
            }) else null,
            kebabDescription = "Settings",
        )
        if (original == null || profile == null) {
            Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 16.dp)) {
                if (working) Text("Reading your profile on this device…")
                else {
                    notice?.let { Text(it) }
                    TextButton(onClick = ::refresh, enabled = active) { Text("Read again") }
                }
            }
        } else {
            MirrorProfileIdentity(
                name = profile.name.ifBlank { "Your profile" },
                avatarName = profile.name,
                bio = profile.bio,
                bioFont = profile.font,
                bioGradient = profile.gradient,
                bioAnimated = profile.animateInk && visualActive,
                details = {
                    Spacer(Modifier.height(10.dp))
                    Text(if (editing != null) "Unsaved preview" else "Only on this device",
                        color = MirrorArt.TextSoft, style = MaterialTheme.typography.labelMedium)
                    if (profile.track != "none" && safeToListen) {
                        Text(profile.track.trackTitle(), color = MirrorArt.Text, style = MaterialTheme.typography.titleSmall)
                        key(interaction, editing != null, profile.track) {
                            if (editing != null) {
                                StoryMusicPreview(profile.track, audioPrivacy = audio, draftPlaybackAllowed = {
                                    currentVisit && draft?.track == profile.track && !working && discardReview == null && !exitReview
                                })
                            } else {
                                StoryMusicPreview(profile.track, audioPrivacy = audio, playbackAllowed = {
                                    currentVisit && draft == null && saved === original && !working && discardReview == null &&
                                        !exitReview && cover.otherActionsAllowed()
                                })
                            }
                        }
                    }
                    Spacer(Modifier.height(10.dp))
                },
                actions = {
                    if (editing == null) {
                        cover.feedback()
                        MirrorProfileActions(onEditProfile = if (readyToInteract) ::beginEdit else null)
                    }
                    notice?.let {
                        Spacer(Modifier.height(8.dp))
                        Text(it, color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodyMedium)
                    }
                },
            )
            if (editing != null) {
                MirrorSectionLabel("EDIT PROFILE")
                Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp)) {
                    val editable = readyToInteract
                    OutlinedTextField(editing.name, { value ->
                        if (value.length <= MAX_PROFILE_NAME && value.none { it.isISOControl() }) replaceDraft(editing, editing.copy(name = value))
                    }, label = { Text("Display name") }, singleLine = true, modifier = Modifier.fillMaxWidth(), enabled = editable)
                    OutlinedTextField(editing.bio, { value ->
                        if (value.length <= MAX_PROFILE_BIO && value.none { it.isISOControl() && it != '\n' && it != '\t' }) {
                            replaceDraft(editing, editing.copy(bio = value))
                        }
                    }, label = { Text("Bio") }, minLines = 2, maxLines = 5, modifier = Modifier.fillMaxWidth(), enabled = editable,
                        supportingText = { Text("${editing.bio.length} / $MAX_PROFILE_BIO") })
                    LocalProfileChoices("Sky landscape", localScenes, editing.scene, editable) {
                        replaceDraft(editing, editing.copy(scene = it))
                    }
                    LocalProfileChoices("Layout", localLayouts, editing.layout, editable) {
                        replaceDraft(editing, editing.copy(layout = it))
                    }
                    LocalProfileChoices("Bio typeface", localTypefaces, editing.font, editable) {
                        replaceDraft(editing, editing.copy(font = it))
                    }
                    LocalProfileToggle("Gradient ink", editing.gradient, editable) { replaceDraft(editing, editing.copy(gradient = it)) }
                    LocalProfileToggle("Animated ink", editing.animateInk, editable) { replaceDraft(editing, editing.copy(animateInk = it)) }
                    LocalProfileChoices("Original music", localTracks.map { it to it.trackTitle() }, editing.track, editable) {
                        replaceDraft(editing, editing.copy(track = it))
                    }
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = commit@{
                            if (!currentVisit || working || draft !== editing || saved !== original || profile == original ||
                                discardReview != null || exitReview || treeGallery) return@commit
                            audio.stopPreview()
                            working = true; notice = null
                            scope.launch {
                                try {
                                    val accepted = store.save(profile, original)
                                    saved = accepted
                                    if (draft === editing) draft = null
                                    notice = "Saved on this device."
                                } catch (cancelled: CancellationException) { throw cancelled }
                                catch (_: Exception) {
                                    notice = "Couldn’t confirm the save. Reopen Profile to check before retrying."
                                } finally { working = false }
                            }
                        }, enabled = editable && profile != original) { Text("Save on this device") }
                        TextButton(onClick = { cancelEdit() }, enabled = editable) { Text("Cancel editing") }
                    }
                }
            } else {
                MirrorSectionLabel("ON THIS DEVICE")
                Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp)) {
                    MirrorAccountCard {
                        MirrorAccountRow(
                            phosphor = "PStar", iconTint = MirrorArt.Accent2, circleTint = MirrorArt.Chip,
                            title = "Explore the tree gallery", subtitle = "Four trees, from early growth through the seasons",
                            titleTint = MirrorArt.Text,
                            onClick = if (readyToInteract) ({
                                if (currentVisit && !working && draft == null && !exitReview && discardReview == null &&
                                    cover.otherActionsAllowed()) {
                                    audio.stopPreview()
                                    treeGallery = true
                                }
                            }) else null,
                        )
                        MirrorAccountRow(
                            phosphor = "PSignOut", iconTint = MirrorArt.Red, circleTint = Color(0x1FFF453A),
                            title = "Exit offline demo", subtitle = "Your saved profile and stories stay on this device",
                            titleTint = MirrorArt.Red,
                            onClick = if (readyToInteract) ({
                                if (currentVisit && !working && draft == null && !exitReview && discardReview == null &&
                                    cover.otherActionsAllowed()) {
                                    audio.stopPreview()
                                    exitReview = true
                                }
                            }) else null,
                        )
                    }
                }
            }
        }
    })
    discardReview?.let { reviewed ->
        fun cancel() { if (discardReview === reviewed) discardReview = null }
        AlertDialog(onDismissRequest = ::cancel, title = { Text("Discard the unsaved profile?") },
            text = { Text("Your previously saved profile and local stories stay here.") },
            confirmButton = { TextButton(onClick = {
                if (currentVisit && !working && discardReview === reviewed && draft === reviewed) {
                    cancel(); draft = null
                }
            }) { Text("Discard") } },
            dismissButton = { TextButton(onClick = ::cancel) { Text("Keep editing") } })
    }
    if (exitReview) AlertDialog(onDismissRequest = { exitReview = false },
        title = { Text("Exit offline demo?") },
        text = { Text("Your saved local profile and stories stay on this device.") },
        confirmButton = { TextButton(onClick = {
            if (currentVisit && !working && exitReview && draft == null) { exitReview = false; leaveDemo() }
        }) { Text("Exit demo") } },
        dismissButton = { TextButton(onClick = { exitReview = false }) { Text("Stay") } })
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun LocalProfileChoices(
    label: String, choices: List<Pair<String, String>>, selected: String, enabled: Boolean, onPick: (String) -> Unit,
) {
    Text(label, style = MaterialTheme.typography.titleSmall)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        choices.forEach { (id, name) ->
            FilterChip(selected == id, onClick = { onPick(id) }, enabled = enabled, label = { Text(name) })
        }
    }
}

@Composable
private fun LocalProfileToggle(label: String, checked: Boolean, enabled: Boolean, onChange: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(app.pulse.ui.pulseAuthoredChromeDp(8f)),
        verticalAlignment = Alignment.CenterVertically) {
        Text(label, Modifier.weight(1f), style = MaterialTheme.typography.titleSmall)
        Switch(checked = checked, onCheckedChange = onChange, enabled = enabled,
            modifier = Modifier.semantics { contentDescription = label })
    }
}
