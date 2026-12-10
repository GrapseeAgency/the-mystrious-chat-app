package app.pulse.protocol

import kotlin.math.PI
import kotlin.math.abs
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.*

private val treeKey = Regex("[0-9a-f]{24}")
private val treeSeasons = setOf("spring", "summer", "autumn", "winter")

@Serializable data class TreeFrameSpace(val convention: String, val unit: String, val origin: String, val localBasis: String)
@Serializable data class TreeOrganMount(val along: Double, val azimuthRad: Double) {
    internal fun valid() = along.isFinite() && along in 0.0..1.0 &&
        azimuthRad.isFinite() && azimuthRad >= 0 && azimuthRad < 2 * PI
}
@Serializable data class TreeStem(
    val key: String, val parent: String? = null, val site: Int,
    val lengthQ: Int, val radiusQ: Int, val angleMilliTurns: Int,
    val parentAlong: Double, val localDirection: List<Double>, val lengthM: Double,
    val baseRadiusM: Double, val tipRadiusM: Double,
)
@Serializable data class TreeLeaf(
    val key: String, val stem: String, val side: Int, val areaQ: Int,
    val autumnPigmentQ: Int, val mount: TreeOrganMount,
)
@Serializable data class TreeAdornment(val key: String, val stem: String, val kind: String, val mount: TreeOrganMount)

@Serializable data class ProfileTreeFrame(
    val version: Int, val space: TreeFrameSpace, val sceneKey: String, val scopeKey: String,
    val transition: String, val season: String, val stems: List<TreeStem>, val leaves: List<TreeLeaf>,
    val flowers: List<TreeAdornment>, val birds: List<TreeAdornment>, val habitat: List<TreeAdornment>,
) {
    // Not a receipt, database row, or offline asset. Validate before exposing anything to a renderer.
    fun checked(visitor: Boolean): ProfileTreeFrame {
        require(version == 1 && space == TreeFrameSpace("gltf-rh-y-up","meter","root-collar","shortest-arc:+Y-to-direction"))
        require(transition == "current-grants-only-v1" && sceneKey.matches(treeKey) && scopeKey.matches(treeKey) && season in treeSeasons)
        require(stems.size in 1..384 && leaves.size <= 2*stems.size && flowers.size <= 32 && birds.size <= 32 && habitat.size <= 2)
        if (visitor) require(birds.size == 1 && habitat.isEmpty())
        val used = HashSet<String>()
        val wood = HashSet<String>()
        val buds = HashSet<Pair<String,Int>>()
        val blades = HashSet<Pair<String,Int>>()
        fun fresh(key: String) = key.matches(treeKey) && used.add(key)
        for ((index,s) in stems.withIndex()) {
            require(fresh(s.key) && s.site in 0..2 && s.lengthQ in 1..1024 && s.radiusQ in 1..4096 && s.angleMilliTurns in 0..999)
            require(s.parentAlong.isFinite() && s.localDirection.size == 3 && s.localDirection.all { it.isFinite() && abs(it) <= 1.000001 })
            require(s.localDirection[1] > 0 && abs(s.localDirection.sumOf { it*it } - 1.0) < 1e-6)
            require(abs(s.lengthM-s.lengthQ*0.0025) < 1e-9 && abs(s.baseRadiusM-s.radiusQ*0.00040) < 1e-9 &&
                s.tipRadiusM > 0 && s.tipRadiusM < s.baseRadiusM && abs(s.tipRadiusM-s.baseRadiusM*0.66) < 1e-9)
            if (index == 0) require(s.parent == null && s.site == 0 && s.parentAlong == 0.0 && s.localDirection == listOf(0.0,1.0,0.0))
            else { val p = requireNotNull(s.parent)
                require(p in wood && buds.add(p to s.site))
                require(if (s.site == 0) s.parentAlong == 1.0 else s.parentAlong > 0 && s.parentAlong < 1)
            }
            wood.add(s.key)
        }
        leaves.forEach { require(fresh(it.key) && it.stem in wood && it.side in 0..1 && blades.add(it.stem to it.side) &&
            it.areaQ in 1..64 && it.autumnPigmentQ in 0..100 && it.mount.valid()) }
        fun marks(items: List<TreeAdornment>, allowed: Set<String>) = items.all {
            fresh(it.key) && it.stem in wood && it.kind in allowed && it.mount.valid()
        }
        require(marks(flowers,setOf("story-flower")) && marks(birds,setOf("resident-bird")) &&
            marks(habitat,setOf("nest","chick","fledgling")))
        if (habitat.isNotEmpty()) require(!visitor && birds.size >= 2 && habitat.first().kind == "nest" &&
            (habitat.size == 1 || habitat[1].kind in setOf("chick","fledgling")))
        return this
    }

    // A mismatch means destroy old geometry, not a fade. The access handle separately enforces identity and TTL.
    fun sharesRenderScope(other: ProfileTreeFrame) = sceneKey == other.sceneKey && scopeKey == other.scopeKey

    private data class Attachment(val kind:String, val parent:String?, val site:Int, val along:Double, val angle:Double, val axes:List<Double>?)
    private fun attachments() = buildMap<String,Attachment> {
        stems.forEach { put(it.key,Attachment("wood",it.parent,it.site,it.parentAlong,0.0,it.localDirection)) }
        leaves.forEach { put(it.key,Attachment("leaf",it.stem,it.side,it.mount.along,it.mount.azimuthRad,null)) }
        (flowers + birds + habitat).forEach { val kind = if (it.kind=="fledgling" || it.kind=="chick") "brood" else it.kind
            put(it.key,Attachment(kind,it.stem,0,it.mount.along,it.mount.azimuthRad,null)) }
    }
    // A changed attachment on a common key requires a hard replacement, not a flying or reparented organ.
    // Never draw old-only keys, regardless of the return value.
    fun canInterpolateFrom(previous: ProfileTreeFrame): Boolean {
        if (!sharesRenderScope(previous)) return false
        val old=previous.attachments()
        return attachments().all { (key,pos) -> old[key]?.let { it==pos } ?: true }
    }
}
@Serializable data class ProfileTreeConsent(val active: Boolean, val revision: Long, val policyVersion: Int, val canEnroll: Boolean) {
    fun checked() = apply { require(policyVersion == 1 && revision in 0L..(1L shl 62) && (!active || revision > 0)) }
}

