package app.pulse.android.mirror

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.net.Uri
import java.util.concurrent.atomic.AtomicBoolean
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NativePlayStoreCatalog
import app.pulse.protocol.NativePlayStoreOffer
import com.android.billingclient.api.*
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull
import java.time.Period
import java.util.UUID
import kotlin.coroutines.resume

@Composable
internal fun NativePlayMembershipPanel(repository: PulseRepository, owner: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey() ?: return
    val binding = remember(repository, owner, epoch) { repository.boundMembership() } ?: return
    val appId = LocalContext.current.packageName
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    var catalog by remember(binding) { mutableStateOf<NativePlayStoreCatalog?>(null) }
    var failed by remember(binding) { mutableStateOf(false) }
    var retry by remember(binding) { mutableIntStateOf(0) }

    LaunchedEffect(binding, phase, retry) {
        if (!phase.isAtLeast(Lifecycle.State.RESUMED) || binding.attachmentSessionKey() != epoch || catalog != null) return@LaunchedEffect
        failed = false
        val read = binding.nativePlayStoreCatalog(appId, forRestore = true).getOrNull()
        if (binding.attachmentSessionKey() != epoch) return@LaunchedEffect
        catalog = read?.takeIf { it.ownerId == owner }
        failed = catalog == null
    }
    if (binding.attachmentSessionKey() != epoch) return
    Card(modifier.fillMaxWidth()) {
        Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Google Play membership", style = MaterialTheme.typography.titleMedium)
            val reviewed = catalog
            when {
                reviewed?.available == true -> PlayMembershipCheckout(binding, reviewed, epoch)
                reviewed != null -> {
                    Text("Membership is unavailable for this sign-in.", style = MaterialTheme.typography.bodySmall)
                    TextButton(enabled = phase.isAtLeast(Lifecycle.State.RESUMED), onClick = {
                        catalog = null
                        retry++
                    }) { Text("Reload Google Play membership") }
                }
                failed -> TextButton(onClick = { retry++ }) { Text("Reload Google Play membership") }
                else -> Text("Checking membership options…", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

private data class PlayOption(
    val plan: NativePlayStoreOffer,
    val product: ProductDetails,
    val offer: ProductDetails.SubscriptionOfferDetails,
)

@Composable
private fun PlayMembershipCheckout(binding: PulseRepository, catalog: NativePlayStoreCatalog, epoch: String) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val scope = rememberCoroutineScope()
    var client by remember(binding, catalog) { mutableStateOf<BillingClient?>(null) }
    var choices by remember(binding, catalog) { mutableStateOf<List<PlayOption>?>(null) }
    var owned by remember(binding, catalog) { mutableStateOf<List<Purchase>?>(null) }
    var foreignMembership by remember(binding, catalog) { mutableStateOf(false) }
    var busy by remember(binding, catalog) { mutableStateOf(false) }
    var awaitingStore by remember(binding, catalog) { mutableStateOf(false) }
    var notice by remember(binding, catalog) { mutableStateOf<String?>(null) }
    var retry by remember(binding, catalog) { mutableIntStateOf(0) }
    fun current() = binding.viewerId == catalog.ownerId && binding.attachmentSessionKey() == epoch
    fun foreground() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    fun known(purchase: Purchase): Boolean =
        purchase.products.any { id -> catalog.offers.any { it.productId == id } }
    fun owns(purchase: Purchase): Boolean =
        purchase.accountIdentifiers?.obfuscatedAccountId == catalog.accountBinding && known(purchase)
    fun sameStoreSnapshot(rows: List<Purchase>) {
        foreignMembership = rows.any { known(it) && !owns(it) &&
            it.purchaseState in setOf(Purchase.PurchaseState.PURCHASED, Purchase.PurchaseState.PENDING) }
        owned = rows.filter(::owns)
    }

    suspend fun confirm(rows: List<Purchase>) {
        if (!current()) return
        val matching = rows.filter(::owns)
        val purchased = matching.filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }
            .distinctBy { it.purchaseToken }.take(8)
        if (purchased.isEmpty()) {
            notice = if (matching.any { it.purchaseState == Purchase.PurchaseState.PENDING })
                "Google Play is waiting for payment confirmation."
            else if (foreignMembership) "Restore using the Anuxeve account that made this purchase."
            else "No Google Play purchase was found for this Anuxeve account."
            return
        }
        var tier: String? = null
        for (payment in purchased) {
            if (!current()) return
            val result = binding.claimNativePlaySubscription(payment.purchaseToken, UUID.randomUUID().toString()).getOrNull()
            if (!current()) return
            if (result?.eligible == true && (tier == null || result.tier == "elite")) tier = result.tier
        }
        notice = tier?.let { "Membership confirmed: " + it.replaceFirstChar { c -> c.uppercaseChar() } }
            ?: "Membership wasn’t confirmed. If you purchased it, use Restore membership; don’t buy it again."
    }

    DisposableEffect(context, catalog, binding, epoch, retry) {
        var resident = true
        owned = null
        choices = null
        val store = BillingClient.newBuilder(context.applicationContext)
            .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().enablePrepaidPlans().build())
            .enableAutoServiceReconnection()
            .setListener { result, purchases ->
                scope.launch {
                    if (!resident || !current()) return@launch
                    awaitingStore = false
                    when (result.responseCode) {
                        BillingClient.BillingResponseCode.OK -> {
                            busy = true
                            try {
                                val confirmed = withTimeoutOrNull(8_000) { playPurchases(client ?: return@withTimeoutOrNull null) }
                                if (!resident || !current()) return@launch
                                if (confirmed != null) sameStoreSnapshot(confirmed)
                                confirm((purchases.orEmpty() + confirmed.orEmpty()).distinctBy { it.purchaseToken })
                            } finally { busy = false }
                        }
                        BillingClient.BillingResponseCode.USER_CANCELED -> Unit
                        BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED ->
                            notice = "Google Play already has a purchase. Use Restore membership."
                        else -> notice = "Google Play didn’t confirm a purchase."
                    }
                }
            }.build()
        client = store
        val initialization = scope.launch {
            val connected = withTimeoutOrNull(8_000) { connectPlayBilling(store) } == true
            if (!resident || !current()) return@launch
            if (!connected) {
                choices = emptyList()
                notice = "Couldn’t connect to Google Play."
                return@launch
            }
            val purchases = withTimeoutOrNull(8_000) { playPurchases(store) }
            val products = withTimeoutOrNull(8_000) { playProducts(store, catalog.offers.map { it.productId }.distinct()) }
            if (!resident || !current()) return@launch
            if (purchases != null) sameStoreSnapshot(purchases)
            choices = catalog.offers.mapNotNull { plan ->
                val product = products?.singleOrNull { it.productId == plan.productId } ?: return@mapNotNull null
                val offer = product.subscriptionOfferDetails?.singleOrNull {
                    it.basePlanId == plan.basePlanId && it.offerId == null
                } ?: return@mapNotNull null
                if (offer.pricingPhases.pricingPhaseList.isEmpty()) return@mapNotNull null
                PlayOption(plan, product, offer)
            }.sortedWith(compareBy<PlayOption> { it.plan.tier }.thenBy { it.product.name })
            if (choices.isNullOrEmpty()) notice = "No matching membership plans are available from Google Play."
        }
        onDispose {
            resident = false
            initialization.cancel()
            store.endConnection()
            if (client === store) client = null
        }
    }

    val store = client
    val playing = phase.isAtLeast(Lifecycle.State.RESUMED)
    val currentPurchases = owned.orEmpty().filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }
    val pending = owned.orEmpty().any { it.purchaseState == Purchase.PurchaseState.PENDING }
    val activeLine = currentPurchases.singleOrNull()
    binding.boundMembershipGateway()?.let { gateway ->
        app.pulse.android.AnuxeveLegalLinks(gateway, catalog.checkoutPolicyVersion.takeIf { catalog.checkoutReady })
    }
    if (catalog.otherPaidStore == "apple") {
        Text("This Anuxeve account has an App Store membership. Manage it in the App Store before buying here.",
            style = MaterialTheme.typography.bodySmall)
    } else if (!catalog.checkoutReady) {
        Text("New purchases are unavailable. You can still restore an existing membership.", style = MaterialTheme.typography.bodySmall)
    }
    for (option in choices.orEmpty().takeIf { catalog.checkoutReady }.orEmpty()) {
        val price = option.offer.pricingPhases.pricingPhaseList.joinToString(" · ") {
            it.formattedPrice + " " + playPeriod(it.billingPeriod)
        }
        val sameProduct = activeLine?.products?.contains(option.product.productId) == true
        val canBuy = owned != null && !foreignMembership && !busy && !awaitingStore && !pending &&
            currentPurchases.size <= 1 && !sameProduct
        Button(enabled = playing && canBuy && store?.isReady == true, onClick = {
            val activity = context.playActivity() ?: return@Button
            val ready = store?.takeIf { it.isReady } ?: return@Button
            if (!foreground() || !current() || !canBuy) return@Button
            val item = BillingFlowParams.ProductDetailsParams.newBuilder()
                .setProductDetails(option.product).setOfferToken(option.offer.offerToken)
            val flow = BillingFlowParams.newBuilder().setObfuscatedAccountId(catalog.accountBinding)
            if (activeLine != null) {
                val old = activeLine.products.filter { id -> catalog.offers.any { it.productId == id } }
                    .singleOrNull() ?: return@Button
                val elite = catalog.offers.any { it.tier == "elite" && it.productId == old }
                val replacement = if (elite && option.plan.tier == "pro")
                    BillingFlowParams.ProductDetailsParams.SubscriptionProductReplacementParams.ReplacementMode.WITHOUT_PRORATION
                else BillingFlowParams.ProductDetailsParams.SubscriptionProductReplacementParams.ReplacementMode.WITH_TIME_PRORATION
                item.setSubscriptionProductReplacementParams(
                    BillingFlowParams.ProductDetailsParams.SubscriptionProductReplacementParams.newBuilder()
                        .setOldProductId(old).setReplacementMode(replacement).build(),
                )
                flow.setSubscriptionUpdateParams(BillingFlowParams.SubscriptionUpdateParams.newBuilder()
                    .setOldPurchaseToken(activeLine.purchaseToken).build())
            }
            notice = null
            busy = true
            val reviewedPurchases = owned
            scope.launch {
                try {
                    val latest = withTimeoutOrNull(6_000) {
                        binding.nativePlayStoreCatalog(catalog.applicationId).getOrNull()
                    }
                    if (!foreground() || !current() || client !== ready || !ready.isReady ||
                        activity.isFinishing || activity.isDestroyed || awaitingStore || foreignMembership ||
                        owned != reviewedPurchases) return@launch
                    if (latest == null || !latest.checkoutReady || latest.checkoutPolicyVersion != catalog.checkoutPolicyVersion ||
                        latest.accountBinding != catalog.accountBinding || latest.offers != catalog.offers) {
                        notice = if (latest?.otherPaidStore == "apple") {
                            "An App Store membership is already active on this Anuxeve account."
                        } else "Checkout couldn’t be confirmed. Reopen membership options and review the current policies."
                        return@launch
                    }
                    val outcome = ready.launchBillingFlow(activity, flow.setProductDetailsParamsList(listOf(item.build())).build())
                    awaitingStore = outcome.responseCode == BillingClient.BillingResponseCode.OK
                    if (!awaitingStore && outcome.responseCode != BillingClient.BillingResponseCode.USER_CANCELED)
                        notice = "Google Play could not open this membership."
                } finally { busy = false }
            }
        }) {
            Text((if (activeLine == null) option.product.name else "Change to " + option.product.name) + " · " + price)
        }
    }
    if (choices == null || busy) Text("Checking Google Play membership…", style = MaterialTheme.typography.bodySmall)
    TextButton(enabled = playing && !busy && store?.isReady == true, onClick = {
        val ready = store?.takeIf { it.isReady } ?: return@TextButton
        if (!foreground() || !current()) return@TextButton
        busy = true; awaitingStore = false
        scope.launch {
            try {
                val result = withTimeoutOrNull(8_000) { playPurchases(ready) }
                if (!current()) return@launch
                if (result == null) notice = "Couldn't check Google Play. Try restoring again." else confirm(result)
            } finally { busy = false }
        }
    }) { Text("Restore membership") }
    if (foreignMembership) Text("A Google Play purchase is linked to another Anuxeve sign-in.")
    TextButton(enabled = playing && !busy && !awaitingStore, onClick = {
        if (foreground() && current()) {
            val address = Uri.parse("https://play.google.com/store/account/subscriptions").buildUpon()
                .appendQueryParameter("package", catalog.applicationId).build()
            runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, address).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
                .onFailure { notice = "Google Play could not open subscription settings." }
        }
    }) { Text("Manage on Google Play") }
    if (choices.isNullOrEmpty() && !busy && !awaitingStore) TextButton(onClick = { retry++ }) { Text("Retry") }
    Text("Google Play shows renewal and cancellation details before purchase.", style = MaterialTheme.typography.bodySmall)
    notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
}

