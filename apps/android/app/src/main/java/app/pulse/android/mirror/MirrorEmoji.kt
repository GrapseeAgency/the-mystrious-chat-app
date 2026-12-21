package app.pulse.android.mirror

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyGridScope
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.itemsIndexed
import androidx.compose.foundation.lazy.grid.rememberLazyGridState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.foundation.text.InlineTextContent
import androidx.compose.ui.text.Placeholder
import androidx.compose.ui.text.PlaceholderVerticalAlign
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.isUnspecified
import androidx.compose.foundation.text.appendInlineContent
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject

/**
 * The app draws emoji itself, from its own artwork, the way WhatsApp does - never from the phone's
 * font. `apps/shared/emoji-pack/` (scripts/build-emoji-pack.mjs) holds sheets of 96 px cells plus a
 * catalog of every emoji; [MirrorEmojiCatalog] finds emoji in text and [MirrorEmojiImages] crops them.
 */
internal object MirrorEmojiCatalog {
    class Entry(val id: String, val char: String, val tab: Int, val sheet: Int, val column: Int, val row: Int)

    /** One emoji in a string: [start], [end) are UTF-16 offsets, [index] its catalog row. */
    class Run(val start: Int, val end: Int, val index: Int)

    class Header(val tab: Int, val title: String)

    private class Loaded(
        val entries: List<Entry>,
        val tabs: List<String>,
        // Keyed by code points without FE0F, so "❤️" typed with or without the variation mark matches.
        val byKey: HashMap<String, Int>,
        val starts: HashSet<Int>,
        val names: List<Array<String>>,
    ) {
        fun runAt(text: String, from: Int): Run? {
            val key = StringBuilder()
            var hit: Run? = null
            var at = from
            var depth = 0
            while (at < text.length && depth < 10) {
                val cp = text.codePointAt(at)
                at += Character.charCount(cp)
                // A trailing variation mark ("❤️") belongs to the emoji before it.
                if (cp == 0xFE0F) { if (hit?.end == at - 1) hit = Run(from, at, hit.index); continue }
                if (depth == 0 && cp !in starts) return null
                if (depth > 0) key.append('-')
                key.append(Integer.toHexString(cp))
                depth++
                // Longest wins: "👩🏻‍💻" is one emoji, not three.
                byKey[key.toString()]?.let { hit = Run(from, at, it) }
            }
            return hit
        }
    }

    private var loaded: Loaded? = null
    // Read by whoever builds message text, so it rebuilds once the pack is in.
    private val ready = mutableStateOf(false)

    /** Installs the pack; until then text keeps its system glyphs. */
    fun install(entries: List<Entry>, tabs: List<String>, names: Map<String, Array<String>>) {
        val byKey = HashMap<String, Int>(entries.size * 2)
        val starts = HashSet<Int>()
        entries.forEachIndexed { i, entry ->
            byKey[entry.char.codePoints().toArray().filter { it != 0xFE0F }.joinToString("-") { Integer.toHexString(it) }] = i
            starts.add(entry.char.codePointAt(0))
        }
        loaded = Loaded(entries, tabs, byKey, starts, entries.map { names[it.id] ?: emptyArray() })
        ready.value = true
    }

    fun isReady(): Boolean = loaded != null
    val readyState get() = ready

    /** The longest emoji starting exactly at [from], if any. */
    fun runAt(text: String, from: Int): Run? = loaded?.runAt(text, from)

    /** The catalog row of a string that is exactly one emoji, or -1. */
    fun indexOf(char: String): Int = runAt(char, 0)?.takeIf { it.end == char.length }?.index ?: -1

    /** Splits [text] into emoji runs and the plain text between them. */
    fun split(text: String): List<Any> {
        val out = ArrayList<Any>()
        var last = 0
        var at = 0
        while (at < text.length) {
            val run = runAt(text, at)
            if (run == null) { at += Character.charCount(text.codePointAt(at)); continue }
            if (run.start > last) out.add(text.substring(last, run.start))
            out.add(run)
            last = run.end
            at = run.end
        }
        if (last < text.length || out.isEmpty()) out.add(text.substring(last))
        return out
    }

    /** True when every non-blank character of [text] is one of our emoji. */
    fun isOnlyEmoji(text: String): Boolean {
        var found = false
        var at = 0
        while (at < text.length) {
            val cp = text.codePointAt(at)
            if (cp == 0xFE0F || Character.isWhitespace(cp)) { at += Character.charCount(cp); continue }
            val run = runAt(text, at) ?: return false
            found = true
            at = run.end
        }
        return found
    }

