package app.pulse.android

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import org.junit.Assert.*
import org.junit.Test

class ShareInPresentationTest {
    private data class Entry(val id: String)
    private fun workers() = Executors.newFixedThreadPool(2).asCoroutineDispatcher()
    private fun waitFor(gate: CountDownLatch) = check(gate.await(5, TimeUnit.SECONDS))

    @Test fun recoveryDoesNotBlockTheCallerAndRunsOnTheDiskDispatcher() = runBlocking {
        val caller = Thread.currentThread()
        val worker = CompletableDeferred<Thread>()
        val finish = CountDownLatch(1)
        workers().use { disk ->
            val queue = ShareInPresentation<Entry>(Entry::id, {
                worker.complete(Thread.currentThread()); waitFor(finish); Entry("old")
            }, disk)
            try {
                val pending = launch { queue.restore() }
                assertNotSame(caller, withTimeout(5_000) { worker.await() })
                assertNull(queue.current.value)
                finish.countDown(); pending.join()
                assertEquals("old", queue.current.value?.id)
            } finally { finish.countDown() }
        }
    }

    @Test fun acceptedNewEntryInvalidatesAStaleScanEvenAfterThePickerIsDismissed() = runBlocking {
        val started = CompletableDeferred<Unit>()
        val finish = CountDownLatch(1)
        workers().use { disk ->
            val queue = ShareInPresentation<Entry>(Entry::id, {
                started.complete(Unit); waitFor(finish); Entry("old")
            }, disk)
            try {
                val pending = launch { queue.restore() }
                withTimeout(5_000) { started.await() }
                queue.presentNew(Entry("new"))
                queue.presentNew(Entry("unrelated"))
                queue.dismiss("unrelated")
                assertEquals("new", queue.current.value?.id)
                queue.dismiss("new")
                finish.countDown(); pending.join()
                assertNull(queue.current.value)
            } finally { finish.countDown() }
        }
    }

    @Test fun theNewestRecoveryWinsWhenTwoDiskReadsFinishOutOfOrder() = runBlocking {
        val busy = CompletableDeferred<Unit>()
        val finish = CountDownLatch(1)
        val requests = AtomicInteger()
        workers().use { disk ->
            val queue = ShareInPresentation<Entry>(Entry::id, {
                when (requests.incrementAndGet()) {
                    1 -> { busy.complete(Unit); waitFor(finish); Entry("stale") }
                    else -> Entry("current")
                }
            }, disk)
            try {
                val pending = launch { queue.restore() }
                withTimeout(5_000) { busy.await() }
                queue.restore()
                assertEquals("current", queue.current.value?.id)
                queue.dismiss("current")
                finish.countDown(); pending.join()
                assertNull(queue.current.value)
            } finally { finish.countDown() }
        }
    }

    @Test fun anActivePickerIsNotReadOrReplacedByRecovery() = runBlocking {
        workers().use { disk ->
            val queue = ShareInPresentation<Entry>(Entry::id, { error("must not scan while visible") }, disk)
            queue.presentNew(Entry("active"))
            queue.dismiss("different")
            queue.restore()
            assertEquals("active", queue.current.value?.id)
        }
    }

    @Test fun aCancelledActivityRecoveryCannotPublishACompletedDiskRead() = runBlocking {
        val start = CompletableDeferred<Unit>()
        val finish = CountDownLatch(1)
        workers().use { disk ->
            val queue = ShareInPresentation<Entry>(Entry::id, {
                start.complete(Unit); waitFor(finish); Entry("old")
            }, disk)
            try {
                val pending = launch { queue.restore() }
                withTimeout(5_000) { start.await() }
                pending.cancel()
                finish.countDown()
                pending.cancelAndJoin()
                assertNull(queue.current.value)
            } finally { finish.countDown() }
        }
    }
}
