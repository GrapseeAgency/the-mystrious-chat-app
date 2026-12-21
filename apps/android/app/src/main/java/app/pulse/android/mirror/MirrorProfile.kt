package app.pulse.android.mirror

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.sizeIn
import android.content.Intent
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.foundation.background
import app.pulse.feature.settings.ProtectedProfileCover
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.UserProfile
import app.pulse.domain.model.UserStats
import app.pulse.domain.model.ProfilePatch
import app.pulse.domain.repository.PulseRepository
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.launch

private enum class OwnedProfilePresence(val label:String,val showDot:Boolean=true){
    ONLINE("Online"), AWAY("Away"), DND("Do not disturb"), OFFLINE("Offline"),
    HIDDEN("Presence hidden",false), UNKNOWN("Presence unavailable",false);
}

@Composable
private fun rememberOwnedProfilePresence(repository:PulseRepository,owner:String,epoch:String?):OwnedProfilePresence{
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val preferences by repository.pulsePrefs.collectAsState(initial=null)
    val mode=preferences?.presenceMode
    val permitted=preferences?.lastSeenVisible==true && (mode=="available"||mode=="away"||mode=="dnd")
    val hidden=preferences?.lastSeenVisible==false || mode=="invisible"
    var observed by remember(repository,owner,epoch,mode,permitted){mutableStateOf(OwnedProfilePresence.UNKNOWN)}
    LaunchedEffect(repository,owner,epoch,mode,permitted,lifecycle){
        if(epoch==null||!permitted||repository.viewerId!=owner)return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            observed=OwnedProfilePresence.UNKNOWN
            try{
                while(repository.attachmentSessionKey()==epoch&&repository.viewerId==owner){
                    // A profile read is not a heartbeat and cannot make us online.
                    val profile=kotlinx.coroutines.withTimeoutOrNull(5_000){repository.userProfile(owner).getOrNull()}
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if(repository.attachmentSessionKey()!=epoch||repository.viewerId!=owner)return@repeatOnLifecycle
                    val state=profile?.takeIf{it.id==owner}?.availability
                        ?.takeIf{mode=="available"||it==mode||it=="offline"}
                    observed=when(state){
                        "available"->OwnedProfilePresence.ONLINE
                        "away"->OwnedProfilePresence.AWAY
                        "dnd"->OwnedProfilePresence.DND
                        "offline"->OwnedProfilePresence.OFFLINE
                        else->OwnedProfilePresence.UNKNOWN
                    }
                    kotlinx.coroutines.delay(10_000)
                }
            }finally{observed=OwnedProfilePresence.UNKNOWN}
        }
    }
    return when{
        hidden->OwnedProfilePresence.HIDDEN
        phase!=Lifecycle.State.RESUMED||!permitted||epoch==null||repository.attachmentSessionKey()!=epoch->OwnedProfilePresence.UNKNOWN
        else->observed
    }
}

