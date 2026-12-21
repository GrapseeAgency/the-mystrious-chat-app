package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.MeasurePolicy
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.constrainWidth
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveCircles
import app.pulse.protocol.AnuxeveCirclePeer
import kotlinx.coroutines.*

private fun AnuxeveCirclePeer.displayName(): String {
    val handle = username?.takeIf { it.isNotBlank() }?.let { "@$it" }
    return listOfNotNull(name.takeIf { it.isNotBlank() }, handle).joinToString(" · ").ifBlank { "Connection" }
}

private data class CircleSaveReview(val page: AnuxeveCircles, val mode: String, val ids: List<String>)

private data class CirclePageRequest(val sequence: Long, val search: String, val after: String)

@Composable
internal fun AnuxeveCirclesPanel(
    repository: PulseRepository,
    owner: String,
    modifier: Modifier = Modifier,
    initiallyExpanded: Boolean = false,
) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundCircles() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    var foreground by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var foregroundEpoch by remember(lifecycle, bound, epoch) { mutableStateOf(0L) }
    var expanded by remember(bound, epoch, initiallyExpanded) { mutableStateOf(initiallyExpanded) }
    var baseline by remember(bound, epoch) { mutableStateOf<AnuxeveCircles?>(null) }
    var page by remember(bound, epoch) { mutableStateOf<AnuxeveCircles?>(null) }
    var mode by remember(bound, epoch) { mutableStateOf("peers") }
    var selected by remember(bound, epoch) { mutableStateOf<List<AnuxeveCirclePeer>>(emptyList()) }
    var search by remember(bound, epoch) { mutableStateOf("") }
    var pending by remember(bound, epoch) { mutableStateOf<CirclePageRequest?>(null) }
    var sequence by remember(bound, epoch) { mutableStateOf(0L) }
    var review by remember(bound, epoch) { mutableStateOf<CircleSaveReview?>(null) }
    var busy by remember(bound, epoch) { mutableStateOf(false) }
    var conflict by remember(bound, epoch) { mutableStateOf(false) }
    var error by remember(bound, epoch) { mutableStateOf<String?>(null) }
    var notice by remember(bound, epoch) { mutableStateOf<String?>(null) }

    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey()==epoch && bound.viewerId == owner
    fun visible() = current() && expanded && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    fun matchesDraft(receipt: AnuxeveCircles) = mode == receipt.mode &&
        selected.map { it.id }.toSet() == receipt.selected.map { it.id }.toSet()
    fun clearPage() { pending = null; page = null }
    fun startPage(after: String = "") {
        if (!visible() || busy || conflict) return
        page = null; error = null
        pending = CirclePageRequest(++sequence, search, after)
    }

    DisposableEffect(lifecycle, bound, epoch) {
        val observer = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_RESUME -> foreground = true
                Lifecycle.Event.ON_PAUSE -> {
                    foreground = false
                    foregroundEpoch++
                    review = null
                    notice = null
                    clearPage()
                }
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(bound, epoch, expanded, foreground, busy) {
        if (visible() && !busy && pending == null && page == null && error == null) startPage()
    }
    LaunchedEffect(bound, epoch, pending) {
        val request = pending ?: return@LaunchedEffect
        val phase = foregroundEpoch
        if (!visible()) return@LaunchedEffect
        val result = bound.anuxeveCircles(request.search, request.after)
        currentCoroutineContext().ensureActive()
        if (!visible() || foregroundEpoch != phase || pending != request || search != request.search) return@LaunchedEffect
        pending = null
        result.fold(onSuccess = { receipt ->
            if (receipt == null) {
                error = "Story circles unavailable."
            } else {
                val original = baseline
                val dirty = original != null && !matchesDraft(original)
                val matchesSaved = matchesDraft(receipt)
                if (dirty && original?.revision != receipt.revision && !matchesSaved) {
                    conflict = true
                    error = "Saved settings changed elsewhere. Reload to discard this draft."
                } else {
                    if (!dirty || matchesSaved) { mode = receipt.mode; selected = receipt.selected }
                    baseline = receipt
                    page = receipt
                }
            }
        }, onFailure = { error = it.message ?: "Could not load circles." })
    }

    fun save(request: CircleSaveReview) {
        val saved = baseline ?: return
        if (!visible() || busy || conflict || error != null || page !== request.page ||
            saved.revision != request.page.revision || request.mode != mode ||
            request.ids != selected.map { it.id } || matchesDraft(saved)) return
        val phase = foregroundEpoch
        busy = true; clearPage(); error = null; notice = null
        scope.launch {
            try {
                if (!visible() || phase != foregroundEpoch) return@launch
                val receipt=bound.anuxeveCirclesSave(request.mode,saved.revision,request.ids,saved.operationVersion==1){
                    visible()&&phase==foregroundEpoch
                }.getOrNull()
                currentCoroutineContext().ensureActive()
                if (!visible() || phase != foregroundEpoch) return@launch
                if (receipt != null) {
                    baseline = receipt; mode = receipt.mode; selected = receipt.selected; search = ""; page = receipt
                    notice = "Story audience saved."
                    return@launch
                }
                // A lost reply is not a failed write. Read the exact owner's
                // current audience once; never replay the membership mutation.
                val observed = bound.anuxeveCircles("", "").getOrNull()
                currentCoroutineContext().ensureActive()
                if (!visible() || phase != foregroundEpoch) return@launch
                when {
                    observed != null && observed.revision > saved.revision &&
                        observed.mode == request.mode && observed.selected.map { it.id }.toSet() == request.ids.toSet() -> {
                        baseline = observed; mode = observed.mode; selected = observed.selected; search = ""; page = observed
                        notice="The current audience matches your review, but the original save wasn’t confirmed."
                    }
                    observed != null && observed.revision > saved.revision -> {
                        conflict = true
                        error = "Saved settings changed elsewhere. Your draft hasn’t been reapplied."
                    }
                    else -> error = "Save not confirmed. Your draft is kept. Check saved settings before retrying."
                }
            } finally { busy = false }
        }
    }
    review?.let { request ->
        if (visible() && page === request.page) {
            val before = request.page.selected.map { it.id }.toSet()
            val after = request.ids.toSet()
            val label = when (request.mode) {
                "close" -> "Close friends"
                "private" -> "Only me"
                else -> "Connections"
            }
            AlertDialog(
                onDismissRequest = { review = null },
                title = { Text("Save story audience?") },
                text = {
                    Text("Default for new stories: $label. Adding ${(after - before).size} and removing ${(before - after).size} close friends. These membership changes also affect active close-friends stories.",
                        modifier = Modifier.verticalScroll(rememberScrollState()))
                },
                confirmButton = { TextButton(onClick = { review = null; save(request) }) { Text("Save audience") } },
                dismissButton = { TextButton(onClick = { review = null }) { Text("Keep editing") } },
            )
        }
    }

    Column(modifier.fillMaxWidth().padding(vertical = 8.dp).profileSeasonalPanel().padding(12.dp)) {
        if (!initiallyExpanded) {
            TextButton(enabled = !busy, onClick = { expanded = !expanded; notice = null; clearPage(); if (!conflict) error = null }) {
                Text("Story audience & close friends", color = BotanicalChrome.accent)
            }
        }
        if (!expanded || !foreground || !current()) return@Column
        val saved = baseline
        val shown = page
        val editable = shown != null && !busy && !conflict && error == null
        if (pending != null || (saved == null && error == null)) CircularProgressIndicator(color = BotanicalChrome.accent)
        if (saved != null && !conflict) {
            Text("The default applies to new stories. Changes to your close friends list also affect active close-friends stories.", color = MirrorArt.TextSoft)
            listOf("peers" to "Connections", "close" to "Close friends", "private" to "Only me").forEach { (key, label) ->
                Row {
                    RadioButton(selected = mode == key, onClick = { mode = key }, enabled = editable,
                        colors = RadioButtonDefaults.colors(selectedColor = BotanicalChrome.accent, unselectedColor = BotanicalChrome.muted))
                    Text(label, modifier = Modifier.padding(top = 14.dp), color = MirrorArt.Text)
                }
            }
            Text("Close friends · ${selected.size}/100", color = MirrorArt.Text)
            if (shown != null) selected.forEach { peer ->
                CirclePeerActionRow(peer.displayName()) {
                    TextButton(onClick = { selected = selected.filterNot { it.id == peer.id } }, enabled = editable,
                        modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)) { Text("Remove") }
                }
            }
            OutlinedTextField(value = search, onValueChange = {
                if (it.toByteArray(Charsets.UTF_8).size <= 256) { search = it; clearPage(); error = null }
            }, singleLine = true, label = { Text("Search accepted connections") }, modifier = Modifier.fillMaxWidth(), enabled = !busy)
            TextButton(onClick = { startPage() }, enabled = !busy) { Text("Search") }
            if (shown != null) {
                shown.candidates.filter { p -> selected.none { it.id == p.id } }.forEach { peer ->
                    CirclePeerActionRow(peer.displayName()) {
                        TextButton(onClick = {
                            if (visible() && page === shown && !busy && selected.size < 100 &&
                                selected.none { it.id == peer.id }) selected = selected + peer
                        }, enabled = editable && selected.size < 100,
                            modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)) { Text("Add") }
                    }
                }
                shown.nextCursor?.let { cursor ->
                    TextButton(onClick = { if (page === shown) startPage(cursor) }, enabled = editable) { Text("More connections") }
                }
            }
            Button(onClick = {
                if (!editable || !visible() || busy || page !== shown || shown == null ||
                    baseline?.revision != saved.revision || matchesDraft(saved)) return@Button
                review = CircleSaveReview(shown, mode, selected.map { it.id })
            }, enabled = editable && !matchesDraft(saved)) { Text(if (busy) "Saving…" else "Review audience") }
        }
        notice?.let { Text(it, color = BotanicalChrome.muted) }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        if (error != null && !conflict) TextButton(onClick = { startPage() }, enabled = !busy) { Text("Retry") }
        if (saved != null || conflict) {
            TextButton(onClick = {
                baseline = null; selected = emptyList(); mode = "peers"; conflict = false; notice = null; startPage()
            }, enabled = !busy) { Text("Discard draft and reload saved settings") }
        }
    }
}


