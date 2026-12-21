package app.pulse.android

import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeSp
import app.pulse.ui.pulseAuthoredChromeStyle
import app.pulse.ui.PulseIcons
import app.pulse.ui.pulseTabBackdrop
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.drawOutline
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedback
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.ui.PulseMotion
import app.pulse.ui.pulsePress
import app.pulse.ui.rememberPressSource

// ─────────────────────────────────────────────────────────────
// Pulse onboarding - native mirror of the web OnboardingScreen:
// hero + wordmark, name/color step, @handle step with live
// availability, "log in instead" and "skip for now" affordances.
// ─────────────────────────────────────────────────────────────

// Tailwind palette slices the web screen uses (light/dark variants).
private val Zinc200 = Color(0xFFE4E4E7)
private val Zinc400 = Color(0xFFA1A1AA)
private val Zinc500 = Color(0xFF71717A)
private val Zinc600 = Color(0xFF52525B)
private val Zinc700 = Color(0xFF3F3F46)
private val Zinc800 = Color(0xFF27272A)
// EMB-B: the brand-adjacent shades ride the ember language (the SWATCH
// picker below keeps its full user-choosable rainbow untouched).
private val Emerald400 = Color(0xFFFFD9A8)
private val Emerald500 = Color(0xFFF2A65A)
private val Emerald600 = Color(0xFFC9762B)
private val Emerald700 = Color(0xFFB45309)
private val Amber400 = Color(0xFFFBBF24)
private val Amber500 = Color(0xFFF59E0B)
private val Amber600 = Color(0xFFD97706)
private val Amber700 = Color(0xFFB45309)
private val White = Color(0xFFFFFFFF)

/** Web AVATAR_GRADIENTS - Tailwind 400→600 pairs, same order as PULSE_COLORS. */
private data class Swatch(val name: String, val from: Color, val to: Color)

private val SWATCHES = listOf(
    Swatch("emerald", Color(0xFF34D399), Color(0xFF059669)),
    Swatch("rose", Color(0xFFFB7185), Color(0xFFE11D48)),
    Swatch("amber", Color(0xFFFBBF24), Color(0xFFD97706)),
    Swatch("violet", Color(0xFFA78BFA), Color(0xFF7C3AED)),
    Swatch("teal", Color(0xFF2DD4BF), Color(0xFF0D9488)),
    Swatch("orange", Color(0xFFFB923C), Color(0xFFEA580C)),
    Swatch("pink", Color(0xFFF472B6), Color(0xFFDB2777)),
    Swatch("cyan", Color(0xFF22D3EE), Color(0xFF0E7490)),
)

private enum class NoticeTone { EMERALD, AMBER, MUTED }

@Composable
fun OnboardingScreen(
    /** Wave 8 - honest session-rotated notice ("log in again") from the shell. */
    sessionNotice: String? = null,
    /** R50-a - adopt a probed gateway (SessionViewModel.setServerBase wires it). */
    onApplyServerBase: (String) -> Unit = {},
    viewModel: OnboardingViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val haptics = app.pulse.ui.rememberGatedHaptics()
    if(state.step==OnboardingStep.PROTECTED){AnuxeveProtectedOnboarding(viewModel);return}

    val season = app.pulse.ui.LocalPulseUiTheme.current
    val dark = app.pulse.ui.isPulseDarkTheme()
    val still = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseHighContrast.current
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    Column(
        modifier = Modifier
            .fillMaxSize()
            .then(if (season.isSeasonal) Modifier.pulseTabBackdrop(season, dark) else Modifier)
            .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime))
            .verticalScroll(rememberScrollState())
            .padding(start = pulseAuthoredChromeDp(24f), end = pulseAuthoredChromeDp(24f),
                top = pulseAuthoredChromeDp(32f), bottom = pulseAuthoredChromeDp(24f)),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(20f), Alignment.CenterVertically),
    ) {
        OnboardingHero()
        Wordmark()

        if (sessionNotice != null) {
            NoticeLine(text = sessionNotice, tone = NoticeTone.AMBER)
        }

        AnimatedContent(
            targetState = state.step,
            transitionSpec = {
                if (still) androidx.compose.animation.EnterTransition.None togetherWith androidx.compose.animation.ExitTransition.None
                else if (gentle) fadeIn() togetherWith fadeOut()
                else (fadeIn(PulseMotion.snappy()) + slideInHorizontally(PulseMotion.snappy()) { full -> full / 4 }) togetherWith
                    (fadeOut(PulseMotion.snappy()) + slideOutHorizontally(PulseMotion.snappy()) { full -> -full / 4 })
            },
            label = "onboardingStep",
        ) { step ->
            when (step) {
                OnboardingStep.CONNECT -> ConnectStep(
                    state = state,
                    viewModel = viewModel,
                    haptics = haptics,
                    onApplyServerBase = onApplyServerBase,
                )
                OnboardingStep.NAME -> NameStep(state = state, viewModel = viewModel, haptics = haptics)
                OnboardingStep.HANDLE -> HandleStep(state = state, viewModel = viewModel, haptics = haptics)
                OnboardingStep.PROTECTED -> Unit
            }
        }

        TipCard()
    }
}