    fun charOf(index: Int): String? = loaded?.entries?.getOrNull(index)?.char
    fun entryAt(index: Int): Entry? = loaded?.entries?.getOrNull(index)

    /** Name for accessibility; the first CLDR word list entry is the display name. */
    fun nameOf(index: Int): String? = loaded?.names?.getOrNull(index)?.firstOrNull()

    fun tabCount(): Int = loaded?.tabs?.size ?: 0
    fun tabName(tab: Int): String = loaded?.tabs?.getOrNull(tab) ?: ""

    /** Emoji whose name or keywords match every word of [query], best first. */
    fun search(query: String): List<Int> {
        val data = loaded ?: return emptyList()
        val phrase = query.trim().lowercase()
        if (phrase.isEmpty()) return emptyList()
        val words = phrase.split(Regex("\\s+"))
        val scored = ArrayList<Pair<Int, Int>>()
        for (i in data.entries.indices) {
            if (data.entries[i].char.contains(phrase)) { scored.add(0 to i); continue }
            val names = data.names[i]
            if (names.isEmpty()) continue
            var worst = 0
            for (word in words) {
                val hit = names.indexOfFirst { it.contains(word) }
                // Display name outranks keywords: exact, suffix, prefix, substring in turn.
                val name = names[0]
                val score = when {
                    hit < 0 -> 6
                    name == word -> 0
                    name.endsWith(word) -> 1
                    name.startsWith(word) -> 2
                    name.contains(word) -> 3
                    hit <= 2 -> 4
                    else -> 5
                }
                if (score > worst) worst = score
            }
            if (worst < 6) scored.add(worst to i)
        }
        return scored.sortedWith(compareBy({ it.first }, { it.second })).map { it.second }
    }

    /** The picker grid in WhatsApp's order: recents, then each tab top to bottom. */
    fun browsing(recents: List<Int>): List<Any> {
        val data = loaded ?: return emptyList()
        val out = ArrayList<Any>(data.entries.size + data.tabs.size + 2)
        if (recents.isNotEmpty()) {
            out.add(Header(-1, "Recent"))
            out.addAll(recents)
        }
        for (tab in data.tabs.indices) {
            out.add(Header(tab, data.tabs[tab]))
            for (i in data.entries.indices) if (data.entries[i].tab == tab) out.add(i)
        }
        return out
    }
}

internal const val MIRROR_EMOJI_INLINE = "mirror-emoji"

/**
 * Every emoji in [text] becomes inline content carrying its own characters as the alternate text,
 * so copying and quoting a message still yield real Unicode. Text drawn without an inline map
 * falls back to the system glyphs, which is also what shows until the pack has been read.
 */
internal fun AnnotatedString.Builder.appendMirrorEmoji(text: String) {
    for (part in MirrorEmojiCatalog.split(text)) when (part) {
        is MirrorEmojiCatalog.Run -> appendInlineContent(MIRROR_EMOJI_INLINE, text.substring(part.start, part.end))
        is String -> append(part)
    }
}

/** [text] with every emoji as inline content for [MIRROR_EMOJI_INLINE]; every character is kept. */
internal fun mirrorEmojiAnnotated(text: String): AnnotatedString = buildAnnotatedString { appendMirrorEmoji(text) }

/** Puts [char] into [draft] at caret [at]; returns the new text and the caret after the emoji. */
internal fun mirrorInsertEmoji(draft: String, at: Int, char: String): Pair<String, Int> {
    var cut = at.coerceIn(0, draft.length)
    // Never split a surrogate pair the caret sits inside.
    if (cut in 1 until draft.length && draft[cut].isLowSurrogate() && draft[cut - 1].isHighSurrogate()) cut--
    return (draft.take(cut) + char + draft.substring(cut)) to cut + char.length
}

/** Crops emoji out of the sheets. Memory stays flat: only the small crops are cached, never a sheet. */
internal object MirrorEmojiImages {
    private val cache = object : LruCache<String, Bitmap>(24 * 1024 * 1024) {
        override fun sizeOf(key: String, value: Bitmap): Int = value.byteCount
    }
    // At most four decoded sheets; decoding 1536² is fast, memory is what has to stay bounded.
    private var sheets = HashMap<String, Bitmap>()

