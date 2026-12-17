package app.pulse.android

import android.content.Context
import android.content.SharedPreferences
import android.content.pm.PackageManager
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.protocol.PulseWave7Logic
import app.pulse.ui.media.AnuxeveWhisperline
import app.pulse.ui.media.ExplosiveEmoji
import app.pulse.ui.media.ExplosiveLetters
import app.pulse.ui.media.MagicGestureMessage
import app.pulse.ui.media.SoundWordMessage
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONObject

private const val EFFECT_NOTE_LIMIT = 800
private const val EFFECT_NOTE_KEY = "last_local_effect_note"
private val effectDisk = Mutex()

private enum class LocalEffect(val title: String) {
    LETTERS("Explosive letters"), MAGIC("Magic Gesture"), SOUND("SoundWord"),
    WHISPER("Whisperline paper"), EMOJI("Explosive emoji"),
}
private data class LocalEffectNote(val id: String, val effect: LocalEffect, val body: String)
private enum class NoteAction { REPLACE, REMOVE }
private data class LocalNoteReview(val action: NoteAction, val prior: LocalEffectNote, val replacement: LocalEffectNote? = null)

private fun SharedPreferences.readEffectNote(): LocalEffectNote? {
    val raw = getString(EFFECT_NOTE_KEY, null) ?: return null
    val packet = JSONObject(raw)
    check(packet.getInt("version") == 1)
    val id = packet.getString("id")
    check(UUID.fromString(id).toString() == id)
    val effect = LocalEffect.valueOf(packet.getString("effect"))
    val text = packet.getString("text")
    check(if (effect == LocalEffect.EMOJI) text in PulseWave7Logic.popEmoji
          else text.isNotBlank() && text.length <= EFFECT_NOTE_LIMIT)
    return LocalEffectNote(id, effect, text)
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun OfflineEffectStudio(close: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val prefs = remember(context) {
        check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
        context.getSharedPreferences("offline_effects_private_v1", Context.MODE_PRIVATE)
    }
    val scope = rememberCoroutineScope()
    var saved by remember { mutableStateOf<LocalEffectNote?>(null) }
    var preview by remember { mutableStateOf<LocalEffectNote?>(null) }
    var effect by remember { mutableStateOf(LocalEffect.LETTERS) }
    var text by remember { mutableStateOf("") }
    var emoji by remember { mutableStateOf<String?>(null) }
    var loaded by remember { mutableStateOf(false) }
    var working by remember { mutableStateOf(false) }
    var feedback by remember { mutableStateOf<String?>(null) }
    var confirmation by remember { mutableStateOf<LocalNoteReview?>(null) }

    LaunchedEffect(prefs) {
        try {
            saved = withContext(Dispatchers.IO) { effectDisk.withLock { prefs.readEffectNote() } }
            loaded = true
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) { feedback = "Couldn’t read the existing local note. It won’t be overwritten." }
    }

    fun commit(expected: LocalEffectNote?, value: LocalEffectNote?) {
        if (!loaded || working || saved != expected || (value != null && preview !== value)) return
        working = true; feedback = null
        scope.launch {
            try {
                val result = withContext(Dispatchers.IO) {
                    effectDisk.withLock {
                        val current = prefs.readEffectNote()
                        if (current != expected) return@withLock false to current
                        val update = prefs.edit()
                        if (value == null) update.remove(EFFECT_NOTE_KEY)
                        else update.putString(EFFECT_NOTE_KEY, JSONObject().put("version", 1)
                            .put("id", value.id).put("effect", value.effect.name).put("text", value.body).toString())
                        check(update.commit())
                        true to value
                    }
                }
                saved = result.second
                feedback = when {
                    !result.first -> "The saved note changed. Review it again first."
                    value == null -> "The saved copy was removed from this device."
                    else -> "Note saved only on this device."
                }
                if (result.first && value == null && preview == expected) {
                    preview = null; text = ""; emoji = null
                }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { feedback = "Couldn’t confirm the local change. Reopen Local Effects to check." }
            finally { working = false }
        }
    }

    Dialog(onDismissRequest = { if (!working) close() }, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                .verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                    Text("Local Effects", style = MaterialTheme.typography.headlineSmall)
                    TextButton(onClick = close, enabled = !working) { Text("Close") }
                }
                Text("Your own note, only on this device. Nothing is delivered or shared. Effects do not encrypt it.",
                    style = MaterialTheme.typography.bodyMedium)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    LocalEffect.entries.forEach { choice ->
                        FilterChip(selected = effect == choice, enabled = !working, onClick = {
                            if (effect != choice) { effect = choice; preview = null }
                        }, label = { Text(choice.title) })
                    }
                }
                if (effect == LocalEffect.EMOJI) {
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        PulseWave7Logic.popEmoji.forEach { glyph ->
                            FilterChip(selected = emoji == glyph, enabled = !working, onClick = {
                                if (emoji != glyph) { emoji = glyph; preview = null }
                            }, label = { Text(glyph) })
                        }
                    }
                } else {
                    OutlinedTextField(text, onValueChange = {
                        if (!working && it.length <= EFFECT_NOTE_LIMIT) { text = it; preview = null }
                    }, modifier = Modifier.fillMaxWidth(), label = { Text("Your own text") }, enabled = !working,
                        minLines = 2, maxLines = 5)
                }
                val body = if (effect == LocalEffect.EMOJI) emoji else text.takeIf(String::isNotBlank)
                Button(enabled = !working && body != null, onClick = {
                    if (!working && body != null) preview = LocalEffectNote(UUID.randomUUID().toString(), effect, body)
                }) { Text(if (preview == null) "Try this effect" else "Start effect again") }
                val reviewed = preview
                if (reviewed != null) {
                    Text("Your local preview", style = MaterialTheme.typography.titleMedium)
                    val ink = MaterialTheme.colorScheme.onSurface
                    key(reviewed.id) {
                        when (reviewed.effect) {
                            LocalEffect.LETTERS -> ExplosiveLetters(reviewed.id, reviewed.body, mine = false, color = ink)
                            LocalEffect.MAGIC -> {
                                Text("Swipe or tap. This preview does not use your microphone or motion sensors.")
                                MagicGestureMessage(reviewed.id, reviewed.body, ink, preciseThread = true, touchOnly = true)
                            }
                            LocalEffect.SOUND -> SoundWordMessage(reviewed.body, ink, expiresAtMs = null, draftPreview = true,
                                playbackAllowed = { preview === reviewed && confirmation == null })
                            LocalEffect.WHISPER -> {
                                Text("Paper preview, not a sent private message.")
                                AnuxeveWhisperline(reviewed.id, reviewed.body, ink, mine = false, expiresAtMs = null)
                            }
                            LocalEffect.EMOJI -> ExplosiveEmoji(reviewed.body, ink)
                        }
                    }
                    Button(enabled = loaded && !working && saved != reviewed, onClick = {
                        if (preview !== reviewed || working) return@Button
                        val old = saved
                        if (old == null) commit(null, reviewed)
                        else confirmation = LocalNoteReview(NoteAction.REPLACE, old, reviewed)
                    }) { Text("Save local note") }
                }
                saved?.let { entry ->
                    Text("Saved locally · " + entry.effect.title, style = MaterialTheme.typography.titleMedium)
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        TextButton(enabled = !working, onClick = {
                            if (saved == entry) {
                                effect = entry.effect
                                if (effect == LocalEffect.EMOJI) emoji = entry.body else text = entry.body
                                preview = entry
                            }
                        }) { Text("Open saved note") }
                        TextButton(enabled = !working, onClick = {
                            if (saved == entry) confirmation = LocalNoteReview(NoteAction.REMOVE, entry)
                        }) { Text("Remove saved note") }
                    }
                }
                feedback?.let { Text(it) }
            }
        }
    }

    confirmation?.let { request ->
        val replacing = request.action == NoteAction.REPLACE
        val exact = request.replacement
        fun cancel() { if (confirmation === request) confirmation = null }
        AlertDialog(
            onDismissRequest = ::cancel,
            title = { Text(if (replacing) "Replace the saved local note?" else "Remove the saved local note?") },
            text = { Text("Only the single note stored in this app on this device is affected.") },
            confirmButton = { TextButton(onClick = confirm@{
                if (confirmation !== request || saved != request.prior || working ||
                    (replacing && (exact == null || preview !== exact))) return@confirm
                cancel()
                commit(request.prior, if (replacing) exact else null)
            }) { Text(if (replacing) "Replace" else "Remove") } },
            dismissButton = { TextButton(onClick = ::cancel) { Text("Keep saved note") } },
        )
    }
}
