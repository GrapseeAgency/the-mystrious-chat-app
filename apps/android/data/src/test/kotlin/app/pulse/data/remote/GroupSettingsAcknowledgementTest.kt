package app.pulse.data.remote

import app.pulse.core.result.PulseResult
import app.pulse.domain.model.RoomTimerReview
import io.ktor.client.HttpClient
import io.ktor.client.engine.mock.MockEngine
import io.ktor.client.engine.mock.respond
import io.ktor.http.HttpStatusCode
import io.ktor.http.headersOf
import kotlinx.coroutines.test.runTest
import org.junit.Assert.*
import org.junit.Test

class GroupSettingsAcknowledgementTest {
    @Test fun missingFieldsCannotAcknowledgeTurningSettingsOff() = runTest {
        for (body in listOf("{}", """{"ok":true}""", """{"ok":true,"slowModeSeconds":null,"screenPrivacy":null}""")) {
            val http = HttpClient(MockEngine { respond(body, HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                val api = PulseApi(http, gateway = { "https://groups.test" })
                val slow = api.setSlowMode("room", "me", 0)
                val privacy = api.setMyScreenPrivacy("room", "me", false)
                assertEquals(PulseResult.Failure.Kind.SERVER, (slow as PulseResult.Failure).kind)
                assertEquals(PulseResult.Failure.Kind.SERVER, (privacy as PulseResult.Failure).kind)
            } finally { http.close() }
        }
    }
    @Test fun explicitAcknowledgementsPreserveZeroAndFalse() = runTest {
        val http = HttpClient(MockEngine {
            respond("""{"ok":true,"slowModeSeconds":0,"screenPrivacy":false}""", HttpStatusCode.OK, headersOf("Content-Type", "application/json"))
        })
        try {
            val api = PulseApi(http, gateway = { "https://groups.test" })
            assertTrue(api.setSlowMode("room", "me", 0) is PulseResult.Success)
            assertTrue(api.setMyScreenPrivacy("room", "me", false) is PulseResult.Success)
            assertTrue(api.setSlowMode("room", "me", 5) is PulseResult.Failure)
            assertTrue(api.setMyScreenPrivacy("room", "me", true) is PulseResult.Failure)
        } finally { http.close() }
    }
    @Test fun ttlNeedsTheRightRoomAndAnExplicitSupportedValue() = runTest {
        for (body in listOf(
            """{"conversation":{"id":"other","ttlSeconds":86400}}""",
            """{"conversation":{"id":"room"}}""",
            """{"conversation":{"id":"room","ttlSeconds":3}}""",
        )) {
            val http = HttpClient(MockEngine { respond(body, HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                val result = PulseApi(http, gateway = { "https://groups.test" }).setDisappearingTtl("room", "me", 86400, RoomTimerReview(0, 7L))
                assertEquals(PulseResult.Failure.Kind.SERVER, (result as PulseResult.Failure).kind)
            } finally { http.close() }
        }
    }
    @Test fun ttlRequiresExactReviewedRevisionAndPreservesTheConfirmedServerValue() = runTest {
        val http = HttpClient(MockEngine {
            respond("""{"conversation":{"id":"room","members":[{"id":"me","name":"Me"}],"ttlSeconds":86400,"ttlRevision":8},"timerReceipt":{"version":1,"conversationId":"room","userId":"me","previousTtlSeconds":0,"previousTtlRevision":7,"ttlSeconds":86400,"ttlRevision":8}}""", HttpStatusCode.OK, headersOf("Content-Type", "application/json"))
        })
        try {
            val result = PulseApi(http, gateway = { "https://groups.test" }).setDisappearingTtl("room", "me", 86400, RoomTimerReview(0, 7L))
            assertEquals(86400, (result as PulseResult.Success).value.ttlSeconds)
            assertTrue(result.value.ttlRevision == 8L)
        } finally { http.close() }
    }
    @Test fun roomPrivacyCannotBeConfirmedByMissingFieldsOrAnotherRoom() = runTest {
        for (body in listOf("""{"conversation":{"id":"room"}}""", """{"conversation":{"id":"other","screenPrivacy":true}}""")) {
            val http = HttpClient(MockEngine { respond(body, HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                val result = PulseApi(http, gateway = { "https://groups.test" }).patchConversation("room", "me", screenPrivacy = true)
                assertTrue(result is PulseResult.Failure)
            } finally { http.close() }
        }
    }
    @Test fun membershipAndInviteActionsCannotSucceedFromAnEmptyAcknowledgement() = runTest {
        val http = HttpClient(MockEngine { respond("{}", HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
        try {
            val api = PulseApi(http, gateway = { "https://groups.test" })
            for (result in listOf(api.addMembers("room", "me", listOf("friend")),
                api.kickMember("room", "me", "friend"), api.leaveGroup("room", "me"), api.createInvite("room", "me", false))) {
                assertEquals(PulseResult.Failure.Kind.SERVER, (result as PulseResult.Failure).kind)
            }
        } finally { http.close() }
    }
    @Test fun additionsMustAcknowledgeOnlyDistinctRequestedMembers() = runTest {
        for (body in listOf("""{"added":["stranger"]}""", """{"added":["friend","friend"]}""")) {
            val http = HttpClient(MockEngine { respond(body, HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                assertTrue(PulseApi(http, gateway = { "https://groups.test" }).addMembers("room", "me", listOf("friend")) is PulseResult.Failure)
            } finally { http.close() }
        }
        val http = HttpClient(MockEngine { respond("""{"added":[]}""", HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
        try {
            val result = PulseApi(http, gateway = { "https://groups.test" }).addMembers("room", "me", listOf("friend"))
            assertEquals(emptyList<String>(), (result as PulseResult.Success).value.added)
        } finally { http.close() }
    }
    @Test fun inviteAcknowledgementMustBeARawUsableCode() = runTest {
        for (code in listOf("", "abc", "not a code", "pulse://invite/ABCD1234")) {
            val http = HttpClient(MockEngine { respond("""{"inviteCode":"$code"}""", HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                assertTrue(PulseApi(http, gateway = { "https://groups.test" }).createInvite("room", "me", false) is PulseResult.Failure)
            } finally { http.close() }
        }
    }
    @Test fun channelDefaultsCannotInventMembershipOrDeparture() = runTest {
        for (body in listOf("{}", """{"ok":false,"memberCount":0}""")) {
            val http = HttpClient(MockEngine { respond(body, HttpStatusCode.OK, headersOf("Content-Type", "application/json")) })
            try {
                val api = PulseApi(http, gateway = { "https://groups.test" })
                assertTrue(api.subscribeChannel("room", "me") is PulseResult.Failure)
                assertTrue(api.unsubscribeChannel("room", "me") is PulseResult.Failure)
            } finally { http.close() }
        }
        val http = HttpClient(MockEngine {
            respond("""{"already":false,"ok":true,"memberCount":2}""", HttpStatusCode.OK, headersOf("Content-Type", "application/json"))
        })
        try {
            val api = PulseApi(http, gateway = { "https://groups.test" })
            assertTrue(api.subscribeChannel("room", "me") is PulseResult.Success)
            assertTrue(api.unsubscribeChannel("room", "me") is PulseResult.Success)
        } finally { http.close() }
    }
}
