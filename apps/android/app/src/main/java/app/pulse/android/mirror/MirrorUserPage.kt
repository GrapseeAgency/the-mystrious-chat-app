package app.pulse.android.mirror

import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.background
import app.pulse.feature.settings.ProtectedProfileCover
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
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import coil.compose.AsyncImage
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.UserProfile
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/**
 * R72 - the web #/user/:id route page (user-route-page.tsx) as a native
 * sub-page: palette cover (photo when set), 96dp avatar (photo/initials),
 * presence pill, name + registered badge, tap-to-copy handle chip, status
 * glyph + text, about, real activity stamps, SHARED GROUPS computed from
 * the live conversations cache, Continue-direct-chat dedupe, Message action
 * (createDm), copy account ID, block/unblock + report panel. Every value
 * rides the real repository - zero mocks.
 */

/** "Active 5m ago" - web activeAgoLabel verbatim (refreshes while open). */
private fun userActiveAgoLabel(iso: String, now: Long): String {
    val t = runCatching { Instant.parse(iso).toEpochMilli() }.getOrNull() ?: return "Active a while ago"
    val seconds = ((now - t) / 1000).coerceAtLeast(0)
    return when {
        seconds < 60 -> "Active just now"
        seconds < 3_600 -> "Active ${seconds / 60}m ago"
        seconds < 86_400 -> "Active ${seconds / 3_600}h ago"
        seconds < 7 * 86_400 -> "Active ${seconds / 86_400}d ago"
        else -> "Active " + DateTimeFormatter.ofPattern("MMM d")
            .withZone(ZoneId.systemDefault()).format(Instant.ofEpochMilli(t))
    }
}

