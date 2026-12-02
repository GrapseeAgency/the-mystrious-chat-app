package app.pulse.protocol

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.Test
import kotlinx.serialization.SerializationException

class AnuxeveSocialWireTest {
    @Test fun pairRejectsForeignAndStaleReceipts() {
        val p=AnuxevePairDto("a","b","connected",3)
        assertEquals(p, AnuxeveSocialWire.pair(p,"a","b","accept",2))
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.pair(p,"b","a") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.pair(p,"a","b","accept",1) }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.pair(p,"a","b","decline",2) }
    }
    @Test fun pageRejectsSelfDuplicatesAndInvalidCursor() {
        val p=AnuxeveConnectionDto("b","B",null,"incoming",1)
        val page=AnuxeveConnectionsDto("a",listOf(p),null)
        assertEquals(page,AnuxeveSocialWire.page(page,"a",""))
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.page(page.copy(connections=listOf(p,p)),"a","") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.page(page.copy(nextCursor="b"),"a","") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.page(page,"a","b") }
    }
    @Test fun treeRejectsFabricatedAndForeignCounters() {
        val t=AnuxeveTreeDto("a",2,1,2,2,1,10)
        assertEquals(t,AnuxeveSocialWire.tree(t,"a"))
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t,"b") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t.copy(birds=5),"a") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t.copy(stage=9),"a") }
    }
}
