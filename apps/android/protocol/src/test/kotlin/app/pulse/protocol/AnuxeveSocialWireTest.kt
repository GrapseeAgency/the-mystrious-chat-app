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
    @Test fun oneShotReceiptMustMatchSignalAndExactRevision() {
        val receipt = AnuxevePairDto("a", "b", "connected", 4, "flare", true, "spark",
            AnuxeveAutoAcceptRuleDto("off", 0))
        assertEquals(receipt, AnuxeveSocialWire.pair(receipt, "a", "b", "flare", 3))
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.pair(receipt, "a", "b", "spark", 3) }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.pair(receipt, "a", "b", "flare", 2) }
        assertThrows(SerializationException::class.java) {
            AnuxeveSocialWire.pair(receipt.copy(autoAcceptRule = null), "a", "b", "flare", 3)
        }
        assertThrows(SerializationException::class.java) {
            AnuxeveSocialWire.pair(receipt.copy(autoAcceptRule = AnuxeveAutoAcceptRuleDto("spark", 0)), "a", "b")
        }
    }

    @Test fun rulePageValidatesOwnerOrderAndCursor() {
        val row = AnuxeveAutoAcceptEntryDto("b", "B", "b", "spark", 1)
        val page = AnuxeveAutoAcceptPageDto("a", listOf(row), null)
        assertEquals(page, page.confirmed("a", ""))
        assertThrows(IllegalArgumentException::class.java) { page.confirmed("c", "") }
        assertThrows(IllegalArgumentException::class.java) { page.confirmed("a", "b") }
        assertThrows(IllegalArgumentException::class.java) { page.copy(nextCursor = "b").confirmed("a", "") }
        assertThrows(IllegalArgumentException::class.java) { page.copy(rules = listOf(row, row)).confirmed("a", "") }
        assertThrows(IllegalArgumentException::class.java) { page.copy(rules = listOf(row.copy(signal = "off"))).confirmed("a", "") }
    }

    @Test fun treeRejectsFabricatedAndForeignCounters() {
        val t=AnuxeveTreeDto("a",2,1,2,2,1,10)
        assertEquals(t,AnuxeveSocialWire.tree(t,"a"))
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t,"b") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t.copy(birds=5),"a") }
        assertThrows(SerializationException::class.java) { AnuxeveSocialWire.tree(t.copy(stage=9),"a") }
    }
}