@Composable
internal fun MirrorUserPage(
    userId: String,
    viewerId: String,
    repository: PulseRepository,
    presence: Set<String>,
    onDismiss: () -> Unit,
    onOpenConversation: (String) -> Unit,
) {
    val ownerEpoch = repository.attachmentSessionKey()
    val headerAudio = remember(repository, viewerId, userId, ownerEpoch) { ProfileHeaderAudio() }
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    val presentedUser by rememberUpdatedState(userId)
    val dismissProfile by rememberUpdatedState(onDismiss)
    val reviewedProfile=remember(repository,viewerId,userId,ownerEpoch){repository.boundProfilePresentation()}
    fun ownsProfile()=presentedUser==userId&&ownerEpoch!=null&&reviewedProfile!=null&&reviewedProfile.attachmentSessionKey()==ownerEpoch&&
        repository.attachmentSessionKey()==ownerEpoch&&reviewedProfile.viewerId==viewerId
    fun foregroundProfile()=ownsProfile()&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    var blockKnown by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var profile by remember(repository, userId, ownerEpoch) { mutableStateOf<UserProfile?>(null) }
    var profileUntil by remember(repository,userId,ownerEpoch){mutableStateOf(0L)}
    var worldScene by remember(repository, userId, ownerEpoch) { mutableStateOf("classic") }
    var worldAtmosphere by remember(repository, userId, ownerEpoch) { mutableStateOf("natural") }
    var coverStyle by remember(repository, userId, ownerEpoch) {
        mutableStateOf<app.pulse.protocol.AnuxeveProfileExpression?>(null)
    }
    var loadFailed by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var loadRetry by remember(repository, userId, ownerEpoch) { mutableStateOf(0) }
    var presenceFresh by remember(repository,userId,ownerEpoch) { mutableStateOf(false) }
    var blocked by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reviewedBlockedAt by remember(repository, userId, ownerEpoch) { mutableStateOf<String?>(null) }
    var blockBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var blockArmed by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportOpen by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportReason by remember(repository, userId, ownerEpoch) { mutableStateOf<String?>(null) }
    var reportDetails by remember(repository, userId, ownerEpoch) { mutableStateOf("") }
    var reportBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportDone by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var dmBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var handleCopied by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var nowTick by remember(repository, userId, ownerEpoch) { mutableStateOf(System.currentTimeMillis()) }
    val context = LocalContext.current

    // the web refreshes the relative stamps every 30s while the page is open
    LaunchedEffect(userId) {
        while (true) {
            nowTick = System.currentTimeMillis()
            delay(30_000)
        }
    }
    fun retireProfile(){
        profile=null;profileUntil=0L;presenceFresh=false
    }
    fun adoptProfile(fresh:UserProfile?,began:Long){
        val deadline=began+30_000L
        profile=fresh?.takeIf{it.id==userId&&!blocked&&foregroundProfile()&&deadline>android.os.SystemClock.elapsedRealtime()}
        profileUntil=if(profile==null)0L else deadline
        presenceFresh=profile!=null
        loadFailed=profile==null
    }
    LaunchedEffect(profileUntil){
        val deadline=profileUntil
        if(deadline==0L)return@LaunchedEffect
        delay((deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if(profileUntil==deadline){retireProfile();loadFailed=true}
    }
    LaunchedEffect(reviewedProfile, userId, ownerEpoch, loadRetry,lifecycle) {
        val owned = reviewedProfile ?: return@LaunchedEffect
        if(!ownsProfile())return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            presenceFresh=false
            try{
                loadFailed = false
                val began=android.os.SystemClock.elapsedRealtime()
                val user = owned.userProfile(userId).getOrNull()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!foregroundProfile()) return@repeatOnLifecycle
                adoptProfile(user,began)
                blockBusy = true
                try {
                    val result = owned.blockSnapshot(userId)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!foregroundProfile()) return@repeatOnLifecycle
                    result.onSuccess {
                        blocked = it.first
                        reviewedBlockedAt = it.second
                        blockKnown = true
                        if (blocked) {
                            retireProfile()
                            loadFailed=true
                        }else{adoptProfile(user,began)}
                    }
                } finally {
                    if (ownsProfile()) blockBusy = false
                }
                presenceFresh=profile!=null
                while (foregroundProfile()) {
                    delay(15_000)
                    if (blockBusy) continue
                    if(userId!=viewerId){
                        val state=owned.blockSnapshot(userId).getOrNull()
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if(!foregroundProfile())return@repeatOnLifecycle
                        if(blockBusy)continue
                        if(state==null){blockKnown=false;reviewedBlockedAt=null;continue}
                        blockKnown=true;reviewedBlockedAt=state.second;blocked=state.first
                        if(blocked){retireProfile();loadFailed=true;continue}
                    }
                    val began=android.os.SystemClock.elapsedRealtime()
                    val fresh=owned.userProfile(userId).getOrNull()
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if(!foregroundProfile())return@repeatOnLifecycle
                    if(blockBusy)continue
                    adoptProfile(fresh,began)
                }
            }finally{presenceFresh=false}
        }
    }

    fun changeBlock(desired: Boolean?) {
        if (blockBusy) return
        val owned=reviewedProfile ?: return
        if(!foregroundProfile())return
        blockBusy = true; blockArmed = false
        actionScope.launch {
            try {
                if(!foregroundProfile())return@launch
                val timestamp = reviewedBlockedAt
                val confirmed = if (desired == null || desired == false && timestamp == null) {
                    val snapshot = owned.blockSnapshot(userId).getOrThrow()
                    if (!foregroundProfile()) return@launch
                    reviewedBlockedAt = snapshot.second
                    if (desired == false && snapshot.first) {
                        throw IllegalStateException("The block was refreshed. Review it before unblocking.")
                    }
                    snapshot.first
                } else {
                    (if (desired) owned.block(userId) else owned.unblockReviewed(userId, requireNotNull(timestamp))).getOrThrow()
                    reviewedBlockedAt = null
                    desired
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!foregroundProfile()) return@launch
                blocked = confirmed; blockKnown = true
                if (confirmed) {
                    retireProfile()
                    loadFailed=true
                } else if (desired==false) {
                    val began=android.os.SystemClock.elapsedRealtime()
                    val fresh=owned.userProfile(userId).getOrNull()
                    if(foregroundProfile())adoptProfile(fresh,began)
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (ownsProfile()) android.widget.Toast.makeText(context,
                    "Block status was not confirmed. Please retry.", android.widget.Toast.LENGTH_LONG).show()
            } finally {
                if (ownsProfile()) blockBusy = false
            }
        }
    }

    LaunchedEffect(reviewedProfile,ownerEpoch,userId){
        if(reviewedProfile==null)return@LaunchedEffect
        while(ownsProfile())delay(250L)
        if(presentedUser==userId)dismissProfile()
    }
    LaunchedEffect(phase){
        if(phase!=Lifecycle.State.RESUMED){blockArmed=false;retireProfile()}
    }
    val user=profile.takeIf{foregroundProfile()&&profileUntil>android.os.SystemClock.elapsedRealtime()}
    val roomBinder=reviewedProfile
    var profileRooms by remember(roomBinder,userId){mutableStateOf<List<Conversation>?>(null)}
    var roomDeadline by remember(roomBinder,userId){mutableStateOf(0L)}
    var roomError by remember(roomBinder,userId){mutableStateOf<String?>(null)}
    fun canUseRooms()=foregroundProfile()&&viewerId!=userId&&profile?.id==userId&&
        profileUntil>android.os.SystemClock.elapsedRealtime()&&blockKnown&&!blocked&&!blockBusy
    LaunchedEffect(roomBinder,user?.id,blockKnown,blocked,blockBusy,phase){
        val owned=roomBinder ?: return@LaunchedEffect
        if(!canUseRooms()){profileRooms=null;roomDeadline=0L;roomError=null;return@LaunchedEffect}
        while(canUseRooms()){
            val started=android.os.SystemClock.elapsedRealtime()
            val result=owned.profileRooms(userId)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if(!canUseRooms())return@LaunchedEffect
            val deadline=started+25_000L
            profileRooms=result.getOrNull()?.takeIf{deadline>android.os.SystemClock.elapsedRealtime()}
            roomDeadline=if(profileRooms==null)0L else deadline
            roomError=if(profileRooms==null)"Shared rooms couldn’t be confirmed." else null
            delay((started + 15_000L - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(1_000L))
        }
    }
    LaunchedEffect(roomDeadline){
        val deadline=roomDeadline
        if(deadline==0L)return@LaunchedEffect
        delay((deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if(roomDeadline==deadline){profileRooms=null;roomDeadline=0L}
    }
    val freshRooms=profileRooms.takeIf{canUseRooms()&&roomDeadline>android.os.SystemClock.elapsedRealtime()}
    fun openReviewedRoom(room:Conversation){
        val owned=roomBinder ?: return
        if(dmBusy||!canUseRooms()||roomDeadline<=android.os.SystemClock.elapsedRealtime()||
           profileRooms?.none{it.id==room.id}!=false)return
        dmBusy=true;roomError=null
        actionScope.launch{
            try{
                val reviewed=owned.confirmProfileRoom(userId,room.id,room.isGroupish)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(canUseRooms())reviewed.fold(onSuccess={onOpenConversation(it.id)},onFailure={
                    profileRooms=null;roomDeadline=0L;roomError="This room couldn’t be confirmed as shared."
                })
            }finally{dmBusy=false}
        }
    }
    val presenceVisible=phase.isAtLeast(Lifecycle.State.RESUMED)&&presenceFresh
    val online=presenceVisible&&user?.lastSeenIso!=null&&presence.contains(userId)&&
        !setOf("away","offline").contains(user?.availability)
    // groups where BOTH the viewer and this person are members (real overlap)
    val sharedGroups = freshRooms.orEmpty().filter { it.isGroupish }.take(6)
    val existingDm = freshRooms?.firstOrNull { !it.isGroupish }
    BindFullProfileNativeAccess(repository, viewerId, userId, FullProfileEntry.Visitor) {
        foregroundProfile() && profile?.id == userId && android.os.SystemClock.elapsedRealtime() < profileUntil &&
            (viewerId == userId || blockKnown) && !blocked && !blockBusy && !blockArmed && !reportOpen
    }
    val isSelf = userId == viewerId

    val profileAccent = BotanicalChrome.accent
    val inkOnAccent = app.pulse.ui.pulseInkOnAccent(profileAccent)
    val secondaryInk = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    Box(Modifier.fillMaxSize().then(botanicalSurface(
        app.pulse.ui.LocalPulseUiTheme.current,
        Modifier.background(app.pulse.ui.seasonalModalBase(MirrorArt.Bg)),
    ))) {
        Box(Modifier.fillMaxSize().shellDestinationViewport(dockFootprint = null).nativePhoneStage()) {
        when {
            // not found - web UserX state
            loadFailed -> {
                Column(
                    Modifier.fillMaxSize().verticalScroll(rememberScrollState())
                        .padding(authoredChromeDp(32f)),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Box(
                        Modifier.size(64.dp).clip(RoundedCornerShape(24.dp))
                            .background(Color(0x1AF43F5E)),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LUserRoundMinus", tint = MirrorArt.Red, modifier = Modifier.size(32.dp))
                    }
                    Spacer(Modifier.height(12.dp))
                    Text("Profile unavailable", color = MirrorArt.Text, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                    Text(
                        if (blockKnown && blocked) "You blocked this account." else "Profile access could not be confirmed.",
                        color = secondaryInk, fontSize = 12.sp, textAlign = TextAlign.Center,
                        modifier = Modifier.padding(top = 4.dp),
                    )
                    Spacer(Modifier.height(16.dp))
                    if (blockKnown && blocked) {
                        androidx.compose.material3.TextButton(onClick = { changeBlock(false) }, enabled = !blockBusy) {
                            Text("Unblock")
                        }
                    } else {
                        androidx.compose.material3.TextButton(onClick={loadRetry++},enabled=!blockBusy) {
                            Text("Retry")
                        }
                    }
                    MirrorUserBackButton(onDismiss)
                }
            }
            user == null -> {
                // loading skeleton - web skeleton shape
                Column(Modifier.fillMaxSize()) {
                    Box(Modifier.fillMaxWidth().height(176.dp).background(BotanicalChrome.field))
                    Column(Modifier.padding(horizontal = 16.dp)) {
                        Spacer(Modifier.height(12.dp))
                        Box(Modifier.size(96.dp).clip(CircleShape).background(BotanicalChrome.field))
                        Spacer(Modifier.height(16.dp))
                        Box(Modifier.fillMaxWidth(0.4f).height(22.dp).clip(RoundedCornerShape(8.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(10.dp))
                        Box(Modifier.fillMaxWidth(0.6f).height(32.dp).clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(22.dp))
                        Box(Modifier.fillMaxWidth().height(96.dp).clip(RoundedCornerShape(24.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(14.dp))
                        Box(Modifier.fillMaxWidth().height(80.dp).clip(RoundedCornerShape(24.dp)).background(BotanicalChrome.field))
                    }
                }
            }
            else -> {
                val firstName = user.name.trim().split(" ").firstOrNull() ?: user.name
                val scroll = rememberScrollState()
                val parallax = coverStyle?.layout == "immersive" && !app.pulse.ui.LocalPulseReducedMotion.current
                Column(Modifier.fillMaxSize().verticalScroll(scroll)) {
                    // cover: photo over the palette gradient (web h-44)
                    Box(Modifier.fillMaxWidth().height(when(coverStyle?.layout) {
                        "immersive" -> authoredChromeDp(214f); "dynamic" -> authoredChromeDp(190f)
                        else -> authoredChromeDp(176f)
                    }).clipToBounds()) {
                        Box(Modifier.fillMaxSize().background(MirrorArt.avatarBrush(user.color, false, user.id))
                            .graphicsLayer {
                                if (parallax) {
                                    scaleX = 1.09f; scaleY = 1.09f
                                    translationY = (scroll.value * .14f).coerceIn(0f, 8.dp.toPx())
                                }
                            }) {
                            val coverIso = user.coverImage
                            if (!coverIso.isNullOrBlank()) {
                                ProtectedProfileCover(repository, user.id, coverIso, "Cover picture of ${user.name}")
                            } else if (coverStyle?.layout in setOf("dynamic", "immersive")) {
                                AnuxeveProfileScene(worldScene,
                                    interactive = coverStyle?.layout == "immersive" && worldScene != "classic",
                                    atmosphere = worldAtmosphere)
                            }
                        }
                        val moodTint = profileMoodTint(coverStyle?.mood)
                        if (moodTint != Color.Transparent) Box(Modifier.fillMaxSize().background(
                            androidx.compose.ui.graphics.Brush.verticalGradient(listOf(moodTint.copy(alpha = .16f), Color.Transparent)),
                        ))
                    }
                    val profileVerification = currentProfileVerification(repository, user.id)
                    Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
                        // avatar overlapping the cover + presence pill
                        Row(
                            Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.Bottom,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            Box(Modifier.offset(y = (-48).dp).size(96.dp)) {
                                MirrorAvatar(
                                    name = user.name,
                                    color = user.color,
                                    isGroup = false,
                                    groupId = user.id,
                                    online = online,
                                    showPresence = true,
                                    sizeDp = 96,
                                    cornerDp = 48,
                                    photo = user.avatar,
                                    avatarSubject = user.id,
                                    modifier = Modifier.fillMaxSize(),
                                )
                                ProfileAvatarAura(coverStyle, Modifier.fillMaxSize())
                                ProfileVerificationRim(profileVerification, Modifier.fillMaxSize())
                            }
                            Row(
                                Modifier.weight(1f).clip(RoundedCornerShape(16.dp))
                                    .background(BotanicalChrome.field).padding(horizontal = 12.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                Box(
                                    Modifier.size(8.dp).clip(CircleShape)
                                        .background(if (online && user.availability != "offline") MirrorArt.PresenceOnline else MirrorArt.PresenceOffline),
                                )
                                Text(
                                    text = run {
                                        val seenIso = user.lastSeenIso
                                        when {
                                            !presenceVisible -> "Status unavailable"
                                            user.availability == "offline" -> "Offline"
                                            seenIso != null && user.availability == "dnd" -> "Do not disturb"
                                            seenIso != null && user.availability == "away" -> "Away"
                                            online && user.availability != "offline" -> "Online now"
                                            !seenIso.isNullOrBlank() -> userActiveAgoLabel(seenIso, nowTick)
                                            else -> "Last seen hidden"
                                        }
                                    },
                                    color = secondaryInk, fontSize = 11.sp, fontWeight = FontWeight.Bold,
                                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                                )
                            }
                        }
                        Spacer(Modifier.height(12.dp))
                        // name + registered badge
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(
                                user.name,
                                color = MirrorArt.Text, fontSize = 24.sp, fontWeight = FontWeight.Bold,
                                maxLines = 1, overflow = TextOverflow.Ellipsis,
                                modifier = Modifier.widthIn(max = 260.dp),
                            )
                            ProfileVerifiedNameMark(profileVerification)
                        }
                        Spacer(Modifier.height(8.dp))
                        // handle chip - tap to copy (web copyHandle)
                        if (!user.handle.isNullOrBlank()) {
                            Row(
                                Modifier.clip(RoundedCornerShape(50)).background(BotanicalChrome.field)
                                    .clickable {
                                        handleCopied = true
                                        mirrorCopyText(context, "@${user.handle}", "@${user.handle} copied")
                                    }
                                    .padding(horizontal = 12.dp, vertical = 6.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                if (handleCopied) {
                                    MirrorLucideIcon("LCheck", tint = profileAccent, modifier = Modifier.size(14.dp))
                                    Text("Copied", color = profileAccent, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                } else {
                                    PremiumProfileHandle(text="@${user.handle}",color=profileAccent,size=12.sp,weight=FontWeight.Bold,enabled=coverStyle?.nameMotion==true)
                                    MirrorLucideIcon("LCopy", tint = profileAccent, modifier = Modifier.size(12.dp))
                                }
                            }
                        } else {
                            Text("No handle yet", color = secondaryInk, fontSize = 11.sp, fontWeight = FontWeight.Medium)
                        }
                        if (!isSelf && blockKnown && !blocked) {
                            AnuxevePeerControl(repository, viewerId, userId)
                        }
                        if (blockKnown && !blocked) headerAudio.Bar(Modifier.padding(top = 9.dp))
                        // status glyph + text
                        if (!user.statusEmoji.isNullOrBlank() || !user.statusText.isNullOrBlank()) {
                            val effect = coverStyle?.statusMotion.takeIf { blockKnown && !blocked }
                            Row(
                                Modifier.padding(top = 12.dp)
                                    .then(profileStatusMotion(effect, profileAccent, userId, user.statusEmoji, user.statusText))
                                    .padding(bottom = 3.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                mirrorStatusGlyphName(user.statusEmoji)?.let { glyph ->
                                    MirrorLucideIcon(glyph, tint = profileAccent, modifier = Modifier.size(16.dp))
                                }
                                val statusValue = user.statusText
                                if (!statusValue.isNullOrBlank()) {
                                    Text(statusValue, color = MirrorArt.TextSoft, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                        // about
                        val bio = user.about?.trim()?.takeIf { it.isNotBlank() }
                        ProfileBioText(bio ?: "No bio yet", coverStyle?.bioStyle.takeIf { bio != null },
                            secondaryInk, profileAccent, modifier = Modifier.padding(top = 6.dp), size = 13.sp,
                            typeface = coverStyle?.bioFont.takeIf { bio != null },
                            useGradient = coverStyle?.bioGradient.takeIf { bio != null },
                            animate = coverStyle?.bioAnimated.takeIf { bio != null })
                        if (!isSelf && blockKnown && !blocked) {
                            // Keep the signed audio controls with the profile introduction.
                            AnuxeveWorldPanel(repository,viewerId,userId,onScene={worldScene=it},onAtmosphere={worldAtmosphere=it},headerAudio=headerAudio)
                            NativeProfileSoundtrackPanel(repository, viewerId, userId, headerAudio)
                        }
                        Spacer(Modifier.height(16.dp))
                        // activity stamps
                        Column(
                            Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp))
                                .background(BotanicalChrome.field).padding(6.dp),
                        ) {
                            MirrorUserStampRow("LCalendarDays", "Member since", memberSinceLabel(user))
                            Box(Modifier.padding(horizontal = 12.dp).height(1.dp).fillMaxWidth().background(MirrorArt.Hairline))
                            val seenIso2 = user.lastSeenIso
                            MirrorUserStampRow(
                                "LWaves", "Last seen",
                                when {
                                    !presenceVisible -> "Unavailable"
                                    online -> "Online now"
                                    !seenIso2.isNullOrBlank() -> userActiveAgoLabel(seenIso2, nowTick)
                                    else -> "Hidden"
                                },
                            )
                        }
                        Spacer(Modifier.height(12.dp))
                        // shared groups (real membership overlap)
                        if(!isSelf) Column(
                            Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp))
                                .background(BotanicalChrome.field).padding(6.dp),
                        ) {
                            Text(
                                "SHARED GROUPS",
                                color = secondaryInk, fontSize = 10.sp, fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 8.dp),
                            )
                            if (sharedGroups.isEmpty()) {
                                Text(
                                    roomError ?: if(freshRooms==null)"Checking shared groups…" else "No shared groups yet.",
                                    color = secondaryInk, fontSize = 12.sp,
                                    modifier = Modifier.padding(horizontal = 10.dp).padding(bottom = 10.dp),
                                )
                            } else {
                                for (room in sharedGroups) {
                                    Row(
                                        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp))
                                            .clickable(enabled=!dmBusy) { openReviewedRoom(room) }
                                            .padding(horizontal = 8.dp, vertical = 6.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                                    ) {
                                        MirrorAvatar(
                                            name = room.title,
                                            color = room.accentColor,
                                            isGroup = true,
                                            groupId = room.id,
                                            online = false,
                                            showPresence = false,
                                            sizeDp = 36,
                                            cornerDp = 18,
                                            photo = room.avatar,
                                        )
                                        Column(Modifier.weight(1f)) {
                                            Text(room.title, color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                            val n = room.members.size
                                            Text("$n ${if (n == 1) "member" else "members"}", color = secondaryInk, fontSize = 11.sp)
                                        }
                                        MirrorLucideIcon("LChevronRight", tint = secondaryInk, modifier = Modifier.size(16.dp))
                                    }
                                }
                            }
                            if (existingDm != null) {
                                Box(Modifier.padding(horizontal = 10.dp).height(1.dp).fillMaxWidth().background(MirrorArt.Hairline))
                                Row(
                                    Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp))
                                        .clickable(enabled=!dmBusy) { openReviewedRoom(existingDm) }
                                        .padding(horizontal = 8.dp, vertical = 6.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                                ) {
                                    Box(
                                        Modifier.size(36.dp).clip(CircleShape).background(profileAccent.copy(alpha = 0.15f)),
                                        contentAlignment = Alignment.Center,
                                    ) {
                                        MirrorLucideIcon("LMessageCircle", tint = profileAccent, modifier = Modifier.size(16.dp))
                                    }
                                    Text("Continue direct chat", color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                                    MirrorLucideIcon("LChevronRight", tint = secondaryInk, modifier = Modifier.size(16.dp))
                                }
                            }
                        }
                        Spacer(Modifier.height(16.dp))
                        // actions: Message + copy ID (web actions row)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(
                                Modifier.weight(1f).height(48.dp).clip(RoundedCornerShape(16.dp))
                                    .background(if (dmBusy || isSelf) BotanicalChrome.field else profileAccent)
                                    .clickable(enabled = !isSelf && !dmBusy && canUseRooms()) {
                                        val owned=roomBinder ?: return@clickable
                                        if(!canUseRooms())return@clickable
                                        if(existingDm!=null){openReviewedRoom(existingDm);return@clickable}
                                        dmBusy=true
                                        actionScope.launch {
                                            try {
                                                val target=owned.openProfileDm(userId,::canUseRooms).getOrThrow()
                                                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                                if(canUseRooms())onOpenConversation(target.id)
                                            }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
                                            catch(error:Exception){
                                                if(canUseRooms())android.widget.Toast.makeText(context,
                                                    error.message ?: "Could not open chat",android.widget.Toast.LENGTH_LONG).show()
                                            }finally{dmBusy=false}
                                        }
                                    }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                val messageInk = if (dmBusy || isSelf) secondaryInk else inkOnAccent
                                MirrorLucideIcon("LMessageCircle", tint = messageInk, modifier = Modifier.size(16.dp))
                                Text(if (dmBusy) "Opening chat…" else "Message $firstName",
                                    color = messageInk, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                            }
                            Box(
                                Modifier.size(48.dp).clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field)
                                    .clickable(onClickLabel = "Copy account ID") {
                                        mirrorCopyText(context, user.id, "Account ID copied")
                                    },
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon("LCopy", tint = MirrorArt.TextSoft, modifier = Modifier.size(16.dp))
                            }
                        }
                        if (!isSelf && blockKnown && !blocked) {
                            AnuxeveMembershipPanel(repository,viewerId,userId)
                            AnuxeveTrophyShelf(repository, userId)
                            NativePriorityContactControl(repository, viewerId, userId)
                            NativeVoiceBioPanel(repository, viewerId, userId)
                            NativeActivityPresencePanel(repository,viewerId,userId)
                            AnuxeveExpressionPanel(repository,viewerId,userId,onStyle={coverStyle=it})
                        }
                        // block / unblock + report (web danger rows)
                        if (!isSelf) {
                            val blockLabel = if (blockBusy) "Checking…" else if (!blockKnown) "Retry block status" else if (blocked) "Unblock $firstName" else "Block $firstName"
                            Row(
                                Modifier.fillMaxWidth().padding(top = 8.dp).heightIn(min = 48.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .border(1.dp, Color(0x40F43F5E), RoundedCornerShape(16.dp))
                                    .background(Color(0x0FF43F5E))
                                    .clickable(enabled = !blockBusy) {
                                        if (!blockKnown) changeBlock(null)
                                        else if (blocked || blockArmed) changeBlock(!blocked)
                                        else blockArmed = true
                                    }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                MirrorLucideIcon("LBan", tint = MirrorArt.Red, modifier = Modifier.size(16.dp))
                                Text(
                                    if (blockArmed && !blocked) "Tap again to block" else blockLabel,
                                    color = MirrorArt.Red, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                                )
                            }
                            Row(
                                Modifier.fillMaxWidth().padding(top = 8.dp).heightIn(min = 48.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .border(1.dp, BotanicalChrome.border, RoundedCornerShape(16.dp))
                                    .background(BotanicalChrome.field)
                                    .clickable(enabled = !reportBusy) { reportOpen = !reportOpen }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                MirrorLucideIcon("LFlag", tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
                                Text("Report $firstName", color = BotanicalChrome.accent, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                            if (reportOpen) {
                                Column(
                                    Modifier.fillMaxWidth().padding(top = 8.dp)
                                        .clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field).padding(10.dp),
                                ) {
                                    if (reportDone) {
                                        Text("Report sent. Thank you for keeping Pulse safe.", color = BotanicalChrome.muted, fontSize = 12.sp)
                                    } else {
                                        val canSubmitReport = reportReason != null && !reportBusy
                                        val accent = BotanicalChrome.accent
                                        val actionInk = app.pulse.ui.pulseInkOnAccent(accent)
                                        Text(
                                            "Why are you reporting $firstName?",
                                            color = BotanicalChrome.text, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                                        )
                                        Spacer(Modifier.height(6.dp))
                                        // web ReportPanel REASONS verbatim
                                        for (reason in listOf(
                                            "spam" to "Spam",
                                            "harassment" to "Harassment or bullying",
                                            "impersonation" to "Impersonation",
                                            "inappropriate" to "Inappropriate content",
                                            "scam" to "Scam or fraud",
                                            "other" to "Something else",
                                        )) {
                                            val active = reportReason == reason.first
                                            Row(
                                                Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp))
                                                    .background(if (active) BotanicalChrome.accent.copy(alpha = 0.15f) else Color.Transparent)
                                                    .selectable(selected = active, enabled = !reportBusy, role = androidx.compose.ui.semantics.Role.RadioButton) { reportReason = reason.first }
                                                    .padding(horizontal = 8.dp, vertical = 6.dp),
                                                verticalAlignment = Alignment.CenterVertically,
                                            ) {
                                                Text(reason.second, color = if (active) accent else BotanicalChrome.text, fontSize = 12.sp, fontWeight = if (active) FontWeight.Bold else FontWeight.Medium)
                                            }
                                        }
                                        androidx.compose.foundation.text.BasicTextField(
                                            value = reportDetails,
                                            enabled = !reportBusy,
                                            onValueChange = { if (it.length <= 500) reportDetails = it },
                                            textStyle = androidx.compose.ui.text.TextStyle(color = BotanicalChrome.text, fontSize = 12.sp),
                                            cursorBrush = androidx.compose.ui.graphics.SolidColor(BotanicalChrome.accent),
                                            decorationBox = { inner ->
                                                Box(
                                                    Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp))
                                                        .background(BotanicalChrome.field)
                                                        .padding(horizontal = 8.dp, vertical = 8.dp),
                                                ) {
                                                    if (reportDetails.isBlank()) {
                                                        Text("Extra details (optional)", color = BotanicalChrome.muted, fontSize = 12.sp)
                                                    }
                                                    inner()
                                                }
                                            },
                                            modifier = Modifier.fillMaxWidth().padding(top = 6.dp),
                                        )
                                        Row(
                                            Modifier.fillMaxWidth().padding(top = 8.dp).heightIn(min = 48.dp)
                                                .clip(RoundedCornerShape(12.dp))
                                                .background(if (canSubmitReport) accent else BotanicalChrome.field)
                                                .clickable(enabled = canSubmitReport) {
                                                    val chosen = reportReason ?: return@clickable
                                                    val owned=reviewedProfile ?: return@clickable
                                                    if(!foregroundProfile())return@clickable
                                                    val details = reportDetails
                                                    reportBusy = true
                                                    actionScope.launch {
                                                        try {
                                                            if(!foregroundProfile())return@launch
                                                            owned.report(userId, chosen, details).getOrThrow()
                                                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                                            if(!foregroundProfile())return@launch
                                                            reportDone = true; reportOpen = true
                                                        } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                                            throw cancelled
                                                        } catch (error: Exception) {
                                                            if(foregroundProfile())android.widget.Toast.makeText(context,
                                                                "Report was not confirmed. Please retry.", android.widget.Toast.LENGTH_LONG).show()
                                                        } finally {
                                                            if(ownsProfile())reportBusy=false
                                                        }
                                                    }
                                                }
                                                .padding(horizontal = 12.dp),
                                            verticalAlignment = Alignment.CenterVertically,
                                            horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                                        ) {
                                            Text(
                                                if (reportBusy) "Sending..." else "Send report",
                                                color = if (canSubmitReport) actionInk else BotanicalChrome.muted,
                                                fontSize = 12.sp, fontWeight = FontWeight.Bold,
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        Spacer(Modifier.height(24.dp))
                    }
                }
                // floating back - glass pill over the cover
                MirrorUserBackButton(
                    onDismiss,
                    Modifier.align(Alignment.TopStart).padding(start = authoredChromeDp(12f), top = authoredChromeDp(12f)),
                )
            }
        }
        }
    }
}

@Composable
private fun MirrorUserBackButton(onDismiss: () -> Unit, modifier: Modifier = Modifier) {
    PhoneOpticalIconTarget(48f, "Back", onDismiss, modifier,
        paint = Modifier.clip(CircleShape).background(BotanicalChrome.sheet)
            .border(authoredChromeDp(1f), BotanicalChrome.border, CircleShape)) {
        MirrorLucideIcon("LChevronLeft", tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(18f)))
    }
}

@Composable
private fun MirrorUserStampRow(glyph: String, label: String, value: String) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MirrorLucideIcon(glyph, tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
        Text(label, color = MirrorArt.Dim, fontSize = 13.sp, fontWeight = FontWeight.Medium)
        Text(
            value,
            color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.Bold,
            modifier = Modifier.weight(1f),
            textAlign = androidx.compose.ui.text.style.TextAlign.End,
            maxLines = 1, overflow = TextOverflow.Ellipsis,
        )
    }
}

/** Web formatMemberSince: "MMM yyyy" from the real createdAt stamp. */
private fun memberSinceLabel(user: UserProfile): String {
    val iso = user.createdAtIso ?: return ""
    return runCatching {
        DateTimeFormatter.ofPattern("MMM yyyy").withZone(ZoneId.systemDefault())
            .format(Instant.parse(iso))
    }.getOrDefault("")
}