// ── hero + wordmark ──────────────────────────────────────────

@Composable
private fun OnboardingHero() {
    val shape = RoundedCornerShape(pulseAuthoredChromeDp(24f))
    // This is an opaque original bitmap. A perpetual glow behind it added a redraw
    // loop to the credential screen without adding visible detail to the image.
    BoxWithConstraints {
        val square = minOf(maxWidth, pulseAuthoredChromeDp(196f))
        Image(
        painter = painterResource(R.drawable.onboarding_hero),
        contentDescription = null,
        contentScale = ContentScale.Crop,
        modifier = Modifier.size(square).shadow(pulseAuthoredChromeDp(8f), shape).clip(shape)
            .border(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = .38f), shape),
        )
    }
}

@Composable
private fun Wordmark() {
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val dark = app.pulse.ui.isPulseDarkTheme()
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(
                "Pulse",
                fontSize = pulseAuthoredChromeSp(26f), lineHeight = pulseAuthoredChromeSp(30f), softWrap = false, maxLines = 1,
                fontWeight = FontWeight.Bold,
                letterSpacing = pulseAuthoredChromeSp(-.5f),
                color = if (dark) Color(0xFFFAFAFA) else Color(0xFF18181B),
            )
            Box(
                Modifier
                    .size(pulseAuthoredChromeDp(8f))
                    .clip(CircleShape)
                    .background(Brush.linearGradient(
                        if (theme.isSeasonal)
                            listOf(theme.accent(dark), theme.accent2(dark)) else listOf(Emerald400, Emerald600),
                    )),
            )
        }
        Spacer(Modifier.height(4.dp))
        Text(
            "Your conversations, instantly alive.",
            fontSize = 13.sp,
            fontWeight = FontWeight.Medium,
            color = if (dark) Zinc400 else Zinc500,
        )
    }
}

// ── step 0: connect to a live Pulse server (the honest front door) ──

@Composable
private fun ConnectStep(
    state: OnboardingUiState,
    viewModel: OnboardingViewModel,
    haptics: HapticFeedback,
    onApplyServerBase: (String) -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                FieldLabel("Pulse server")
                // R99 - a stale/recycled address must be one tap away from
                // gone, never a mystery string the user cannot get rid of.
                if (state.serverUrl.isNotEmpty() && !state.probing) {
                    Text(
                        "Clear",
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Medium,
                        color = if (app.pulse.ui.isPulseDarkTheme()) Zinc400 else Zinc600,
                        modifier = Modifier
                            .clip(RoundedCornerShape(8.dp))
                            .clickable {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                viewModel.clearServerUrl()
                            }
                            .padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                }
            }
            PulseTextField(
                value = state.serverUrl,
                onValueChange = viewModel::setServerUrl,
                placeholder = "https://your-pulse-gateway",
                keyboardType = KeyboardType.Uri,
                autoFocus = true,
                onGo = {
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.connect(onApplyServerBase)
                },
            )
            Text(
                "Paste the same address you use to open Pulse in your browser. " +
                    "Chat lives on a live server - offline Pulse keeps drafts only.",
                fontSize = 11.5.sp,
                lineHeight = 15.sp,
                color = if (app.pulse.ui.isPulseDarkTheme()) Zinc400 else Zinc500,
            )
        }

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            PulsePrimaryButton(
                text = "Connect",
                icon = PulseIcons.ArrowRight,
                enabled = state.serverUrl.isNotBlank() && !state.probing && !state.signingIn,
                loading = state.probing || state.signingIn,
                onClick = {
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.connect(onApplyServerBase)
                },
            )
        }

        if (state.connectNotice != null) {
            NoticeLine(
                text = state.connectNotice,
                tone = when (state.connectNoticeTone) {
                    ConnectNoticeTone.EMERALD -> NoticeTone.EMERALD
                    ConnectNoticeTone.AMBER -> NoticeTone.AMBER
                },
            )
        }
    }
}