/** Typed validation alone permits quoted numeric primitives in some JSON decoders. Validate wire kinds
 * before constructing the strictly versioned model, not after coercion. Bounded HTTP reads precede this. */
object ProfileTreeWire {
    private val json = Json { ignoreUnknownKeys = false; isLenient = false; coerceInputValues = false }
    // Unknown and duplicate keys must fail closed even if a platform parser silently keeps the last one.
    // The server writes plain ASCII member names. The JSON decoder still verifies the complete grammar.
    private fun uniqueMembers(b: ByteArray) {
        val levels = ArrayList<MutableSet<String>?>()
        var i = 0
        while (i < b.size) {
            when (val v = b[i].toInt()) {
                123, 91 -> {
                    require(levels.size < 8)
                    levels.add(if (v == 123) HashSet() else null)
                }
                125, 93 -> { require(levels.isNotEmpty() && (levels.removeAt(levels.lastIndex) != null) == (v == 125)) }
                34 -> {
                    val start = ++i
                    while (i < b.size && b[i].toInt() != 34) { if (b[i].toInt() == 92) i++; i++ }
                    require(i < b.size)
                    var next=i+1
                    while(next<b.size && (b[next].toInt()==9 || b[next].toInt()==10 || b[next].toInt()==13 || b[next].toInt()==32)) next++
                    if(next<b.size && b[next].toInt()==58) {
                        require(i-start in 1..32)
                        val name=b.decodeToString(start,i,throwOnInvalidSequence=true)
                        require(name.all { it in 'a'..'z' || it in 'A'..'Z' || it in '0'..'9' } && levels.lastOrNull()?.add(name)==true)
                    }
                }
            }
            i++
        }
        require(levels.isEmpty())
    }
    private fun read(bytes: ByteArray, cap: Int): JsonObject {
        require(bytes.isNotEmpty() && bytes.size <= cap)
        uniqueMembers(bytes)
        return json.parseToJsonElement(bytes.decodeToString(throwOnInvalidSequence = true)).jsonObject
    }
    private fun numeric(v: JsonElement?): Boolean = v is JsonPrimitive && !v.isString && v.doubleOrNull?.isFinite() == true
    private fun text(v: JsonElement?): Boolean = v is JsonPrimitive && v.isString
    private fun bool(v: JsonElement?): Boolean = v is JsonPrimitive && !v.isString && v.booleanOrNull != null
    private fun nums(v: JsonObject, vararg keys: String) = keys.all { numeric(v[it]) }
    private fun strings(v: JsonObject, vararg keys: String) = keys.all { text(v[it]) }
    // Called only on the direct, exact successful POST. Ambiguous or extended evidence must not
    // invalidate the underlying connection result or enter its replayable DTO.
    fun directResidentScope(bytes: ByteArray, kind: String, scene: String, from: String): String? = runCatching {
        require(kind == "accepted" || kind == "removed")
        val v = read(bytes,8192)["treeResidentReceipt"] as? JsonObject ?: return@runCatching null
        require(v.keys == setOf("version","eventKey","kind","sceneKey","fromScopeKey","toScopeKey"))
        require(v["version"] == JsonPrimitive(1) && v["kind"] == JsonPrimitive(kind) &&
            treeKey.matches(scene) && v["sceneKey"] == JsonPrimitive(scene) &&
            treeKey.matches(from) && v["fromScopeKey"] == JsonPrimitive(from) && strings(v,"eventKey","toScopeKey"))
        require(treeKey.matches(v.getValue("eventKey").jsonPrimitive.content))
        v.getValue("toScopeKey").jsonPrimitive.content.takeIf { it != from && treeKey.matches(it) }
    }.getOrNull()

