package app.pulse.feature.hub

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator

import app.pulse.ui.EmberPalette
import app.pulse.ui.PulseIcons
import app.pulse.ui.LocalPulseUiTheme
import app.pulse.ui.emberBackdrop
import app.pulse.ui.pulseTabBackdrop
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import app.pulse.core.fx.PulseFx
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.HubLogDto
import app.pulse.protocol.HubLogUserDto
import app.pulse.protocol.HubTaskDto
import app.pulse.protocol.HubTasksPageDto
import app.pulse.protocol.LedgerEntryDto
import app.pulse.protocol.MarketListingDto
import app.pulse.protocol.PulseJson
import app.pulse.protocol.SwapPageDto
import app.pulse.protocol.WalletPageDto
import app.pulse.ui.PulsePalette
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.delay
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import javax.inject.Inject

/**
 * Wave 7 F-HB-01…10 - the LIVE hub. Replaces the Wave-0 static tile grid:
 * real wallet + ledger, daily check-in (+25 PC, +2/day streak bonus capped
 * +20), @handle transfers, PC⇄GEM swap (100/80 rates), personal tasks,
 * market with atomic buy, logs stream, the 100-app matrix (bundled catalog
 * JSON - browsable offline) with install/connect, app communities
 * (auto-provisioned real conversations) and My apps (fan-out install state
 * - web hub-data.tsx parity).
 */

// Bundled catalog (generated from src/lib/hub-catalog.ts - tools/gen-hub-catalog.mjs).
@kotlinx.serialization.Serializable
data class HubCatalogApp(
    val n: Int = 0,
    val name: String = "",
    val nav: String = "",
    val input: String = "",
    val category: String = "",
    val secret: String = "",
)

@kotlinx.serialization.Serializable
data class HubCatalog(
    val apps: List<HubCatalogApp> = emptyList(),
    val categories: List<CategoryMeta> = emptyList(),
    val taglines: Map<String, String> = emptyMap(),
) {
    @kotlinx.serialization.Serializable
    data class CategoryMeta(
        val slug: String = "",
        val label: String = "",
        val blurb: String = "",
        val from: String = "",
        val to: String = "",
    )
}

object HubCatalogLoader {
    @Volatile private var cached: HubCatalog? = null

    fun load(context: android.content.Context): HubCatalog {
        cached?.let { return it }
        val parsed = runCatching {
            val json = context.assets.open("hub_catalog.json").bufferedReader().use { it.readText() }
            PulseJson.decodeFromString(HubCatalog.serializer(), json)
        }.getOrDefault(HubCatalog())
        cached = parsed
        return parsed
    }
}