/**
 * Profile surface (web profile-tab.tsx R26-d parity): cover ridges, ringed
 * avatar, handle chip, status line, bio, Edit profile / Share pills, the
 * real stats instrument row, SAVED + ACCOUNT sections. The corner kebab
 * opens the web ProfileMoreMenu (Hub / Settings / Saved messages); Add
 * cover rides the real upload pipeline (POST /api/uploads + PATCH
 * coverImage); Share fires the OS share sheet with clipboard fallback;
 * sign-out carries the web's confirm dialog. Zero dead controls.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun MirrorProfile(
    viewerId: String,
    repository: PulseRepository,
    onSignOut: () -> Unit,
    onOpenHub: () -> Unit,
    onOpenSettings: () -> Unit,
    onOpenSaved: () -> Unit,
    onEditProfile: () -> Unit,
    showStoryCircles: Boolean = true,
    dockFootprint: Dp? = null,
) {
    val context = LocalContext.current
    var worldScene by remember(viewerId){mutableStateOf("classic")}
    var worldAtmosphere by remember(repository, viewerId) { mutableStateOf("natural") }
    var coverStyle by remember(viewerId, repository.attachmentSessionKey()) {
        mutableStateOf<app.pulse.protocol.AnuxeveProfileExpression?>(null)
    }
    val ownerEpoch=repository.attachmentSessionKey()
    val headerAudio = remember(repository, viewerId, ownerEpoch) { ProfileHeaderAudio() }
    val ownPresence=rememberOwnedProfilePresence(repository,viewerId,ownerEpoch)
    var profile by remember(repository,viewerId,ownerEpoch) { mutableStateOf<UserProfile?>(null) }
    var stats by remember(repository,viewerId,ownerEpoch) { mutableStateOf<UserStats?>(null) }
    var coins by remember(repository,viewerId,ownerEpoch) { mutableStateOf<Long?>(null) }
    var profileFailed by remember(repository,viewerId,ownerEpoch) { mutableStateOf(false) }
    var profileLoading by remember(repository,viewerId,ownerEpoch) { mutableStateOf(true) }
    var profileRetry by remember(repository,viewerId,ownerEpoch) { mutableStateOf(0) }
    var kebabOpen by remember { mutableStateOf(false) }
    var signOutOpen by remember { mutableStateOf(false) }
    var coverBusy by remember { mutableStateOf(false) }
    // R95 - back pops the topmost profile surface first (the sign-out dialog
    // sits above the More menu) before the root contract switches tabs -
    // the same layering rule the room got in R93.
    androidx.activity.compose.BackHandler(enabled = signOutOpen || kebabOpen) {
        when {
            signOutOpen -> signOutOpen = false
            kebabOpen -> kebabOpen = false
        }
    }

    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val gate = remember(repository, viewerId, ownerEpoch) { app.pulse.domain.sync.RoomControlGate { repository.attachmentSessionKey() } }
    var coverTicket by remember(gate) { mutableStateOf<app.pulse.domain.sync.RoomControlGate.Ticket?>(null) }
    var coverRemovalReview by remember(gate) { mutableStateOf<Pair<String,String>?>(null) }
    androidx.compose.runtime.DisposableEffect(gate) { onDispose { gate.invalidate() } }
    fun note(text: String) { android.widget.Toast.makeText(context, text, android.widget.Toast.LENGTH_LONG).show() }

    LaunchedEffect(repository, viewerId, ownerEpoch, profileRetry) {
        val ticket = gate.beginRead() ?: return@LaunchedEffect
        profileLoading=true;profileFailed=false
        // Independent panels: a slow/failed profile or statistics request must
        // not prevent the wallet request from starting (or vice versa).
        launch {
            try {
                if (!gate.isCurrent(ticket)) return@launch
                val loaded = repository.userProfile(viewerId).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(gate.isCurrent(ticket)){
                    if(loaded.id==viewerId)profile=loaded else profileFailed=true
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (_: Exception) {
                if(gate.isCurrent(ticket))profileFailed=true
            } finally {
                if(gate.isCurrent(ticket))profileLoading=false
            }
        }
        launch {
            try {
                if (repository.attachmentSessionKey() != ticket.owner) return@launch
                val loaded = repository.userStats(viewerId).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() == ticket.owner) stats = loaded
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (_: Exception) {
                // Unknown statistics remain unknown; never turn failure into zero.
            }
        }
        launch {
            try {
                if (repository.attachmentSessionKey() != ticket.owner) return@launch
                val wallet = repository.wallet().getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() == ticket.owner) coins = wallet.wallet.coins
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (_: Exception) {
                // A failed balance read is independent of the statistics panel.
            }
        }
    }

    fun changeCover(ticket: app.pulse.domain.sync.RoomControlGate.Ticket, uri: android.net.Uri?, reviewed: String) {
        scope.launch {
            try {
                if (!gate.isCurrent(ticket)) return@launch
                val path = if (uri != null) {
                    val dataUrl = mirrorProfileUriToDataUrl(context, uri, cover = true)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!gate.isCurrent(ticket)) return@launch
                    repository.uploadReviewedProfilePhoto(dataUrl).getOrThrow()
                } else ""
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!gate.isCurrent(ticket)) return@launch
                val confirmed = repository.patchReviewedProfile(
                    ProfilePatch(coverImage = path), ProfilePatch(coverImage = reviewed),
                ).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!gate.isCurrent(ticket)) return@launch
                check(confirmed.id == viewerId && confirmsProfileMedia(path, confirmed.coverImage)) {
                    "Couldn’t confirm the cover change. Refresh before retrying."
                }
                profile = profile?.copy(coverImage = confirmed.coverImage) ?: confirmed
                note(if (uri == null) "Cover removed" else "Cover updated")
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                if (gate.isCurrent(ticket)) {
                    note(error.message ?: "Could not confirm the cover update")
                    if (error is app.pulse.domain.model.ProfileReviewConflict) profileRetry++
                }
            } finally { if (gate.isCurrent(ticket)) { gate.finishWrite(ticket); coverBusy = false } }
        }
    }
    var coverPickerBaseline by remember(gate) { mutableStateOf<String?>(null) }
    val pickCover = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia(),
    ) { uri ->
        val ticket = coverTicket; coverTicket = null
        val reviewed = coverPickerBaseline; coverPickerBaseline = null
        if (ticket != null && gate.isCurrent(ticket)) {
            if (uri == null || reviewed == null) { gate.finishWrite(ticket); coverBusy = false }
            else changeCover(ticket, uri, reviewed)
        } else if (uri != null) note("Selection was interrupted. Choose the cover again.")
    }
    val removeCover: () -> Unit = {
        val owner=repository.attachmentSessionKey()
        val oldCover=profile?.coverImage
        if(!coverBusy&&owner!=null&&!oldCover.isNullOrBlank())coverRemovalReview=owner to oldCover
    }
    coverRemovalReview?.takeIf{repository.attachmentSessionKey()==it.first&&profile?.coverImage==it.second}?.let{review->
        androidx.compose.material3.AlertDialog(
            onDismissRequest={coverRemovalReview=null},
            title={Text("Remove your cover photo?")},
            text={Text("Your profile will show its standard cover instead.")},
            confirmButton={androidx.compose.material3.TextButton(onClick={
                coverRemovalReview=null
                if(!coverBusy&&repository.attachmentSessionKey()==review.first&&profile?.coverImage==review.second){
                    gate.beginWrite()?.let{ticket->coverBusy=true;changeCover(ticket,null,review.second)}
                }
            }){Text("Remove cover")}},
            dismissButton={androidx.compose.material3.TextButton(onClick={coverRemovalReview=null}){Text("Keep photo")}},
        )
    }

    if(profile==null){
        Box(Modifier.fillMaxSize().then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current,Modifier))
            .statusBarsPadding().padding(24.dp),contentAlignment=Alignment.Center){
            Column(horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(10.dp)){
                if(profileLoading&&!profileFailed){
                    androidx.compose.material3.CircularProgressIndicator(color=BotanicalChrome.accent)
                    Text("Loading your profile…",color=BotanicalChrome.text)
                }else{
                    Text("Couldn’t load your profile",color=BotanicalChrome.text,fontWeight=FontWeight.SemiBold)
                    androidx.compose.material3.TextButton(onClick = { profileRetry++ }, modifier = Modifier.heightIn(min = 48.dp)) {
                        Text("Retry", color = BotanicalChrome.accent)
                    }
                    androidx.compose.material3.TextButton(onClick = onOpenSettings, modifier = Modifier.heightIn(min = 48.dp)) {
                        Text("Open settings", color = BotanicalChrome.accent)
                    }
                }
            }
        }
        return
    }
    BindFullProfileNativeAccess(repository, viewerId, viewerId, FullProfileEntry.Owner) {
        profile?.id == viewerId && !profileFailed && !profileLoading && showStoryCircles &&
            !kebabOpen && !signOutOpen && !coverBusy && coverRemovalReview == null
    }
    val profileVerification = currentProfileVerification(repository, viewerId)
    MirrorProfileSurfaceLayout(content = { scroll ->
                if(profileFailed){
                    androidx.compose.material3.TextButton(enabled=!coverBusy,onClick={profileRetry++}){
                        Text("Couldn’t refresh profile · Retry",color=BotanicalChrome.accent)
                    }
                }
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(20f), vertical = authoredChromeDp(10f)),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("Profile", color = BotanicalChrome.text, fontSize = authoredChromeSp(28f), fontWeight = FontWeight.SemiBold,
                        lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
                        softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f).semantics { heading() })
                    PhoneOpticalIconTarget(48f, "Settings", onOpenSettings,
                        paint = Modifier.clip(CircleShape).background(BotanicalChrome.field)) {
                        MirrorLucideIcon("LSettings", tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(20f)))
                    }
                }
                MirrorCoverHeader(
                    hasCover = profile?.coverImage != null,
                    coverBusy = coverBusy,
                    coverPhoto = if (profile?.coverImage.isNullOrBlank()) null else ({
                        ProtectedProfileCover(repository, viewerId, profile?.coverImage.orEmpty(), "Profile cover picture")
                    }),
                    sceneTheme=worldScene, atmosphere=worldAtmosphere, layoutStyle=coverStyle?.layout, profileMood=coverStyle?.mood, scrollOffset={scroll.value},
                    onKebab = { kebabOpen = true },
                    onAddCover = {
                        gate.beginWrite()?.let { ticket ->
                            coverTicket = ticket; coverBusy = true; coverPickerBaseline = profile?.coverImage.orEmpty()
                            try { pickCover.launch(androidx.activity.result.PickVisualMediaRequest(
                                androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia.ImageOnly)) }
                            catch (_: Exception) { coverTicket = null; coverPickerBaseline = null; coverBusy = false; gate.finishWrite(ticket); note("Photo picker is unavailable") }
                        }
                    },
                    onRemoveCover = removeCover,
                )

                MirrorProfileIdentity(
                    name = profile?.name ?: viewerId,
                    avatarName = profile?.name ?: "...",
                    color = profile?.color,
                    photo = profile?.avatar,
                    avatarSubject = profile?.id,
                    online = ownPresence == OwnedProfilePresence.ONLINE,
                    presenceLabel = ownPresence.label,
                    showPresence = ownPresence.showDot,
                    portraitDecoration = {
                        ProfileAvatarAura(coverStyle, Modifier.fillMaxSize())
                        ProfileVerificationRim(profileVerification, Modifier.fillMaxSize())
                    },
                    nameMark = { ProfileVerifiedNameMark(profileVerification) },
                    bio = profile?.about,
                    bioStyle = coverStyle?.bioStyle,
                    bioFont = coverStyle?.bioFont,
                    bioGradient = coverStyle?.bioGradient,
                    bioAnimated = coverStyle?.bioAnimated,
                    details = {
                        Spacer(Modifier.height(10.dp))
                        // Quiet signed handle. Keep its independent tap target for copy/edit.
                        Row(
                            Modifier
                                .heightIn(min = 48.dp)
                                .clip(RoundedCornerShape(14.dp))
                                .clickable(role = Role.Button) {
                                    val handle = profile?.handle
                                    if (!handle.isNullOrBlank()) {
                                        mirrorCopyText(context, "@$handle", "Handle copied")
                                    } else {
                                        onEditProfile()
                                    }
                                }
                                .padding(end = 12.dp, top = 6.dp, bottom = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            PremiumProfileHandle(
                                text=profile?.handle?.takeIf{it.isNotBlank()}?.let{"@$it"} ?: "Set your handle",
                                color=BotanicalChrome.muted,size=15.sp,weight=FontWeight.SemiBold,
                                enabled=coverStyle?.nameMotion==true && !profile?.handle.isNullOrBlank(),
                            )
                        }

                        headerAudio.Bar(Modifier.padding(top = 9.dp))

                        // status glyph + text (web parity row)
                        if (!profile?.statusEmoji.isNullOrBlank() || !profile?.statusText.isNullOrBlank()) {
                            Spacer(Modifier.height(10.dp))
                            Row(Modifier.widthIn(max=380.dp).padding(horizontal=12.dp)
                                .then(profileStatusMotion(coverStyle?.statusMotion, MirrorArt.Accent, viewerId, profile?.statusEmoji, profile?.statusText))
                                .padding(bottom = 3.dp),
                                verticalAlignment = Alignment.CenterVertically) {
                                mirrorStatusGlyphName(profile?.statusEmoji)?.let { glyph ->
                                    MirrorLucideIcon(glyph, tint = MirrorArt.Accent, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(6.dp))
                                }
                                Text(
                                    profile?.statusText.orEmpty(),
                                    color = MirrorArt.TextSoft,
                                    fontSize = 13.sp,
                                    fontWeight = FontWeight.Medium,
                                    modifier = Modifier.weight(1f,fill=false),
                                )
                            }
                        }
                    },
                    actions = {
                        MirrorProfileActions(onEditProfile = onEditProfile, onShare = {
                            val confirmed = profile?.takeIf {
                                it.id==viewerId && ownerEpoch!=null && repository.attachmentSessionKey()==ownerEpoch
                            }
                            val handle = confirmed?.handle?.trim()?.removePrefix("@")
                            if (handle.isNullOrBlank()) {
                                android.widget.Toast.makeText(
                                    context,
                                    "Claim a handle first - it is how people find you",
                                    android.widget.Toast.LENGTH_SHORT,
                                ).show()
                                onEditProfile()
                            } else {
                                val link = confirmed?.id?.let { app.pulse.core.link.PulseDeepLink.userUri(it) }
                                val text = listOfNotNull("Find me on Pulse - @$handle",link).joinToString("\n")
                                runCatching {
                                    val send = Intent(Intent.ACTION_SEND).apply {
                                        type = "text/plain"
                                        putExtra(Intent.EXTRA_TEXT, text)
                                    }
                                    context.startActivity(Intent.createChooser(send, "Share your profile"))
                                }.onFailure {
                                    mirrorCopyText(context, text, "Share text copied")
                                }
                            }
                        })
                        Spacer(Modifier.height(16.dp))
                        MirrorStatsCard(
                            messages = stats?.messages,
                            rooms = stats?.chats,
                            coins = coins,
                            since = MirrorMonthYear(stats?.joinedAtIso),
                        )
                    },
                )

                MirrorSectionLabel("Saved")
                Column(Modifier.padding(horizontal = 12.dp)) {
                    MirrorAccountCard {
                        MirrorAccountRow(
                            phosphor = "PStar",
                            iconTint = BotanicalChrome.accent,
                            circleTint = BotanicalChrome.field,
                            title = "Saved messages",
                            subtitle = "Long-press any message in a chat, then Save",
                            titleTint = BotanicalChrome.text,
                            onClick = onOpenSaved,
                        )
                    }
                }

                AnuxeveMembershipPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp))
                AnuxeveTrophyShelf(repository, viewerId, Modifier.padding(horizontal = 20.dp))
                NativeVoiceBioPanel(repository, viewerId, viewerId, Modifier.padding(horizontal = 20.dp))
                AnuxeveWorldPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp),onScene={worldScene=it},onAtmosphere={worldAtmosphere=it},headerAudio=headerAudio)
                NativeProfileSoundtrackPanel(repository, viewerId, viewerId, headerAudio)
                if (showStoryCircles) {
                    AnuxeveCirclesPanel(repository, viewerId, Modifier.padding(horizontal = 20.dp))
                }
                NativeActivityPresencePanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp))
                AnuxeveExpressionPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp)){coverStyle=it}
                AnuxeveSocialPanel(repository, viewerId, Modifier.padding(horizontal = 20.dp))
                MirrorSectionLabel("Account")
                Column(Modifier.padding(horizontal = 12.dp)) {
                    MirrorAccountCard {
                        MirrorAccountRow(
                            phosphor = "PFingerprint",
                            iconTint = MirrorArt.TextSoft,
                            circleTint = MirrorArt.Chip,
                            title = "Copy account ID",
                            subtitle = viewerId,
                            titleTint = MirrorArt.Text,
                            onClick = { mirrorCopyText(context, viewerId, "Account ID copied") },
                        )
                        Box(
                            Modifier
                                .fillMaxWidth()
                                .height(1.dp)
                                .background(MirrorArt.Hairline),
                        )
                        MirrorAccountRow(
                            phosphor = "PSignOut",
                            iconTint = MirrorArt.Red,
                            circleTint = Color(0x1FFF453A),
                            title = "Sign out",
                            subtitle = "Return to the welcome screen - nothing is deleted",
                            titleTint = MirrorArt.Red,
                            onClick = { signOutOpen = true },
                        )
                    }
                }
    }, overlays = {
        if (kebabOpen) {
            MirrorProfileMoreMenu(
                onOpenHub = onOpenHub,
                onOpenSettings = onOpenSettings,
                onOpenSaved = onOpenSaved,
                onDismiss = { kebabOpen = false },
            )
        }
        if (signOutOpen) {
            MirrorSignOutDialog(
                onConfirm = {
                    signOutOpen = false
                    onSignOut()
                },
                onDismiss = { signOutOpen = false },
            )
        }
    }, viewport = Modifier.shellDestinationViewport(dockFootprint))
}

/** Scoped to the root’s installed offline profile slot; no sizing override for user text. */
internal data class MirrorProfileViewport(val dockFootprint: Dp?)
internal val LocalMirrorProfileViewport =
    androidx.compose.runtime.staticCompositionLocalOf<MirrorProfileViewport?> { null }