// ── step 1: display name + avatar color ──────────────────────

@Composable
private fun NameStep(
    state: OnboardingUiState,
    viewModel: OnboardingViewModel,
    haptics: HapticFeedback,
) {
    val validName = state.name.trim().isNotEmpty() && state.name.trim().length <= NAME_MAX
    val busy = state.pending || state.signingIn
    val notice = state.notice

    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            FieldLabel("Display name")
            PulseTextField(
                value = state.name,
                onValueChange = viewModel::setName,
                placeholder = "What should people call you?",
                error = state.nameTaken,
                autoFocus = true,
                capitalization = KeyboardCapitalization.Words,
                onGo = { if (validName && !busy) viewModel.startHandleStep() },
            )
            if (state.nameTaken) {
                NoticeLine(
                    text = "Already on Pulse as “${state.name.trim()}”?",
                    tone = NoticeTone.AMBER,
                )
            }
        }

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            FieldLabel("Avatar color")
            SwatchRow(selected = state.color, onSelect = { viewModel.setColor(it) })
        }

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            PulsePrimaryButton(
                text = "Continue",
                icon = PulseIcons.ArrowRight,
                enabled = validName && !busy,
                onClick = {
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.startHandleStep()
                },
            )
            if (state.nameTaken) {
                PulseLoginButton(
                    text = if (state.signingIn) "Signing you in…" else "That's me - log in instead",
                    icon = PulseIcons.Login,
                    loading = state.signingIn,
                    enabled = validName && !state.signingIn,
                    onClick = { viewModel.loginInstead() },
                )
            }

        }

        if (notice != null && state.step == OnboardingStep.NAME) {
            NoticeLine(text = notice, tone = NoticeTone.AMBER)
        } else if (state.serverConnected && state.connectNotice != null) {
            NoticeLine(
                text = state.connectNotice,
                tone = when (state.connectNoticeTone) {
                    ConnectNoticeTone.EMERALD -> NoticeTone.EMERALD
                    ConnectNoticeTone.AMBER -> NoticeTone.AMBER
                },
            )
        }
    }
}

// ── step 2: pick a @handle ───────────────────────────────────

@Composable
private fun HandleStep(
    state: OnboardingUiState,
    viewModel: OnboardingViewModel,
    haptics: HapticFeedback,
) {
    val trimmed = state.handle.trim()
    val validHandle = isValidHandle(trimmed)
    // availability only counts when it belongs to the handle currently on screen
    val stale = state.checkedHandle != trimmed
    val checking = validHandle && (stale || state.checking)
    val checkAvailable = validHandle && !stale && state.checkAvailable == true
    val checkTaken = validHandle && !stale && state.checkAvailable == false && !checking
    val blocked = state.serverTakenMessage != null
    val canSubmit = validHandle && !checking && !checkTaken && !state.pending && !blocked

    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            val backInteraction = rememberPressSource()
            Box(
                modifier = Modifier
                    .size(36.dp)
                    .pulsePress(backInteraction)
                    .clip(CircleShape)
                    .clickable(
                        interactionSource = backInteraction,
                        indication = null,
                    ) { viewModel.backToName() },
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    PulseIcons.ChevronLeft,
                    contentDescription = "Back to name step",
                    tint = Zinc500,
                    modifier = Modifier.size(18.dp),
                )
            }
            Column {
                Text(
                    "Pick your handle",
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = (-0.2).sp,
                    color = MaterialTheme.colorScheme.onBackground,
                )
                Text(
                    "Creating account for “${state.name.trim()}” - optional, but it makes you findable.",
                    fontSize = 11.sp,
                    color = Zinc500,
                )
            }
        }

        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                FieldLabel("@handle")
                Text(
                    "OPTIONAL",
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Medium,
                    letterSpacing = 0.8.sp,
                    color = Zinc400,
                )
            }
            PulseTextField(
                value = state.handle,
                onValueChange = viewModel::setHandle,
                placeholder = "e.g. alice_chen",
                leadingAt = true,
                error = checkTaken || blocked,
                keyboardType = KeyboardType.Ascii,
                onGo = { if (canSubmit) viewModel.submit() },
            )

            // live availability line (web aria-live region)
            Box(
                Modifier
                    .fillMaxWidth()
                    .height(18.dp),
                contentAlignment = Alignment.CenterStart,
            ) {
                when {
                    trimmed.isEmpty() ->
                        NoticeLine("Skip it if you prefer - you can add one later in Profile.", NoticeTone.MUTED)
                    !validHandle ->
                        NoticeLine("3–20 characters: lowercase letters, digits, underscore.", NoticeTone.MUTED)
                    checking -> Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(14.dp),
                            strokeWidth = 2.dp,
                            color = Zinc500,
                        )
                        Text(
                            "Checking @$trimmed…",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Medium,
                            color = Zinc500,
                        )
                    }
                    checkAvailable ->
                        NoticeLine("@$trimmed is free!", NoticeTone.EMERALD)
                    checkTaken ->
                        TakenLine(
                            text = "@$trimmed is taken",
                            suggestion = state.checkSuggestion,
                            onUse = viewModel::useSuggestion,
                        )
                    blocked ->
                        TakenLine(
                            text = state.serverTakenMessage ?: "",
                            suggestion = state.serverTakenSuggestion,
                            onUse = viewModel::useSuggestion,
                        )
                }
            }
        }

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            PulsePrimaryButton(
                text = if (state.pending) "Creating your account…" else "Start chatting",
                icon = if (state.pending) null else PulseIcons.ArrowRight,
                enabled = canSubmit,
                loading = state.pending,
                onClick = {
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.submit()
                },
            )
            PulseGhostButton(
                text = "Skip for now",
                enabled = !state.pending,
                onClick = { viewModel.skip() },
            )
        }
    }
}

