import Foundation

/// Empty edits and prepared effects retain their intent rather than becoming a microphone.
enum PulseComposerSlot: Equatable {
    case working(String), cooling, recording, record, edit(hasText: Bool), attachment, text(title: String?, hasText: Bool)

    static func resolve(draft: String, editing: Bool, staged: Bool, canRecord: Bool, recording: Bool,
                        savingEdit: Bool, sendingVoice: Bool, preparingAttachment: Bool, cooling: Bool,
                        effectTitle: String?) -> Self {
        if savingEdit { return .working("Saving edit") }
        if sendingVoice { return .working("Sending voice note") }
        if preparingAttachment { return .working("Preparing attachment") }
        if cooling { return .cooling }
        if recording { return .recording }
        let hasText = !draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        if editing { return .edit(hasText: hasText) }
        if staged { return .attachment }
        if !hasText, canRecord, effectTitle == nil { return .record }
        return .text(title: effectTitle, hasText: hasText)
    }

    var enabled: Bool {
        switch self {
        case .working, .cooling: return false
        case .edit(let hasText), .text(_, let hasText): return hasText
        default: return true
        }
    }
    var label: String {
        switch self {
        case .working(let status): return status
        case .cooling: return "Slow mode, wait to send"
        case .recording: return "Send voice note"
        case .record: return "Record voice note"
        case .edit: return "Save edit"
        case .attachment: return "Send attachment"
        case .text(let title, _): return title.map { "Send as \($0)" } ?? "Send message"
        }
    }
}