/** Shared production presentation. Child slots contain all actions and data ownership. */
@Composable
internal fun MirrorProfileSurface(
    content: @Composable (androidx.compose.foundation.ScrollState) -> Unit,
    overlays: @Composable () -> Unit = {},
) {
    val active = LocalMirrorProfileViewport.current
    val viewport = active?.let { Modifier.shellDestinationViewport(it.dockFootprint) }
    MirrorProfileSurfaceLayout(content, overlays, viewport = viewport)
}

@Composable
private fun MirrorProfileSurfaceLayout(
    content: @Composable (androidx.compose.foundation.ScrollState) -> Unit,
    overlays: @Composable () -> Unit = {},
    viewport: Modifier?,
) {
    val scroll = rememberScrollState()
    Box(Modifier.fillMaxSize().then(botanicalSurface(
        app.pulse.ui.LocalPulseUiTheme.current, Modifier,
    ))) {
        Column(
            Modifier
                .fillMaxSize()
                // R60 - the profile starts below the status bar like the web's
                // safe-area padding (the audited build tucked the cover under the clock).
                .then(viewport ?: Modifier.shellDestinationViewport(dockFootprint = null))
                .verticalScroll(scroll)
                .padding(bottom = if (viewport == null) 110.dp else 12.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(Modifier.widthIn(max = authoredChromeDp(NativePhoneDesign.stageMax.value))) {
                content(scroll)
            }
        }
        overlays()
    }
}

/** Shared identity chrome. Visible data and authorized artwork are supplied by the owning route. */
@Composable
internal fun MirrorProfileIdentity(
    name: String,
    avatarName: String = name,
    color: String? = null,
    photo: String? = null,
    avatarSubject: String? = null,
    online: Boolean = false,
    presenceLabel: String? = null,
    showPresence: Boolean = false,
    portraitDecoration: @Composable () -> Unit = {},
    nameMark: (@Composable () -> Unit)? = null,
    bio: String? = null,
    bioStyle: String? = null,
    bioFont: String? = null,
    bioGradient: Boolean? = null,
    bioAnimated: Boolean? = null,
    details: @Composable () -> Unit = {},
    actions: @Composable () -> Unit,
) {
    Box(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(horizontal = authoredChromeDp(20f))) {
            // overlapping avatar: gradient ring + carbon gap + 84dp disc
            Box(
                Modifier
                    .offset(y = authoredChromeDp(-44f))
                    .size(authoredChromeDp(92f)),
            ) {
                Box(
                    Modifier
                        .fillMaxSize()
                        .clip(CircleShape)
                        .background(
                            androidx.compose.ui.graphics.Brush.linearGradient(
                                MirrorArt.avatarGradient(color),
                            ),
                        )
                        .padding(authoredChromeDp(2.5f)),
                ) {
                    Box(
                        Modifier
                            .fillMaxSize()
                            .clip(CircleShape)
                            .background(BotanicalChrome.control(Color(0xFF1E1610), 0xFF211824, 0xFF172425))
                            .padding(authoredChromeDp(2.5f)),
                    ) {
                        MirrorAvatar(
                            name = avatarName,
                            color = color,
                            isGroup = false,
                            groupId = "",
                            online = online,
                            showPresence = showPresence,
                            modifier = if (presenceLabel == null) Modifier else Modifier.semantics { stateDescription = presenceLabel },
                            sizeDp = 84,
                            cornerDp = 42,
                            opticalChrome = true,
                            // R72 - the uploaded avatar photo renders
                            // (web UserAvatar avatar={me.avatar})
                            photo = photo,
                            avatarSubject = avatarSubject,
                        )
                    }
                }
                portraitDecoration()
            }

            // name + quiet trust mark
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    name,
                    color = BotanicalChrome.text,
                    fontSize = 24.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f, fill = false),
                )
                if (nameMark != null) {
                    Spacer(Modifier.width(6.dp))
                    nameMark()
                }
            }

            details()
            val visibleBio = bio?.trim()?.takeIf { it.isNotBlank() }
            ProfileBioText(visibleBio ?: "No bio yet", bioStyle.takeIf { visibleBio != null },
                MirrorArt.TextSoft, BotanicalChrome.accent, lineHeight = 18.sp,
                typeface = bioFont.takeIf { visibleBio != null },
                useGradient = bioGradient.takeIf { visibleBio != null },
                animate = bioAnimated.takeIf { visibleBio != null })

            actions()
        }
    }
}

