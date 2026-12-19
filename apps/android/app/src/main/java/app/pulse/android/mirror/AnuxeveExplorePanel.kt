package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.clickable
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveDiscoveryPreference
import app.pulse.protocol.AnuxeveDiscoveryPage
import app.pulse.protocol.DiscoveryBoostReceipt
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import java.util.UUID
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay

private data class ExploreQuery(val scope:String,val revision:Long,val text:String,val region:String?,val after:String,val retry:Int,val proofRevision:Long?)
private val ExploreQuery.trailKey get() = copy(after = "", retry = 0)
private data class ExploreTap(val query: ExploreQuery, val peer: String, val spotlight: Boolean, val readFence: Long)
private enum class ExploreNoticeKind(val message: String) {
    Unconfirmed("Couldn’t confirm this profile. Try again."),
    Removed("This profile is no longer in these results."),
}
private data class ExploreNotice(val tap: ExploreTap, val kind: ExploreNoticeKind)
private const val PRIVACY_SAVE_UNCONFIRMED =
    "Save wasn’t confirmed. Check your last confirmed settings before trying again."

/** This label describes the signed owner snapshot, never the editable draft or an inferred save. */
private fun confirmedDiscoveryLabel(saved: AnuxeveDiscoveryPreference, supportsRegionFilter: Boolean): String =
    when (saved.visibility) {
        "region" -> "Last confirmed: Nearby · " + saved.region.orEmpty()
        "global" -> "Last confirmed: Worldwide" + if (supportsRegionFilter) {
            saved.worldwideRegion?.let { " · shared region: " + it } ?: " · no region shared"
        } else ""
        else -> "Last confirmed: Hidden"
    }