    /** Decodes on the caller's thread; call from Dispatchers.IO. */
    fun load(context: Context, index: Int, targetPx: Int): Bitmap? {
        val key = "$index:$targetPx"
        synchronized(cache) { cache.get(key)?.let { return it } }
        val entry = MirrorEmojiCatalog.entryAt(index) ?: return null
        // Half resolution is plenty below ~48 px and decodes four times cheaper.
        val sample = if (targetPx <= 48) 2 else 1
        val cell = 96 / sample
        val options = BitmapFactory.Options().apply { inSampleSize = sample; inPreferredConfig = Bitmap.Config.ARGB_8888 }
        val sheetKey = "${entry.sheet}:$sample"
        val sheet = synchronized(this) {
            sheets[sheetKey]?.takeUnless { it.isRecycled } ?: run {
                val decoded = context.assets.open("emoji-pack-a${entry.sheet}.webp").use { BitmapFactory.decodeStream(it, null, options) } ?: return null
                if (sheets.size >= 4) {
                    sheets.values.forEach { if (!it.isRecycled) it.recycle() }
                    sheets = HashMap()
                }
                sheets[sheetKey] = decoded
                decoded
            }
        }
        // A copy, because the sheet goes on living in the cache and may be recycled later.
        val crop = Bitmap.createBitmap(sheet, entry.column * cell, entry.row * cell, cell, cell).copy(Bitmap.Config.ARGB_8888, false)
        val done = if (cell == targetPx) crop else Bitmap.createScaledBitmap(crop, targetPx, targetPx, true).also { if (it !== crop) crop.recycle() }
        synchronized(cache) { cache.put(key, done) }
        return done
    }
}

/** Reads `emoji-pack.json` and `emoji-names.json` from the bundled pack. Blocking; call off the main thread. */
internal object MirrorEmojiPack {
    fun read(context: Context) {
        fun text(name: String) = context.assets.open(name).bufferedReader().use { it.readText() }
        val root = JSONObject(text("emoji-pack.json"))
        val rows = root.getJSONArray("entries")
        val entries = ArrayList<MirrorEmojiCatalog.Entry>(rows.length())
        for (i in 0 until rows.length()) {
            val row = rows.getJSONArray(i)
            entries.add(MirrorEmojiCatalog.Entry(row.getString(0), row.getString(1), row.getInt(2), row.getInt(3), row.getInt(4), row.getInt(5)))
        }
        val tabRows = root.getJSONArray("tabs")
        val names = runCatching { JSONObject(text("emoji-names.json")) }.getOrDefault(JSONObject())
        val words = HashMap<String, Array<String>>()
        for (key in names.keys()) words[key] = names.getJSONArray(key).let { list -> Array(list.length()) { list.getString(it).lowercase() } }
        MirrorEmojiCatalog.install(entries, List(tabRows.length()) { tabRows.getJSONArray(it).getString(1) }, words)
    }
}

/** Reads the pack once per process; message text picks it up through [MirrorEmojiCatalog]. */
@Composable
internal fun RememberMirrorEmojiPack() {
    val context = LocalContext.current.applicationContext
    LaunchedEffect(Unit) {
        if (MirrorEmojiCatalog.isReady()) return@LaunchedEffect
        withContext(Dispatchers.IO) { runCatching { MirrorEmojiPack.read(context) } }
    }
}

/** One emoji drawn from the app's artwork at [size]; [fallback] shows until its crop is decoded. */
@Composable
internal fun MirrorEmojiImage(index: Int, size: Dp, modifier: Modifier = Modifier, fallback: String? = null) {
    val context = LocalContext.current.applicationContext
    val px = with(LocalDensity.current) { size.roundToPx() }
    val bitmap by produceState<Bitmap?>(null, index, px) {
        value = withContext(Dispatchers.IO) { runCatching { MirrorEmojiImages.load(context, index, px) }.getOrNull() }
    }
    val ready = bitmap
    Box(modifier.size(size), contentAlignment = Alignment.Center) {
        if (ready != null) Image(ready.asImageBitmap(), contentDescription = MirrorEmojiCatalog.nameOf(index), modifier = Modifier.size(size))
        else if (fallback != null) Text(fallback, fontSize = (size.value * 0.8f).sp, maxLines = 1)
    }
}

/**
 * The inline map every message Text needs, one per font size. Each placeholder resolves its own
 * emoji through the alternate text, so a single map serves any message.
 */
@Composable
internal fun rememberMirrorEmojiInline(fontSize: TextUnit): Map<String, InlineTextContent> {
    RememberMirrorEmojiPack()
    val size = with(LocalDensity.current) { (fontSize.toPx() * 1.25f).toInt().coerceAtLeast(16).toDp() }
    return remember(size) {
        mapOf(
            MIRROR_EMOJI_INLINE to InlineTextContent(Placeholder(1.25.em, 1.25.em, PlaceholderVerticalAlign.TextCenter)) { alternate ->
                val index = MirrorEmojiCatalog.indexOf(alternate)
                if (index >= 0) MirrorEmojiImage(index, size)
            },
        )
    }
}

