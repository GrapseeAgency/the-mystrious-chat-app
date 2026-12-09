package app.pulse.android.mirror

import app.pulse.domain.model.Message
import app.pulse.domain.repository.PulseEvent
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class MirrorRoomCelebrationsTest {
    private var now = 10_000L
    private val presentation = MirrorRoomCelebrations("room", "t", "me", { now }, { now })
    private fun row(id:String, who:String = "other", effect:String = "echo", at:Long = now) =
        Message(id=id, conversationId="room", topicId="t", authorId=who, authorName="Member",
            kind=Message.Kind.TEXT, body="content", createdAt=Instant.ofEpochMilli(at).toString(),
            payload="""{"effect":"${effect}"}""")
    private fun delivered(client:String, row: Message) = PulseEvent.OutboxFlushed(client, row)

    @Test fun oldWindowsAndOptimisticEchoesStaySilent() {
        val anchor=row("anchor", at=9_000)
        presentation.enter(listOf(anchor))
        presentation.observe(listOf(row("historic", at=1_000),anchor,row("local_q","me")))
        assertNull(presentation.active)
        presentation.observe(listOf(row("replacement", at=now)))
        assertNull(presentation.active)
        presentation.observe(listOf(row("replacement"),row("another-devices-send","me")))
        assertNull(presentation.active)
    }

    @Test fun confirmedIncomingPlaysOnlyOnceAndADeletionRemovesTheQueuedCarrier() {
        val anchor=row("anchor",at=8_000)
        presentation.enter(listOf(anchor))
        now++
        val one=row("one")
        val two=row("two",effect="lasers")
        presentation.event(PulseEvent.MessageReceived("room",one),listOf(anchor))
        assertNull(presentation.active)
        presentation.observe(listOf(anchor,one,two))
        val first=requireNotNull(presentation.active)
        assertEquals(MirrorMessageEffect.ECHO,first.effect)
        presentation.event(PulseEvent.MessageReceived("room",one),listOf(anchor,one,two))
        presentation.observe(listOf(anchor,one,two.copy(deletedAt=one.createdAt)))
        presentation.finished(first.nonce,listOf(anchor,one,two))
        assertNull(presentation.active)
        presentation.observe(listOf(anchor,one,two));assertNull(presentation.active)
    }

    @Test fun earlyAndLateAcksRequireTheExactLocalSendAndVisit() {
        presentation.enter(emptyList());val visit=presentation.visit
        val temp=row("local_q","me");val real=row("server","me")
        presentation.event(delivered("q",real),listOf(real));assertNull(presentation.active)
        presentation.submitted(visit,now,MirrorMessageEffect.ECHO,temp,listOf(real))
        assertEquals(MirrorMessageEffect.ECHO,presentation.active?.effect)
        presentation.leave();presentation.enter(emptyList())
        presentation.submitted(visit,now,MirrorMessageEffect.ECHO,real,listOf(real))
        assertNull(presentation.active)
        val second=row("other","me")
        presentation.submitted(presentation.visit,now,MirrorMessageEffect.ECHO,row("local_r","me"),emptyList())
        presentation.event(delivered("other-client",second),listOf(second));assertNull(presentation.active)
        presentation.event(delivered("r",second),listOf(second));assertNotNull(presentation.active)
    }

    @Test fun protectedOrContradictoryRowsAndBulkRecoveryDoNotTriggerArt() {
        val anchor=row("anchor",at=8_000)
        presentation.enter(listOf(anchor)); now++
        val x=row("x")
        val samples=listOf(x.copy(viewOnce=true),x.copy(anon=true),x.copy(topicId="elsewhere"),
            x.copy(conversationId="wrong"),x.copy(viaAutomation=true),x.copy(kind=Message.Kind.IMAGE),
            x.copy(imagePath="/hidden"),x.copy(expiresAtEpochMs=now),x.copy(editedAt=x.createdAt),
            x.copy(payload="""{"effect":"echo","other":"x"}"""))
        samples.forEach { sample -> presentation.event(PulseEvent.MessageReceived("room",sample),listOf(sample)) }
        presentation.observe(listOf(anchor)+(1..9).map{row("batch$it")})
        assertNull(presentation.active)
    }
}
