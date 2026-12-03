package app.pulse.domain.model

/** Obsolete local-only room identity retained to filter and clean older caches. */
object PulseDemo {
    const val CONVERSATION_ID = "demo_conversation_nova"

    fun isDemoConversation(conversationId: String): Boolean = conversationId == CONVERSATION_ID
}