/** The two displayed directories are disjoint, using Spotlight's current lease at this instant. */
private fun AnuxeveDiscoveryPage.peopleOnSurface(spotlight: Boolean, now: Long): List<app.pulse.protocol.AnuxeveDiscoveryPerson> {
    val featured = currentSpotlights(now)
    if (spotlight) return featured
    if (featured.isEmpty()) return people
    val featuredIds = featured.map { it.id }.toSet()
    return people.filterNot { it.id in featuredIds }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun AnuxeveExplorePanel(
    repository: PulseRepository,
    owner: String,
    canPresentProfile: () -> Boolean,
    canPresentBoost: () -> Boolean,
    onProfile: (String) -> Unit,
) {
    val epoch = repository.attachmentSessionKey()
    var signed by remember(repository, owner, epoch) { mutableStateOf<PulseRepository?>(null) }
    val bound = signed
    if (bound == null) {
        DiscoveryEntry(expanded = false, enabled = epoch != null && canPresentProfile(), onClick = {
            if (epoch != null && repository.attachmentSessionKey() == epoch && canPresentProfile()) {
                signed = repository.boundExplore()
            }
        })
        return
    }
    key(bound) {
        ScopedExplorePanel(repository, bound, owner, epoch, canPresentProfile, canPresentBoost, onProfile) {
            if (signed === bound) signed = null
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ScopedExplorePanel(repository: PulseRepository, bound: PulseRepository, owner: String, epoch: String?,
    canPresentProfile: () -> Boolean, canPresentBoost: () -> Boolean, onProfile: (String) -> Unit, onClose: () -> Unit) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    var confirmed by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPreference?>(null)}
    var draft by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPreference?>(null)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var saveError by remember(bound,epoch){mutableStateOf<String?>(null)}
    var unavailable by remember(bound,epoch){mutableStateOf(false)}
    var busy by remember(bound,epoch){mutableStateOf(false)}
    var retry by remember(bound,epoch){mutableStateOf(0)}
    var settingsRead by remember(bound,epoch){mutableLongStateOf(0L)}
    var browseRetry by remember(bound,epoch){mutableStateOf(0)}
    var input by remember(bound,epoch){mutableStateOf("")}
    var query by remember(bound,epoch){mutableStateOf("")}
    var regionInput by remember(bound,epoch){mutableStateOf("")}
    var regionQuery by remember(bound,epoch){mutableStateOf<String?>(null)}
    var supportsRegionFilter by remember(bound,epoch){mutableStateOf(false)}
    var supportsSaveProof by remember(bound,epoch){mutableStateOf(false)}
    var requiresProof by remember(bound,epoch){mutableStateOf(false)}
    var after by remember(bound,epoch){mutableStateOf("")}
    var trail by remember(bound, epoch) { mutableStateOf<ExplorePageTrail<ExploreQuery>?>(null) }
    var page by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPage?>(null)}
    var pageError by remember(bound,epoch){mutableStateOf<String?>(null)}
    var pageIdentity by remember(bound,epoch){mutableStateOf<ExploreQuery?>(null)}
    var directoryFence by remember(bound, epoch) { mutableLongStateOf(0L) }
    var profileTap by remember(bound,epoch){mutableStateOf<ExploreTap?>(null)}
    var profileError by remember(bound,epoch){mutableStateOf<ExploreNotice?>(null)}
    val profileAction by rememberUpdatedState(onProfile)
    val presentation by rememberUpdatedState(canPresentProfile)
    val scope=rememberCoroutineScope()
    var closed by remember(bound, epoch) { mutableStateOf(false) }
    fun current() = !closed && epoch != null && repository.attachmentSessionKey() == epoch &&
        bound.attachmentSessionKey() == epoch && bound.viewerId == owner
    fun canReviewProfile() = current() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && presentation()
    val showingProfileReview = canReviewProfile()
    val close by rememberUpdatedState(onClose)
    fun retireDirectory(){
        directoryFence++
        browseRetry++;trail=null;page=null;pageIdentity=null;pageError=null;profileTap=null;profileError=null;after=""
    }
    fun closeExplore() {
        if (closed) return
        closed = true
        retireDirectory()
        close()
    }
    LaunchedEffect(bound, epoch) {
        while (current()) delay(250)
        closeExplore()
    }
    LaunchedEffect(bound, epoch, showingProfileReview) {
        if (!showingProfileReview && profileTap != null) {
            // Retire only the navigation intent on cover: keep the current signed
            // directory and typed search. The old tap must not reopen on return.
            directoryFence++
            profileTap = null
        }
    }
    DisposableEffect(lifecycle,bound,epoch){
        val observer=LifecycleEventObserver{_,event->
            if(event==Lifecycle.Event.ON_PAUSE){
                if (busy) saveError = PRIVACY_SAVE_UNCONFIRMED
                settingsRead++;confirmed=null;supportsRegionFilter=false;supportsSaveProof=false;unavailable=false
                retireDirectory()
            }
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer)}
    }
    suspend fun load(){
        if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        val ticket=++settingsRead
        val result=bound.anuxeveDiscoverySettings()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!current()||settingsRead!=ticket||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        result.fold(onSuccess={
                val next=it?.preference
                val regionSupport = it?.canShareWorldwideRegion == true
                val proofRequired = requiresProof || it?.resultProofVersion == 1
                if (confirmed != next || supportsRegionFilter != regionSupport || requiresProof != proofRequired) {
                    retireDirectory()
                    if (next?.visibility != "global" || !regionSupport) { regionInput = ""; regionQuery = null }
                }
                confirmed=next;supportsRegionFilter=regionSupport
                supportsSaveProof=it?.saveOperationVersion==1
                unavailable=it==null
                requiresProof=proofRequired;error=null
            },onFailure={
                confirmed=null;supportsRegionFilter=false;supportsSaveProof=false;retireDirectory()
                unavailable=false;error="Couldn’t load discovery settings."
            })
    }
    LaunchedEffect(bound,epoch,retry,busy,lifecycle){
        if(busy)return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            while(current()&&!busy){
                load()
                if(unavailable)break
                delay(15_000)
            }
        }
    }
    val saved=confirmed
    val focus = LocalFocusManager.current
    fun hasRegionQuery() = confirmed?.visibility == "global" && supportsRegionFilter
    fun draftedRegion() = regionInput.trim().takeIf { it.isNotEmpty() && hasRegionQuery() }
    fun fieldsMatch() = input.trim() == query && draftedRegion() == regionQuery.takeIf { hasRegionQuery() }
    fun invalidateSelection() {
        page = null; pageIdentity = null; pageError = null; profileTap = null; profileError = null
    }
    fun privacyPending() = draft != null && draft != confirmed
    fun canEditSearch() = current() && !busy && !privacyPending() && (confirmed?.visibility == "global" || confirmed?.visibility == "region") &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    fun submitSearch() {
        val needle = input.trim()
        if (!canEditSearch() || fieldsMatch() || exploreSearchIssue(needle) != null) return
        retireDirectory()
        input = needle; query = needle; regionQuery = draftedRegion(); regionInput = regionQuery.orEmpty()
        focus.clearFocus()
    }
    fun clearSearch() {
        if (!canEditSearch()) return
        retireDirectory(); input = ""; query = ""; regionInput = ""; regionQuery = null
        focus.clearFocus()
    }
    val issue = exploreSearchIssue(input.trim())
    val pendingSearch = !fieldsMatch()
    val browse=saved?.takeIf{!pendingSearch&&!privacyPending()&&!busy&&it.visibility!="off"&&lifecycleState.isAtLeast(Lifecycle.State.RESUMED)}?.let{pref->
        ExploreQuery(pref.visibility,pref.revision,query,regionQuery.takeIf{pref.visibility=="global"&&supportsRegionFilter},after,browseRetry,pref.revision.takeIf{requiresProof})
    }
    val liveBrowse by rememberUpdatedState(browse)
    fun stillRequested(q: ExploreQuery): Boolean {
        val pref = confirmed ?: return false
        return canEditSearch() && fieldsMatch() && query == q.text && after == q.after && browseRetry == q.retry &&
            pref.visibility == q.scope && pref.revision == q.revision &&
            draftedRegion() == q.region && pref.revision.takeIf { requiresProof } == q.proofRevision
    }
    fun retireRestoredNotice(request: ExploreQuery, latest: AnuxeveDiscoveryPage) {
        val notice = profileError ?: return
        val now = android.os.SystemClock.elapsedRealtime()
        if (notice.kind != ExploreNoticeKind.Removed || notice.tap.query != request || !latest.isDisplayable(now)) return
        if (latest.peopleOnSurface(notice.tap.spotlight, now).any { it.id == notice.tap.peer }) profileError = null
    }
    LaunchedEffect(bound,epoch,browse){
        page=null;pageError=null;pageIdentity=null
        val request=browse?:return@LaunchedEffect
        while(stillRequested(request)){
            // A deliberate profile recheck is the only directory read while it is pending.
            // Don't add a poll or publish a pre-tap response after the newer recheck.
            if (profileTap != null) { delay(15_000L); continue }
            val fence = directoryFence
            val result=bound.anuxeveDiscover(request.scope,request.text,request.after,request.region,request.proofRevision)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!stillRequested(request) || liveBrowse != request) return@LaunchedEffect
            if (fence != directoryFence) {
                val wait = (result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.retryAfter ?: 0
                delay(maxOf(15_000L, wait.toLong() * 1_000L))
                continue
            }
            val refusal = result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException
            if (refusal?.status == 410 && refusal.code == "discovery_cursor_unavailable" && request.after.isNotEmpty()) {
                retireDirectory()
                return@LaunchedEffect
            }
            result.fold(onSuccess={
                page=it;pageError=null
                retireRestoredNotice(request,it)
            },onFailure={
                if (refusal?.status in listOf(401, 403, 409, 410)) {
                    directoryFence++; trail = null; profileTap = null
                }
                page=null
                pageError=if (refusal?.status == 409)
                    "Discovery settings changed. Refresh settings before continuing." else "Couldn’t load people for this search."
            })
            pageIdentity=request
            if (refusal?.status == 409) break
            delay(maxOf(15_000L, (refusal?.retryAfter ?: 0).toLong() * 1_000L))
        }
    }
    LaunchedEffect(bound, epoch, profileTap, browse, showingProfileReview) {
        val tap = profileTap ?: return@LaunchedEffect
        if (!canReviewProfile() || directoryFence != tap.readFence || liveBrowse != tap.query || !stillRequested(tap.query)) {
            if (profileTap == tap) profileTap = null
            return@LaunchedEffect
        }
        try {
            val q = tap.query
            val result = bound.anuxeveDiscover(q.scope, q.text, q.after, q.region, q.proofRevision)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!canReviewProfile() || directoryFence != tap.readFence || profileTap != tap ||
                liveBrowse != q || !stillRequested(q)) return@LaunchedEffect
            val latest = result.getOrNull()
            if (latest != null) {
                page = latest
                pageError = null
                pageIdentity = q
                val now = android.os.SystemClock.elapsedRealtime()
                val candidates = latest.peopleOnSurface(tap.spotlight, now)
                if (!latest.isDisplayable(now)) profileError = ExploreNotice(tap, ExploreNoticeKind.Unconfirmed)
                else if (candidates.any { it.id == tap.peer }) {
                    if (canReviewProfile()) profileAction(tap.peer)
                } else profileError = ExploreNotice(tap, ExploreNoticeKind.Removed)
            } else {
                val refusal = result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException
                if (refusal?.status in listOf(401, 403, 409, 410)) {
                    directoryFence++; trail = null; page = null; pageIdentity = q
                }
                if (q.after.isNotEmpty() && refusal?.status == 410 &&
                    refusal.code == "discovery_cursor_unavailable") retireDirectory()
                else if (refusal?.status in listOf(401, 403, 409, 410)) {
                    page = null
                    pageIdentity = q
                    pageError = "Discovery settings changed. Refresh settings before continuing."
                } else profileError = ExploreNotice(tap, ExploreNoticeKind.Unconfirmed)
            }
        } finally {
            if (profileTap == tap) profileTap = null
        }
    }
    fun reviewProfile(peer: String, spotlight: Boolean) {
        val query = liveBrowse ?: return
        val now = android.os.SystemClock.elapsedRealtime()
        val shown = page ?: return
        if (!canReviewProfile() || profileTap != null || !stillRequested(query) ||
            pageIdentity != query || !shown.isDisplayable(now)) return
        val candidates = shown.peopleOnSurface(spotlight, now)
        if (candidates.none { it.id == peer }) return
        profileError = null
        directoryFence++
        profileTap = ExploreTap(query, peer, spotlight, directoryFence)
    }
    fun nextPage(request: ExploreQuery, shown: AnuxeveDiscoveryPage, cursor: String) {
        val now = android.os.SystemClock.elapsedRealtime()
        if (!stillRequested(request) || pageIdentity != request || page !== shown ||
            shown.nextCursor != cursor || !shown.isDisplayable(now)) return
        trail = if (request.proofRevision != null && shown.proof?.cursorVersion == 2)
            ExplorePageTrail.advance(trail, request.trailKey, request.after, cursor, now) else null
        invalidateSelection(); after = cursor; browseRetry++
    }
    fun previousPage(request: ExploreQuery) {
        if (!stillRequested(request)) return
        val previous = trail?.previous(request.trailKey, request.after, android.os.SystemClock.elapsedRealtime()) ?: return
        invalidateSelection()
        trail = previous.takeIf { it.cursor.isNotEmpty() }; after = previous.cursor; browseRetry++
    }
    LaunchedEffect(after) { if (after.isEmpty()) trail = null }
    val reviewedPage=page.takeIf{browse!=null&&pageIdentity==browse}
    var lifetimeTick by remember(bound, epoch) { mutableStateOf(0L) }
    val displayNow = maxOf(lifetimeTick, android.os.SystemClock.elapsedRealtime())
    val visiblePage = reviewedPage?.takeIf { it.isDisplayable(displayNow) }
    val deadlines = reviewedPage?.let { it.spotlightDeadlinesElapsedMs.values + it.pageDeadlineElapsedMs }.orEmpty() +
        trail?.deadlines.orEmpty()
    LaunchedEffect(bound, epoch, deadlines) {
        for (deadline in deadlines.distinct().sorted()) {
            delay((deadline - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
            lifetimeTick = android.os.SystemClock.elapsedRealtime()
            trail = trail?.pruned(lifetimeTick)
        }
    }
    val visibleError=pageError.takeIf{browse!=null&&pageIdentity==browse}
    if(!current())return
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        DiscoveryEntry(expanded = true, enabled = true, contained = true, onClick = ::closeExplore)
        saveError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
        if(error!=null){
            Text(error.orEmpty());TextButton(onClick={retry++}){Text("Retry settings")};return@Column
        }
        if(unavailable){
            Text("Explore is not available on this server.");return@Column
        }
        if(saved==null){
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                CircularProgressIndicator(Modifier.size(18.dp));Text("Loading discovery settings…")
            }
            return@Column
        }
        val pref=draft?:saved
        Text("Discovery privacy", color = BotanicalChrome.text,
            style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
        Text(confirmedDiscoveryLabel(saved, supportsRegionFilter), color = BotanicalChrome.text,
            style = MaterialTheme.typography.bodyMedium)
        Text("Choose who can discover you. These saved settings do not use device location.",
            color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            listOf("off" to "Hidden", "region" to "Nearby", "global" to "Worldwide").forEach { (mode, label) ->
                FilterChip(
                    selected = pref.visibility == mode,
                    onClick = {
                        retireDirectory()
                        draft = pref.copy(visibility = mode, region = if (mode == "region") pref.region ?: "" else null,
                            worldwideRegion = pref.worldwideRegion.takeIf { mode == "global" })
                    },
                    label = { Text(label) },
                    modifier = Modifier.heightIn(min = 48.dp),
                    shape = RoundedCornerShape(12.dp),
                    enabled = !busy,
                )
            }
        }
        if(pref.visibility=="region")OutlinedTextField(value=pref.region.orEmpty(),onValueChange={retireDirectory();draft=pref.copy(region=it.take(64))},label={Text("Province or state")},singleLine=true,enabled=!busy,modifier=Modifier.fillMaxWidth())
        if (pref.visibility == "region") {
            Text("The regional list matches people who chose the same province or state without using device location.",
                style=MaterialTheme.typography.bodySmall)
        }
        if(pref.visibility=="global" && supportsRegionFilter){
            OutlinedTextField(pref.worldwideRegion.orEmpty(),{retireDirectory();draft=pref.copy(worldwideRegion=it.take(64))},
                label={Text("Share a broad region (optional)")},singleLine=true,enabled=!busy,modifier=Modifier.fillMaxWidth())
            Text("Only add a province or state if you want to appear in searches for it. Leave it blank to keep your region private.",
                style=MaterialTheme.typography.bodySmall)
        }
        if(draft!=null){
            val reviewNeeded=pref.revision!=saved.revision
            val regionValid=pref.visibility!="region"||!pref.region.isNullOrBlank()
            val worldwideValid=supportsRegionFilter||pref.worldwideRegion.isNullOrBlank()
            if(reviewNeeded){
                Text("Your draft is based on older settings. Compare it with the last confirmed settings before saving again.")
                TextButton(enabled=!busy,onClick={
                    retireDirectory();draft=pref.copy(revision=saved.revision)
                }){Text("Review my draft against the latest settings")}
            }
            if(!regionValid)Text("Enter a province or state to use Nearby.")
            if(!worldwideValid){
                Text("Remove the optional region to use this server.")
                TextButton(enabled=!busy,onClick={retireDirectory();draft=pref.copy(worldwideRegion=null)}){Text("Remove region from draft")}
            }
            val canSave=!busy&&!reviewNeeded&&regionValid&&worldwideValid&&pref!=saved&&
                lifecycleState.isAtLeast(Lifecycle.State.RESUMED)
            FlowRow(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                Button(enabled=canSave,onClick={
                    if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||
                       confirmed?.revision!=pref.revision)return@Button
                    settingsRead++;busy=true;saveError=null
                    scope.launch{
                        try{
                            val submitted=if(supportsRegionFilter&&pref.visibility=="global")
                                pref.copy(worldwideRegion=pref.worldwideRegion.orEmpty().trim()) else pref
                            val result=bound.anuxeveDiscoverySave(submitted,supportsSaveProof){
                                current()&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&confirmed?.revision==submitted.revision
                            }
                            if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                            result.fold(onSuccess={confirmed=it.preference;supportsRegionFilter=it.canShareWorldwideRegion;supportsSaveProof=it.saveOperationVersion==1;requiresProof=requiresProof||it.resultProofVersion==1;draft=null;saveError=null;page=null;after="";query="";input="";
                                regionInput="";regionQuery=null},onFailure={saveError=PRIVACY_SAVE_UNCONFIRMED;load()})
                        }finally{busy=false}
                    }
                }){Text("Save privacy")}
                TextButton(enabled=!busy,onClick={draft=null;saveError=null}){Text("Discard")}
            }
        }
        if (privacyPending()) Text("Save or discard the privacy change before browsing.")
        if (saved.visibility == "region" && !saved.region.isNullOrBlank() && !privacyPending() && !busy) {
            key(bound, owner, epoch, saved.revision) {
                ApproximateNearbyPanel(bound, owner, saved.revision, showingProfileReview,
                    canUse = { canReviewProfile() && !busy && !privacyPending() && confirmed == saved },
                    onProfile = { peer -> if (canReviewProfile()) profileAction(peer) })
            }
        }
        if(saved.visibility!="off"){
            if (saved.visibility == "region") Text("People in your chosen region", style=MaterialTheme.typography.titleSmall)
            if (saved.visibility == "global") {
                key(saved.revision) {
                    DiscoveryBoostControl(bound, owner, epoch, saved.revision, canPresent = {
                        current() && canPresentBoost() && !busy && !privacyPending() && confirmed == saved
                    }) { after = ""; browseRetry++ }
                }
            }
            Text("Find people", color = BotanicalChrome.text,
                style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
            val searchKeys = KeyboardOptions(imeAction = ImeAction.Search)
            val searchActions = KeyboardActions(onSearch = { submitSearch() })
            OutlinedTextField(input, { text ->
                input = text
                if (!fieldsMatch()) retireDirectory()
            }, label = { Text("Name or @username") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                isError = issue != null, shape = RoundedCornerShape(16.dp),
                leadingIcon = { MirrorLucideIcon("LSearch", BotanicalChrome.muted, Modifier.size(18.dp)) },
                keyboardOptions = searchKeys, keyboardActions = searchActions)
            if (hasRegionQuery()) {
                OutlinedTextField(regionInput, {
                    regionInput = it.take(64)
                    if (!fieldsMatch()) retireDirectory()
                }, label = { Text("Search in a province or state") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                    keyboardOptions = searchKeys, keyboardActions = searchActions)
            }
            Text(issue ?: if (pendingSearch) "Press Search to see matches." else
                "Enter the full @username for an exact match.", style = MaterialTheme.typography.bodySmall,
                color = if (issue == null) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.error)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(enabled = pendingSearch && issue == null && canEditSearch(), onClick = { submitSearch() }) { Text("Search") }
                if (input.isNotEmpty() || query.isNotEmpty() || draftedRegion() != null || regionQuery != null)
                    TextButton(enabled = canEditSearch(), onClick = { clearSearch() }) { Text("Clear search") }
                if (hasRegionQuery() && regionQuery != null) TextButton(enabled = !busy, onClick = {
                    retireDirectory(); regionInput = ""; regionQuery = null
                }) { Text("Clear region filter") }
            }
            if (profileTap?.query == browse && browse != null) Text("Confirming profile…")
            profileError?.takeIf { it.tap.query == browse }?.let { Text(it.kind.message) }
            if(visibleError!=null){
                Text(visibleError)
                FlowRow(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    TextButton(onClick={browseRetry++}){Text("Retry people")}
                    TextButton(onClick={after="";retry++;browseRetry++}){Text("Refresh discovery settings")}
                }
            }
            else if(visiblePage==null&&browse!=null) {
                Text(if (reviewedPage == null) "Finding people…" else "Refreshing people…")
                if (reviewedPage != null) TextButton(onClick={browseRetry++}){Text("Retry people")}
            }
            else visiblePage?.let { result ->
                val currentSpotlights = result.peopleOnSurface(spotlight = true, now = displayNow)
                if(currentSpotlights.isNotEmpty()){
                    Text("Worldwide spotlights", style = MaterialTheme.typography.titleSmall,
                        color = BotanicalChrome.text, modifier = Modifier.semantics { heading() })
                    currentSpotlights.forEach { person ->
                        DiscoverPersonRow(person, enabled = profileTap == null,
                            checking = profileTap?.let { it.query == browse && it.peer == person.id && it.spotlight } == true) {
                            if (page === result) reviewProfile(person.id, spotlight = true)
                        }
                    }
                }
                if (result.proof?.relevanceRanks?.any { it == 1 || it == 2 } == true) {
                    Text("Exact matches come first. Membership can change the order of partial matches.",
                        style = MaterialTheme.typography.bodySmall)
                }
                if(result.people.isEmpty() && currentSpotlights.isEmpty()){
                    Text(if(after.isNotEmpty()) "No more people on this page."
                        else if(query.isNotEmpty()||regionQuery!=null) "No people match these filters."
                        else "No people are available in this view yet.")
                }
                result.peopleOnSurface(spotlight = false, now = displayNow).forEach { person ->
                    DiscoverPersonRow(person, enabled = profileTap == null,
                        checking = profileTap?.let { it.query == browse && it.peer == person.id && !it.spotlight } == true) {
                        if (page === result) reviewProfile(person.id, spotlight = false)
                    }
                }
            }
            FlowRow(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                browse?.let { request ->
                    if (request.after.isNotEmpty()) TextButton(onClick = {
                        if (stillRequested(request)) retireDirectory()
                    }) { Text("First page") }
                    if (trail?.previous(request.trailKey, request.after, displayNow) != null)
                        TextButton(onClick = { previousPage(request) }) { Text("Previous page") }
                    visiblePage?.let { shown -> shown.nextCursor?.let { cursor ->
                        TextButton(onClick = { nextPage(request, shown, cursor) }) { Text("Next page") }
                    } }
                }
            }
        }
    }
}

@Composable
private fun DiscoveryEntry(expanded: Boolean, enabled: Boolean, contained: Boolean = false, onClick: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().then(if (contained) Modifier else Modifier.padding(horizontal = 16.dp, vertical = 4.dp))
            .profileSeasonalPanel().clickable(role = Role.Button, enabled = enabled, onClick = onClick)
            .semantics { stateDescription = if (expanded) "Expanded" else "Collapsed" }
            .heightIn(min = 58.dp).padding(horizontal = 10.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Box(Modifier.size(36.dp).clip(RoundedCornerShape(11.dp)).background(BotanicalChrome.field),
            contentAlignment = Alignment.Center) {
            MirrorLucideIcon("LCompass", BotanicalChrome.accent, Modifier.size(20.dp))
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text("Discover people", color = BotanicalChrome.text, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
            Text(if (expanded) "Discovery settings and results" else "Find people by name or username",
                color = BotanicalChrome.muted, fontSize = 13.sp, lineHeight = 18.sp)
        }
        MirrorLucideIcon(if (expanded) "LX" else "LChevronRight", BotanicalChrome.muted, Modifier.size(16.dp))
    }
}

@Composable
private fun DiscoverPersonRow(
    person: app.pulse.protocol.AnuxeveDiscoveryPerson,
    enabled: Boolean,
    checking: Boolean,
    onOpen: () -> Unit,
) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 52.dp).clip(RoundedCornerShape(13.dp))
            .clickable(role = Role.Button, onClickLabel = "Open profile", enabled = enabled, onClick = onOpen)
            .semantics { if (checking) stateDescription = "Confirming profile" }
            .padding(horizontal = 6.dp, vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        MirrorAvatar(person.name, person.color, false, "", false, false, 40, 20, photo = person.avatar)
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(person.name, color = BotanicalChrome.text, style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.Medium)
            person.username?.takeIf { it.isNotBlank() }?.let {
                Text("@$it", color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            }
        }
        if (checking) ExploreProfileIndexMark(true)
        else MirrorLucideIcon("LChevronRight", BotanicalChrome.muted, Modifier.size(16.dp))
    }
}

