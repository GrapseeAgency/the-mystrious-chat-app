package app.pulse.android.mirror

import android.content.Intent
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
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

    fun changeCover(ticket: app.pulse.domain.sync.RoomControlGate.Ticket, uri: android.net.Uri?) {
        scope.launch {
            try {
                if (!gate.isCurrent(ticket)) return@launch
                val path = if (uri != null) {
                    val dataUrl = mirrorProfileUriToDataUrl(context, uri, cover = true)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!gate.isCurrent(ticket)) return@launch
                    repository.uploadMedia(dataUrl).getOrThrow()
                } else ""
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!gate.isCurrent(ticket)) return@launch
                val confirmed = repository.patchProfile(ProfilePatch(coverImage = path)).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!gate.isCurrent(ticket)) return@launch
                check(confirmed.id == viewerId && confirmsProfileMedia(path, confirmed.coverImage)) {
                    "Couldn’t confirm the cover change. Refresh before retrying."
                }
                profile = profile?.copy(coverImage = confirmed.coverImage) ?: confirmed
                note(if (uri == null) "Cover removed" else "Cover updated")
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                if (gate.isCurrent(ticket)) note(error.message ?: "Could not confirm the cover update")
            } finally { if (gate.isCurrent(ticket)) { gate.finishWrite(ticket); coverBusy = false } }
        }
    }
    val pickCover = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia(),
    ) { uri ->
        val ticket = coverTicket; coverTicket = null
        if (ticket != null && gate.isCurrent(ticket)) {
            if (uri == null) { gate.finishWrite(ticket); coverBusy = false }
            else changeCover(ticket, uri)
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
                    gate.beginWrite()?.let{ticket->coverBusy=true;changeCover(ticket,null)}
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
                    androidx.compose.material3.TextButton(onClick={profileRetry++}){Text("Retry")}
                    androidx.compose.material3.TextButton(onClick=onOpenSettings){Text("Open settings")}
                }
            }
        }
        return
    }
    val profileVerification = currentProfileVerification(repository, viewerId)
    val scroll = rememberScrollState()
    Box(Modifier.fillMaxSize().then(botanicalSurface(
        app.pulse.ui.LocalPulseUiTheme.current, Modifier,
    ))) {
        Column(
            Modifier
                .fillMaxSize()
                // R60 - the profile starts below the status bar like the web's
                // safe-area padding (the audited build tucked the cover under the clock).
                .statusBarsPadding()
                .verticalScroll(scroll)
                .padding(bottom = 110.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(Modifier.widthIn(max = 560.dp)) {
                if(profileFailed){
                    androidx.compose.material3.TextButton(enabled=!coverBusy,onClick={profileRetry++}){
                        Text("Couldn’t refresh profile · Retry",color=BotanicalChrome.accent)
                    }
                }
                MirrorCoverHeader(
                    hasCover = profile?.coverImage != null,
                    coverBusy = coverBusy,
                    coverPath = profile?.coverImage,
                    repository = repository, subject = viewerId,
                    sceneTheme=worldScene, atmosphere=worldAtmosphere, layoutStyle=coverStyle?.layout, profileMood=coverStyle?.mood, scrollOffset={scroll.value},
                    onKebab = { kebabOpen = true },
                    onAddCover = {
                        gate.beginWrite()?.let { ticket ->
                            coverTicket = ticket; coverBusy = true
                            try { pickCover.launch(androidx.activity.result.PickVisualMediaRequest(
                                androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia.ImageOnly)) }
                            catch (_: Exception) { coverTicket = null; coverBusy = false; gate.finishWrite(ticket); note("Photo picker is unavailable") }
                        }
                    },
                    onRemoveCover = removeCover,
                )

                Box(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(horizontal = 20.dp)) {
                        // overlapping avatar: gradient ring + carbon gap + 84dp disc
                        Box(
                            Modifier
                                .offset(y = (-44).dp)
                                .size(92.dp),
                        ) {
                            Box(
                                Modifier
                                    .fillMaxSize()
                                    .clip(CircleShape)
                                    .background(
                                        androidx.compose.ui.graphics.Brush.linearGradient(
                                            MirrorArt.avatarGradient(profile?.color),
                                        ),
                                    )
                                    .padding(2.5.dp),
                            ) {
                                Box(
                                    Modifier
                                        .fillMaxSize()
                                        .clip(CircleShape)
                                        .background(BotanicalChrome.control(Color(0xFF1E1610), 0xFF211824, 0xFF172425))
                                        .padding(2.5.dp),
                                ) {
                                    MirrorAvatar(
                                        name = profile?.name ?: "...",
                                        color = profile?.color,
                                        isGroup = false,
                                        groupId = "",
                                        online = ownPresence==OwnedProfilePresence.ONLINE,
                                        showPresence = ownPresence.showDot,
                                        modifier = Modifier.semantics { stateDescription=ownPresence.label },
                                        sizeDp = 84,
                                        cornerDp = 42,
                                        // R72 - the uploaded avatar photo renders
                                        // (web UserAvatar avatar={me.avatar})
                                        photo = profile?.avatar,
                                    )
                                }
                            }
                            ProfileAvatarAura(coverStyle, Modifier.fillMaxSize())
                            ProfileVerificationRim(profileVerification, Modifier.fillMaxSize())
                        }

                        // name + quiet trust mark
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                profile?.name ?: viewerId,
                                color = BotanicalChrome.text,
                                fontSize = 22.sp,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                modifier = Modifier.weight(1f, fill = false),
                            )
                            Spacer(Modifier.width(6.dp))
                            MirrorVerifiedMark(profileVerification)
                        }

                        Spacer(Modifier.height(10.dp))
                        // @handle chip - tap to copy (web copyHandle)
                        Row(
                            Modifier
                                .height(32.dp)
                                .clip(CircleShape)
                                .background(MirrorArt.Chip)
                                .border(1.dp, MirrorArt.Hairline, CircleShape)
                                .clickable {
                                    val handle = profile?.handle
                                    if (!handle.isNullOrBlank()) {
                                        mirrorCopyText(context, "@$handle", "Handle copied")
                                    } else {
                                        onEditProfile()
                                    }
                                }
                                .padding(horizontal = 12.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            MirrorPhosphorIcon("PAt", tint = MirrorArt.Accent2, modifier = Modifier.size(13.dp))
                            PremiumProfileHandle(
                                text=profile?.handle?.takeIf{it.isNotBlank()}?.let{"@$it"} ?: "Set your handle",
                                color=MirrorArt.Accent2,size=13.sp,weight=FontWeight.SemiBold,
                                enabled=coverStyle?.nameMotion==true && !profile?.handle.isNullOrBlank(),
                            )
                        }

                        headerAudio.Bar(Modifier.padding(top = 9.dp))

                        // status glyph + text (web parity row)
                        if (!profile?.statusEmoji.isNullOrBlank() || !profile?.statusText.isNullOrBlank()) {
                            Spacer(Modifier.height(10.dp))
                            Row(Modifier.widthIn(max=380.dp).padding(horizontal=12.dp),verticalAlignment = Alignment.CenterVertically) {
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

                        val bio = profile?.about?.trim()?.takeIf { it.isNotBlank() }
                        ProfileBioText(bio ?: "No bio yet", coverStyle?.bioStyle.takeIf { bio != null },
                            MirrorArt.TextSoft, BotanicalChrome.accent, lineHeight = 18.sp,
                            typeface = coverStyle?.bioFont.takeIf { bio != null },
                            useGradient = coverStyle?.bioGradient.takeIf { bio != null },
                            animate = coverStyle?.bioAnimated.takeIf { bio != null })

                        Spacer(Modifier.height(14.dp))
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(10.dp,Alignment.CenterHorizontally),
                            verticalArrangement=Arrangement.spacedBy(8.dp)) {
                            // Edit profile - ember pill, dark ink text (artboard truth)
                            Row(
                                Modifier
                                    .heightIn(min=48.dp)
                                    .clip(CircleShape)
                                    .background(
                                        BotanicalChrome.control(Color.Transparent, 0xFFA74877, 0xFF4B7668).let { themed ->
                                            if (themed == Color.Transparent) MirrorArt.FabGradient
                                            else androidx.compose.ui.graphics.SolidColor(themed)
                                        },
                                    )
                                    .clickable(onClick = onEditProfile)
                                    .padding(horizontal = 16.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                MirrorPhosphorIcon("PEdit", tint = Color(0xFF241304), modifier = Modifier.size(16.dp))
                                Text("Edit profile", color = Color(0xFF241304), fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                            // Share - glass pill, OS share sheet + clipboard fallback
                            Row(
                                Modifier
                                    .heightIn(min=48.dp)
                                    .clip(CircleShape)
                                    .background(MirrorArt.Chip)
                                    .border(1.dp, MirrorArt.Hairline, CircleShape)
                                    .clickable {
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
                                    }
                                    .padding(horizontal = 16.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                MirrorPhosphorIcon("PShare", tint = MirrorArt.Text, modifier = Modifier.size(16.dp))
                                Text("Share", color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                        }

                        Spacer(Modifier.height(16.dp))
                        MirrorStatsCard(
                            messages = stats?.messages,
                            rooms = stats?.chats,
                            coins = coins,
                            since = MirrorMonthYear(stats?.joinedAtIso),
                        )
                    }
                }

                AnuxeveMembershipPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp))
                AnuxeveTrophyShelf(repository, viewerId, Modifier.padding(horizontal = 20.dp))
                NativeVoiceBioPanel(repository, viewerId, viewerId, Modifier.padding(horizontal = 20.dp))
                AnuxeveWorldPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp),onScene={worldScene=it},onAtmosphere={worldAtmosphere=it},headerAudio=headerAudio)
                NativeProfileSoundtrackPanel(repository, viewerId, viewerId, headerAudio)
                AnuxeveCirclesPanel(repository,viewerId,Modifier.padding(horizontal=20.dp))
                NativeActivityPresencePanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp))
                AnuxeveExpressionPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=20.dp)){coverStyle=it}
                AnuxeveSocialPanel(repository, viewerId, Modifier.padding(horizontal = 20.dp))
                MirrorSectionLabel("SAVED")
                Column(Modifier.padding(horizontal = 12.dp)) {
                    MirrorAccountCard {
                        MirrorAccountRow(
                            phosphor = "PStar",
                            iconTint = Color(0xFFE5A33C),
                            circleTint = Color(0x14E5A33C),
                            title = "Saved messages",
                            subtitle = "Long-press any message in a chat, then Save",
                            titleTint = MirrorArt.Text,
                            onClick = onOpenSaved,
                        )
                    }
                }

                MirrorSectionLabel("ACCOUNT")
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
            }
        }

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
    }
}

