package app.pulse.android.mirror

import java.util.UUID

/** Each part is sent separately against a real receipt-bound root, never a
 * guessed id or the receipt key. Draft text is memory-only and account scoped. */
internal data class UpdateThreadPlan(
    val root:String?=null, val sent:Int=0, val waiting:List<Part> = emptyList(),
) {
    data class Part(val id:String=UUID.randomUUID().toString(),val text:String="")
    sealed class Step {
        data class Next(val plan:UpdateThreadPlan,val body:String):Step()
        data class Finished(val root:String?):Step()
        object NeedsRoot:Step()
    }
    val active get()=root!=null || waiting.isNotEmpty()
    val current get()=sent+1
    val total get()=current+waiting.size
    val valid get()=waiting.all{it.text.isNotBlank() && '\u0000' !in it.text && it.text.codePointCount(0,it.text.length)<=5000}
    fun add()=if(total<8)copy(waiting=waiting+Part()) else this
    fun confirmed(publishedId:String?):Step {
        if(waiting.isEmpty())return Step.Finished(root)
        val authorizedParent=root ?: publishedId?.takeIf{it.isNotEmpty()} ?: return Step.NeedsRoot
        return Step.Next(copy(root=authorizedParent,sent=sent+1,waiting=waiting.drop(1)),waiting.first().text)
    }
}

/** Count Unicode scalar values, not UTF-16 units; never truncate a composed emoji. */
internal fun appendUpdateEmoji(text:String,symbol:String):String? {
    if(symbol.isBlank() || '\u0000' in symbol || text.codePointCount(0,text.length)+symbol.codePointCount(0,symbol.length)>5000) return null
    return text+symbol
}

/** A single memory-only signed feed draft. Switching surfaces retires the inline
 * input callback but keeps the same publication journal key and text. */
internal data class UpdatePostDraft(val owner:String?,val key:String=UUID.randomUUID().toString(),
    val text:String="",val field:String=UUID.randomUUID().toString()) {
    fun handOff()=copy(field=UUID.randomUUID().toString())
    fun beginReview(epoch:String?,visible:Boolean):UpdatePostDraft? =
        if(visible && !owner.isNullOrBlank() && owner==epoch) handOff() else null
    fun editInline(value:String,epoch:String?,expected:String,source:String,visible:Boolean):UpdatePostDraft? {
        if(owner.isNullOrBlank() || owner!=epoch || key!=expected || field!=source || !visible ||
            '\u0000' in value || value.codePointCount(0,value.length)>5000)return null
        return copy(text=value)
    }
}

internal fun confirmedUpdateDestination(threadRoot:String?,signedId:String?,originalPost:Boolean):String? =
    threadRoot?.takeIf{it.isNotEmpty()} ?: signedId?.takeIf{originalPost && it.isNotEmpty()}