@Composable
internal fun MirrorProfileActions(
    onEditProfile: (() -> Unit)?,
    onShare: (() -> Unit)? = null,
) {
    if (onEditProfile == null && onShare == null) return
    Spacer(Modifier.height(authoredChromeDp(14f)))
    Row(
        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        onEditProfile?.let { ProfileAction("PEdit", "Edit profile", true, it) }
        onShare?.let { ProfileAction("PShare", "Share profile", false, it) }
    }
}

@Composable
private fun ProfileAction(icon: String, label: String, primary: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(authoredChromeDp(14f))
    val ink = if (primary) BotanicalChrome.selectedInk else BotanicalChrome.text
    Box(
        Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)
            .clickable(role = Role.Button, onClick = onClick)
            .semantics { contentDescription = label },
        contentAlignment = Alignment.Center,
    ) {
        Row(
            Modifier.heightIn(min = authoredChromeDp(48f)).clip(shape)
                .background(if (primary) BotanicalChrome.accent else BotanicalChrome.groupSurface)
                .then(if (app.pulse.ui.LocalPulseHighContrast.current)
                    Modifier.border(authoredChromeDp(1f), BotanicalChrome.border, shape) else Modifier)
                .padding(horizontal = authoredChromeDp(13f), vertical = authoredChromeDp(8f)),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
        ) {
            MirrorPhosphorIcon(icon, tint = ink, modifier = Modifier.size(authoredChromeDp(17f)))
            Text(label, color = ink, fontSize = authoredChromeSp(14f),
                lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
                softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                fontWeight = FontWeight.SemiBold)
        }
    }
}