@HiltViewModel
class HubViewModel @Inject constructor(
    private val repo: PulseRepository,
) : ViewModel() {

    private val _walletMutationBusy = MutableStateFlow(false)
    val walletMutationBusy = _walletMutationBusy.asStateFlow()
    private var walletReadRevision = 0L
    private fun walletOwner() = repo.viewerId to repo.reminderDeliveryOwner()

    internal fun <T> mutateWallet(send: suspend () -> Result<T>, receive: (Result<T>) -> Unit): Job? {
        if (_walletMutationBusy.value) return null
        _walletMutationBusy.value = true
        walletReadRevision++ // reads started before this write cannot restore old balances
        val owner = walletOwner()
        return viewModelScope.launch {
            try {
                if (walletOwner() != owner) return@launch
                val result = send()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (walletOwner() == owner) receive(result)
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (walletOwner() == owner) receive(Result.failure(error))
            } finally { _walletMutationBusy.value = false }
        }
    }

    data class WalletUi(
        val loading: Boolean = false,
        val page: WalletPageDto? = null,
        val stale: Boolean = false,
        val error: String? = null,
    )
    private val _wallet = MutableStateFlow(WalletUi())
    val wallet: StateFlow<WalletUi> = _wallet.asStateFlow()

    /**
     * R5-B ITEM 3 - the per-app install truth now carries the full GET
     * /api/hub/apps/[appId]/install payload: installedAt (viewer's own connect
     * day) + installers (≤6 most-recent REAL connected users) + status.
     */
    data class AppInstallRow(
        val appId: String,
        val installed: Boolean,
        val installs: Int,
        val status: String? = null,
        val installedAt: String? = null,
        val installers: List<HubLogUserDto> = emptyList(),
    )

    /** R5-B ITEM 3 - viewer id for "(you)" marks + the own-row relative stamp. */
    val viewerId: String? get() = repo.viewerId

    private val _installs = MutableStateFlow<Map<String, AppInstallRow>>(emptyMap())
    val installs: StateFlow<Map<String, AppInstallRow>> = _installs.asStateFlow()

    private val _notice = MutableStateFlow<String?>(null)
    val notice: StateFlow<String?> = _notice.asStateFlow()

    /**
     * R1-W2H D38 - one-shot check-in success event (carries the reward). The
     * screen turns it into the F-HB-02 celebration; never replayed to a
     * re-entering surface (extraBufferCapacity=1, DROP_OLDEST, no replay).
     */
    private val _checkinSuccess = MutableSharedFlow<Long>(
        replay = 0,
        extraBufferCapacity = 1,
        onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    val checkinSuccess: SharedFlow<Long> = _checkinSuccess.asSharedFlow()

    private fun notify(text: String, isError: Boolean = false) {
        // R35 Neo - plain verdict text, no glyph decoration in toasts.
        _notice.value = if (isError) "Error: $text" else text
    }

    fun consumeNotice() { _notice.value = null }

    // ── F-HB-01 wallet ──
    fun loadWallet() {
        val ticket = ++walletReadRevision
        val owner = walletOwner()
        viewModelScope.launch {
            if (ticket != walletReadRevision || walletOwner() != owner) return@launch
            _wallet.value = _wallet.value.copy(loading = true, error = null)
            if (_wallet.value.page == null) {
                val cached = repo.cachedWallet()
                if (ticket != walletReadRevision || walletOwner() != owner) return@launch
                if (cached != null) _wallet.value = WalletUi(loading = true, page = cached, stale = true)
            }
            val result = repo.wallet()
            if (ticket != walletReadRevision || walletOwner() != owner) return@launch
            result.fold(
                onSuccess = { page -> _wallet.value = WalletUi(loading = false, page = page, stale = false) },
                onFailure = { t ->
                    val hasCache = _wallet.value.page != null
                    _wallet.value = _wallet.value.copy(loading = false, stale = hasCache,
                        error = t.message ?: "Wallet unavailable. Retry when connected.")
                },
            )
        }
    }

    // ── F-HB-02 check-in (409 body carries {error, wallet}) ──
    fun checkin() {
        mutateWallet(send = { repo.checkinWallet() }) { result ->
            result.fold(
                onSuccess = { v ->
                    notify("Checked in - +${v.reward} PC${if (v.streak > 1) " · ${v.streak}-day streak" else ""}")
                    _checkinSuccess.tryEmit(v.reward) // R1-W2H D38 - once per success
                    loadWallet()
                },
                onFailure = { t ->
                    loadWallet()
                    notify(t.message ?: "Check-in failed", isError = true)
                },
            )
        }
    }

    // ── F-HB-03 transfer ──
    fun transfer(handle: String, amount: Long, note: String?, onDone: (Boolean, String) -> Unit) {
        mutateWallet(send = { repo.transferCoins(handle, amount, note) }) { result ->
            result.fold(
                onSuccess = { v ->
                    notify("Sent $amount PC to @${v.to.username ?: v.to.name}")
                    loadWallet()
                    onDone(true, "")
                },
                onFailure = { t -> loadWallet(); onDone(false, t.message ?: "Transfer failed") },
            )
        }
    }

    // ── F-HB-04 swap ──
    private val _swap = MutableStateFlow<SwapPageDto?>(null)
    val swap: StateFlow<SwapPageDto?> = _swap.asStateFlow()

    fun loadSwap() {
        viewModelScope.launch {
            repo.swapRates().fold(
                onSuccess = { v -> _swap.value = v },
                onFailure = { t -> notify(t.message ?: "Could not load swap rates", isError = true) },
            )
        }
    }

    fun swap(direction: String, amount: Long, onDone: (Boolean, String) -> Unit) {
        mutateWallet(send = { repo.swap(direction, amount) }) { result ->
            result.fold(
                onSuccess = { v ->
                    notify(v.note ?: "Swap complete")
                    loadWallet()
                    onDone(true, "")
                },
                onFailure = { t -> loadWallet(); onDone(false, t.message ?: "Swap failed") },
            )
        }
    }

    // ── F-HB-05 tasks ──
    private val _tasks = MutableStateFlow<HubTasksPageDto?>(null)
    val tasks: StateFlow<HubTasksPageDto?> = _tasks.asStateFlow()

    private val _taskMutationBusy = MutableStateFlow(false)
    val taskMutationBusy = _taskMutationBusy.asStateFlow()
    private var taskReads = 0L
    private var taskScope: PulseRepository? = null
    private fun ownsTaskBoard(account: PulseRepository, epoch: String?): Boolean =
        epoch != null && taskScope === account && repo.attachmentSessionKey() == epoch && account.attachmentSessionKey() == epoch

    fun loadTasks() {
        if (_taskMutationBusy.value) return
        val ticket = ++taskReads
        val epoch = repo.attachmentSessionKey()
        if (taskScope?.attachmentSessionKey() != epoch || taskScope == null) {
            _tasks.value = null
            taskScope = repo.boundPersonalTasks()
        }
        val owned = taskScope ?: run { notify("Sign in again to open Tasks.", isError = true); return }
        if (_tasks.value?.userId != owned.viewerId) _tasks.value = null
        viewModelScope.launch {
            try {
                if (!ownsTaskBoard(owned, epoch)) return@launch
                val cached = if (_tasks.value == null) owned.cachedHubTasks() else null
                if (taskReads != ticket || !ownsTaskBoard(owned, epoch)) return@launch
                if (cached != null) _tasks.value = cached
                val page = owned.hubTasks().getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (taskReads == ticket && ownsTaskBoard(owned, epoch)) _tasks.value = page
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (taskReads == ticket && ownsTaskBoard(owned, epoch)) notify(error.message ?: "Could not load tasks", isError = true)
            }
        }
    }

    private fun taskAction(operation: suspend (PulseRepository) -> Unit, completed: (Boolean) -> Unit = {}) {
        if (_taskMutationBusy.value) { completed(false); return }
        val epoch = repo.attachmentSessionKey() ?: run { completed(false); return }
        val owned = taskScope?.takeIf { ownsTaskBoard(it, epoch) } ?: run { completed(false); return }
        _taskMutationBusy.value = true; taskReads++
        viewModelScope.launch {
            var accepted = false
            try {
                if (!ownsTaskBoard(owned, epoch)) return@launch
                operation(owned)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                accepted = ownsTaskBoard(owned, epoch)
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (ownsTaskBoard(owned, epoch)) notify(error.message ?: "Could not update this task", isError = true)
            } finally { _taskMutationBusy.value = false; taskReads++ }
            if (ownsTaskBoard(owned, epoch)) { completed(accepted); loadTasks() }
        }
    }

    fun createTask(title: String, completed: (Boolean) -> Unit) = taskAction({ owned ->
        owned.createHubTask(title, "todo").getOrThrow()
    }, { accepted -> if (accepted) notify("Task added"); completed(accepted) })

    fun moveTask(task: HubTaskDto, status: String) = taskAction({ owned ->
        owned.updateReviewedHubTask(task, null, status).getOrThrow()
    })

    fun renameTask(task: HubTaskDto, title: String, completed: (Boolean) -> Unit) =
        taskAction({ owned -> owned.updateReviewedHubTask(task, title, null).getOrThrow() }, completed)
    fun deleteTask(task: HubTaskDto) = taskAction({ owned -> owned.deleteReviewedHubTask(task).getOrThrow() })

    // ── F-HB-06 market ──
    private val _market = MutableStateFlow<List<MarketListingDto>>(emptyList())
    val market: StateFlow<List<MarketListingDto>> = _market.asStateFlow()

    private val _marketBusy = MutableStateFlow(false)
    val marketBusy = _marketBusy.asStateFlow()
    private val _marketLoaded = MutableStateFlow(false)
    val marketLoaded = _marketLoaded.asStateFlow()
    private val _marketLoading = MutableStateFlow(false)
    val marketLoading = _marketLoading.asStateFlow()
    private val _marketError = MutableStateFlow<String?>(null)
    val marketError = _marketError.asStateFlow()
    private val _marketActionError = MutableStateFlow<String?>(null)
    val marketActionError = _marketActionError.asStateFlow()
    private var marketReads = 0L
    private var marketOwner: String? = null

    fun loadMarket() {
        val epoch = repo.attachmentSessionKey()
        if (marketOwner != epoch) {
            _market.value = emptyList(); _marketLoaded.value = false; marketOwner = epoch
            _marketError.value = "Account changed. Refresh the market."; _marketActionError.value = null; marketReads++
        }
        if (_marketBusy.value) return
        val ticket = ++marketReads
        _marketLoading.value = true; _marketError.value = null
        val owned = repo.boundToCurrentAccount()
        viewModelScope.launch {
            try {
                if (repo.attachmentSessionKey() != epoch) return@launch
                val page = owned.market().getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (ticket == marketReads && repo.attachmentSessionKey() == epoch) { _market.value = page.listings; _marketLoaded.value = true }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (ticket == marketReads && repo.attachmentSessionKey() == epoch) _marketError.value = error.message ?: "Could not load the market"
            } finally {
                if (ticket == marketReads && repo.attachmentSessionKey() == epoch) _marketLoading.value = false
            }
        }
    }

    internal fun <T> marketAction(spendsMoney: Boolean = false, operation: suspend (PulseRepository) -> T,
        accepted: (T) -> Unit, completed: (Boolean) -> Unit = {}) {
        if (_marketBusy.value || _walletMutationBusy.value) { completed(false); return }
        val epoch = repo.attachmentSessionKey() ?: run { completed(false); return }
        val owned = repo.boundToCurrentAccount()
        _marketBusy.value = true; marketReads++; _marketLoading.value = false; _marketActionError.value = null
        if (spendsMoney) { _walletMutationBusy.value = true; walletReadRevision++ }
        viewModelScope.launch {
            var confirmed = false
            try {
                if (repo.attachmentSessionKey() != epoch) return@launch
                val value = operation(owned)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repo.attachmentSessionKey() == epoch) { accepted(value); confirmed = true }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (repo.attachmentSessionKey() == epoch) {
                    _marketActionError.value = error.message ?: "Market action was not confirmed; refresh before retrying."
                    notify(_marketActionError.value!!, isError = true)
                }
            } finally {
                _marketBusy.value = false; marketReads++
                if (spendsMoney) _walletMutationBusy.value = false
            }
            if (repo.attachmentSessionKey() == epoch) { completed(confirmed); loadMarket(); if (spendsMoney) loadWallet() }
        }
    }

    fun createListing(title: String, price: Long, description: String?, completed: (Boolean) -> Unit) =
        marketAction(operation = { it.createListing(title, description, price).getOrThrow() }, accepted = { row ->
            _market.value = listOf(row) + _market.value.filterNot { it.id == row.id }; _marketLoaded.value = true
            notify("Listed \"${row.title}\" for $price PC")
        }, completed = completed)

    fun buy(listing: MarketListingDto) = marketAction(spendsMoney = true,
        operation = { it.buyListing(listing.id).getOrThrow() }, accepted = {
            _market.value = _market.value.filterNot { it.id == listing.id }
            notify("Bought \"${listing.title}\"")
        })

    // ── F-HB-07 logs ──
    private val _logs = MutableStateFlow<List<HubLogDto>>(emptyList())
    val logs: StateFlow<List<HubLogDto>> = _logs.asStateFlow()

    private var logsRequest = 0L
    fun loadLogs() {
        val ticket = ++logsRequest
        val epoch = repo.attachmentSessionKey()
        val owned = repo.boundToCurrentAccount()
        val owner = owned.viewerId
        _logs.value = if (owner == null) emptyList() else _logs.value.filter { it.user?.id == owner }
        viewModelScope.launch {
            if (logsRequest != ticket || repo.attachmentSessionKey() != epoch) return@launch
            try {
                val page = owned.hubLogs(limit = 80, kind = null).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (logsRequest == ticket && repo.attachmentSessionKey() == epoch) _logs.value = page.logs
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (logsRequest == ticket && repo.attachmentSessionKey() == epoch) notify(error.message ?: "Could not load activity", isError = true)
            }
        }
    }

    // ── F-HB-08/09/10 apps ──
    private val appGates = mutableMapOf<String, app.pulse.domain.sync.RoomRefreshGate>()
    private val _appBusy = MutableStateFlow<Set<String>>(emptySet())
    val appBusy = _appBusy.asStateFlow()
    private val _appErrors = MutableStateFlow<Map<String, String>>(emptyMap())
    val appErrors = _appErrors.asStateFlow()
    private var appsOwner: String? = null
    private var appsScan = 0L
    private val _appsLoading = MutableStateFlow(false)
    val appsLoading = _appsLoading.asStateFlow()
    private fun prepareApps() {
        if (appsOwner != repo.attachmentSessionKey()) {
            _installs.value = emptyMap(); _appErrors.value = emptyMap(); appGates.clear()
            appsOwner = repo.attachmentSessionKey(); appsScan++; _appsLoading.value = false
        }
    }
    private suspend fun fetchInstall(appId: String, owned: PulseRepository, epoch: String?) {
        if (repo.attachmentSessionKey() != epoch || "install:$appId" in _appBusy.value) return
        val gate = appGates.getOrPut("install:$appId") { app.pulse.domain.sync.RoomRefreshGate() }
        val ticket = gate.beginRead() ?: return
        try {
            val row = owned.appInstallState(appId).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (repo.attachmentSessionKey() == epoch && gate.accepts(ticket)) {
                _installs.value = _installs.value + (appId to AppInstallRow(appId, row.installed, row.installs, row.status, row.installedAt, row.installers))
                _appErrors.value = _appErrors.value - "read:$appId"
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
        } catch (error: Exception) {
            if (repo.attachmentSessionKey() == epoch && gate.accepts(ticket)) _appErrors.value = _appErrors.value + ("read:$appId" to (error.message ?: "Connection status unavailable."))
        }
    }
    fun loadInstallState(appId: String) {
        prepareApps()
        val owned = repo.boundToCurrentAccount(); val epoch = repo.attachmentSessionKey()
        viewModelScope.launch { fetchInstall(appId, owned, epoch) }
    }
    private fun <T> appAction(key: String, operation: suspend (PulseRepository) -> T, accepted: (T) -> Unit, refresh: () -> Unit = {}) {
        prepareApps()
        if (key in _appBusy.value) return
        val owned = repo.boundToCurrentAccount(); val epoch = repo.attachmentSessionKey() ?: return
        val gate = appGates.getOrPut(key) { app.pulse.domain.sync.RoomRefreshGate() }
        _appBusy.value = _appBusy.value + key; _appErrors.value = _appErrors.value - key; gate.beginWrite()
        viewModelScope.launch {
            try {
                if (repo.attachmentSessionKey() != epoch) return@launch
                val row = operation(owned)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repo.attachmentSessionKey() == epoch) accepted(row)
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (repo.attachmentSessionKey() == epoch) _appErrors.value = _appErrors.value + (key to (error.message ?: "App action was not confirmed."))
            } finally { _appBusy.value = _appBusy.value - key; gate.endWrite() }
            if (repo.attachmentSessionKey() == epoch) refresh()
        }
    }
    private fun setInstalled(appId: String, name: String, installed: Boolean) = appAction("install:$appId", operation = { owned ->
        (if (installed) owned.installApp(appId) else owned.uninstallApp(appId)).getOrThrow()
    }, accepted = { row ->
        _installs.value = _installs.value + (appId to AppInstallRow(appId, row.installed, row.installs, row.status, row.installedAt, row.installers))
        notify(if (installed) "Connected to $name" else "Disconnected from $name")
    }, refresh = { loadInstallState(appId) })
    fun installApp(appId: String, name: String) = setInstalled(appId, name, true)
    fun uninstallApp(appId: String, name: String) = setInstalled(appId, name, false)
    fun joinCommunity(appId: String, name: String, onJoined: (String) -> Unit) = appAction("community:$appId",
        operation = { it.joinAppCommunity(appId).getOrThrow() }, accepted = { row ->
            require(row.joined); onJoined(requireNotNull(row.conversation).id)
        })
    fun loadMyApps(catalog: HubCatalog) {
        prepareApps()
        if (_appsLoading.value) return
        val epoch = repo.attachmentSessionKey(); val owned = repo.boundToCurrentAccount(); val ticket = ++appsScan
        _appsLoading.value = true
        viewModelScope.launch {
            try {
                // All catalog entries, bounded sequential traffic; never silently drop apps 25–100.
                for (app in catalog.apps) {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (ticket != appsScan || repo.attachmentSessionKey() != epoch) return@launch
                    fetchInstall(app.n.toString(), owned, epoch)
                }
            } finally { if (ticket == appsScan && repo.attachmentSessionKey() == epoch) _appsLoading.value = false }
        }
    }

}