/**
 * Plain message text - previews, quoted replies, captions - with the app's own emoji in place of
 * the phone's. The same arguments as the Text call it replaces.
 */
@Composable
internal fun MirrorEmojiText(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = Color.Unspecified,
    fontSize: TextUnit = TextUnit.Unspecified,
    lineHeight: TextUnit = TextUnit.Unspecified,
    fontWeight: FontWeight? = null,
    fontStyle: androidx.compose.ui.text.font.FontStyle? = null,
    maxLines: Int = Int.MAX_VALUE,
    overflow: TextOverflow = TextOverflow.Clip,
) {
    val annotated = remember(text) { buildAnnotatedString { appendMirrorEmoji(text) } }
    Text(annotated, modifier, color = color, fontSize = fontSize, lineHeight = lineHeight, fontWeight = fontWeight,
        fontStyle = fontStyle, maxLines = maxLines, overflow = overflow, inlineContent = rememberMirrorEmojiInline(if (fontSize.isUnspecified) 14.sp else fontSize))
}

/** A message that is only emoji, sent large like every chat app does. */
@Composable
internal fun MirrorJumboEmoji(text: String, size: Dp = 46.dp) {
    val runs = MirrorEmojiCatalog.split(text).filterIsInstance<MirrorEmojiCatalog.Run>().take(9)
    Row {
        for (run in runs) MirrorEmojiImage(run.index, size, fallback = text.substring(run.start, run.end))
    }
}

private sealed interface EmojiRow {
    class Header(val tab: Int, val title: String) : EmojiRow
    class Emoji(val index: Int) : EmojiRow
}

private const val RECENTS_MAX = 24
private const val RECENTS_PREFS = "mirror-emoji"
private val EmojiPickerTarget = 48.dp

private data class EmojiGridHeader(val tab: Int, val index: Int)

private fun emojiGridHeaders(rows: List<EmojiRow>, showCategories: Boolean): List<EmojiGridHeader> {
    val prefix = if (showCategories) 3 else 2 // Search, optional categories, original grid gap.
    return rows.mapIndexedNotNull { at, row ->
        (row as? EmojiRow.Header)?.let { EmojiGridHeader(it.tab, at + prefix) }
    }
}

private fun emojiActiveTab(headers: List<EmojiGridHeader>, firstVisibleItem: Int): Int? =
    (headers.lastOrNull { it.index <= firstVisibleItem } ?: headers.firstOrNull())?.tab

private fun LazyGridScope.emojiPickerItems(
    rows: List<EmojiRow>,
    showCategories: Boolean,
    showEmpty: Boolean,
    search: @Composable () -> Unit,
    categories: @Composable () -> Unit,
    empty: @Composable () -> Unit,
    heading: @Composable (EmojiRow.Header) -> Unit,
    tile: @Composable (EmojiRow.Emoji) -> Unit,
) {
    item(key = "emoji-search", span = { GridItemSpan(maxLineSpan) }) { search() }
    if (showCategories) {
        item(key = "emoji-categories", span = { GridItemSpan(maxLineSpan) }) { categories() }
    }
    item(key = "emoji-gap", span = { GridItemSpan(maxLineSpan) }) { Spacer(Modifier.height(6.dp)) }
    if (showEmpty) {
        item(key = "emoji-empty", span = { GridItemSpan(maxLineSpan) }) { empty() }
    }
    itemsIndexed(
        rows,
        key = { at, row -> if (row is EmojiRow.Header) "emoji-header-${row.tab}" else "e-${(row as EmojiRow.Emoji).index}-$at" },
        span = { _, row -> GridItemSpan(if (row is EmojiRow.Header) maxLineSpan else 1) },
    ) { _, row ->
        when (row) {
            is EmojiRow.Header -> heading(row)
            is EmojiRow.Emoji -> tile(row)
        }
    }
}

/**
 * The emoji picker: search over CLDR names, a tab per category in WhatsApp's order, recents.
 * Tapping inserts the character into the draft - ordinary Unicode, which the app then draws itself.
 */