/** Cover band: 132dp warm gradient with the fine horizontal ridge texture + kebab + cover pills. */
@Composable
internal fun MirrorCoverHeader(
    hasCover: Boolean = false,
    coverBusy: Boolean = false,
    coverPhoto: (@Composable () -> Unit)? = null,
    sceneTheme:String="classic",
    atmosphere:String = "natural",
    layoutStyle:String?=null,
    profileMood:String?=null,
    scrollOffset:()->Int={0},
    allowsSceneMotion: Boolean = true,
    onKebab: (() -> Unit)? = null,
    kebabDescription: String? = null,
    onAddCover: (() -> Unit)? = null,
    onRemoveCover: (() -> Unit)? = null,
    removeCoverLabel: String? = null,
) {
    Box(
        Modifier
            .fillMaxWidth()
            .height(authoredChromeDp(when(layoutStyle){"immersive"->204f;"dynamic"->164f;else->132f}))
            .clipToBounds(),
    ) {
        Canvas(Modifier.fillMaxSize()) {
            // base vertical wash (#2B1C10 -> #191009)
            drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(listOf(MirrorArt.SceneTop, Color(0xFF191009))))
            // horizontal ridges: 1px every 6px, white 5%
            var y = 0f
            while (y < size.height) {
                drawLine(Color(0x0DFFFFFF), Offset(0f, y), Offset(size.width, y), 1f)
                y += 6f
            }
        }
        val move = allowsSceneMotion && layoutStyle == "immersive" && !app.pulse.ui.LocalPulseReducedMotion.current
        Box(Modifier.fillMaxSize().graphicsLayer {
            if (move) {
                scaleX = 1.09f; scaleY = 1.09f
                translationY = (scrollOffset() * .14f).coerceIn(0f, 8.dp.toPx())
            }
        }) {
            if (!hasCover || coverPhoto == null) AnuxeveProfileScene(sceneTheme,
                allowsMotion = allowsSceneMotion,
                interactive = layoutStyle == "immersive" && sceneTheme != "classic",
                atmosphere = atmosphere)
            else coverPhoto()
        }
        val moodTint = profileMoodTint(profileMood)
        if (moodTint != Color.Transparent) Box(Modifier.fillMaxSize().background(
            androidx.compose.ui.graphics.Brush.verticalGradient(listOf(moodTint.copy(alpha = .16f), Color.Transparent)),
        ))
        // the signal line - hairline bright edge grounding the cover
        Box(
            Modifier
                .align(Alignment.BottomCenter)
                .fillMaxWidth()
                .height(2.dp)
                .background(
                    androidx.compose.ui.graphics.Brush.horizontalGradient(
                        listOf(Color.Transparent, Color(0xCCFFFFFF), Color.Transparent),
                    ),
                ),
        )
        if (onKebab != null) {
            PhoneOpticalIconTarget(
                authoredSize = 40f, label = kebabDescription ?: "Profile options", onClick = onKebab,
                modifier = Modifier.align(Alignment.TopEnd).padding(authoredChromeDp(12f)),
                paint = Modifier.clip(CircleShape).background(MirrorArt.Chip)
                    .border(authoredChromeDp(1f), MirrorArt.Hairline, CircleShape),
            ) {
                MirrorLucideIcon("LKebab", tint = MirrorArt.Text, modifier = Modifier.size(authoredChromeDp(20f)))
            }
        }
        if (onAddCover != null) Row(
            Modifier
                .align(Alignment.CenterEnd)
                .padding(end = authoredChromeDp(16f))
                .offset(y = authoredChromeDp(-8f))
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f)),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            val addLabel = if (hasCover) "Change" else "Add cover"
            Box(
                Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                    .clickable(enabled = !coverBusy, role = Role.Button, onClick = onAddCover)
                    .semantics { contentDescription = addLabel },
                contentAlignment = Alignment.Center,
            ) {
                Row(
                    Modifier.clip(CircleShape)
                        .background(Color(0x59000000))
                        .border(authoredChromeDp(1f), Color(0x40FFFFFF), CircleShape)
                        .padding(horizontal = authoredChromeDp(10f), vertical = authoredChromeDp(5f)),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f)),
                ) {
                    if (coverBusy) {
                        MirrorLucideIcon("LLoaderCircle", tint = Color.White, modifier = Modifier.size(authoredChromeDp(14f)))
                    } else {
                        MirrorPhosphorIcon("PPhoto", tint = Color.White, modifier = Modifier.size(authoredChromeDp(14f)))
                    }
                    Text(addLabel, color = Color.White, fontSize = authoredChromeSp(11f),
                        lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
                        softWrap = false, maxLines = 1, fontWeight = FontWeight.Medium)
                }
            }
            if (hasCover && onRemoveCover != null) {
                PhoneOpticalIconTarget(
                    authoredSize = 23f, label = removeCoverLabel ?: "Remove cover", onClick = onRemoveCover,
                    enabled = !coverBusy,
                    paint = Modifier.clip(CircleShape).background(Color(0x59000000))
                        .border(authoredChromeDp(1f), Color(0x40FFFFFF), CircleShape),
                ) {
                    MirrorLucideIcon("LTrash2", tint = Color.White, modifier = Modifier.size(authoredChromeDp(13f)))
                }
            }
        }
    }
}

/** Existing account stats use a two-column rhythm that also admits longer numbers. */
@Composable
private fun MirrorStatsCard(messages: Long?, rooms: Long?, coins: Long?, since: String) {
    Column(
        Modifier.fillMaxWidth().profileSeasonalPanel().padding(horizontal = 14.dp, vertical = 11.dp),
        verticalArrangement = Arrangement.spacedBy(11.dp),
    ) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            ProfileStat(messages?.toString() ?: "—", "Messages", Modifier.weight(1f))
            ProfileStat(rooms?.toString() ?: "—", "Chats", Modifier.weight(1f))
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            ProfileStat(coins?.toString() ?: "—", "Coins", Modifier.weight(1f))
            ProfileStat(since.ifBlank { "—" }, "Joined", Modifier.weight(1f))
        }
    }
}

@Composable
private fun ProfileStat(value: String, label: String, modifier: Modifier) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Text(label, color = BotanicalChrome.muted, fontSize = 13.sp, lineHeight = 17.sp)
        Text(value, color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
internal fun MirrorSectionLabel(text: String) {
    Text(
        text,
        color = BotanicalChrome.text,
        fontSize = 16.sp,
        fontWeight = FontWeight.SemiBold,
        modifier = Modifier
            .fillMaxWidth()
            .padding(start = 24.dp, top = 18.dp, bottom = 8.dp)
            .semantics { heading() },
    )
}

@Composable
internal fun MirrorAccountCard(content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .profileSeasonalPanel(),
    ) {
        content()
    }
}

@Composable
internal fun MirrorAccountRow(
    phosphor: String,
    iconTint: Color,
    circleTint: Color,
    title: String,
    subtitle: String,
    titleTint: Color,
    onClick: (() -> Unit)? = null,
) {
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 56.dp)
            .clickable(enabled = onClick != null, role = Role.Button) { onClick?.invoke() }
            .padding(horizontal = 14.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            Modifier
                .size(36.dp)
                .clip(CircleShape)
                .background(circleTint),
            contentAlignment = Alignment.Center,
        ) {
            MirrorPhosphorIcon(phosphor, tint = iconTint, modifier = Modifier.size(20.dp))
        }
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(title, color = titleTint, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
            Spacer(Modifier.height(2.dp))
            Text(
                subtitle,
                color = BotanicalChrome.muted,
                fontSize = 13.sp,
                lineHeight = 18.sp,
            )
        }
        MirrorLucideIcon("LChevronRight", tint = MirrorArt.Faint, modifier = Modifier.size(18.dp))
    }
}

/** Aug 2026 - the SINCE cell format. */
private fun MirrorMonthYear(iso: String?): String {
    val parsed = iso?.let { runCatching { java.time.Instant.parse(it) }.getOrNull() } ?: return ""
    val month = DateTimeFormatter.ofPattern("MMM").withZone(ZoneId.systemDefault()).format(parsed)
    val year = DateTimeFormatter.ofPattern("yyyy").withZone(ZoneId.systemDefault()).format(parsed)
    return "$month $year"
}

/** App-local name retained for all existing owner/visitor/preview call sites. */
@Composable
internal fun AnuxeveProfileScene(theme: String = "classic", allowsMotion: Boolean = true,
    interactive: Boolean = false, atmosphere: String = "natural") {
    app.pulse.ui.TimeAwareProfileScene(theme, allowsMotion, interactive, atmosphere)
}

internal fun connectionSignalName(signal: String?) = if (signal == "flare") "Flare" else "Spark"
internal fun connectionActionMessage(error: Throwable): String? = error.message?.takeIf {
    it in setOf(
        "Your connection limit has been reached. Change it in Settings or remove a connection.",
        "This connection cannot be accepted right now.",
        "This connection request is unavailable.",
    )
}
internal fun connectionPendingName(signal: String?) = if (signal == "flare") "Flaring" else "Sparking"
internal fun connectionAcceptedName(signal: String?) = if (signal == "flare") "Linked" else "Ignited"

private fun anuxeveActions(state: String, kind: String? = null, supportsFlare: Boolean = false): List<Pair<String,String>> = when (state) {
    "none" -> if (supportsFlare) listOf("spark" to "Spark", "flare" to "Flare") else listOf("spark" to "Spark")
    "incoming" -> listOf("accept" to "Accept ${connectionSignalName(kind)}", "decline" to "Decline")
    "outgoing" -> listOf("cancel" to "Withdraw ${connectionSignalName(kind)}")
    "connected" -> listOf("remove" to "Remove connection")
    else -> emptyList()
}
private fun anuxeveLabel(state: String, kind: String?) = when (state) {
    "incoming" -> "${connectionSignalName(kind)} received"
    "outgoing" -> "${connectionSignalName(kind)} sent"
    "connected" -> "${connectionAcceptedName(kind)} · Connected"
    else -> "Not connected"
}

