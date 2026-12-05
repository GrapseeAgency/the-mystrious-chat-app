package app.pulse.domain.model

import app.pulse.domain.sync.messageExpiryEpochMs

/** Scoped tap metadata, never an authorization or an instruction to answer. */
data class NativeCallAlert private constructor(
    val kind:String, val callId:String, val roomId:String, val recipient:String,
    val origin:String, val expiresAt:String, val expiresMs:Long,
) {
    val source:String get()=if(kind=="gcall") GROUP_SOURCE else DIRECT_SOURCE
    fun identityDigest():String{
        val identity=listOf(origin,recipient,roomId,kind,callId).joinToString("\u0000")
        return java.security.MessageDigest.getInstance("SHA-256").digest(identity.toByteArray(Charsets.UTF_8))
            .joinToString(""){"%02x".format(it)}
    }

    fun matchesScope(owner:String?,gateway:String?):Boolean=owner==recipient && normalize(gateway)==origin

    fun validFor(owner:String?,gateway:String?,nowMs:Long=System.currentTimeMillis()):Boolean =
        matchesScope(owner,gateway) && expiresMs>nowMs && expiresMs-nowMs<=120_000

    fun matchesProof(owner:String?,room:String?,call:String?,proofKind:String?)=
        recipient==owner && roomId==room && callId==call && kind==proofKind

    fun validProof(owner:String?,room:String?,call:String?,proofKind:String?,stamp:String?,nowMs:Long):Boolean =
        matchesProof(owner,room,call,proofKind) &&
            messageExpiryEpochMs(stamp)?.let{it>nowMs && it-nowMs<=120_000}==true

    companion object {
        private const val DIRECT_SOURCE="go-direct-v1"
        private const val GROUP_SOURCE="go-group-v1"
        private val id=Regex("[a-zA-Z0-9_-]{1,128}")
        private val callIdPattern=Regex("[a-zA-Z0-9_-]{16,128}")
        fun isNativeSource(source:String?)=source==DIRECT_SOURCE||source==GROUP_SOURCE
        private fun normalize(value:String?):String?{
            val raw=value?.trim()?.takeIf{it.isNotEmpty()&&it.length<=512} ?: return null
            val uri=runCatching{java.net.URI(raw)}.getOrNull() ?: return null
            if(uri.scheme?.lowercase()!="https" || uri.host.isNullOrBlank() || uri.rawUserInfo!=null ||
                uri.rawQuery!=null || uri.rawFragment!=null || uri.rawPath !in listOf("","/"))return null
            return raw.trimEnd('/').lowercase()
        }

        fun decode(source:String?,kind:String?,call:String?,room:String?,owner:String?,origin:String?,
            expiresAt:String?,nowMs:Long=System.currentTimeMillis(),allowExpired:Boolean=false):NativeCallAlert?{
            if(!isNativeSource(source)||kind==null||call==null||room==null||owner==null||expiresAt==null)return null
            if((kind!="call"||source!=DIRECT_SOURCE) && (kind!="gcall"||source!=GROUP_SOURCE))return null
            if(!callIdPattern.matches(call)||!id.matches(room)||!id.matches(owner)||
                ((kind=="gcall")!=room.startsWith("g_"))||(kind=="call" && call.length>64))return null
            val normalized=normalize(origin) ?: return null
            if(expiresAt.length>64)return null
            val stamp=messageExpiryEpochMs(expiresAt) ?: return null
            if((!allowExpired && stamp<=nowMs)||stamp-nowMs>120_000)return null
            return NativeCallAlert(kind,call,room,owner,normalized,expiresAt,stamp)
        }
    }
}
