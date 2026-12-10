package app.pulse.feature.settings

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.settings.DevicePreferenceBackup
import java.io.ByteArrayOutputStream
import java.io.IOException
import javax.crypto.AEADBadTagException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
fun DeviceBackupOptions(
    owner: String?,
    read: suspend () -> DevicePreferenceBackup,
    restore: suspend (String, DevicePreferenceBackup, DevicePreferenceBackup) -> Boolean,
) {
    if (owner.isNullOrBlank()) return
    // Closing settings or replacing its account destroys all transfer state.
    key(owner) { DeviceBackupControls(owner, read, restore) }
}

private enum class BackupField(val label: String) {
    Motion("Motion"), TextSize("Minimum text"), Contrast("Increased contrast"), Download("Photo downloads"), Quality("Photo quality");

    fun raw(value: DevicePreferenceBackup): String = when (this) {
        Motion -> value.motion; TextSize -> value.textSize; Contrast -> value.contrast.toString()
        Download -> value.photoDownload; Quality -> value.photoQuality
    }
    fun display(value: DevicePreferenceBackup): String = when (this) {
        Motion -> motionLabel(value.motion); TextSize -> value.textSize.replaceFirstChar { it.uppercase() }
        Contrast -> if (value.contrast) "On" else "Off"
        Download -> downloadLabel(value.photoDownload); Quality -> qualityLabel(value.photoQuality)
    }
}
private data class BackupReview(val current: DevicePreferenceBackup, val replacement: DevicePreferenceBackup,
                                val selected: Set<BackupField> = emptySet()) {
    val differences: Set<BackupField> = BackupField.entries.filterTo(linkedSetOf()) { it.raw(current) != it.raw(replacement) }
    fun projected(): DevicePreferenceBackup = current.copy(
        motion = if (BackupField.Motion in selected) replacement.motion else current.motion,
        textSize = if (BackupField.TextSize in selected) replacement.textSize else current.textSize,
        contrast = if (BackupField.Contrast in selected) replacement.contrast else current.contrast,
        photoDownload = if (BackupField.Download in selected) replacement.photoDownload else current.photoDownload,
        photoQuality = if (BackupField.Quality in selected) replacement.photoQuality else current.photoQuality,
    )
}
private enum class BackupStage(val label: String) {
    PICKING("Choose an encrypted backup file"), READING("Reading encrypted backup…"),
    SEALING("Encrypting selected device settings…"), SAVING("Choose where to save the encrypted file"),
    WRITING("Writing encrypted backup…"), OPENING("Unlocking and validating backup…"),
    RESTORING("Restoring reviewed device settings…"),
}