@Composable
private fun AnuxeveActionRows(state: String, kind: String?, busy: Boolean, onAction: (String) -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        ConnectionSignalMark(kind, state, MirrorArt.TextSoft, Modifier.size(16.dp))
        Text(anuxeveLabel(state, kind), color = MirrorArt.TextSoft, fontSize = 12.sp, fontWeight = FontWeight.Medium)
    }
    anuxeveActions(state, kind).forEach { (action,label) ->
        androidx.compose.material3.OutlinedButton(onClick = { onAction(action) }, enabled = !busy,
            modifier = Modifier.fillMaxWidth()) { Text(label, color = MirrorArt.Text) }
    }
}

@Composable
internal fun AnuxevePeerControl(repository: PulseRepository, owner: String, peer: String) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    var pair by remember(bound, peer, epoch) { mutableStateOf<app.pulse.protocol.AnuxevePairDto?>(null) }
    var readError by remember(bound, peer, epoch) { mutableStateOf<String?>(null) }
    var actionError by remember(bound, peer, epoch) { mutableStateOf<String?>(null) }
    var pending by remember(bound, peer, epoch) { mutableStateOf<String?>(null) }
    var confirmed by remember(bound, peer, epoch) { mutableStateOf<Pair<Long, String>?>(null) }
    var receiptCue by remember(bound, peer, epoch) { mutableStateOf<Pair<Long, String>?>(null) }
    var retry by remember(bound, peer, epoch) { mutableStateOf(0) }
    var removeRevision by remember(bound, peer, epoch) { mutableStateOf<Long?>(null) }
    var reviewedRulePair by remember(bound, peer, epoch) { mutableStateOf<app.pulse.protocol.AnuxevePairDto?>(null) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val ownerLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by ownerLifecycle.currentStateFlow.collectAsState()
    var ruleForegroundStamp by remember(bound, peer, epoch) { mutableStateOf(0L) }
    fun resumed() = ownerLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    androidx.compose.runtime.DisposableEffect(ownerLifecycle, bound, peer, epoch) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                ruleForegroundStamp++
                reviewedRulePair = null
                removeRevision = null
                confirmed = null
                receiptCue = null
                pair = null
                readError = "Checking connection…"
                actionError = null
            }
        }
        ownerLifecycle.addObserver(observer)
        onDispose { ownerLifecycle.removeObserver(observer) }
    }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.viewerId == owner
    suspend fun refresh() {
        if (!current() || !resumed()) return
        val stamp = ruleForegroundStamp
        val result = bound.anuxevePair(peer)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!current() || !resumed() || stamp != ruleForegroundStamp || pending != null) return
        result.fold(
            { value ->
                if (confirmed?.first != value?.revision) confirmed = null
                if (receiptCue?.first != value?.revision || receiptCue?.second != value?.operation?.operationId) receiptCue = null
                pair = value
                readError = if (value == null) "This connection is unavailable." else null
            },
            { receiptCue = null; readError = "Could not refresh the connection." },
        )
    }
    LaunchedEffect(bound, owner, peer, epoch, retry, pending, lifecycle) {
        if (pending != null || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED) return@LaunchedEffect
        bound.connectionRefreshes().takeWhile { current() }.collect {
            refresh()
            kotlinx.coroutines.delay(1500)
        }
    }
    var recoveryRevision by remember(bound,peer,epoch){mutableStateOf(0L)}
    fun submit(action: String, revision: Long) {
        if (!current() || pending != null || readError != null || pair?.revision != revision) return
        val shown = pair ?: return
        val modern = shown.connectionOperationVersion == 1
        val stamp = ruleForegroundStamp
        fun ownsReview() = current() && resumed() && stamp == ruleForegroundStamp
        pending = action
        actionError = null
        confirmed = null
        receiptCue = null
        scope.launch {
            try {
                if(!ownsReview()||pair?.revision!=revision)return@launch
                val result=bound.anuxeveChange(peer,action,revision,modern,::ownsReview)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (ownsReview()) result.fold(
                    { receipt ->
                        pair = receipt
                        val signal = connectionSignalName(shown.signalKind)
                        confirmed = when (action) {
                            "cancel" -> receipt.revision to "$signal withdrawn."
                            "decline" -> receipt.revision to "$signal declined."
                            "remove" -> receipt.revision to "Connection removed."
                            else -> null
                        }
                        if (modern && receipt.state in setOf("outgoing", "connected")) {
                            receipt.operation?.operationId?.let { receiptCue = receipt.revision to it }
                        }
                    },
                    { failure ->
                        val observed = bound.anuxevePair(peer).getOrNull()
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if (ownsReview()) {
                            if(observed!=null)pair=observed else readError="Checking connection…"
                            actionError = connectionActionMessage(failure)
                                ?: "The change wasn’t confirmed. Review the current connection before trying again."
                        }
                    },
                )
            } finally { if(current()){pending=null;recoveryRevision++} }
        }
    }

    fun setRule(signal: String, reviewed: app.pulse.protocol.AnuxevePairDto) {
        val reviewedRule = reviewed.autoAcceptRule ?: return
        val revision = reviewedRule.revision
        fun reviewIsCurrent() = pair?.revision == reviewed.revision && pair?.autoAcceptRule == reviewedRule &&
            (signal == "off" || pair?.state == "none")
        if (!current() || !resumed() || pending != null || readError != null) return
        if (!reviewIsCurrent()) {
            reviewedRulePair = null
            actionError = "Connection changed. Reopen auto-accept to review the current rule."
            return
        }
        val stamp = ruleForegroundStamp
        pending = "auto-accept"
        actionError = null
        scope.launch {
            try {
                if (!current() || !resumed() || stamp != ruleForegroundStamp || !reviewIsCurrent()) return@launch
                val changed=bound.setAnuxeveAutoAcceptRule(peer,signal,revision,reviewedRule.operationVersion==1){
                    current()&&resumed()&&stamp==ruleForegroundStamp
                }.getOrNull()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current() || !resumed() || stamp != ruleForegroundStamp) return@launch
                if (changed != null) {
                    pair = pair?.copy(autoAcceptRule = changed)
                    reviewedRulePair = null
                } else {
                    val observed = bound.anuxevePair(peer).getOrNull()
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!current() || !resumed() || stamp != ruleForegroundStamp) return@launch
                    if (observed != null) pair = observed
                    reviewedRulePair=null
                    actionError="Auto-accept wasn’t confirmed. Review the current rule before retrying."
                }
            } finally { if (current()) pending = null }
        }
    }

    if (!current()) return
    val value = pair
    val state = value?.state
    val shape = RoundedCornerShape(18.dp)
    Column(
        Modifier.fillMaxWidth().padding(vertical = 8.dp).clip(shape)
            .background(BotanicalChrome.panel).border(1.dp, BotanicalChrome.border, shape).padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        ConnectionRecoveryControls(bound,peer,current()&&resumed()&&pending==null,recoveryRevision){retry++}
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            ConnectionSignalMark(value?.signalKind, state, BotanicalChrome.accent,
                receiptCue = receiptCue?.takeIf { it.first == value?.revision && it.second == value?.operation?.operationId &&
                    readError == null && lifecycle == androidx.lifecycle.Lifecycle.State.RESUMED }?.second)
            Text(if (state == null || state == "none") "Connect" else anuxeveLabel(state, value?.signalKind),
                color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.Bold)
        }
        Text(when (state) {
            "none" -> "Send a connection request. They decide whether to accept."
            "incoming" -> "This person sent you a ${connectionSignalName(value?.signalKind)}."
            "outgoing" -> "${connectionPendingName(value?.signalKind)} · Waiting for a response."
            "connected" -> "You’re connected."
            else -> if (readError == null) "Checking connection…" else "No connection actions are available."
        }, color = BotanicalChrome.muted, fontSize = 13.sp)
        if (value != null) {
            anuxeveActions(value.state, value.signalKind, value.supportsFlare)
                .sortedByDescending { it.first == value.preferredSignal }.forEach { (action, label) ->
                val enabled = pending == null && readError == null
                if (action == "spark" || action == "flare" || action == "accept") {
                    androidx.compose.material3.Button(
                        onClick = { submit(action, value.revision) },
                        enabled = enabled,
                        colors = androidx.compose.material3.ButtonDefaults.buttonColors(
                            containerColor = BotanicalChrome.accent,
                            contentColor = app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent),
                        ),
                        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                    ) {
                        ConnectionSignalMark(if (action == "accept") value.signalKind else action,
                            null, androidx.compose.material3.LocalContentColor.current, Modifier.size(17.dp))
                        Spacer(Modifier.width(7.dp))
                        Text(if (pending == action) "Saving…" else label, fontWeight = FontWeight.SemiBold)
                    }
                } else {
                    androidx.compose.material3.TextButton(
                        onClick = { if (action == "remove") removeRevision = value.revision else submit(action, value.revision) },
                        enabled = enabled,
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text(if (pending == action) "Saving…" else label, color = if (enabled) SubPageInk.Rose400 else BotanicalChrome.muted) }
                }
            }
        }
        value?.autoAcceptRule?.let { rule ->
            if (state == "none" || rule.signal != "off") {
                androidx.compose.material3.TextButton(
                    onClick = { if (resumed()) reviewedRulePair = value },
                    enabled = pending == null && readError == null,
                    modifier = Modifier.heightIn(min = 48.dp),
                ) {
                    Text(if (rule.signal == "off") "Auto-accept from this person"
                        else "Auto-accept: ${connectionSignalName(rule.signal)}", color = BotanicalChrome.accent)
                }
            }
        }
        readError?.let { message ->
            Text(message, color = BotanicalChrome.muted, fontSize = 12.sp)
            androidx.compose.material3.TextButton(onClick = { retry++ }, enabled = pending == null) {
                Text("Retry connection", color = BotanicalChrome.accent)
            }
        }
        confirmed?.takeIf { it.first == value?.revision && readError == null }?.second?.let {
            Text(it, color = BotanicalChrome.text, fontSize = 13.sp,
                modifier = Modifier.semantics { liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite })
        }
        actionError?.let { Text(it, color = BotanicalChrome.muted, fontSize = 12.sp) }
    }
    val reviewed = reviewedRulePair
    val rule = reviewed?.autoAcceptRule
    if (reviewed != null && rule != null && resumed()) {
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { if (pending == null) reviewedRulePair = null },
            title = { Text("Auto-accept from this person") },
            text = {
                Column {
                    Text("Choose one future request to accept automatically. This is private and does not send a request. Your limits still apply.")
                    if (reviewed.state == "none") {
                        listOf("spark", "flare").forEach { signal ->
                            androidx.compose.material3.TextButton(
                                enabled = pending == null && readError == null && rule.signal != signal,
                                onClick = { setRule(signal, reviewed) },
                            ) { Text("Accept next ${connectionSignalName(signal)}") }
                        }
                    }
                    if (rule.signal != "off") {
                        androidx.compose.material3.TextButton(
                            enabled = pending == null && readError == null,
                            onClick = { setRule("off", reviewed) },
                        ) { Text("Turn off auto-accept") }
                    }
                    actionError?.let { Text(it, color = SubPageInk.Rose400) }
                }
            },
            confirmButton = {
                androidx.compose.material3.TextButton(enabled = pending == null, onClick = { reviewedRulePair = null }) {
                    Text("Close")
                }
            },
        )
    }
    removeRevision?.let { revision ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { removeRevision = null },
            title = { Text("Remove connection?") },
            text = { Text("You’ll no longer be connected to this person.") },
            confirmButton = {
                androidx.compose.material3.TextButton(onClick = { removeRevision = null; submit("remove", revision) }) {
                    Text("Remove", color = SubPageInk.Rose400)
                }
            },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { removeRevision = null }) { Text("Keep connection") } },
        )
    }
}