@Composable
internal fun MirrorEmojiSheet(onDismiss: () -> Unit, onPick: (String) -> Unit) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences(RECENTS_PREFS, Context.MODE_PRIVATE) }
    var recents by remember {
        mutableStateOf(prefs.getString("recents", "").orEmpty().split('\u0001').filter { it.isNotEmpty() })
    }
    var query by remember { mutableStateOf("") }
    var jumpTab by remember { mutableStateOf<Int?>(null) }
    val grid = rememberLazyGridState()
    // Empty until the pack is read; recomposed when it lands.
    val ready = MirrorEmojiCatalog.readyState.value
    val browsing = query.isBlank()
    val showCategories = browsing && ready && MirrorEmojiCatalog.tabCount() > 0
    val rows: List<EmojiRow> = remember(recents, query, ready) {
        if (query.isNotBlank()) {
            MirrorEmojiCatalog.search(query).map { EmojiRow.Emoji(it) }
        } else {
            MirrorEmojiCatalog.browsing(recents.mapNotNull { MirrorEmojiCatalog.indexOf(it).takeIf { it >= 0 } }).map {
                when (it) {
                    is MirrorEmojiCatalog.Header -> EmojiRow.Header(it.tab, it.title)
                    else -> EmojiRow.Emoji(it as Int)
                }
            }
        }
    }
    val headers = remember(rows, showCategories) { emojiGridHeaders(rows, showCategories) }
    val active by remember(grid, headers) {
        derivedStateOf { emojiActiveTab(headers, grid.firstVisibleItemIndex) }
    }
    LaunchedEffect(jumpTab, headers, browsing) {
        val tab = jumpTab ?: return@LaunchedEffect
        val target = headers.firstOrNull { it.tab == tab }
        if (browsing && target != null) grid.scrollToItem(target.index)
        if (jumpTab == tab) jumpTab = null
    }
    LaunchedEffect(query) {
        if (query.isNotBlank() && (grid.firstVisibleItemIndex != 0 || grid.firstVisibleItemScrollOffset != 0)) {
            grid.scrollToItem(0)
        }
    }

    MirrorSheet(title = "Emoji", onDismiss = onDismiss) {
        val accent = BotanicalChrome.accent
        val onAccent = app.pulse.ui.pulseInkOnAccent(accent)
        // Search, categories, headings and cells share the one bounded sheet viewport.
        // Nothing on the data side is reparented or filtered by available height.
        LazyVerticalGrid(
            columns = GridCells.Adaptive(minSize = EmojiPickerTarget),
            state = grid,
            modifier = Modifier.fillMaxWidth().heightIn(max = if (showCategories) 498.dp else 440.dp),
        ) {
            emojiPickerItems(
                rows = rows,
                showCategories = showCategories,
                showEmpty = rows.isEmpty() && ready,
                search = { MirrorSheetSearchField(query, onQuery = { query = it }) },
                categories = {
                    Row(
                        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(top = 10.dp),
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        for (tab in 0 until MirrorEmojiCatalog.tabCount()) {
                            val name = MirrorEmojiCatalog.tabName(tab)
                            val selected = active == tab
                            Box(
                                Modifier.sizeIn(minWidth = EmojiPickerTarget, minHeight = EmojiPickerTarget)
                                    .clickable(role = Role.Button) { jumpTab = tab }
                                    .semantics { this.selected = selected },
                                contentAlignment = Alignment.Center,
                            ) {
                                Box(
                                    Modifier.clip(CircleShape)
                                        .background(if (selected) accent else BotanicalChrome.field)
                                        .border(1.dp, if (selected) BotanicalChrome.border else Color.Transparent, CircleShape)
                                        .padding(horizontal = 12.dp, vertical = 6.dp),
                                ) {
                                    Text(name, color = if (selected) onAccent else BotanicalChrome.muted,
                                        fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                    }
                },
                empty = {
                    Box(Modifier.fillMaxWidth().padding(vertical = 28.dp), contentAlignment = Alignment.Center) {
                        Text("No emoji match", color = BotanicalChrome.muted, fontSize = 13.sp)
                    }
                },
                heading = { row ->
                    Box(Modifier.fillMaxWidth().padding(start = 4.dp, top = 8.dp, bottom = 4.dp),
                        contentAlignment = Alignment.CenterStart) {
                        Text(row.title, color = BotanicalChrome.text, fontSize = 12.sp, fontWeight = FontWeight.SemiBold,
                            maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                },
                tile = { row ->
                    val char = MirrorEmojiCatalog.charOf(row.index).orEmpty()
                    Box(
                        Modifier.size(EmojiPickerTarget)
                            .clip(CircleShape)
                            .clickable(role = Role.Button) {
                                recents = (listOf(char) + recents.filter { it != char }).take(RECENTS_MAX)
                                prefs.edit().putString("recents", recents.joinToString("\u0001")).apply()
                                onPick(char)
                            }
                            .semantics { contentDescription = MirrorEmojiCatalog.nameOf(row.index) ?: char },
                        contentAlignment = Alignment.Center,
                    ) { MirrorEmojiImage(row.index, 36.dp, fallback = char) }
                },
            )
        }
    }
}