/** Measured identity before a real member action; fit determines reflow, not a type/width guess. */
internal fun circlePeerActionMeasure(labelPx: Int, gapDp: Dp) = MeasurePolicy { children, viewport ->
    val width = if (viewport.hasBoundedWidth) viewport.maxWidth else viewport.constrainWidth(440.dp.roundToPx())
    val gap = gapDp.roundToPx()
    val action = children[1].measure(Constraints(maxWidth = width, maxHeight = viewport.maxHeight))
    val inlineLabel = (width - action.width - gap).coerceAtLeast(0)
    val below = labelPx > inlineLabel
    val labelWidth = if (below) width else inlineLabel
    val label = children[0].measure(Constraints(
        minWidth = labelWidth, maxWidth = labelWidth,
        maxHeight = if (below && viewport.hasBoundedHeight)
            (viewport.maxHeight - action.height - gap).coerceAtLeast(0) else viewport.maxHeight,
    ))
    val h = viewport.constrainHeight(if (below) label.height + gap + action.height else maxOf(label.height, action.height))
    layout(width, h) {
        label.placeRelative(0, if (below) 0 else ((action.height - label.height) / 2).coerceAtLeast(0))
        action.placeRelative(width - action.width,
            if (below) minOf(label.height + gap, (h - action.height).coerceAtLeast(0))
            else ((label.height - action.height) / 2).coerceAtLeast(0))
    }
}

@Composable
private fun CirclePeerActionRow(label: String, action: @Composable () -> Unit) {
    val style = LocalTextStyle.current
    val labelPx = rememberTextMeasurer().measure(AnnotatedString(label), style, softWrap = false, maxLines = 1).size.width
    val gap = authoredChromeDp(6f)
    val policy = remember(labelPx, gap) { circlePeerActionMeasure(labelPx, gap) }
    Layout(modifier = Modifier.fillMaxWidth(), measurePolicy = policy, content = {
        Text(label, style = style, color = MirrorArt.Text)
        Box { action() }
    })
}