@Composable
private fun AnuxeveLivingTree(tree: app.pulse.protocol.AnuxeveTreeDto) {
    AnuxeveTreeDrawing(tree.treeStyle, tree.stage, tree.blossoms, tree.birds, tree.foliage)
    Text("${tree.treeStyle.replaceFirstChar { it.uppercase() }} · Growth stage ${tree.stage+1} of 6 · ${tree.friends} connections · ${tree.stories} active stories",
        color=MirrorArt.Text, fontSize=13.sp)
    Text("${tree.recentMessages} messages this week. Only visible to you.", color=MirrorArt.TextSoft,fontSize=12.sp)
}

@Composable
internal fun AnuxeveTreeDrawing(style: String, stage: Int, blossoms: Int, birds: Int, foliage: Int?) {
    Canvas(Modifier.fillMaxWidth().height(168.dp).clip(RoundedCornerShape(14.dp))) {
        val w = size.width; val h = size.height; val unit = minOf(w/360f,h/168f)
        fun at(x:Float,y:Float)=Offset(x*w/360f,y*h/168f)
        drawRect(Color(0xFF182C2C))
        drawCircle(Color(0xFFF2DDAB),14*unit,at(294f,31f))
        val ground=androidx.compose.ui.graphics.Path().apply {
            moveTo(0f,h*.85f); quadraticBezierTo(w*.25f,h*.76f,w*.5f,h*.85f)
            quadraticBezierTo(w*.75f,h*.92f,w,h*.84f); lineTo(w,h);lineTo(0f,h);close()
        }
        drawPath(ground,Color(0xFF29493E))
        val branches=androidx.compose.ui.graphics.Path().apply {
            fun move(x:Float,y:Float){val p=at(x,y);moveTo(p.x,p.y)}
            fun line(x:Float,y:Float){val p=at(x,y);lineTo(p.x,p.y)}
            fun curve(cx:Float,cy:Float,x:Float,y:Float){val c=at(cx,cy);val p=at(x,y);quadraticBezierTo(c.x,c.y,p.x,p.y)}
            when(style){
                "willow"->{move(180f,148f);curve(174f,105f,180f,38f);move(180f,53f);curve(113f,17f,90f,110f);move(180f,53f);curve(247f,17f,270f,110f);move(180f,74f);curve(125f,48f,112f,119f);move(180f,74f);curve(235f,48f,248f,119f)}
                "pine"->{move(180f,148f);line(180f,24f);move(180f,63f);line(150f,72f);move(180f,63f);line(210f,72f);move(180f,91f);line(120f,107f);move(180f,91f);line(240f,107f)}
                else->{move(180f,148f);curve(174f,106f,180f,57f);move(180f,115f);curve(145f,89f,113f,64f);move(180f,107f);curve(217f,84f,245f,68f);move(180f,78f);line(148f,49f);move(180f,78f);line(212f,50f)}
            }
        }
        drawPath(branches,Color(0xFFAF9273),style=androidx.compose.ui.graphics.drawscope.Stroke((7+stage)*unit,cap=androidx.compose.ui.graphics.StrokeCap.Round))
        val leaves=when(style){
            "willow"->listOf(180f to 34f,143f to 39f,217f to 39f,113f to 53f,247f to 53f,90f to 74f,270f to 74f,84f to 96f,276f to 96f,105f to 112f,255f to 112f,180f to 63f)
            "pine"->listOf(180f to 24f,180f to 41f,162f to 58f,198f to 58f,145f to 78f,215f to 78f,180f to 72f,127f to 100f,233f to 100f,151f to 112f,209f to 112f,180f to 100f)
            else->listOf(88f to 87f,113f to 64f,148f to 49f,180f to 34f,212f to 50f,245f to 68f,268f to 91f,151f to 92f,207f to 89f,179f to 72f,112f to 106f,245f to 110f)
        }
        val density = (foliage ?: 100).coerceIn(0, 100)
        val clusterCount = ((2 + stage * 2) * density + 50) / 100
        val leafScale = 0.60f + density * 0.004f
        val clusterUnit = unit * leafScale
        leaves.take(clusterCount).forEachIndexed { i,(x,y) ->
            val p=at(x,y)
            if(style=="pine"){
                val r=(17+stage)*clusterUnit
                val triangle=androidx.compose.ui.graphics.Path().apply {
                    moveTo(p.x,p.y-r);lineTo(p.x+r,p.y+10*clusterUnit);lineTo(p.x-r,p.y+10*clusterUnit);close()
                }
                drawPath(triangle,if(i%2==0)Color(0xFF679789) else Color(0xFF426C64))
            }else{
                val willow=style=="willow"
                val rx=((if(willow)10 else 18)+stage)*clusterUnit;val ry=((if(willow)22 else 13)+stage)*clusterUnit
                val tint=if(willow){if(i%2==0)Color(0xFFABC28A) else Color(0xFF799764)}else{if(i%2==0)Color(0xFF87AA79) else Color(0xFF638E6A)}
                drawOval(tint,topLeft=Offset(p.x-rx,p.y-ry),size=androidx.compose.ui.geometry.Size(2*rx,2*ry))
            }
        }
        leaves.take(blossoms).forEach { (x,y) -> drawCircle(Color(0xFFF1C1A5),5*unit,at(x+4,y-4)) }
        repeat(birds) { i ->
            val p=at(26f+i*45,25f+(i%3)*10)
            val bird=androidx.compose.ui.graphics.Path().apply {
                moveTo(p.x,p.y);quadraticBezierTo(p.x+5*unit,p.y-5*unit,p.x+10*unit,p.y)
                quadraticBezierTo(p.x+15*unit,p.y-5*unit,p.x+20*unit,p.y)
            }
            drawPath(bird,Color(0xFFF6E4C3),style=androidx.compose.ui.graphics.drawscope.Stroke(1.5f*unit,cap=androidx.compose.ui.graphics.StrokeCap.Round))
        }
    }
}