/** Cover band: 132dp warm gradient with the fine horizontal ridge texture + kebab + cover pills. */
@Composable
private fun MirrorCoverHeader(
    hasCover: Boolean,
    coverBusy: Boolean,
    coverPath: String? = null,
    repository: PulseRepository,
    subject: String,
    sceneTheme:String="classic",
    atmosphere:String = "natural",
    layoutStyle:String?=null,
    profileMood:String?=null,
    scrollOffset:()->Int={0},
    onKebab: () -> Unit,
    onAddCover: () -> Unit,
    onRemoveCover: () -> Unit,
) {
    Box(
        Modifier
            .fillMaxWidth()
            .height(when(layoutStyle){"immersive"->204.dp;"dynamic"->164.dp;else->132.dp})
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
        val move = layoutStyle == "immersive" && !app.pulse.ui.LocalPulseReducedMotion.current
        Box(Modifier.fillMaxSize().graphicsLayer {
            if (move) {
                scaleX = 1.09f; scaleY = 1.09f
                translationY = (scrollOffset() * .14f).coerceIn(0f, 8.dp.toPx())
            }
        }) {
            if (!hasCover || coverPath.isNullOrBlank()) AnuxeveProfileScene(sceneTheme,
                interactive = layoutStyle == "immersive" && sceneTheme != "classic",
                atmosphere = atmosphere)
            else ProtectedProfileCover(repository, subject, coverPath, "Profile cover picture")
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
        Row(
            Modifier
                .align(Alignment.TopEnd)
                .padding(12.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            // corner kebab (three dots) - 40dp glass circle (web ProfileMoreMenu trigger)
            Box(
                Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(MirrorArt.Chip)
                    .border(1.dp, MirrorArt.Hairline, CircleShape)
                    .clickable(onClick = onKebab),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LKebab", tint = MirrorArt.Text, modifier = Modifier.size(20.dp))
            }
        }
        Row(
            Modifier
                .align(Alignment.CenterEnd)
                .padding(end = 16.dp)
                .offset(y = (-8).dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Row(
                Modifier
                    .clip(CircleShape)
                    .background(Color(0x59000000))
                    .border(1.dp, Color(0x40FFFFFF), CircleShape)
                    .clickable(enabled = !coverBusy, onClick = onAddCover)
                    .padding(horizontal = 10.dp, vertical = 5.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                if (coverBusy) {
                    MirrorLucideIcon("LLoaderCircle", tint = Color.White, modifier = Modifier.size(14.dp))
                } else {
                    MirrorPhosphorIcon("PPhoto", tint = Color.White, modifier = Modifier.size(14.dp))
                }
                Text(
                    if (hasCover) "Change" else "Add cover",
                    color = Color.White,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Medium,
                )
            }
            if (hasCover) {
                Box(
                    Modifier
                        .clip(CircleShape)
                        .background(Color(0x59000000))
                        .border(1.dp, Color(0x40FFFFFF), CircleShape)
                        .clickable(enabled = !coverBusy, onClick = onRemoveCover)
                        .padding(5.dp),
                ) {
                    MirrorLucideIcon("LTrash2", tint = Color.White, modifier = Modifier.size(13.dp))
                }
            }
        }
    }
}

/** 4 column stats: MESSAGES / ROOMS / COINS / SINCE (coins in ember). */
@Composable
private fun MirrorStatsCard(messages: Long?, rooms: Long?, coins: Long?, since: String) {
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(MirrorArt.Panel)
            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(24.dp))
            .padding(vertical = 16.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        MirrorStatCell(messages?.toString() ?: "—", "MESSAGES", MirrorArt.Text, Modifier.weight(1f))
        MirrorStatCell(rooms?.toString() ?: "—", "ROOMS", MirrorArt.Text, Modifier.weight(1f))
        MirrorStatCell(coins?.toString() ?: "—", "COINS", MirrorArt.Accent, Modifier.weight(1f))
        MirrorStatCell(since, "SINCE", MirrorArt.Text, Modifier.weight(1.2f), small = true)
    }
}

@Composable
private fun RowScope.MirrorStatCell(
    value: String,
    label: String,
    tint: Color,
    weight: Modifier,
    small: Boolean = false,
) {
    Column(
        weight
            .fillMaxWidth()
            .padding(horizontal = 4.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(
            value,
            color = tint,
            fontSize = if (small) 15.sp else 17.sp,
            fontWeight = FontWeight.Bold,
            maxLines = 1,
        )
        Spacer(Modifier.height(3.dp))
        Text(label, color = MirrorArt.Dim, fontSize = 10.sp, fontWeight = FontWeight.Medium)
    }
}

@Composable
private fun MirrorSectionLabel(text: String) {
    Text(
        text,
        color = MirrorArt.Faint,
        fontSize = 11.sp,
        fontWeight = FontWeight.Bold,
        modifier = Modifier
            .fillMaxWidth()
            .padding(start = 24.dp, top = 18.dp, bottom = 8.dp),
    )
}

@Composable
private fun MirrorAccountCard(content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(20.dp))
            .background(MirrorArt.Panel)
            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(20.dp)),
    ) {
        content()
    }
}

@Composable
private fun MirrorAccountRow(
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
            .clickable(enabled = onClick != null) { onClick?.invoke() }
            .padding(horizontal = 14.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            Modifier
                .size(44.dp)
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
                color = MirrorArt.Dim,
                fontSize = 12.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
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

/** Local-clock scene. Motion runs only in a resumed profile and respects reduced motion. */
@Composable
internal fun AnuxeveProfileScene(theme: String = "classic", allowsMotion: Boolean = true, interactive: Boolean = false, atmosphere: String = "natural") {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val reduceMotion = app.pulse.ui.LocalPulseReducedMotion.current
    var hour by remember { mutableStateOf(java.time.LocalTime.now().hour) }
    var frameSeconds by remember { mutableStateOf(0.0) }
    LaunchedEffect(lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                hour = java.time.LocalTime.now().hour
                kotlinx.coroutines.delay(30_000)
            }
        }
    }
    val animate = allowsMotion && !reduceMotion
    LaunchedEffect(lifecycle, animate) {
        if (!animate) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            val start = withFrameNanos { it }
            while (true) {
                frameSeconds = withFrameNanos { (it - start) / 1_000_000_000.0 }
                kotlinx.coroutines.delay(40)
            }
        }
    }
    val scene = when (hour) {
        in 5..9 -> listOf(Color(0xFF688A9E), Color(0xFFF5C58A), Color(0xFF577868), Color(0xFF294C49), Color(0xFFFFF1BA))
        in 10..16 -> listOf(Color(0xFF5593BF), Color(0xFFC6E2DC), Color(0xFF729C89), Color(0xFF416C60), Color(0xFFFFF8D4))
        in 17..20 -> listOf(Color(0xFF594E79), Color(0xFFED9D68), Color(0xFF825965), Color(0xFF393D52), Color(0xFFFFDDAA))
        else -> listOf(Color(0xFF101B36), Color(0xFF344765), Color(0xFF34465A), Color(0xFF192C3E), Color(0xFFE8ECDC))
    }
    val night = hour !in 5..20
    var pan by remember(theme) { mutableStateOf(0f) }
    val panning = interactive && !reduceMotion && theme != "classic"
    val gesture = if (panning) Modifier
        .semantics {
            contentDescription = "Interactive profile scene"
            customActions = listOf(
                CustomAccessibilityAction("Look left") { pan = (pan + 0.02f).coerceIn(-0.04f, 0.04f); true },
                CustomAccessibilityAction("Look right") { pan = (pan - 0.02f).coerceIn(-0.04f, 0.04f); true },
                CustomAccessibilityAction("Center scene") { pan = 0f; true },
            )
        }
        .pointerInput(theme) {
            detectHorizontalDragGestures { change, delta ->
                change.consume()
                pan = (pan + delta / size.width.coerceAtLeast(1) * .22f).coerceIn(-.04f, .04f)
            }
        }
    else Modifier
    Box(Modifier.fillMaxSize().clipToBounds().then(gesture)) {
    Canvas(Modifier.fillMaxSize().graphicsLayer {
        if (panning) {
            scaleX = 1.10f
            translationX = size.width * pan
        }
    }) {
        val phase = if (animate) frameSeconds else 0.0
        drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(scene.take(2)))
        val tint = when (atmosphere) {
            "mist" -> Color(0xFFB9D5E3).copy(alpha = .33f)
            "honey" -> Color(0xFFEFB66B).copy(alpha = .25f)
            "moonlit" -> Color(0xFF645A9E).copy(alpha = .36f)
            else -> Color.Transparent
        }
        if (tint != Color.Transparent) drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(listOf(tint, Color.Transparent)))
        val w = size.width
        val h = size.height
        val scale = minOf(w / 360f, h / 132f)
        val center = when (hour) {
            in 5..9 -> Offset(w * .306f, h * .447f)
            in 10..16 -> Offset(w * .5f, h * .182f)
            in 17..20 -> Offset(w * .667f, h * .568f)
            else -> Offset(w * .675f + scale * 3f * kotlin.math.sin(phase * .38).toFloat(),
                h * .235f + scale * 2f * kotlin.math.sin(phase * .59).toFloat())
        }
        if (night) {
            listOf(.067f to .14f, .15f to .30f, .24f to .11f, .35f to .25f, .43f to .10f, .52f to .36f, .77f to .15f, .87f to .32f, .94f to .09f).forEachIndexed { index, (x, y) ->
                val alpha = if (!animate) .78f else .63f + .23f * kotlin.math.sin(phase * 1.20 + index * 1.61).toFloat()
                drawCircle(scene[4].copy(alpha = alpha), 1.15f * scale, Offset(x * w, y * h))
            }
            val moon = androidx.compose.ui.graphics.Path().apply {
                moveTo(center.x + 8f * scale, center.y - 17f * scale)
                cubicTo(center.x - 15f * scale, center.y - 20f * scale, center.x - 23f * scale, center.y + 20f * scale, center.x + 17f * scale, center.y + 11f * scale)
                cubicTo(center.x + 1f * scale, center.y + 10f * scale, center.x - 1f * scale, center.y - 7f * scale, center.x + 8f * scale, center.y - 17f * scale)
                close()
            }
            drawPath(moon, scene[4])
        } else {
            drawCircle(scene[4].copy(alpha = .14f), 29f * scale, center)
            drawCircle(scene[4], 17f * scale, center)
            val birds = androidx.compose.ui.graphics.Path().apply {
                listOf(.106f to .26f, .272f to .364f).forEachIndexed { i, (x, y) ->
                    val drift = if (!animate) 0f else .031f * kotlin.math.sin(phase * .52 + i * .8).toFloat()
                    val lift = if (!animate) 0f else .015f * kotlin.math.sin(phase * .77 + i).toFloat()
                    val wing = .056f + (if (!animate) 0f else .016f * kotlin.math.sin(phase * 3.2 + i).toFloat())
                    val cx = w * (x + drift)
                    val cy = h * (y + lift)
                    moveTo(cx - .055f * w, cy)
                    quadraticBezierTo(cx - .028f * w, cy - wing * h, cx, cy)
                    quadraticBezierTo(cx + .028f * w, cy - wing * h, cx + .055f * w, cy)
                }
            }
            drawPath(birds, scene[3].copy(alpha=.7f), style=androidx.compose.ui.graphics.drawscope.Stroke(width=1.4f*scale, cap=androidx.compose.ui.graphics.StrokeCap.Round))
            drawLine(Color.White.copy(alpha=.26f), Offset(w*.76f,h*.38f),Offset(w*.92f,h*.38f),3f*scale,androidx.compose.ui.graphics.StrokeCap.Round)
            drawLine(Color.White.copy(alpha=.26f), Offset(w*.80f,h*.42f),Offset(w*.96f,h*.42f),3f*scale,androidx.compose.ui.graphics.StrokeCap.Round)
        }
        val hills = androidx.compose.ui.graphics.Path().apply {
            moveTo(0f,h*.795f); quadraticBezierTo(w*.13f,h*.50f,w*.283f,h*.697f)
            quadraticBezierTo(w*.43f,h*.88f,w*.583f,h*.659f)
            quadraticBezierTo(w*.78f,h*.49f,w,h*.674f)
            lineTo(w,h); lineTo(0f,h); close()
        }
        drawPath(hills,scene[2])
        val land = androidx.compose.ui.graphics.Path().apply {
            moveTo(0f,h*.879f); quadraticBezierTo(w*.18f,h*.67f,w*.347f,h*.833f)
            quadraticBezierTo(w*.51f,h*.98f,w*.678f,h*.795f)
            quadraticBezierTo(w*.84f,h*.65f,w,h*.818f)
            lineTo(w,h); lineTo(0f,h); close()
        }
        drawPath(land,scene[3])
        when(theme){
            "ocean"->{
                drawRect(scene[2],topLeft=Offset(0f,h*.63f),size=androidx.compose.ui.geometry.Size(w,h*.37f))
                repeat(5){i->
                    val y=h*(.68f+i*.07f)
                    val wave=androidx.compose.ui.graphics.Path().apply{moveTo(0f,y);repeat(4){j->quadraticBezierTo(w*(j+.5f)/4,y-h*.04f,w*(j+1)/4,y)}}
                    drawPath(wave,if(i%2==0)scene[4].copy(alpha=.55f) else scene[3],style=androidx.compose.ui.graphics.drawscope.Stroke(width=2f*scale))
                }
            }
            "city"->{
                val heights=listOf(32,55,42,72,48,64,35,56,42,68,37,48)
                drawRect(scene[3],topLeft=Offset(0f,h*.8f),size=androidx.compose.ui.geometry.Size(w,h*.2f))
                heights.forEachIndexed{i,v->
                    val bh=v*h/132f;val left=w*(i+.08f)/12;val top=h*.833f-bh
                    drawRect(scene[if(i%2==0)2 else 3],Offset(left,top),androidx.compose.ui.geometry.Size(w*.069f,bh))
                    repeat(v/12){j->drawRect(scene[4].copy(alpha=.65f),Offset(left+w*.018f,top+h*(.045f+j*.09f)),androidx.compose.ui.geometry.Size(w*.008f,h*.038f))}
                }
            }
            "forest"->listOf(.067f,.145f,.258f,.797f,.90f,.97f).forEachIndexed{i,x->
                val top=h*(.51f+(i%3)*.07f)
                val tree=androidx.compose.ui.graphics.Path().apply{moveTo(w*x,top);lineTo(w*x-w*.055f,h*.8f);lineTo(w*x-w*.023f,h*.8f);lineTo(w*x-w*.07f,h*.96f);lineTo(w*x+w*.07f,h*.96f);lineTo(w*x+w*.023f,h*.8f);lineTo(w*x+w*.055f,h*.8f);close()}
                drawPath(tree,scene[3])
            }
        }
    }
    }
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
    "outgoing" -> connectionPendingName(kind)
    "connected" -> connectionAcceptedName(kind)
    else -> "Not connected"
}