private data class BoostReview(val boost: Long, val discovery: Long?) {
    constructor(receipt: DiscoveryBoostReceipt) : this(receipt.revision, receipt.discoveryRevision)
}
private class BoostConfirmation(val review: BoostReview)
private data class BoostAttempt(val active: Boolean, val review: BoostReview, val id: String)
private class BoostSnapshot(val receipt: DiscoveryBoostReceipt, requestedAt: Long) {
    // Server durations, bounded by the existing signed decoder. Anchoring at
    // request start is deliberately conservative when the network is slow.
    val deadline = receipt.activeUntil?.let {
        requestedAt + java.time.Duration.between(
            java.time.Instant.parse(receipt.serverTime), java.time.Instant.parse(it),
        ).toMillis()
    }
    fun isFresh() = deadline?.let { android.os.SystemClock.elapsedRealtime() < it } != false
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun DiscoveryBoostControl(
    account: PulseRepository, owner: String, epoch: String?, savedRevision: Long,
    canPresent: () -> Boolean, onChanged: () -> Unit,
) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val presentNow by rememberUpdatedState(canPresent)
    val changed by rememberUpdatedState(onChanged)
    val mounted = remember(account, epoch, lifecycle) { java.util.concurrent.atomic.AtomicBoolean(true) }
    val scope = rememberCoroutineScope()
    var visit by remember(mounted) { mutableStateOf(Any()) }
    var snapshot by remember(mounted) { mutableStateOf<BoostSnapshot?>(null) }
    var pending by remember(mounted) { mutableStateOf<BoostAttempt?>(null) }
    var work by remember(mounted) { mutableStateOf<BoostAttempt?>(null) }
    var review by remember(mounted) { mutableStateOf<BoostConfirmation?>(null) }
    var error by remember(mounted) { mutableStateOf<String?>(null) }
    var refresh by remember(mounted) { mutableIntStateOf(0) }