private fun Context.playActivity(): Activity? {
    var value: Context? = this
    repeat(12) {
        when (val current = value) {
            is Activity -> return current
            is ContextWrapper -> value = current.baseContext
            else -> return null
        }
    }
    return null
}

private fun playPeriod(raw: String): String = runCatching {
    val period = Period.parse(raw)
    val unit = when {
        period.years > 0 -> period.years to "year"
        period.months > 0 -> period.months to "month"
        period.days > 0 && period.days % 7 == 0 -> period.days / 7 to "week"
        else -> period.days to "day"
    }
    if (unit.first == 1) "per " + unit.second else "every " + unit.first + " " + unit.second + "s"
}.getOrDefault("per billing period")

private suspend fun connectPlayBilling(client: BillingClient): Boolean = suspendCancellableCoroutine { waiting ->
    val finished = AtomicBoolean()
    fun finish(value: Boolean) { if (finished.compareAndSet(false, true) && waiting.isActive) waiting.resume(value) }
    client.startConnection(object : BillingClientStateListener {
        override fun onBillingSetupFinished(result: BillingResult) {
            finish(result.responseCode == BillingClient.BillingResponseCode.OK)
        }
        override fun onBillingServiceDisconnected() { finish(false) }
    })
}

private suspend fun playPurchases(client: BillingClient): List<Purchase>? = suspendCancellableCoroutine { waiting ->
    val query = QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.SUBS).build()
    client.queryPurchasesAsync(query) { result, purchases ->
        if (waiting.isActive) waiting.resume(purchases.takeIf { result.responseCode == BillingClient.BillingResponseCode.OK })
    }
}

private suspend fun playProducts(client: BillingClient, ids: List<String>): List<ProductDetails>? = suspendCancellableCoroutine { waiting ->
    val query = QueryProductDetailsParams.newBuilder().setProductList(ids.map {
        QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(BillingClient.ProductType.SUBS).build()
    }).build()
    client.queryProductDetailsAsync(query) { result, payload ->
        if (waiting.isActive) waiting.resume(payload.productDetailsList.takeIf { result.responseCode == BillingClient.BillingResponseCode.OK })
    }
}