// ── Surface routing (hub tab → sub-surface sheets) ───────────────────────

private enum class HubSurface { WALLET, TRANSFER, SWAP, TASKS, MARKET, LOGS, APPS, MY_APPS }

private data class HubTileSpec(val label: String, val sub: String, val surface: HubSurface)

private val HUB_TILES = listOf(
    HubTileSpec("Wallet", "PC · GEM · ledger", HubSurface.WALLET),
    HubTileSpec("Transfer", "@handle → PC", HubSurface.TRANSFER),
    HubTileSpec("Swap", "PC ⇄ GEM", HubSurface.SWAP),
    HubTileSpec("Tasks", "personal kanban", HubSurface.TASKS),
    HubTileSpec("Market", "buy & sell", HubSurface.MARKET),
    HubTileSpec("Logs", "activity stream", HubSurface.LOGS),
    HubTileSpec("Mini apps", "100-app matrix", HubSurface.APPS),
    HubTileSpec("My apps", "installed", HubSurface.MY_APPS),
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HubScreen(
    viewerName: String,
    onOpenConversation: (String) -> Unit,
    vm: HubViewModel = hiltViewModel(),
) {
    val context = LocalContext.current
    val catalog = remember { HubCatalogLoader.load(context) }
    val wallet by vm.wallet.collectAsStateWithLifecycle()
    val monetaryBusy by vm.walletMutationBusy.collectAsStateWithLifecycle()
    val tasks by vm.tasks.collectAsStateWithLifecycle()
    val market by vm.market.collectAsStateWithLifecycle()
    val logs by vm.logs.collectAsStateWithLifecycle()
    val swap by vm.swap.collectAsStateWithLifecycle()
    val installs by vm.installs.collectAsStateWithLifecycle()
    val notice by vm.notice.collectAsStateWithLifecycle()
    var surface by remember { mutableStateOf<HubSurface?>(null) }
    var toast by remember { mutableStateOf<String?>(null) }
    var communityRoom by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(Unit) {
        vm.loadWallet()
        vm.loadMyApps(catalog)
    }
    LaunchedEffect(notice) { notice?.let { toast = it; vm.consumeNotice() } }
    LaunchedEffect(toast) { toast?.let { delay(2_600); toast = null } }

    // R1-W2H D38 - check-in celebration (spec F-HB-02 "Success haptic +
    // particles"; the web's toast-only ground truth is exceeded, sanctioned).
    // ONE confetti burst per successful check-in via the same API onboarding
    // uses - the shell's global ParticleBurstHost renders it and ticks its own
    // subtle haptic. The screen adds the house screen-haptic (LocalHapticFeedback,
    // the idiom every other surface uses) so the success feedback survives
    // Reduce Motion, where the host gates everything.
    val haptics = app.pulse.ui.rememberGatedHaptics()
    LaunchedEffect(Unit) {
        vm.checkinSuccess.collect {
            haptics.performHapticFeedback(HapticFeedbackType.LongPress)
            PulseFx.fire(PulseFx.BurstKind.CONFETTI, count = 90)
        }
    }

    Box(
        Modifier
            .fillMaxSize()
            .pulseTabBackdrop(LocalPulseUiTheme.current)
            .statusBarsPadding(),
    ) {
        Column(
            Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 18.dp),
        ) {
            Spacer(Modifier.height(14.dp))
            Text("Hub", fontSize = 26.sp, fontWeight = FontWeight.Bold)
            Text(
                if (viewerName.isBlank()) "XP · streaks · mini apps" else "Hey $viewerName - XP · streaks · mini apps",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 13.sp,
            )
            Spacer(Modifier.height(14.dp))

            // ── Wallet hero (F-HB-01 + F-HB-02) ──
            val page = wallet.page
            Column(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(20.dp))
                    .background(Brush.linearGradient(listOf(EmberPalette.BackdropMid, EmberPalette.BackdropBase)))
                    .padding(16.dp),
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Pulse Wallet", color = Color.White, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                    if (wallet.stale) Text("offline - cached", color = Color(0x99FFFFFF), fontSize = 11.sp)
                    if (wallet.loading) {
                        Spacer(Modifier.width(8.dp))
                        CircularProgressIndicator(Modifier.size(14.dp), strokeWidth = 2.dp, color = Color.White)
                    }
                }
                Spacer(Modifier.height(8.dp))
                Row {
                    HeroStat("PC", page?.wallet?.coins, Modifier.weight(1f))
                    HeroStat("GEM", page?.wallet?.gems, Modifier.weight(1f))
                    HeroStat("Streak", page?.wallet?.streak?.toLong(), Modifier.weight(1f))
                }
                Spacer(Modifier.height(10.dp))
                val checkedIn = page?.wallet?.checkedInToday == true
                Button(
                    onClick = { vm.checkin() },
                    enabled = !checkedIn && !wallet.loading && !monetaryBusy,
                    modifier = Modifier.fillMaxWidth(),
                ) { Text(if (checkedIn) "Checked in today" else "Daily check-in · +25 PC") }
                page?.wallet?.let { w ->
                    if (!checkedIn && w.streak > 0) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            "Next check-in continues your ${w.streak}-day streak (+${minOf(w.streak, 10) * 2} bonus)",
                            color = Color(0x99FFFFFF), fontSize = 11.sp,
                        )
                    }
                }
                wallet.error?.let {
                    Spacer(Modifier.height(6.dp))
                    Text(it, color = Color(0xFFFFB4AB), fontSize = 12.sp)
                }
            }

            Spacer(Modifier.height(16.dp))

            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                HUB_TILES.chunked(2).forEach { rowTiles ->
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        rowTiles.forEach { tile ->
                            Column(
                                Modifier
                                    .weight(1f)
                                    .clip(RoundedCornerShape(16.dp))
                                    .background(EmberPalette.ChipFill)
                                    .clickable { surface = tile.surface }
                                    .padding(14.dp),
                            ) {
                                Text(tile.label, fontWeight = FontWeight.SemiBold)
                                Spacer(Modifier.height(2.dp))
                                Text(tile.sub, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                        if (rowTiles.size == 1) Spacer(Modifier.weight(1f))
                    }
                }
            }
            Spacer(Modifier.height(120.dp)) // dock clearance
        }

        toast?.let {
            Box(Modifier.align(Alignment.BottomCenter).padding(bottom = 120.dp)) {
                Text(
                    it,
                    Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .background(Color(0xEE1F2937))
                        .padding(horizontal = 16.dp, vertical = 9.dp),
                    color = Color.White, fontSize = 13.sp,
                )
            }
        }
    }

    // ── Sub-surfaces ──
    when (surface) {
        HubSurface.WALLET -> SheetHost(onDismiss = { surface = null }) {
            LedgerBody(wallet.page?.ledger ?: emptyList())
        }
        HubSurface.TRANSFER -> TransferSheet(vm = vm, onDismiss = { surface = null })
        HubSurface.SWAP -> SwapSheet(vm = vm, onDismiss = { surface = null })
        HubSurface.TASKS -> TasksSheet(vm = vm, onDismiss = { surface = null })
        HubSurface.MARKET -> MarketSheet(vm = vm, onDismiss = { surface = null })
        HubSurface.LOGS -> {
            LogsLivePoll(vm) // R1-W2H D40 - 12s live poll while this sheet is open
            SheetHost(onDismiss = { surface = null }) {
                LogsBody(logs = logs)
            }
        }
        HubSurface.APPS -> AppsSheet(
            catalog = catalog, installs = installs, vm = vm, myAppsOnly = false,
            onDismiss = { surface = null },
            onOpenCommunity = { appId, name ->
                vm.joinCommunity(appId, name) { id -> communityRoom = id; surface = null }
            },
        )
        HubSurface.MY_APPS -> AppsSheet(
            catalog = catalog, installs = installs, vm = vm, myAppsOnly = true,
            onDismiss = { surface = null },
            onOpenCommunity = { appId, name ->
                vm.joinCommunity(appId, name) { id -> communityRoom = id; surface = null }
            },
        )
        null -> Unit
    }

    communityRoom?.let { id ->
        LaunchedEffect(id) { onOpenConversation(id); communityRoom = null }
    }
}

