package app.pulse.data.repository

import app.pulse.domain.repository.PulseRepository
import java.lang.reflect.Proxy
import java.util.UUID
import org.junit.Assert.*
import org.junit.Test

class ProfileTreeRouteFenceTest {
    @Suppress("UNCHECKED_CAST")
    @Test fun accountRoundTripNeverResurrectsSurfaceRevision() {
        var captured: (() -> UUID?)? = null
        fun source(owner: String) = Proxy.newProxyInstance(PulseRepository::class.java.classLoader,
            arrayOf(PulseRepository::class.java)) { proxy, method, args ->
            when (method.name) {
                "getViewerId" -> owner
                "boundProfileTree" -> { captured = args!![1] as () -> UUID?; null }
                "equals" -> proxy === args?.firstOrNull()
                "hashCode" -> System.identityHashCode(proxy)
                else -> null
            }
        } as PulseRepository
        val a = source("a"); val b = source("b")
        val r = AccountRepositoryRouter(a, { if (it=="a") a else b }, { a }).repository
        val original = UUID.randomUUID()
        r.boundProfileTree("subject") { original }
        val old = requireNotNull(captured)
        assertEquals(original,old())
        r.start("b"); assertNull(old())
        r.start("a"); assertNull(old())
        r.boundProfileTree("subject") { original }
        assertEquals(original,requireNotNull(captured)())
        r.stop(); assertNull(requireNotNull(captured)())
    }
}