    fun visible() = mounted.get() && epoch != null && account.attachmentSessionKey() == epoch &&
        account.viewerId == owner && lifecycle.currentState == Lifecycle.State.RESUMED && presentNow()
    fun owns(stamp: Any) = visit === stamp && visible()
    fun retireVisit() {
        visit = Any(); snapshot = null; review = null; error = null
        // A PATCH already dispatched is not undone. A fresh GET, not a new
        // PATCH, is what becomes visible when the owner returns.
    }
    fun accept(receipt: DiscoveryBoostReceipt?, started: Long) {
        val next = receipt?.let { BoostSnapshot(it, started) }?.takeIf { it.isFresh() }
        snapshot = next
        if (next == null || !next.receipt.canStart() || review?.review != BoostReview(next.receipt)) review = null
    }
    val presented = phase == Lifecycle.State.RESUMED && visible()
    DisposableEffect(mounted, presented) {
        if (!presented) retireVisit()
        onDispose {}
    }
    DisposableEffect(mounted, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) retireVisit()
        }
        lifecycle.addObserver(observer)
        onDispose { mounted.set(false); lifecycle.removeObserver(observer) }
    }
    val shownVisit = visit
    val displayed = snapshot
    LaunchedEffect(mounted, shownVisit, displayed) {
        val deadline = displayed?.deadline ?: return@LaunchedEffect
        delay((deadline - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (owns(shownVisit) && snapshot === displayed) {
            snapshot = null; review = null; refresh++
        }
    }
    LaunchedEffect(mounted, shownVisit, presented, work, refresh) {
        if (!presented || work != null) return@LaunchedEffect
        val readFence = refresh
        while (owns(shownVisit) && work == null && refresh == readFence) {
            val started = android.os.SystemClock.elapsedRealtime()
            val result = account.discoveryBoost()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (owns(shownVisit) && work == null && refresh == readFence) accept(result.getOrNull(), started)
            delay(15_000)
        }
    }
    fun permits(enabled: Boolean, expected: BoostReview): Boolean {
        val current = snapshot?.takeIf { it.isFresh() }?.receipt ?: return false
        return current.eligible && BoostReview(current) == expected &&
            (if (enabled) current.discoveryRevision == savedRevision && current.canStart() else current.active)
    }
    fun update(enabled: Boolean, expected: BoostReview, stamp: Any) {
        if (!owns(stamp) || work != null || !permits(enabled, expected)) return
        val attempt = pending?.takeIf { it.active == enabled && it.review == expected }
            ?: BoostAttempt(enabled, expected, UUID.randomUUID().toString())
        pending = attempt; work = attempt; refresh++; error = null
        scope.launch {
            try {
                fun mayDispatch() = owns(stamp) && work === attempt && permits(enabled, expected)
                if (!mayDispatch()) return@launch
                val started = android.os.SystemClock.elapsedRealtime()
                val result = account.setDiscoveryBoost(enabled, expected.boost, expected.discovery, attempt.id, ::mayDispatch)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!owns(stamp) || work !== attempt) return@launch
                result.fold(onSuccess = {
                    pending = null
                    accept(it, started)
                    changed()
                }, onFailure = {
                    snapshot = null
                    error = "Boost wasn’t confirmed. Check its latest state before trying again."
                })
            } finally { if (work === attempt) work = null }
        }
    }
    if (!presented) return
    val info = displayed?.takeIf { it.isFresh() }?.receipt
    error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    if (work != null) LinearProgressIndicator(Modifier.fillMaxWidth())
    if (info == null || !info.eligible) return
    Text("Worldwide boost", style = MaterialTheme.typography.titleSmall)
    val reviewed = BoostReview(info)
    val prompt = review
    when {
        info.active -> {
            Text("Your free spotlight is active.")
            TextButton(enabled = work == null, onClick = { update(false, reviewed, shownVisit) }) { Text("End boost") }
        }
        prompt != null && prompt.review == reviewed && permits(true, reviewed) -> {
            Text("Your profile can appear in Worldwide spotlights for 30 minutes, at no cost. You can end it any time.",
                style = MaterialTheme.typography.bodySmall)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(enabled = work == null, onClick = {
                    if (owns(shownVisit) && review === prompt) {
                        review = null
                        update(true, prompt.review, shownVisit)
                    }
                }) { Text("Start boost") }
                TextButton(onClick = { if (review === prompt) review = null }) { Text("Cancel") }
            }
        }
        permits(true, reviewed) -> TextButton(enabled = work == null, onClick = {
            if (owns(shownVisit) && work == null && permits(true, reviewed)) review = BoostConfirmation(reviewed)
        }) { Text("Boost for 30 minutes") }
        info.discoveryRevision == null ->
            Text("Starting a boost isn’t available on this server.", style = MaterialTheme.typography.bodySmall)
        info.discoveryRevision == savedRevision ->
            Text("Your next free boost is available 24 hours after your last start.", style = MaterialTheme.typography.bodySmall)
    }
}