    fun consent(bytes: ByteArray): ProfileTreeConsent {
        val v = read(bytes,4096)
        require(bool(v["active"]) && bool(v["canEnroll"]) && nums(v,"revision","policyVersion"))
        return json.decodeFromJsonElement(ProfileTreeConsent.serializer(),v).checked()
    }
    fun frame(bytes: ByteArray, visitor: Boolean): ProfileTreeFrame {
        val v = read(bytes,512*1024)
        require(nums(v,"version") && strings(v,"season","sceneKey","scopeKey","transition"))
        require(strings(v.getValue("space").jsonObject,"convention","origin","unit","localBasis"))
        val stems = v.getValue("stems").jsonArray
        require(stems.size in 1..384)
        stems.forEach { value ->
            val s = value.jsonObject
            require(strings(s,"key") && (s["parent"] == null || s["parent"] == JsonNull || text(s["parent"])))
            require(nums(s,"site","lengthQ","radiusQ","angleMilliTurns","parentAlong","lengthM","baseRadiusM","tipRadiusM"))
            val dir = s.getValue("localDirection").jsonArray
            require(dir.size == 3 && dir.all(::numeric))
        }
        for ((name,cap) in listOf("leaves" to stems.size*2, "flowers" to 32, "birds" to 32, "habitat" to 2)) {
            val items = v.getValue(name).jsonArray
            require(items.size <= cap)
            items.forEach { value ->
                val m = value.jsonObject
                require(strings(m,"key","stem") && nums(m.getValue("mount").jsonObject,"along","azimuthRad"))
                require(if (name == "leaves") nums(m,"side","areaQ","autumnPigmentQ") else strings(m,"kind"))
            }
        }
        return json.decodeFromJsonElement(ProfileTreeFrame.serializer(),v).checked(visitor)
    }
}