@Composable
private fun AnuxeveSocialPanel(repository: PulseRepository, owner: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository,owner,epoch) { repository.boundToCurrentAccount() }
    var page by remember(bound,owner,epoch) { mutableStateOf<app.pulse.protocol.AnuxeveConnectionsDto?>(null) }
    var tree by remember(bound,owner,epoch) { mutableStateOf<app.pulse.protocol.AnuxeveTreeDto?>(null) }
    var after by remember(bound,owner,epoch) { mutableStateOf("") }
    var error by remember(bound,owner,epoch) { mutableStateOf<String?>(null) }
    var busy by remember(bound,owner,epoch) { mutableStateOf(false) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val lifecycleOwner=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by lifecycleOwner.currentStateFlow.collectAsState()
    var recoveryRevision by remember(bound,epoch){mutableStateOf(0L)}
    var recoveryRefresh by remember(bound,epoch){mutableStateOf(0L)}
    var socialRead by remember(bound,owner,epoch){mutableStateOf<java.util.UUID?>(null)}
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.viewerId == owner
    suspend fun refresh(cursor: String) {
        if (!current() || lifecycleOwner.currentState != Lifecycle.State.RESUMED) return
        val receipt = java.util.UUID.randomUUID(); socialRead = receipt
        fun canPublish() = socialRead == receipt && current() && after == cursor && lifecycleOwner.currentState == Lifecycle.State.RESUMED
        val result = bound.anuxeveConnections(cursor)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!canPublish()) return
        // The pre-existing optional art request is not a prerequisite for the connection list.
        page = result.getOrNull()
        error = result.exceptionOrNull()?.message
        val growth = bound.anuxeveTree()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!canPublish()) return
        tree = growth.getOrNull()
        error = result.exceptionOrNull()?.message ?: growth.exceptionOrNull()?.message
    }
    LaunchedEffect(bound,owner,epoch,after,recoveryRefresh) {
        page = null
        while (true) {
            if (!busy) refresh(after)
            kotlinx.coroutines.delay(15_000)
        }
    }
    if (!current() || (page == null && tree == null && error == null)) return
    Column(modifier.fillMaxWidth().padding(vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
        ConnectionRecoveryControls(bound,null,current()&&phase==androidx.lifecycle.Lifecycle.State.RESUMED&&!busy,
            recoveryRevision){recoveryRefresh++}
        tree?.let {
            Text("Your living tree",color=MirrorArt.Text,fontWeight=FontWeight.Bold,fontSize=16.sp)
            AnuxeveLivingTree(it)
        }
        page?.let { loaded ->
            Text("Connections",color=MirrorArt.Text,fontWeight=FontWeight.Bold,fontSize=16.sp)
            if (loaded.connections.isEmpty()) Text("Send a Spark from someone's profile.",color=MirrorArt.TextSoft,fontSize=12.sp)
            loaded.connections.forEach { entry ->
                androidx.compose.runtime.key(entry.peerId,entry.revision) {
                    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(MirrorArt.Panel).padding(12.dp)) {
                        Text(entry.name,color=MirrorArt.Text,fontWeight=FontWeight.SemiBold)
                        entry.username?.let { Text("@"+it,color=MirrorArt.TextSoft,fontSize=12.sp) }
                        AnuxeveActionRows(entry.state,entry.signalKind,busy) { action ->
                            if (!busy && current()) {
                                busy=true
                                scope.launch {
                                    try {
                                        val result=bound.anuxeveChange(entry.peerId,action,entry.revision,loaded.connectionOperationVersion==1){
                                            current()&&lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
                                        }
                                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                        if (!current()) return@launch
                                        refresh(after)
                                        result.exceptionOrNull()?.let { error=it.message ?: "Connection changed" }
                                    } finally { if(current()){busy=false;recoveryRevision++} }
                                }
                            }
                        }
                    }
                }
            }
            if(after.isNotEmpty()) androidx.compose.material3.TextButton(onClick={after=""},enabled=!busy){Text("First page")}
            loaded.nextCursor?.let { next -> androidx.compose.material3.TextButton(onClick={after=next},enabled=!busy){Text("Next page")} }
        }
        error?.let { Text(it,color=MirrorArt.TextSoft,fontSize=12.sp) }
    }
}