// ── shared atoms ─────────────────────────────────────────────

@Composable
private fun FieldLabel(text: String) {
    Text(
        text,
        fontSize = 12.sp,
        fontWeight = FontWeight.Medium,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

@Composable
private fun NoticeLine(text: String, tone: NoticeTone) {
    val dark = app.pulse.ui.isPulseDarkTheme()
    val color = if (app.pulse.ui.LocalPulseUiTheme.current.isSeasonal) {
        when (tone) {
            NoticeTone.EMERALD -> MaterialTheme.colorScheme.primary
            NoticeTone.AMBER -> MaterialTheme.colorScheme.tertiary
            NoticeTone.MUTED -> MaterialTheme.colorScheme.onSurfaceVariant
        }
    } else when (tone) {
        NoticeTone.EMERALD -> if (dark) Emerald400 else Emerald600
        NoticeTone.AMBER -> if (dark) Amber400 else Amber600
        NoticeTone.MUTED -> if (dark) Zinc400 else Zinc500
    }
    Text(
        text,
        fontSize = 12.sp,
        fontWeight = FontWeight.Medium,
        color = color,
        lineHeight = 16.sp,
    )
}

/** amber "taken" line with the optional Use-@suggestion pill (web parity). */
@Composable
private fun TakenLine(text: String, suggestion: String?, onUse: (String) -> Unit) {
    val seasonal = app.pulse.ui.LocalPulseUiTheme.current.isSeasonal
    val dark = app.pulse.ui.isPulseDarkTheme()
    val ink = if (seasonal) MaterialTheme.colorScheme.tertiary else if (dark) Amber400 else Amber700
    Column(horizontalAlignment = Alignment.Start) {
        Text(text, fontSize = 12.sp, fontWeight = FontWeight.Medium, color = ink)
        if (!suggestion.isNullOrBlank()) {
            androidx.compose.material3.TextButton(onClick = { onUse(suggestion) }, modifier = Modifier.heightIn(min = 48.dp)) {
                Text("Use @$suggestion", color = ink, style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}

@Composable
private fun SwatchRow(selected: String, onSelect: (String) -> Unit) {
    val haptics = app.pulse.ui.rememberGatedHaptics()
    val rim = MaterialTheme.colorScheme.primary
    BoxWithConstraints(Modifier.fillMaxWidth().selectableGroup()) {
        // Eight fixed 36dp swatches used to clip on small screens. Keep a real touch target
        // and let the row wrap without changing the chosen avatar color or its payload.
        val columns = when {
            maxWidth >= 384.dp -> 8
            maxWidth >= 192.dp -> 4
            maxWidth >= 96.dp -> 2
            else -> 1
        }
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            SWATCHES.chunked(columns).forEach { row ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                    row.forEach { sw ->
                        val active = sw.name == selected
                        Box(
                            modifier = Modifier.size(48.dp).selectable(selected = active, role = Role.RadioButton) {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                onSelect(sw.name)
                            }.semantics { contentDescription = "${sw.name} avatar" },
                            contentAlignment = Alignment.Center,
                        ) {
                            if (active) Box(Modifier.size(42.dp).border(2.dp, rim, CircleShape))
                            Box(Modifier.size(34.dp).clip(CircleShape)
                                .background(Brush.linearGradient(listOf(sw.from, sw.to))), contentAlignment = Alignment.Center) {
                                if (active) Box(Modifier.size(18.dp).background(Color.Black.copy(alpha=.8f), CircleShape),
                                    contentAlignment=Alignment.Center) {
                                    Icon(PulseIcons.Check, contentDescription=null, tint=Color.White, modifier=Modifier.size(12.dp))
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

/**
 * The web's shadcn Input: 44dp rounded field on zinc-50/zinc-800,
 * emerald focus ring, amber error border - BasicTextField, exact metrics.
 */
@Composable
private fun PulseTextField(
    value: String,
    onValueChange: (String) -> Unit,
    placeholder: String,
    modifier: Modifier = Modifier,
    leadingAt: Boolean = false,
    error: Boolean = false,
    autoFocus: Boolean = false,
    capitalization: KeyboardCapitalization = KeyboardCapitalization.None,
    keyboardType: KeyboardType = KeyboardType.Text,
    onGo: () -> Unit = {},
) {
    val dark = app.pulse.ui.isPulseDarkTheme()
    val seasonal = app.pulse.ui.LocalPulseUiTheme.current.isSeasonal
    val raised = app.pulse.ui.LocalPulseHighContrast.current
    val action = if (seasonal) MaterialTheme.colorScheme.primary else Emerald600
    var focused by remember { mutableStateOf(false) }
    val focusRequester = remember { FocusRequester() }

    LaunchedEffect(Unit) {
        if (autoFocus) {
            kotlinx.coroutines.delay(350) // let the step transition settle
            focusRequester.requestFocus()
        }
    }

    BasicTextField(
        value = value,
        onValueChange = onValueChange,
        singleLine = true,
        textStyle = TextStyle(
            fontSize = 15.sp,
            fontWeight = FontWeight.Normal,
            color = MaterialTheme.colorScheme.onBackground,
        ),
        cursorBrush = SolidColor(action),
        keyboardOptions = KeyboardOptions(
            capitalization = capitalization,
            keyboardType = keyboardType,
            imeAction = ImeAction.Go,
        ),
        keyboardActions = KeyboardActions(onGo = { onGo() }),
        modifier = modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .focusRequester(focusRequester)
            .onFocusChanged { focused = it.isFocused }
            .clip(RoundedCornerShape(12.dp))
            .background(if (seasonal) MaterialTheme.colorScheme.surfaceContainer else if (dark) Zinc800 else Color(0xFFFAFAFA))
            .border(
                width = if (raised || focused || error) 2.dp else 1.dp,
                color = when {
                    error -> if (seasonal) MaterialTheme.colorScheme.error else Amber400
                    focused -> action
                    seasonal -> MaterialTheme.colorScheme.outline
                    else -> if (dark) Zinc700 else Zinc200
                },
                shape = RoundedCornerShape(12.dp),
            ),
        decorationBox = { inner ->
            Row(
                modifier = Modifier.padding(horizontal = if (leadingAt) 14.dp else 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(if (leadingAt) 4.dp else 0.dp),
            ) {
                if (leadingAt) {
                    Text(
                        "@",
                        fontSize = 15.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = if (seasonal) MaterialTheme.colorScheme.onSurfaceVariant else Zinc400,
                    )
                }
                Box(contentAlignment = Alignment.CenterStart, modifier = Modifier.weight(1f)) {
                    if (value.isEmpty()) {
                        Text(
                            placeholder,
                            fontSize = 15.sp,
                            color = if (seasonal) MaterialTheme.colorScheme.onSurfaceVariant else Zinc400,
                            maxLines = 1,
                        )
                    }
                    inner()
                }
            }
        },
    )
}

/** emerald-600 primary action - web Button classes verbatim (h-12 rounded-xl). */
@Composable
private fun PulsePrimaryButton(
    text: String,
    icon: ImageVector?,
    enabled: Boolean,
    loading: Boolean = false,
    onClick: () -> Unit,
) {
    val interaction = rememberPressSource()
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val seasonal = theme.isSeasonal
    val fill = if (seasonal) MaterialTheme.colorScheme.primary else Emerald600
    val ink = if (seasonal) MaterialTheme.colorScheme.onPrimary else White
    Button(
        onClick = onClick,
        enabled = enabled,
        interactionSource = interaction,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = fill,
            contentColor = ink,
            disabledContainerColor = fill.copy(alpha = 0.5f),
            disabledContentColor = ink,
        ),
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .shadow(6.dp, RoundedCornerShape(12.dp))
            .pulsePress(interaction),
    ) {
        if (loading && !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.LocalPulseGentleMotion.current) {
            CircularProgressIndicator(
                modifier = Modifier.size(16.dp),
                strokeWidth = 2.dp,
                color = ink,
            )
        }
        Text(
            text,
            fontSize = 15.sp,
            fontWeight = FontWeight.SemiBold,
            letterSpacing = (-0.2).sp,
        )
        if (icon != null) {
            Icon(icon, contentDescription = null, modifier = Modifier.size(16.dp))
        }
    }
}

/** "That's me - log in instead" - emerald-tinted outline button (web parity). */
@Composable
private fun PulseLoginButton(
    text: String,
    icon: ImageVector,
    loading: Boolean,
    enabled: Boolean,
    onClick: () -> Unit,
) {
    val dark = app.pulse.ui.isPulseDarkTheme()
    val ink = if (app.pulse.ui.LocalPulseUiTheme.current.isSeasonal) MaterialTheme.colorScheme.primary
        else if (dark) Emerald400 else Emerald700
    val quiet = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseGentleMotion.current
    val interaction = rememberPressSource()
    Button(
        onClick = onClick,
        enabled = enabled,
        interactionSource = interaction,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = ink.copy(alpha = 0.08f),
            contentColor = ink,
        ),
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .border(1.dp, ink.copy(alpha = 0.64f), RoundedCornerShape(12.dp))
            .pulsePress(interaction),
    ) {
        if (loading && !quiet) {
            CircularProgressIndicator(
                modifier = Modifier.size(16.dp),
                strokeWidth = 2.dp,
                color = ink,
            )
        } else {
            Icon(icon, contentDescription = null, modifier = Modifier.size(16.dp))
        }
        Text(text, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
    }
}

/** quiet "Skip for now" ghost action. */
@Composable
private fun PulseGhostButton(text: String, enabled: Boolean, onClick: () -> Unit) {
    val interaction = rememberPressSource()
    Button(
        onClick = onClick,
        enabled = enabled,
        interactionSource = interaction,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color.Transparent,
            contentColor = Zinc500,
            disabledContainerColor = Color.Transparent,
            disabledContentColor = Zinc500,
        ),
        elevation = ButtonDefaults.buttonElevation(defaultElevation = 0.dp, pressedElevation = 0.dp),
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(min = maxOf(48.dp, pulseAuthoredChromeDp(40f)))
            .pulsePress(interaction),
    ) {
        Text(text, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
    }
}

/** dashed zinc tip card - the web footer, copy adapted for the native app. */
@Composable
private fun TipCard() {
    val dark = app.pulse.ui.isPulseDarkTheme()
    Row(
        Modifier
            .fillMaxWidth()
            .dashedBorder(1.dp, if (dark) Zinc700 else Zinc200, RoundedCornerShape(16.dp))
            .background(if (dark) Zinc800.copy(alpha = 0.6f) else Color(0xFFFAFAFA))
            .padding(12.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.Top,
    ) {
        Icon(
            PulseIcons.Sparkle,
            contentDescription = null,
            tint = Emerald500,
            modifier = Modifier.size(14.dp),
        )
        Text(
            "Tip: your @handle is optional - add or change it anytime from your Profile.",
            fontSize = 12.sp,
            lineHeight = 17.sp,
            color = if (dark) Zinc400 else Zinc500,
        )
    }
}

private fun Modifier.dashedBorder(width: Dp, color: Color, shape: RoundedCornerShape): Modifier =
    this.then(
        Modifier.drawBehind {
            val stroke = width.toPx()
            val outline = shape.createOutline(size, layoutDirection, this)
            drawOutline(
                outline = outline,
                color = color,
                style = Stroke(width = stroke, pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f, 8f))),
            )
        },
    )
