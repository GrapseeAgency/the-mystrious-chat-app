package app.pulse.data.local

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.*
import java.io.File
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.first
import org.junit.Assert.*
import org.junit.Test

class LocalReviewVaultClaimTest {
    private val vault = stringPreferencesKey("test.vault")
    private val viewer = stringPreferencesKey("test.viewer")

    private suspend fun withStore(test: suspend (DataStore<Preferences>) -> Unit) {
        val f = File.createTempFile("review-claim", ".preferences_pb").apply { delete() }
        val job = SupervisorJob()
        try {
            test(PreferenceDataStoreFactory.create(scope = CoroutineScope(Dispatchers.IO + job)) { f })
        } finally { job.cancelAndJoin(); f.delete() }
    }

    @Test fun twoConcurrentClaimsEncryptOnlyOnceAndDoNotWriteAnIdentityMirror() = runBlocking {
        withStore { store ->
            val encryptions = AtomicInteger()
            val results = coroutineScope { listOf("cipher-a", "cipher-b").map { value ->
                async(Dispatchers.Default) {
                    value to claimLocalReviewVault(store, vault, viewer) { encryptions.incrementAndGet(); value }
                }
            }.awaitAll() }
            assertEquals(1, encryptions.get())
            assertEquals(results.single { it.second }.first, store.data.first()[vault])
            assertNull(store.data.first()[viewer])
        }
    }

    @Test fun occupiedOpaqueVaultOrViewerIsPreservedAndEncryptionNeverRuns() = runBlocking {
        withStore { store ->
            store.edit { it[vault] = "opaque-unknown" }
            assertFalse(claimLocalReviewVault(store, vault, viewer) { error("must not encrypt") })
            assertEquals("opaque-unknown", store.data.first()[vault])
            store.edit { it.remove(vault); it[viewer] = "different-local-account" }
            assertFalse(claimLocalReviewVault(store, vault, viewer) { error("must not encrypt") })
            assertEquals("different-local-account", store.data.first()[viewer]); assertNull(store.data.first()[vault])
        }
    }

    @Test fun encryptionFailureLeavesTheVaultAndViewerUnclaimed() = runBlocking {
        withStore { store ->
            assertTrue(runCatching { claimLocalReviewVault(store, vault, viewer) { error("synthetic unavailable key") } }.isFailure)
            assertNull(store.data.first()[vault]); assertNull(store.data.first()[viewer])
        }
    }
}
