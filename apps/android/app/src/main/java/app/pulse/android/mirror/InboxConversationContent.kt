package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.AlignmentLine
import androidx.compose.ui.layout.FirstBaseline
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.MeasurePolicy
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/**
 * A reading column with two trailing lanes, not a row of competing badges.
 * Measure the clock and actual status glyphs before deciding where to put them.
 * At a narrow width or larger text, both text lines get their full column and
 * metadata moves below. No second composition or guessed phone-width breakpoint.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun InboxConversationContent(row: ConversationRow, modifier: Modifier = Modifier) {
    val unread = row.unread > 0 || row.manualUnread
    val expandedType = LocalDensity.current.fontScale >= 1.3f
    Layout(modifier = modifier, content = {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(row.title, color = BotanicalChrome.text, fontSize = 16.sp, lineHeight = 20.sp,
                fontWeight = if (unread) FontWeight.SemiBold else FontWeight.Medium,
                maxLines = if (expandedType) 2 else 1, overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f, fill = false))
            MirrorVerifiedMark(row.verificationBadge, Modifier.padding(start = 4.dp))
        }
        InboxConversationPreview(row, expandedType)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(5.dp, Alignment.End), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            if (row.streak > 0) {
                Row(Modifier.semantics(mergeDescendants = true) { contentDescription = "Streak ${row.streak}" }.background(MirrorArt.Chip, CircleShape).padding(horizontal = 4.dp, vertical = 1.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                    MirrorLucideIcon("LFlame", MirrorArt.Dim, Modifier.size(12.dp))
                    Text(if (row.streak > 999) "999+" else row.streak.toString(), fontSize = 10.sp, lineHeight = 14.sp, color = MirrorArt.Dim,
                        fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
            if (row.time.isNotEmpty()) Text(row.time, color = if (unread) MirrorArt.TextSoft else BotanicalChrome.muted,
                fontSize = 11.sp, lineHeight = 14.sp, fontWeight = if (unread) FontWeight.SemiBold else FontWeight.Normal,
                maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            if (row.pinned) MirrorLucideIcon("LPin", BotanicalChrome.muted, Modifier.size(12.dp).graphicsLayer { rotationZ = 45f },
                description = "Pinned", filled = true)
            if (row.muted) MirrorLucideIcon("LBellOff", BotanicalChrome.muted, Modifier.size(12.dp), description = "Muted")
            if (row.unread > 0) {
                Box(Modifier.heightIn(min = 18.dp).widthIn(min = 18.dp).clip(CircleShape)
                    .background(BotanicalChrome.accent).padding(horizontal = 5.dp), contentAlignment = Alignment.Center) {
                    Text(if (row.unread > 99) "99+" else row.unread.toString(), color = BotanicalChrome.selectedInk,
                        fontSize = 11.sp, lineHeight = 16.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                }
            } else if (row.manualUnread) {
                Box(Modifier.size(9.dp).background(BotanicalChrome.accent, CircleShape))
            }
        }
    }, measurePolicy = InboxConversationMeasurePolicy)
}

internal val InboxConversationMeasurePolicy = MeasurePolicy { children, constraints ->
        val width = constraints.maxWidth
        val loose = Constraints(maxWidth = width)
        val clock = children[2].measure(loose)
        val marks = children[3].measure(loose)
        val hGap = 6.dp.roundToPx()
        val channels = inboxRowChannels(width, clock.width, marks.width, hGap, (16.sp.toPx() * 8).toInt())
        val title = children[0].measure(Constraints(maxWidth = channels.titleWidth))
        val preview = children[1].measure(Constraints(maxWidth = channels.previewWidth))
        val vGap = 2.dp.roundToPx()
        val metadataGap = 4.dp.roundToPx()
        if (!channels.stacked) {
            val nameBase = title[FirstBaseline]
            val timeBase = clock[FirstBaseline]
            val clockY = if (nameBase == AlignmentLine.Unspecified || timeBase == AlignmentLine.Unspecified) 0
                else (nameBase - timeBase).coerceAtLeast(0)
            val line2 = maxOf(title.height, clock.height + clockY) + vGap
            val low = maxOf(preview.height, marks.height)
            layout(width, constraints.constrainHeight(line2 + low)) {
                title.placeRelative(0, 0)
                clock.placeRelative(width - clock.width, clockY)
                preview.placeRelative(0, line2 + (low - preview.height) / 2)
                marks.placeRelative(width - marks.width, line2 + (low - marks.height) / 2)
            }
        } else {
            val previewY = title.height + vGap
            val metaY = previewY + preview.height
            val any = clock.width > 0 || marks.width > 0
            val both = clock.width > 0 && marks.width > 0
            val twoLines = both && clock.width + hGap + marks.width > width
            val footer = if (twoLines) clock.height + vGap + marks.height else maxOf(clock.height, marks.height)
            val start = metaY + if (any) metadataGap else 0
            layout(width, constraints.constrainHeight(start + footer)) {
                title.placeRelative(0, 0)
                preview.placeRelative(0, previewY)
                clock.placeRelative(0, start + if (twoLines) 0 else (footer - clock.height) / 2)
                marks.placeRelative(if (twoLines) 0 else width - marks.width,
                    start + if (twoLines) clock.height + vGap else (footer - marks.height) / 2)
            }
        }
}

/** The previous two unweighted Texts let a long group author measure the body to zero. */
@Composable
private fun InboxConversationPreview(row: ConversationRow, expandedType: Boolean) {
    val draft = !row.typing && !row.draft.isNullOrBlank()
    val lines = if (expandedType) 2 else 1
    Layout(content = {
        Row(verticalAlignment = Alignment.CenterVertically) {
            when {
                row.typing -> { MirrorTypingDotsSmall(); Spacer(Modifier.width(5.dp)) }
                draft -> {
                    MirrorLucideIcon("LPencilLine", MirrorArt.Accent, Modifier.size(12.dp))
                    Spacer(Modifier.width(3.dp))
                    Text("Draft:", color = MirrorArt.Accent2, fontSize = 13.sp, lineHeight = 17.sp,
                        fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    Spacer(Modifier.width(3.dp))
                }
                row.previewPrefix.isNotEmpty() -> Text(row.previewPrefix, color = BotanicalChrome.muted,
                    fontSize = 13.sp, lineHeight = 17.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
        if (row.typing) Text("typing…", color = MirrorArt.Accent2, fontSize = 13.sp, lineHeight = 17.sp,
            fontWeight = FontWeight.Medium, fontStyle = FontStyle.Italic, maxLines = lines, overflow = TextOverflow.Ellipsis)
        else MirrorEmojiText(if (draft) row.draft.orEmpty() else row.preview, color = MirrorArt.Dim,
            fontSize = 13.sp, lineHeight = 17.sp, maxLines = lines, overflow = TextOverflow.Ellipsis,
            fontStyle = if (draft || row.previewDeleted) FontStyle.Italic else FontStyle.Normal)
    }, measurePolicy = InboxConversationPreviewMeasurePolicy)
}

internal val InboxConversationPreviewMeasurePolicy = MeasurePolicy { children, constraints ->
        val width = constraints.maxWidth
        val prefixCap = inboxPreviewPrefixCap(width)
        val maxGap = minOf(3.dp.roundToPx(), prefixCap / 12)
        val prefix = children[0].measure(Constraints(maxWidth = prefixCap - maxGap))
        // A long author ellipsizes away its trailing space. Keep that edge readable
        // without spending any of the reserved message share.
        val gap = if (prefix.width > 0 && prefix.width == prefixCap - maxGap) maxGap else 0
        val body = children[1].measure(Constraints(maxWidth = width - prefix.width - gap))
        val first = body[FirstBaseline]
        val leadBase = prefix[FirstBaseline]
        val alignText = leadBase != AlignmentLine.Unspecified && first != AlignmentLine.Unspecified
        val bodyY = if (alignText) (leadBase - first).coerceAtLeast(0) else 0
        // A status made only of dots has no baseline: centre it on line one, not the whole two-line preview.
        val leadY = if (alignText) (first - leadBase).coerceAtLeast(0)
            else ((minOf(body.height, 17.sp.roundToPx()) - prefix.height) / 2).coerceAtLeast(0)
        val h = maxOf(leadY + prefix.height, bodyY + body.height)
        layout(width, constraints.constrainHeight(h),
            alignmentLines = if (first == AlignmentLine.Unspecified) emptyMap() else mapOf(FirstBaseline to first + bodyY)) {
            prefix.placeRelative(0, leadY)
            body.placeRelative(prefix.width + gap, bodyY)
        }
}
