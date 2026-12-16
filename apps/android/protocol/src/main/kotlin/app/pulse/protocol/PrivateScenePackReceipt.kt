package app.pulse.protocol

import kotlinx.serialization.Serializable

private const val maxPackRevision = 9_007_199_254_740_991L
private val packOperationID = Regex("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")

data class PrivateScenePackWrite(val operationId: String, val expectedRevision: Long, val recipe: String?) {
    fun valid(): Boolean = packOperationID.matches(operationId) && expectedRevision in 0L until maxPackRevision &&
        (recipe == null || (recipe.length in 1..1_536 && recipe.all { it == '\n' || it in ' '..'~' }))
}

@Serializable
data class PrivateScenePackContent(val recipe: String, val sha256: String)

@Serializable
data class PrivateScenePackOperation(val operationId: String, val kind: String, val reviewedRevision: Long, val revision: Long)

@Serializable
data class PrivateScenePackReceipt(
    val version: Int,
    val ownerId: String,
    val revision: Long,
    val available: Boolean,
    val hasPack: Boolean,
    val canSave: Boolean,
    val canDelete: Boolean,
    val pack: PrivateScenePackContent? = null,
    val operation: PrivateScenePackOperation? = null,
) {
    fun confirmed(owner: String): PrivateScenePackReceipt {
        require(version == 1 && ownerId == owner && revision in 0L..maxPackRevision && canDelete == hasPack &&
            (!canSave || available) && (pack != null) == (hasPack && canSave) && (!hasPack || revision > 0))
        pack?.let {
            require(it.recipe.length in 1..1_536 && it.recipe.all { c -> c == '\n' || c in ' '..'~' } &&
                it.sha256.length == 64 && it.sha256.all { c -> c in '0'..'9' || c in 'a'..'f' })
        }
        operation?.let {
            require(revision > 0 && it.revision == revision && it.reviewedRevision == revision - 1 &&
                packOperationID.matches(it.operationId) && it.kind == (if (hasPack) "save" else "delete") &&
                (canSave || it.kind == "delete"))
        }
        require(revision == 0L || operation != null || (hasPack && !canSave))
        return this
    }

    fun confirms(request: PrivateScenePackWrite): Boolean {
        val receipt = operation ?: return false
        val effect = if (request.recipe == null) receipt.kind == "delete" && !hasPack && pack == null
        else receipt.kind == "save" && hasPack && canSave && pack?.recipe == request.recipe
        return request.valid() && effect && revision == request.expectedRevision + 1 &&
            receipt.operationId == request.operationId && receipt.reviewedRevision == request.expectedRevision &&
            receipt.revision == revision
    }
}