@Composable
private fun AnuxeveActionRows(state: String, kind: String?, busy: Boolean, onAction: (String) -> Unit) {
    Text(anuxeveLabel(state, kind), color = MirrorArt.TextSoft, fontSize = 12.sp)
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
                pair = value
                readError = if (value == null) "This connection is unavailable." else null
            },
            { readError = "Could not refresh the connection." },
        )
    }
    LaunchedEffect(bound, owner, peer, epoch, retry, pending, lifecycle) {
        if (pending != null || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED) return@LaunchedEffect
        bound.connectionRefreshes().takeWhile { current() }.collect {
            refresh()
            kotlinx.coroutines.delay(1500)
        }
    }
    fun submit(action: String, revision: Long) {
        if (!current() || pending != null || readError != null || pair?.revision != revision) return
        pending = action
        actionError = null
        scope.launch {
            try {
                val result = bound.anuxeveChange(peer, action, revision)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (current()) result.fold(
                    { pair = it },
                    { failure ->
                        val observed = bound.anuxevePair(peer).getOrNull()
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if (current() && observed != null &&
                            app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(observed, action, revision)) {
                            pair = observed
                            actionError = null
                        } else if (current()) {
                            actionError = connectionActionMessage(failure)
                                ?: "The change wasn’t confirmed. Review the current connection before trying again."
                            readError = "Checking connection…"
                        }
                    },
                )
            } finally { if (current()) pending = null }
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
                val changed = bound.setAnuxeveAutoAcceptRule(peer, signal, revision).getOrNull()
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
                    val currentRule = observed?.autoAcceptRule
                    if (currentRule != null && currentRule.signal == signal &&
                        currentRule.revision >= revision) reviewedRulePair = null
                    else actionError = "Auto-accept wasn’t confirmed. Check the current rule before retrying."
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
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            MirrorLucideIcon(if (state == "connected") "LCheck" else "LSparkles", tint = BotanicalChrome.accent, modifier = Modifier.size(20.dp))
            Text(if (state == null || state == "none") "Connect" else anuxeveLabel(state, value?.signalKind),
                color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.Bold)
        }
        Text(when (state) {
            "none" -> "Send a connection request. They decide whether to accept."
            "incoming" -> "This person sent you a ${connectionSignalName(value?.signalKind)}."
            "outgoing" -> "Your request is waiting for a response."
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
                    ) { Text(if (pending == action) "Saving…" else label) }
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
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.viewerId == owner
    suspend fun refresh(cursor: String) {
        if (!current()) return
        val result = bound.anuxeveConnections(cursor)
        val growth = bound.anuxeveTree()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!current() || after != cursor) return
        page = result.getOrNull(); tree = growth.getOrNull()
        error = result.exceptionOrNull()?.message ?: growth.exceptionOrNull()?.message
    }
    LaunchedEffect(bound,owner,epoch,after) {
        page = null
        while (true) {
            if (!busy) refresh(after)
            kotlinx.coroutines.delay(15_000)
        }
    }
    if (!current() || (page == null && tree == null && error == null)) return
    Column(modifier.fillMaxWidth().padding(vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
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
                                        val result=bound.anuxeveChange(entry.peerId,action,entry.revision)
                                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                        if (!current()) return@launch
                                        refresh(after)
                                        result.exceptionOrNull()?.let { error=it.message ?: "Connection changed" }
                                    } finally { if(current()) busy=false }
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
