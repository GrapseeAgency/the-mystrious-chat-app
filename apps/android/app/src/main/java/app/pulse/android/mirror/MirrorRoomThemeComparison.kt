package app.pulse.android.mirror

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.focusGroup
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusProperties
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.ConvTheme

/** A present preview can carry a null override (reviewing a reset), unlike no preview. */
internal data class MirrorRoomThemePreview(val choice: ConvTheme?, val fraction: Float)

/** A drag is a clipped view of the same two full-size washes, never a restyled picture. */
internal fun DrawScope.drawMirrorRoomThemeComparison(
    saved: MirrorRoomWash,
    savedGrid: Boolean,
    preview: MirrorRoomWash,
    previewGrid: Boolean,
    fraction: Float,
) {
    val revealed = fraction.coerceIn(0f, 1f)
    if (revealed <= 0f) {
        drawMirrorRoomWash(saved, savedGrid)
        return
    }
    if (revealed >= 1f) {
        drawMirrorRoomWash(preview, previewGrid)
        return
    }
    val leadingLeft = layoutDirection == LayoutDirection.Ltr
    val edge = size.width * (if (leadingLeft) revealed else 1f - revealed)
    if (leadingLeft) {
        clipRect(right = edge) { drawMirrorRoomWash(preview, previewGrid) }
        clipRect(left = edge) { drawMirrorRoomWash(saved, savedGrid) }
    } else {
        clipRect(left = edge) { drawMirrorRoomWash(preview, previewGrid) }
        clipRect(right = edge) { drawMirrorRoomWash(saved, savedGrid) }
    }
    drawLine(Color.White.copy(alpha = .54f), Offset(edge, 0f), Offset(edge, size.height), 1.dp.toPx())
}

@Composable
internal fun MirrorRoomThemeComparisonHost(
    active: Boolean,
    fraction: Float,
    onFraction: (Float) -> Unit,
    onDismiss: () -> Unit,
    content: @Composable () -> Unit,
) {
    Box(Modifier.fillMaxSize()) {
        // Clear the underlying semantics tree, including routine room and shell controls.
        Box(Modifier.fillMaxSize().then(if (active) Modifier.clearAndSetSemantics {} else Modifier)) { content() }
        if (active) {
            MirrorRoomThemeComparisonControls(fraction, onFraction, onDismiss)
        }
    }
}

@OptIn(androidx.compose.ui.ExperimentalComposeUiApi::class)
@Composable
private fun MirrorRoomThemeComparisonControls(fraction: Float, onFraction: (Float) -> Unit, onDismiss: () -> Unit) {
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    val backFocus = remember { FocusRequester() }
    BackHandler(onBack = onDismiss)
    LaunchedEffect(Unit) {
        focus.clearFocus(force = true)
        keyboard?.hide()
        backFocus.requestFocus()
    }
    // This same-window overlay blocks the real room as a lower sibling, but
    // never defocuses its Android privacy shield. Child controls take input
    // before the parent consumes remaining gestures.
    Box(
        Modifier.fillMaxSize()
            .pointerInput(Unit) {
                awaitPointerEventScope {
                    while (true) awaitPointerEvent(PointerEventPass.Final).changes.forEach { it.consume() }
                }
            }
            .focusProperties { exit = { FocusRequester.Cancel } }
            .focusGroup()
            .semantics { paneTitle = "Compare chat appearance" }
            .statusBarsPadding().padding(horizontal = 12.dp, vertical = 8.dp),
        contentAlignment = Alignment.TopCenter,
    ) {
        val shape = RoundedCornerShape(18.dp)
        Column(
            Modifier.widthIn(max = 440.dp).fillMaxWidth().background(BotanicalChrome.panel, shape)
                .border(1.dp, BotanicalChrome.border, shape).verticalScroll(rememberScrollState())
                .padding(horizontal = 14.dp, vertical = 8.dp),
            verticalArrangement = Arrangement.spacedBy(2.dp),
        ) {
            Text("Compare chat appearance", color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
            Text("Not saved. Chat controls are paused.", color = BotanicalChrome.muted)
            Slider(
                value = fraction,
                onValueChange = onFraction,
                modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Saved to preview wallpaper" },
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                TextButton(onClick = { onFraction(0f) }) { Text("Saved", color = BotanicalChrome.text) }
                TextButton(onClick = { onFraction(1f) }) { Text("Preview", color = BotanicalChrome.text) }
            }
            TextButton(onClick = onDismiss, modifier = Modifier.align(Alignment.End).focusRequester(backFocus)) {
                Text("Back to theme editor", color = BotanicalChrome.text)
            }
        }
    }
}
