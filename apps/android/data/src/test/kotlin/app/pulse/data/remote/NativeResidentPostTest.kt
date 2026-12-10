package app.pulse.data.remote

import app.pulse.core.result.PulseResult
import io.ktor.client.HttpClient
import io.ktor.client.engine.mock.MockEngine
import io.ktor.client.engine.mock.respond
import io.ktor.http.*
import io.ktor.http.content.OutgoingContent
import kotlinx.coroutines.test.runTest
import org.junit.Assert.*
import org.junit.Test

class NativeResidentPostTest {
    @Test fun onlyDirectExactPostMayCarryEvidence() = runTest {
        val op = "01234567-89ab-4cde-8123-123456789abc"
        val fence = "9".repeat(32)
        val scene="1".repeat(24); val from="2".repeat(24); val to="3".repeat(24); val event="4".repeat(24)
        val cause="""{"version":1,"eventKey":"$event","kind":"accepted","sceneKey":"$scene","fromScopeKey":"$from","toScopeKey":"$to"}"""
        val receipt="""{"ownerId":"me","peerId":"peer","state":"connected","revision":2,"signalKind":"spark","supportsFlare":true,"connectionOperationVersion":1,"recoveryFence":"$fence","operation":{"operationId":"$op","action":"accept","reviewedRevision":1,"revision":2,"autoAcceptSupported":true,"state":"connected","signalKind":"spark","fence":"$fence","reviewedFence":"0"},"treeResidentReceipt":$cause}"""
        for (lost in listOf(false,true)) {
            val calls=mutableListOf<HttpMethod>()
            val engine=MockEngine { req ->
                calls += req.method
                val body = (req.body as? OutgoingContent.ByteArrayContent)?.bytes()?.decodeToString().orEmpty()
                if (req.method == HttpMethod.Post) {
                    assertTrue(body.contains("\"treeResidentReview\"")); assertEquals("no-cache, no-store",req.headers[HttpHeaders.CacheControl])
                } else { assertTrue(body.isEmpty()); assertEquals("1",req.url.parameters["recovery"]) }
                val failed=lost && req.method==HttpMethod.Post
                respond(if(failed) """{"error":"synthetic response lost"}""" else receipt,
                    if(failed) HttpStatusCode.ServiceUnavailable else HttpStatusCode.OK, headersOf(HttpHeaders.ContentType,"application/json"))
            }
            val http=HttpClient(engine)
            try {
                val api=PulseApi(http,bearerToken={"a".repeat(64)},gateway={"https://example.invalid"})
                val post=NativeResidentPost(scene,from,"1000000000000."+event,"accepted")
                val result=api.postReviewedConnection("me","peer","accept",1L,op,"0",false,post){true}
                assertTrue(result is PulseResult.Success)
                assertEquals(if(lost) listOf(HttpMethod.Post,HttpMethod.Get) else listOf(HttpMethod.Post),calls)
                assertEquals(if(lost) null else to,post.directScope)
            } finally { http.close() }
        }
    }
}
