package app.pulse.protocol

import org.junit.jupiter.api.Assertions.*
import org.junit.jupiter.api.Test

class ProfileTreeWireTest {
    // Synthetic day three from the actual Go projector; no subject, bearer, social records or activity.
    private val organ = """{"space":{"convention":"gltf-rh-y-up","unit":"meter","origin":"root-collar","localBasis":"shortest-arc:+Y-to-direction"},"sceneKey":"cedd15839d1135d0aaeadeb5","scopeKey":"ec369525e835dbeee44c72a0","transition":"current-grants-only-v1","version":1,"season":"spring","stems":[{"key":"9b29ed808f286573c4d37b74","site":0,"lengthQ":21,"radiusQ":3,"angleMilliTurns":6,"parentAlong":0,"localDirection":[0,1,0],"lengthM":0.0525,"baseRadiusM":0.0012000000000000001,"tipRadiusM":0.0007920000000000001},{"key":"a4c2e3cb5a5ed84c449d0d55","parent":"9b29ed808f286573c4d37b74","site":0,"lengthQ":3,"radiusQ":2,"angleMilliTurns":188,"parentAlong":1,"localDirection":[0.09005278466631654,0.9902680687415703,-0.106111488561242],"lengthM":0.0075,"baseRadiusM":0.0008,"tipRadiusM":0.000528}],"leaves":[{"key":"ba4be119ddff228bf69f841e","stem":"a4c2e3cb5a5ed84c449d0d55","side":0,"areaQ":4,"autumnPigmentQ":0,"mount":{"along":0.76,"azimuthRad":5.416105734788804}},{"key":"4bfb1775828f3ba12bb0aac2","stem":"a4c2e3cb5a5ed84c449d0d55","side":1,"areaQ":4,"autumnPigmentQ":0,"mount":{"along":0.8,"azimuthRad":2.2745130811990104}}],"flowers":[],"birds":[],"habitat":[]}"""
    private fun decode(value: String, visitor: Boolean = false) = ProfileTreeWire.frame(value.encodeToByteArray(),visitor)
    @Test fun acceptsProjectorFrameAndSeparatesPermissions() {
        val source = decode(organ)
        assertEquals(2,source.stems.size)
        assertEquals(2,source.leaves.size)
        assertEquals(source.stems[1].key,source.leaves.first().stem)
        assertFalse(source.sharesRenderScope(decode(organ.replace(source.scopeKey,"000000000000000000000000"))))
        assertFalse(decode(organ.replace("0.76","0.77")).canInterpolateFrom(source))
        assertTrue(source.sharesRenderScope(decode(organ.replace("spring","summer"))))
        assertThrows(Exception::class.java) { decode(organ,true) } // an owner-only frame is not a visitor grant
    }
    @Test fun permitsOnlyTheCurrentlyScopedFlowerAndSingleVisitorBird() {
        // A schema vector, not a claim about a network authorization or a real user's activity.
        val flower = """{"key":"26c26c93b723c372e1815bc8","stem":"9b29ed808f286573c4d37b74","kind":"story-flower","mount":{"along":0.648359375,"azimuthRad":5.445823544592512}}"""
        val bird = """{"key":"fa6127bcc050d81b87b5010f","stem":"9b29ed808f286573c4d37b74","kind":"resident-bird","mount":{"along":0.7675,"azimuthRad":1.361791444445478}}"""
        val visitor = organ.replace("cedd15839d1135d0aaeadeb5","97d518f346448571c7995f2a").replace("ec369525e835dbeee44c72a0","b4b6b8262a0162dae56f77d5")
            .replace("\"flowers\":[]","\"flowers\":["+flower+"]").replace("\"birds\":[]","\"birds\":["+bird+"]")
        val f = decode(visitor,true)
        assertEquals("26c26c93b723c372e1815bc8",f.flowers.single().key)
        assertEquals(f.stems.first().key,f.flowers.single().stem)
        assertFalse(f.canInterpolateFrom(decode(organ)))
        val extra = bird.replace("fa6127bcc050d81b87b5010f","00112233445566778899aabb")
        assertThrows(Exception::class.java) { decode(visitor.replace(bird,bird+","+extra),true) }
        assertThrows(Exception::class.java) { decode(visitor.replace("story-flower","biological-flower"),true) }
        assertThrows(Exception::class.java) { decode(visitor.replace("26c26c93b723c372e1815bc8",f.stems.first().key),true) }
    }
    @Test fun rejectsCorruptionAndUnrecognizedPayloads() {
        for ((from,to) in listOf(
            "\"version\":1" to "\"version\":2",
            "\"version\":1" to "\"version\":\"1\"",
            "\"version\":1" to "\"version\":2,\"version\":1",
            "\"season\":\"spring\"" to "\"season\":\"spring\",\"caption\":\"not-permitted-on-wire\"",
            "\"parent\":\"9b29ed808f286573c4d37b74\"" to "\"parent\":\"a4c2e3cb5a5ed84c449d0d55\"",
            "\"side\":1" to "\"side\":0",
            "0.0525" to "0.0527",
            "\"along\":0.76" to "\"along\":3",
            "\"areaQ\":4" to "\"areaQ\":-1",
            "5.416105734788804" to "6.4",
        )) {
            val altered = organ.replace(from,to)
            assertNotEquals(organ,altered)
            assertThrows(Exception::class.java) { decode(altered) }
        }
    }
    @Test fun residentWitnessHasOneExactPrivateShape() {
        val scene="1".repeat(24); val before="2".repeat(24); val next="3".repeat(24); val event="4".repeat(24)
        val good="""{"treeResidentReceipt":{"version":1,"kind":"accepted","eventKey":"$event","sceneKey":"$scene","fromScopeKey":"$before","toScopeKey":"$next"}}"""
        fun read(s:String, kind:String="accepted")=ProfileTreeWire.directResidentScope(s.encodeToByteArray(),kind,scene,before)
        assertEquals(next,read(good))
        assertEquals(next,read(good.replace("accepted","removed"),"removed"))
        for (bad in listOf("{}",good.replace("accepted","removed"),good.replace(scene,next),good.replace(before,next),
            good.replace(next,before),good.replace(event,"bad"),good.replace("\"version\":1","\"version\":true"),
            good.replace("\"version\":1","\"version\":2,\"version\":1"),
            good.replace("\"version\":1","\"version\":1,\"tier\":\"unknown\"")," ".repeat(8192)+good)) {
            assertNull(read(bad))
        }
    }
    @Test fun consentRequiresARealRevisionAndStrictTypes() {
        val baseline="""{"active":false,"revision":0,"policyVersion":1,"canEnroll":false}"""
        assertEquals(0L,ProfileTreeWire.consent(baseline.encodeToByteArray()).revision)
        for (invalid in listOf(baseline.replace("false","true"),baseline.replace("false","\"false\""),
            baseline.replace("policyVersion\":1","policyVersion\":2"),baseline.replace("revision\":0","revision\":-1"))) {
            assertThrows(Exception::class.java) { ProfileTreeWire.consent(invalid.encodeToByteArray()) }
        }
    }
}
