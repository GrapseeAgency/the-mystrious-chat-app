import Foundation

/// Server rows replace matching IDs, never matching text. Pending operations survive refresh.
enum PulseTimelineMerge {
    static func merge(_ existing: [WireChatMessage], incoming: [WireChatMessage], topicId: String?) -> [WireChatMessage] {
        var rows = Dictionary(existing.map { ($0.id, $0) }, uniquingKeysWith: { _, newest in newest })
        for row in incoming { rows[row.id] = PulseMessageMerge.merge(rows[row.id], incoming: row) }
        return rows.values.filter { row in
            row.parentId == nil && PulseRemediationLogic.isAlive(row.expiresAt) &&
                (topicId == nil || row.topicId == topicId)
        }.sorted {
            PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id)
                .precedes(PulseHistoryCursor(createdAt: $1.createdAt, id: $1.id))
        }
    }
}