@Composable
private fun HeroStat(label: String, value: Long?, modifier: Modifier = Modifier) {
    val animated by androidx.compose.animation.core.animateFloatAsState(
        targetValue = (value ?: 0).toFloat(),
        animationSpec = tween(700),
        label = "hero-$label",
    )
    Column(modifier) {
        Text(
            if (value == null) "…" else animated.toLong().toString(),
            color = Color.White,
            fontSize = 22.sp,
            fontWeight = FontWeight.Bold,
        )
        Text(label, color = Color(0x99FFFFFF), fontSize = 12.sp)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SheetHost(onDismiss: () -> Unit, content: @Composable () -> Unit) {
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState())) {
            content()
            Spacer(Modifier.height(24.dp))
        }
    }
}

/**
 * R1-W2H D40 - hub logs live poll (web ground truth hub-tab.tsx:603-611
 * refetchInterval 12_000). Runs only while the Logs sheet is composed (the
 * call site lives inside the LOGS branch, so closing the sheet disposes it)
 * and pauses whenever the app drops below STARTED - the D25 house pattern
 * (DisposableEffect + LifecycleEventObserver) copied verbatim. First tick is
 * immediate so the sheet never opens empty; failure toasts stay rare (the VM
 * notifies only on error).
 */
@Composable
private fun LogsLivePoll(vm: HubViewModel) {
    val lifecycleOwner = LocalLifecycleOwner.current
    val scope = rememberCoroutineScope()
    DisposableEffect(lifecycleOwner) {
        var job: Job? = null
        fun startLoop() {
            job?.cancel()
            job = scope.launch {
                while (true) {
                    vm.loadLogs()
                    delay(12_000)
                }
            }
        }
        val obs = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_START -> startLoop()
                Lifecycle.Event.ON_STOP -> job?.cancel()
                else -> {}
            }
        }
        lifecycleOwner.lifecycle.addObserver(obs)
        // The sheet can open while the app is already STARTED - the observer
        // only fires on transitions, so kick the loop for the current state.
        if (lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) startLoop()
        onDispose {
            lifecycleOwner.lifecycle.removeObserver(obs)
            job?.cancel()
        }
    }
}

