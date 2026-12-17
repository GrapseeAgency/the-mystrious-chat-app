package app.pulse.android.mirror

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveSceneSettings
import app.pulse.protocol.AnuxeveWorldReceipt
import app.pulse.protocol.AnuxeveWorldSettings
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

private fun AnuxeveWorldReceipt?.editableScene(owner: String): AnuxeveWorldSettings? =
    this?.takeIf { it.subjectId == owner && it.viewerId == owner }?.settings?.takeIf {
        it.canCustomizeTree && it.scene?.atmosphere != null
    }

private val workshopThemes = listOf("classic" to "Classic", "forest" to "Forest", "ocean" to "Ocean", "city" to "City")
private val workshopAtmospheres = listOf("natural" to "Natural", "mist" to "Mist", "honey" to "Honey", "moonlit" to "Moonlit")

@Composable
internal fun ProfileSceneWorkshop(repository: PulseRepository, subject: String, enabled: Boolean) {
    val epoch = repository.attachmentSessionKey()
    val account = remember(epoch, repository, subject) { repository.boundProfileWorld() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val parentEnabled by rememberUpdatedState(enabled)
    var opened by remember(epoch, subject) { mutableStateOf(false) }
    var command by remember(epoch, subject) { mutableStateOf<Any?>(null) }
    var refresh by remember(epoch, subject) { mutableIntStateOf(0) }
    var receipt by remember(epoch, subject) { mutableStateOf<AnuxeveWorldReceipt?>(null) }
    var draft by remember(epoch, subject) { mutableStateOf<AnuxeveSceneSettings?>(null) }
    var viewingSaved by remember(epoch, subject) { mutableStateOf(false) }
    var status by remember(epoch, subject) { mutableStateOf<String?>(null) }
    var packOpen by remember(epoch, subject) { mutableStateOf(false) }

    fun current() = parentEnabled && epoch != null && repository.viewerId == subject &&
        repository.attachmentSessionKey() == epoch && account?.attachmentSessionKey() == epoch &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    fun close() {
        opened = false; packOpen = false; command = null; receipt = null; draft = null; viewingSaved = false; status = null
    }

    DisposableEffect(epoch, account, subject, lifecycle) {
        val observer = LifecycleEventObserver { _, event -> if (event == Lifecycle.Event.ON_PAUSE) close() }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); close() }
    }
    LaunchedEffect(enabled) { if (!enabled) close() }

    LaunchedEffect(opened, refresh, epoch, account) {
        val bound = account ?: return@LaunchedEffect
        if (!opened || !current()) return@LaunchedEffect
        val id = Any()
        command = id
        try {
            val result = bound.anuxeveWorld(subject).getOrThrow()
            currentCoroutineContext().ensureActive()
            if (!current() || !opened || command !== id) return@LaunchedEffect
            val retained = draft
            val live = result.editableScene(subject)?.scene
            receipt = result
            draft = live?.let { retained?.copy(visibility = it.visibility) ?: it }
            viewingSaved = retained != null && draft != live
            status = when {
                draft == null -> "This workshop requires an active Elite or Legacy scene grant."
                viewingSaved -> "Latest scene loaded. Compare it with your draft before saving."
                else -> null
            }
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) {
            if (command === id && opened && current()) status = "Couldn’t confirm your scene. Try again."
        } finally { if (command === id) command = null }
    }

    fun save(renderedDraft: AnuxeveSceneSettings, renderedSaved: AnuxeveSceneSettings) {
        val bound = account ?: return
        val expected = receipt.editableScene(subject) ?: return
        val original = expected.scene ?: return
        val choice = draft ?: return
        if (!current() || !opened || packOpen || viewingSaved || command != null || choice == original ||
            choice != renderedDraft || original != renderedSaved || choice.visibility != original.visibility) return
        val id = Any()
        command = id
        status = null
        scope.launch {
            fun owns() = opened && command === id && current()
            try {
                val fresh = bound.anuxeveWorld(subject).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (!owns()) return@launch
                val latest = fresh.editableScene(subject)
                if (latest != expected) {
                    receipt = fresh
                    draft = latest?.scene?.let { live -> choice.copy(visibility = live.visibility) }
                    viewingSaved = true
                    status = if (latest == null) "Scene access changed. Nothing was saved."
                    else "The scene changed elsewhere. Compare the saved scene and your draft before saving."
                    return@launch
                }
                val selected = expected.copy(scene = choice)
                val saved = bound.anuxeveWorldSave(selected, fresh?.saveOperationVersion == 1, ::owns).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (!owns()) return@launch
                val confirmed = saved.editableScene(subject)
                check(confirmed?.scene == choice)
                receipt = saved
                draft = choice
                status = "Scene saved. Its existing audience was kept."
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (owns()) {
                    receipt = null
                    status = "Save wasn’t confirmed. Refresh the scene before trying again."
                }
            } finally { if (command === id) command = null }
        }
    }

    if (account == null || !current()) return
    if (!opened) {
        TextButton(onClick = { if (current()) opened = true }) { Text("Scene workshop") }
        return
    }
    Column(Modifier.fillMaxWidth().padding(vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("Scene workshop", style = MaterialTheme.typography.titleMedium)
        val saved = receipt.editableScene(subject)?.scene
        val preview = draft
        if (packOpen) {
            ProfileScenePackPreview(account, subject, scenePreviewAllowed = saved != null,
                owns = { opened && packOpen && current() }, onClose = { packOpen = false })
        } else if (saved != null && preview != null) {
            val showing = if (viewingSaved) saved else preview
            val label = if (viewingSaved) "Saved scene" else "Draft scene"
            Text(label, style = MaterialTheme.typography.labelLarge)
            key(showing.theme, showing.atmosphere, viewingSaved) {
                Box(Modifier.fillMaxWidth().height(188.dp).clip(RoundedCornerShape(16.dp))) {
                    AnuxeveProfileScene(theme = showing.theme, interactive = true,
                        atmosphere = showing.atmosphere ?: "natural")
                }
            }
            Text("Drag to look around in the workshop. The sky follows your local time; profile panning requires Immersive layout.",
                style = MaterialTheme.typography.bodySmall)
            Row {
                TextButton(onClick = { if (command == null) viewingSaved = false },
                    enabled = command == null && viewingSaved) { Text("View draft") }
                TextButton(onClick = { if (command == null) viewingSaved = true },
                    enabled = command == null && !viewingSaved) { Text("View saved") }
            }
            WorkshopChoices("Setting", workshopThemes, preview.theme, command == null) {
                draft = preview.copy(theme = it); viewingSaved = false; status = null
            }
            WorkshopChoices("Atmosphere", workshopAtmospheres, preview.atmosphere.orEmpty(), command == null) {
                draft = preview.copy(atmosphere = it); viewingSaved = false; status = null
            }
            val audience = if (saved.visibility == "connections") "Connections" else "Only me"
            Text("Current audience: $audience. An uploaded cover can take precedence.", style = MaterialTheme.typography.bodySmall)
            if (viewingSaved && preview != saved) {
                Text("View your draft before saving it.", style = MaterialTheme.typography.bodySmall)
            }
            Button(onClick = { save(preview, saved) }, enabled = command == null && !viewingSaved && preview != saved) {
                Text("Save scene · $audience")
            }
        } else if (command != null) {
            Text("Checking scene access…")
        } else if (receipt == null) {
            TextButton(onClick = { refresh++ }) { Text("Refresh verified scene") }
        }
        if (!packOpen) {
            TextButton(onClick = { if (current() && command == null) packOpen = true }, enabled = command == null) {
                Text("Manage private scene pack")
            }
        }
        status?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        TextButton(onClick = ::close, enabled = command == null) { Text(if (draft != receipt.editableScene(subject)?.scene) "Close and discard scene draft" else "Close workshop") }
    }
}

@Composable
private fun WorkshopChoices(name: String, choices: List<Pair<String, String>>, selected: String,
                            enabled: Boolean, choose: (String) -> Unit) {
    Text(name, style = MaterialTheme.typography.labelMedium)
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        choices.forEach { (id, label) ->
            FilterChip(selected = selected == id, onClick = { choose(id) }, enabled = enabled, label = { Text(label) })
        }
    }
}
