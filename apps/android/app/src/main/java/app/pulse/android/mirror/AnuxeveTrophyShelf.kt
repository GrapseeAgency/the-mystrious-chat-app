package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.TrophyShelfState
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

private fun trophyName(id: String) = when (id) {
    "connections-100" -> "100 Connections"
    "loyalty-6-months" -> "Six-month loyalty"
    else -> "None"
}

@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
@Composable
internal fun AnuxeveTrophyShelf(repository: PulseRepository, subject: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val account = remember(epoch, repository, subject) { repository.boundToCurrentAccount() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    var view by remember(epoch, subject) { mutableStateOf<TrophyShelfState?>(null) }
    var draft by remember(epoch, subject) { mutableStateOf<TrophyShelfState?>(null) }
    var failure by remember(epoch, subject) { mutableStateOf<String?>(null) }
    var tilt by remember(epoch, subject) { mutableFloatStateOf(0f) }
    var saving by remember(epoch, subject) { mutableStateOf(false) }
    var refresh by remember(epoch, subject) { mutableIntStateOf(0) }
    fun current() = epoch != null && account.attachmentSessionKey() == epoch &&
        repository.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    LaunchedEffect(epoch, account, lifecycle, subject, refresh, saving) {
        if (saving || epoch == null || subject.isBlank()) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try {
                while (current()) {
                    val result = account.trophyShelf(subject)
                    currentCoroutineContext().ensureActive()
                    if (!current()) break
                    result.fold(onSuccess = { loaded ->
                        view = loaded
                        if (loaded == null || loaded.dormant) draft = null
                    }, onFailure = {
                        failure = if (repository.viewerId==subject) "Trophy shelf unavailable. Refresh to try again." else null
                        view = null
                    })
                    delay(30_000)
                }
            } finally {
                if (!saving && !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                    view = null
                    draft = null
                }
            }
        }
    }
    val model = view
    if (model == null) {
        if (failure != null && repository.viewerId == subject) TextButton(onClick = { refresh++; failure = null }) {
            Text("Retry trophy shelf")
        }
        return
    }
    if(model.dormant){
        if(repository.viewerId!=subject||!current())return
        Column(modifier.fillMaxWidth().clipProfileShelf(RoundedCornerShape(18.dp)).padding(12.dp),
            verticalArrangement=Arrangement.spacedBy(8.dp)){
            Text("Trophy shelf",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
            Text("Your shelf is saved but inactive. Connections cannot see it.",color=BotanicalChrome.muted)
            if(model.visibility=="connections"){
                TextButton(enabled=!saving,onClick={
                    if(!current()||saving||view?.revision!=model.revision)return@TextButton
                    saving=true;failure=null
                    scope.launch{
                        try{
                            val saved=account.makeTrophyShelfPrivate(subject,model.revision).getOrThrow()
                            currentCoroutineContext().ensureActive()
                            if(current()){view=saved;draft=null}
                        }catch(cancelled:CancellationException){throw cancelled}
                        catch(_:Exception){if(current())failure="Privacy change wasn’t confirmed. Review the latest shelf before retrying."}
                        finally{saving=false}
                    }
                }){Text(if(saving)"Updating privacy…" else "Keep shelf, make private")}
            }else Text("Sharing is set to Only me.",color=BotanicalChrome.muted)
            failure?.let{Text(it,color=MaterialTheme.colorScheme.error)}
        }
        return
    }
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current
    val shape = RoundedCornerShape(18.dp)
    Column(modifier.fillMaxWidth().clipProfileShelf(shape).padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Trophy shelf", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
        if (model.earned.isEmpty()) Text("No trophies unlocked yet.", color = BotanicalChrome.muted)
        val order = model.earned.sortedBy { it != model.featured }
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            order.forEach { id ->
                val selected = model.featured == id
                val tile = RoundedCornerShape(14.dp)
                Column(Modifier.graphicsLayer { if (!reduced) rotationY = tilt }
                    .background(if (selected) BotanicalChrome.selectionLow else BotanicalChrome.field, tile)
                    .border(1.dp, if (selected) BotanicalChrome.accent else BotanicalChrome.border, tile)
                    .padding(10.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    MirrorLucideIcon(if (id == "connections-100") "LTrophy" else "LStar",
                        tint = BotanicalChrome.accent, modifier = Modifier.size(25.dp))
                    Text(trophyName(id), color = BotanicalChrome.text)
                    if (selected) Text("Featured", color = BotanicalChrome.muted, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        if (!reduced && model.earned.isNotEmpty()) {
            Text("Turn the shelf", style = MaterialTheme.typography.labelSmall, color = BotanicalChrome.muted)
            Slider(value = tilt, onValueChange = { tilt = it }, valueRange = -18f..18f,
                modifier = Modifier.semantics { contentDescription = "Turn the trophy shelf" })
        }
        if (model.canEdit) {
            Text(if (model.visibility == "connections") "Visible to your accepted connections." else "Only you can see this shelf.",
                color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            TextButton(enabled = !saving, onClick = { draft = if (draft == null) model else null; failure = null }) {
                Text(if (draft == null) "Arrange shelf" else "Cancel arrangement")
            }
            draft?.let { proposed ->
                Text("Audience", color = BotanicalChrome.text)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("private" to "Only me", "connections" to "Connections").forEach { (key, label) ->
                        FilterChip(selected = proposed.visibility == key, onClick = { draft = proposed.copy(visibility = key) },
                            enabled = !saving, label = { Text(label) })
                    }
                }
                Text("Featured trophy", color = BotanicalChrome.text)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    (listOf("") + model.earned).forEach { id ->
                        FilterChip(selected = proposed.featured == id, onClick = { draft = proposed.copy(featured = id) },
                            enabled = !saving, label = { Text(trophyName(id)) })
                    }
                }
                Button(enabled = !saving && proposed.revision == model.revision &&
                    (proposed.featured != model.featured || proposed.visibility != model.visibility),
                    onClick = {
                        if (!current()) return@Button
                        saving = true; failure = null
                        scope.launch {
                            try {
                                val saved = account.saveTrophyShelf(subject, proposed.revision, proposed.visibility, proposed.featured).getOrThrow()
                                currentCoroutineContext().ensureActive()
                                if (current()) { view = saved; draft = null }
                            } catch (cancelled: CancellationException) { throw cancelled }
                            catch (_: Exception) {
                                if (current()) { draft = null; failure = "Shelf save was not confirmed. Review the latest settings before retrying." }
                            } finally { saving = false }
                        }
                    }) { Text(if (saving) "Saving…" else "Save arrangement") }
                if (proposed.revision != model.revision) Text("The shelf changed. Cancel and review the latest arrangement.",
                    style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
            }
        }
        failure?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
}

@Composable
private fun Modifier.clipProfileShelf(shape: RoundedCornerShape): Modifier =
    background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape)