/** F-HB-01 ledger (≤30 rows, desc). */
@Composable
private fun LedgerBody(ledger: List<LedgerEntryDto>) {
    Text("Ledger", fontWeight = FontWeight.Bold, fontSize = 18.sp)
    Spacer(Modifier.height(8.dp))
    if (ledger.isEmpty()) Text("No transactions yet.", color = MaterialTheme.colorScheme.onSurfaceVariant)
    ledger.forEach { e ->
        Row(
            Modifier
                .fillMaxWidth()
                .padding(vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(e.note ?: e.kind, maxLines = 1, overflow = TextOverflow.Ellipsis, fontSize = 14.sp)
                Text(e.createdAt?.take(10) ?: "", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Text(
                "${if (e.amount >= 0) "+" else ""}${e.amount} ${e.asset}",
                color = if (e.amount >= 0) EmberPalette.Online else EmberPalette.Signal,
                fontWeight = FontWeight.SemiBold,
                fontSize = 13.sp,
            )
        }
    }
}

/** F-HB-03 @handle transfer. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TransferSheet(vm: HubViewModel, onDismiss: () -> Unit) {
    val monetaryBusy by vm.walletMutationBusy.collectAsStateWithLifecycle()
    var handle by remember { mutableStateOf("") }
    var amount by remember { mutableStateOf("") }
    var note by remember { mutableStateOf("") }
    var error by remember { mutableStateOf<String?>(null) }
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState())) {
            Text("Send PC", fontWeight = FontWeight.Bold, fontSize = 18.sp)
            Text("Whole PC only - max 100,000 per transfer.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
            Spacer(Modifier.height(10.dp))
            OutlinedTextField(enabled = !monetaryBusy, value = handle, onValueChange = { handle = it.take(24) }, label = { Text("@handle") }, modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(6.dp))
            OutlinedTextField(enabled = !monetaryBusy, value = amount, onValueChange = { amount = it.filter(Char::isDigit).take(6) }, label = { Text("Amount PC") }, modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(6.dp))
            OutlinedTextField(enabled = !monetaryBusy, value = note, onValueChange = { note = it.take(140) }, label = { Text("Note (optional)") }, modifier = Modifier.fillMaxWidth())
            error?.let {
                Spacer(Modifier.height(6.dp))
                Text(it, color = EmberPalette.Signal, fontSize = 13.sp)
            }
            Spacer(Modifier.height(10.dp))
            Button(
                enabled = !monetaryBusy,
                onClick = {
                    val amt = amount.toLongOrNull() ?: 0
                    when {
                        handle.isBlank() -> error = "Recipient @handle is required."
                        amt !in 1..100_000 -> error = "Amount must be a positive whole number (max 100,000 PC)."
                        else -> vm.transfer(handle, amt, note.trim().ifBlank { null }) { ok, msg ->
                            if (ok) onDismiss() else error = msg
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) { Text("Send") }
            Spacer(Modifier.height(24.dp))
        }
    }
}

/** F-HB-04 swap (rates 100/80 + real stats). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SwapSheet(vm: HubViewModel, onDismiss: () -> Unit) {
    val monetaryBusy by vm.walletMutationBusy.collectAsStateWithLifecycle()
    var amount by remember { mutableStateOf("") }
    var error by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(Unit) { vm.loadSwap() }
    val swap by vm.swap.collectAsStateWithLifecycle()
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState())) {
            Text("PC ⇄ GEM", fontWeight = FontWeight.Bold, fontSize = 18.sp)
            val s = swap
            Text(
                if (s == null) "Loading rates…" else "Buy 1 GEM = ${s.rates.pcPerGemBuy} PC · Sell 1 GEM = ${s.rates.pcPerGemSell} PC",
                color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp,
            )
            if (s != null) {
                Text(
                    "${s.stats.swaps} swaps · ${s.stats.circulatingCoins} PC · ${s.stats.circulatingGems} GEM circulating",
                    color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 11.sp,
                )
            }
            Spacer(Modifier.height(10.dp))
            OutlinedTextField(enabled = !monetaryBusy, value = amount, onValueChange = { amount = it.filter(Char::isDigit).take(6) }, label = { Text("Amount PC") }, modifier = Modifier.fillMaxWidth())
            error?.let {
                Spacer(Modifier.height(6.dp))
                Text(it, color = EmberPalette.Signal, fontSize = 13.sp)
            }
            Spacer(Modifier.height(10.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(
                    enabled = !monetaryBusy,
                    onClick = {
                        val amt = amount.toLongOrNull() ?: 0
                        when {
                            amt < 100 -> error = "Minimum exchange is 100 PC for 1 GEM."
                            amt % 100 != 0L -> error = "Amount must be a multiple of 100 PC."
                            else -> vm.swap("pc2gem", amt) { ok, msg -> if (ok) onDismiss() else error = msg }
                        }
                    },
                    modifier = Modifier.weight(1f),
                ) { Text("PC → GEM") }
                OutlinedButton(
                    enabled = !monetaryBusy,
                    onClick = {
                        val amt = amount.toLongOrNull() ?: 0
                        if (amt < 1) error = "Amount must be a positive whole number."
                        else vm.swap("gem2pc", amt) { ok, msg -> if (ok) onDismiss() else error = msg }
                    },
                    modifier = Modifier.weight(1f),
                ) { Text("GEM → PC") }
            }
            Spacer(Modifier.height(24.dp))
        }
    }
}

/** F-HB-05 personal tasks (todo/doing/done). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TasksSheet(vm: HubViewModel, onDismiss: () -> Unit) {
    var title by remember { mutableStateOf("") }
    var editing by remember { mutableStateOf<HubTaskDto?>(null) }
    var deleting by remember { mutableStateOf<HubTaskDto?>(null) }
    var editTitle by remember { mutableStateOf("") }
    LaunchedEffect(Unit) { vm.loadTasks() }
    val tasks by vm.tasks.collectAsStateWithLifecycle()
    val pending by vm.taskMutationBusy.collectAsStateWithLifecycle()
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState())) {
            Text("Tasks", fontWeight = FontWeight.Bold, fontSize = 18.sp)
            Spacer(Modifier.height(8.dp))
            OutlinedTextField(
                value = title, onValueChange = { title = it.take(120) },
                label = { Text("New task (1–120)") }, modifier = Modifier.fillMaxWidth(),
            )
            Spacer(Modifier.height(6.dp))
            Button(
                enabled = !pending,
                onClick = {
                    if (title.isNotBlank()) {
                        val submitted = title
                        vm.createTask(title.trim()) { accepted -> if (accepted && title == submitted) title = "" }
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) { Text("Add task") }
            Spacer(Modifier.height(10.dp))
            listOf("doing", "todo", "done").forEach { col ->
                val colTasks = tasks?.tasks?.filter { it.status == col } ?: emptyList()
                Text(
                    (when (col) { "doing" -> "Doing"; "todo" -> "To do"; else -> "Done" }) + " · ${colTasks.size}",
                    fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(4.dp))
                if (colTasks.isEmpty()) Text("Nothing here.", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                colTasks.forEach { t ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(vertical = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(t.title, Modifier.weight(1f).clickable(enabled = !pending, onClickLabel = "Rename task") {
                            editing = t; editTitle = t.title
                        }, fontSize = 14.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        if (col != "todo") Text("‹", Modifier.clickable(enabled = !pending) { vm.moveTask(t, prevStatus(col)) }.padding(6.dp))
                        if (col != "done") Text("›", Modifier.clickable(enabled = !pending) { vm.moveTask(t, nextStatus(col)) }.padding(6.dp))
                        // R35 Neo - icon affordance instead of the old glyph button.
                        IconButton(
                            enabled = !pending,
                            onClick = { deleting = t },
                            modifier = Modifier.size(28.dp),
                        ) {
                            Icon(
                                PulseIcons.X,
                                contentDescription = "Delete task",
                                tint = EmberPalette.Signal,
                                modifier = Modifier.size(15.dp),
                            )
                        }
                    }
                }
                Spacer(Modifier.height(8.dp))
            }
            Spacer(Modifier.height(16.dp))
        }
    }

    editing?.let { task ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { if (!pending) editing = null },
            title = { Text("Rename task") },
            text = { OutlinedTextField(value = editTitle, onValueChange = { editTitle = it.take(120) }, label = { Text("Task title") }) },
            confirmButton = { androidx.compose.material3.TextButton(
                enabled = !pending && editTitle.isNotBlank() && tasks?.tasks?.contains(task) == true,
                onClick = { vm.renameTask(task, editTitle.trim()) { if (it) editing = null } },
            ) { Text("Save") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { editing = null }) { Text("Cancel") } },
        )
    }
    deleting?.let { task ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { deleting = null },
            title = { Text("Delete this task?") },
            text = { Text(task.title) },
            confirmButton = { androidx.compose.material3.TextButton(
                enabled = !pending && tasks?.tasks?.contains(task) == true,
                onClick = { deleting = null; vm.deleteTask(task) },
            ) { Text("Delete") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { deleting = null }) { Text("Cancel") } },
        )
    }

}

private fun prevStatus(s: String) = when (s) { "doing" -> "todo"; else -> "doing" }
private fun nextStatus(s: String) = when (s) { "todo" -> "doing"; else -> "done" }

/** F-HB-06 market (list + buy). */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun MarketSheet(vm: HubViewModel, onDismiss: () -> Unit) {
    var title by remember(vm.viewerId) { mutableStateOf("") }
    var price by remember(vm.viewerId) { mutableStateOf("") }
    var creating by remember(vm.viewerId) { mutableStateOf(false) }
    var error by remember(vm.viewerId) { mutableStateOf<String?>(null) }
    var confirmBuy by remember(vm.viewerId) { mutableStateOf<String?>(null) }
    LaunchedEffect(vm.viewerId) { vm.loadMarket() }
    val listings by vm.market.collectAsStateWithLifecycle()
    val marketBusy by vm.marketBusy.collectAsStateWithLifecycle()
    val walletBusy by vm.walletMutationBusy.collectAsStateWithLifecycle()
    val busy = marketBusy || walletBusy
    val loaded by vm.marketLoaded.collectAsStateWithLifecycle()
    val loading by vm.marketLoading.collectAsStateWithLifecycle()
    val loadError by vm.marketError.collectAsStateWithLifecycle()
    val actionError by vm.marketActionError.collectAsStateWithLifecycle()
    ModalBottomSheet(onDismissRequest = { if (!busy) onDismiss() }, sheetState = rememberModalBottomSheetState(confirmValueChange = { !busy || it != androidx.compose.material3.SheetValue.Hidden })) {
        Column(Modifier.padding(horizontal = 18.dp).verticalScroll(rememberScrollState())) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Market", fontWeight = FontWeight.Bold, fontSize = 18.sp, modifier = Modifier.weight(1f))
                TextButton(enabled = !busy, onClick = { creating = !creating }) { Text(if (creating) "Close" else "+ List") }
            }
            if (creating) {
                OutlinedTextField(enabled = !busy, value = title, onValueChange = { title = it.take(80) }, label = { Text("Title (1–80)") }, modifier = Modifier.fillMaxWidth())
                Spacer(Modifier.height(6.dp))
                OutlinedTextField(enabled = !busy, value = price, onValueChange = { price = it.filter(Char::isDigit).take(6) }, label = { Text("Price PC") }, modifier = Modifier.fillMaxWidth())
                error?.let {
                    Spacer(Modifier.height(6.dp))
                    Text(it, color = EmberPalette.Signal, fontSize = 13.sp)
                }
                Spacer(Modifier.height(8.dp))
                Button(
                    enabled = !busy,
                    onClick = {
                        val p = price.toLongOrNull() ?: 0
                        when {
                            title.isBlank() -> error = "Title must be 1–80 characters."
                            p !in 1..100_000 -> error = "Price must be a positive whole number (max 100,000 PC)."
                            else -> {
                                error = null
                                val sentTitle = title; val sentPrice = price
                                vm.createListing(title.trim(), p, null) { accepted ->
                                    if (accepted && title == sentTitle && price == sentPrice) { title = ""; price = ""; creating = false }
                                }
                            }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                ) { Text("Post listing") }
                Spacer(Modifier.height(10.dp))
            }
            actionError?.let { Text(it, color = EmberPalette.Signal) }
            if (loading) Text("Refreshing market…", color = MaterialTheme.colorScheme.onSurfaceVariant)
            loadError?.let { message ->
                Text(message, color = EmberPalette.Signal)
                TextButton(enabled = !busy && !loading, onClick = { vm.loadMarket() }) { Text("Retry") }
            }
            if (loaded && listings.isEmpty()) Text("Nothing on the market yet.", color = MaterialTheme.colorScheme.onSurfaceVariant)
            listings.forEach { l ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(Modifier.weight(1f)) {
                        Text(l.title, fontWeight = if (l.status == "open") FontWeight.SemiBold else FontWeight.Normal, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        Text(
                            "${l.price} PC · ${l.seller.name}" + if (l.mine) " · yours" else "",
                            fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    when {
                        l.status == "sold" -> Text("SOLD", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
                        l.mine -> Text("Yours", color = EmberPalette.Online, fontSize = 12.sp)
                        confirmBuy == l.id -> Row {
                            TextButton(onClick = { confirmBuy = null }) { Text("No") }
                            Button(enabled = !busy, onClick = { vm.buy(l); confirmBuy = null }) { Text("Buy") }
                        }
                        else -> OutlinedButton(enabled = !busy, onClick = { confirmBuy = l.id }) { Text("Buy") }
                    }
                }
            }
            Spacer(Modifier.height(24.dp))
        }
    }
}

/** F-HB-07 logs stream (≤80). */
@Composable
private fun LogsBody(logs: List<HubLogDto>) {
    Text("Logs", fontWeight = FontWeight.Bold, fontSize = 18.sp)
    Spacer(Modifier.height(8.dp))
    if (logs.isEmpty()) Text("No activity yet.", color = MaterialTheme.colorScheme.onSurfaceVariant)
    logs.forEach { l ->
        Row(Modifier.fillMaxWidth().padding(vertical = 5.dp)) {
            Box(
                Modifier.size(8.dp).clip(CircleShape).background(EmberPalette.Online).align(Alignment.CenterVertically),
            )
            Spacer(Modifier.width(8.dp))
            Column(Modifier.weight(1f)) {
                Text(l.message, fontSize = 13.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
                Text("${l.kind} · ${l.createdAt?.take(16)?.replace('T', ' ') ?: ""}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

/** F-HB-08/10 - apps matrix (bundled catalog, offline-browsable) + My apps. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun AppsSheet(
    catalog: HubCatalog,
    installs: Map<String, HubViewModel.AppInstallRow>,
    vm: HubViewModel,
    myAppsOnly: Boolean,
    onDismiss: () -> Unit,
    onOpenCommunity: (appId: String, name: String) -> Unit,
) {
    var query by remember { mutableStateOf("") }
    var category by remember { mutableStateOf<String?>(null) }
    var expanded by remember { mutableStateOf<HubCatalogApp?>(null) }

    val loading by vm.appsLoading.collectAsStateWithLifecycle()
    val failures by vm.appErrors.collectAsStateWithLifecycle()
    val verified = catalog.apps.all { installs[it.n.toString()] != null && failures["read:${it.n}"] == null }
    val visible = catalog.apps
        .filter { !myAppsOnly || (installs[it.n.toString()]?.installed == true) }
        .filter { category == null || it.category == category }
        .filter { query.isBlank() || it.name.contains(query.trim(), ignoreCase = true) }

    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.padding(horizontal = 14.dp)) {
            Text(
                if (myAppsOnly) "My apps" else "Mini apps",
                fontWeight = FontWeight.Bold, fontSize = 18.sp,
                modifier = Modifier.padding(horizontal = 4.dp),
            )
            Text(
                if (myAppsOnly) "Installed & connected apps"
                else "${catalog.apps.size} apps · ${catalog.categories.size} categories - browsable offline",
                color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp,
                modifier = Modifier.padding(horizontal = 4.dp),
            )
            Spacer(Modifier.height(8.dp))
            if (!myAppsOnly) {
                OutlinedTextField(
                    value = query, onValueChange = { query = it.take(30) },
                    label = { Text("Search apps") }, modifier = Modifier.fillMaxWidth(),
                )
                Spacer(Modifier.height(8.dp))
                Row(Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = 4.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    CategoryChip(label = "All", selected = category == null) { category = null }
                    catalog.categories.forEach { c ->
                        CategoryChip(label = c.label, selected = category == c.label) { category = c.label }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            if (loading) Text("Checking connections…", color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (!loading && !verified) {
                Text("Connections could not all be verified. Previously confirmed apps are kept.", color = MaterialTheme.colorScheme.error)
                TextButton(onClick = { vm.loadMyApps(catalog) }) { Text("Retry") }
            }
            if (visible.isEmpty() && (!myAppsOnly || (verified && !loading))) {
                Text(
                    if (myAppsOnly) "No apps connected yet - open Mini apps to connect."
                    else "No apps match.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 4.dp),
                )
            }
            LazyVerticalGrid(
                columns = GridCells.Adaptive(88.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier.height(((visible.size / 3 + 1) * 108).coerceAtMost(360).dp),
            ) {
                items(visible, key = { it.n }) { app ->
                    val installed = installs[app.n.toString()]?.installed == true
                    Column(
                        Modifier
                            .clip(RoundedCornerShape(14.dp))
                            .background(EmberPalette.ChipFill)
                            .clickable { expanded = app }
                            .padding(10.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Box(
                            Modifier
                                .size(38.dp)
                                .clip(CircleShape)
                                .background(Brush.linearGradient(listOf(EmberPalette.Deep, EmberPalette.BackdropMid))),
                            contentAlignment = Alignment.Center,
                        ) { Text(app.name.take(1), color = Color.White, fontWeight = FontWeight.Bold) }
                        Spacer(Modifier.height(4.dp))
                        Text(app.name, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, textAlign = androidx.compose.ui.text.style.TextAlign.Center)
                        if (installed) {
                            Text("connected", fontSize = 10.sp, color = EmberPalette.Online)
                        }
                    }
                }
            }
            Spacer(Modifier.height(20.dp))
        }
    }

    expanded?.let { app ->
        // R5-B ITEM 3 - the deep app-detail sheet (Overview | Community |
        // Connectors + installer stack + related rail). Same mutations,
        // same community handoff; tapping a related app swaps the detail.
        AppDetailSheet(
            app = app,
            catalog = catalog,
            installs = installs,
            vm = vm,
            onDismiss = { expanded = null },
            onOpenCommunity = onOpenCommunity,
            onOpenRelated = { relatedApp -> expanded = relatedApp },
        )
    }
}

@Composable
private fun CategoryChip(label: String, selected: Boolean, onClick: () -> Unit) {
    Text(
        label,
        Modifier
            .clip(RoundedCornerShape(999.dp))
            .background(if (selected) EmberPalette.Deep else EmberPalette.ChipFill)
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 6.dp),
        color = if (selected) Color(0xFF1C1410) else MaterialTheme.colorScheme.onSurface,
        fontSize = 12.sp,
    )
}