@Composable
private fun DeviceBackupControls(
    owner: String,
    read: suspend () -> DevicePreferenceBackup,
    restore: suspend (String, DevicePreferenceBackup, DevicePreferenceBackup) -> Boolean,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    var stage by remember { mutableStateOf<BackupStage?>(null) }
    var operation by remember { mutableStateOf<String?>(null) }
    var passphrase by remember { mutableStateOf("") }
    var repeatPassphrase by remember { mutableStateOf("") }
    var importBytes by remember { mutableStateOf<ByteArray?>(null) }
    var exportBytes by remember { mutableStateOf<ByteArray?>(null) }
    var busy by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf<String?>(null) }
    var unlockError by remember { mutableStateOf(false) }
    var pendingReview by remember { mutableStateOf<BackupReview?>(null) }
    fun resetEntry() {
        passphrase = ""
        repeatPassphrase = ""
        operation = null
        unlockError = false
    }

    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_STOP && operation != null) { importBytes = null; resetEntry() }
            if ((event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) && pendingReview != null) {
                pendingReview = null
                status = "Restore review closed. Open the backup again to review."
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); pendingReview = null }
    }

    val writeDocument = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/octet-stream")) { uri ->
        val contents = exportBytes
        exportBytes = null
        if (uri == null || contents == null) {
            stage = null
            busy = false
            return@rememberLauncherForActivityResult
        }
        stage = BackupStage.WRITING
        scope.launch {
            try {
                withContext(Dispatchers.IO) {
                    val stream = context.contentResolver.openOutputStream(uri, "wt")
                        ?: throw IOException("Document unavailable")
                    stream.use { it.write(contents) }
                }
                status = "Encrypted settings backup saved."
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                status = "Couldn’t save the backup. Choose another destination and try again."
            } finally {
                stage = null
                busy = false
            }
        }
    }
    val openDocument = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri == null) {
            stage = null
            busy = false
            return@rememberLauncherForActivityResult
        }
        stage = BackupStage.READING
        scope.launch {
            try {
                importBytes = withContext(Dispatchers.IO) {
                    app.pulse.core.media.StreamGuard.read(
                        open = { context.contentResolver.openInputStream(uri) ?: throw IOException("Document unavailable") },
                    ) {
                        val bytes = ByteArrayOutputStream()
                        val chunk = ByteArray(2048)
                        while (true) {
                            val count = it.read(chunk)
                            if (count < 0) break
                            if (count == 0 || bytes.size() + count > DeviceBackupCodec.MAX_BYTES)
                                throw IOException("Invalid backup size")
                            bytes.write(chunk, 0, count)
                        }
                        bytes.toByteArray().also {
                            if (!DeviceBackupCodec.hasSupportedEnvelope(it)) throw IOException("Unsupported backup")
                        }
                    }
                }
                unlockError = false
                operation = "open"
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                status = "Couldn’t read this backup file."
            } finally {
                stage = null
                busy = false
            }
        }
    }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Text("Backup options", style = MaterialTheme.typography.titleSmall)
        Text("Save or restore an encrypted file with motion, text size, contrast, and two chat-photo preferences. Chats, drafts, media, and permissions are not included.",
            style = MaterialTheme.typography.bodySmall)
        TextButton(enabled = !busy && operation == null && pendingReview == null && phase == Lifecycle.State.RESUMED, onClick = {
            status = null
            operation = "create"
        }) { Text("Create encrypted settings backup") }
        TextButton(enabled = !busy && operation == null && pendingReview == null && phase == Lifecycle.State.RESUMED, onClick = {
            status = null
            busy = true
            stage = BackupStage.PICKING
            runCatching { openDocument.launch(arrayOf("application/octet-stream", "*/*")) }.onFailure {
                busy = false
                stage = null
                status = "Android’s file picker is unavailable."
            }
        }) { Text("Choose a settings backup") }
        if (busy) {
            LinearProgressIndicator(Modifier.fillMaxWidth())
            Text(stage?.label ?: "Processing backup…", modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                style = MaterialTheme.typography.bodySmall)
        }
        status?.let { Text(it, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
            style = MaterialTheme.typography.bodySmall) }
    }

    operation?.let { kind ->
        val creating = kind == "create"
        AlertDialog(
            onDismissRequest = { importBytes = null; resetEntry() },
            title = { Text(if (creating) "Protect your backup" else "Unlock backup") },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(if (creating) "Use a unique passphrase of 12 or more characters. It isn’t stored and can’t be recovered."
                        else "Enter the passphrase you used when creating this file.")
                    if (!creating && unlockError) {
                        Text("Couldn’t unlock this file. Check the passphrase and try again.",
                            color = MaterialTheme.colorScheme.error)
                    }
                    OutlinedTextField(passphrase, { passphrase = it.take(256); unlockError = false }, singleLine = true,
                        label = { Text("Passphrase") }, visualTransformation = PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password))
                    if (creating) {
                        OutlinedTextField(repeatPassphrase, { repeatPassphrase = it.take(256) }, singleLine = true,
                            label = { Text("Confirm passphrase") }, visualTransformation = PasswordVisualTransformation(),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password))
                    }
                }
            },
            confirmButton = {
                TextButton(enabled = phase == Lifecycle.State.RESUMED && DeviceBackupCodec.acceptable(passphrase) &&
                    (!creating || passphrase == repeatPassphrase), onClick = {
                        if (busy || lifecycle.currentState != Lifecycle.State.RESUMED || operation != kind) return@TextButton
                        val phrase = passphrase
                        val input = importBytes
                        importBytes = null
                        resetEntry()
                        busy = true
                        stage = if (creating) BackupStage.SEALING else BackupStage.OPENING
                        scope.launch {
                            try {
                                if (creating) {
                                    val selection = read()
                                    exportBytes = withContext(Dispatchers.Default) { DeviceBackupCodec.seal(selection, phrase) }
                                    if (lifecycle.currentState != Lifecycle.State.RESUMED) {
                                        exportBytes = null; busy = false; stage = null
                                        status = "Backup preparation was interrupted. Start again when ready."
                                        return@launch
                                    }
                                    stage = BackupStage.SAVING
                                    writeDocument.launch("Anuxeve-device-settings.anuxeve")
                                } else {
                                    val source = input ?: throw IOException("Backup unavailable")
                                    val replacement = withContext(Dispatchers.Default) { DeviceBackupCodec.open(source, phrase) }
                                    val current = read()
                                    if (lifecycle.currentState == Lifecycle.State.RESUMED) pendingReview = BackupReview(current, replacement)
                                    else status = "Restore review closed. Open the backup again to review."
                                    busy = false; stage = null
                                }
                            } catch (cancelled: CancellationException) {
                                throw cancelled
                            } catch (_: AEADBadTagException) {
                                // Keep only the bounded encrypted bytes, never the entered passphrase.
                                busy = false
                                stage = null
                                if (!creating && input != null && lifecycle.currentState == Lifecycle.State.RESUMED) {
                                    importBytes = input
                                    operation = "open"
                                    unlockError = true
                                } else status = if (creating) "Couldn’t prepare the backup." else "Couldn’t unlock the backup."
                            } catch (_: Exception) {
                                exportBytes = null
                                busy = false
                                stage = null
                                status = if (creating) "Couldn’t prepare the backup." else
                                    "This file doesn’t contain supported device settings."
                            }
                        }
                    }) { Text(if (creating) "Choose where to save" else "Review settings") }
            },
            dismissButton = { TextButton(onClick = { importBytes = null; resetEntry() }) { Text("Cancel") } },
        )
    }

    pendingReview?.let { review ->
        val differences = review.differences
        val selected = review.selected
        fun ownsReview() = !busy && pendingReview === review && lifecycle.currentState == Lifecycle.State.RESUMED
        fun choose(next: Set<BackupField>) {
            if (ownsReview()) pendingReview = review.copy(selected = next.intersect(differences))
        }
        AlertDialog(
            onDismissRequest = { if (pendingReview === review) pendingReview = null },
            title = { Text(if (differences.isEmpty()) "Settings already match" else "Review device settings") },
            text = {
                Column(Modifier.heightIn(min = 56.dp).verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    if (differences.isNotEmpty()) {
                        Text(stringResource(R.string.backup_restore_instruction), style = MaterialTheme.typography.bodySmall)
                        Text(stringResource(R.string.backup_restore_count, selected.size, differences.size),
                            modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                            style = MaterialTheme.typography.labelMedium)
                        TextButton(onClick = { choose(if (selected == differences) emptySet() else differences) }) {
                            Text(stringResource(if (selected == differences) R.string.backup_clear_selection else R.string.backup_select_changes))
                        }
                    }
                    BackupField.entries.forEach { field ->
                        val old = field.display(review.current)
                        if (field in differences) {
                            Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                                .toggleable(value = field in selected, role = Role.Checkbox, onValueChange = { on ->
                                    choose(if (on) selected + field else selected - field)
                                }), verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Checkbox(checked = field in selected, onCheckedChange = null)
                                Column {
                                    Text(field.label)
                                    Text(stringResource(R.string.backup_restore_values, old, field.display(review.replacement)),
                                        style = MaterialTheme.typography.bodySmall)
                                }
                            }
                        } else {
                            Text(stringResource(R.string.backup_restore_unchanged, field.label, old),
                                style = MaterialTheme.typography.bodySmall)
                        }
                    }
                    Text("Other settings and your chats won’t change.", style = MaterialTheme.typography.bodySmall)
                }
            },
            confirmButton = {
                TextButton(enabled = phase == Lifecycle.State.RESUMED && (differences.isEmpty() || selected.isNotEmpty()), onClick = {
                    if (!ownsReview() || (differences.isNotEmpty() && selected.isEmpty())) return@TextButton
                    pendingReview = null
                    if (differences.isEmpty()) return@TextButton
                    val replacement = review.projected()
                    busy = true; stage = BackupStage.RESTORING
                    scope.launch {
                        try {
                            if (lifecycle.currentState != Lifecycle.State.RESUMED) {
                                status = "Restore review closed. Open the backup again to review."
                            } else {
                                status = if (restore(owner, review.current, replacement)) "Selected settings restored."
                                    else "The account or device settings changed. Open the backup again to review before restoring."
                            }
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (_: Exception) {
                            status = "Couldn’t restore these settings."
                        } finally {
                            stage = null; busy = false
                        }
                    }
                }) { Text(if (differences.isEmpty()) "Done" else stringResource(R.string.backup_restore_selected)) }
            },
            dismissButton = {
                if (differences.isNotEmpty()) TextButton(onClick = { if (pendingReview === review) pendingReview = null }) { Text("Cancel") }
            },
        )
    }
}

private fun motionLabel(value: String) = when (value) { "gentle" -> "Gentle"; "still" -> "Still"; else -> "Full" }
private fun downloadLabel(value: String) = when (value) { "unmetered" -> "Unmetered"; "manual" -> "Manual"; else -> "Any network" }
private fun qualityLabel(value: String) = when (value) { "saver" -> "Data saver"; "detail" -> "More detail"; else -> "Balanced" }
