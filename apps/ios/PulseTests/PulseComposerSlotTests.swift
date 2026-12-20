import XCTest
@testable import Pulse

final class PulseComposerSlotTests: XCTestCase {
    private func slot(_ draft: String = "", editing: Bool = false, staged: Bool = false,
                      voiceAllowed: Bool = true, recording: Bool = false, savingEdit: Bool = false,
                      sendingVoice: Bool = false, uploading: Bool = false, cooling: Bool = false, effect: String? = nil) -> PulseComposerSlot {
        .resolve(draft: draft, editing: editing, staged: staged, canRecord: voiceAllowed, recording: recording,
                 savingEdit: savingEdit, sendingVoice: sendingVoice, preparingAttachment: uploading, cooling: cooling, effectTitle: effect)
    }
    func testClearedEditKeepsItsLabelAndCannotRequestAudio() {
        let cleared = slot(" \n", editing: true)
        XCTAssertEqual(cleared, .edit(hasText: false)); XCTAssertEqual(cleared.label, "Save edit"); XCTAssertFalse(cleared.enabled)
        XCTAssertTrue(slot("Revised", editing: true).enabled)
    }
    func testEmptyPreparedEffectOrUnavailableMicRequiresText() {
        XCTAssertEqual(slot(), .record)
        XCTAssertFalse(slot(voiceAllowed: false).enabled)
        let prepared = slot(effect: "Magic")
        XCTAssertEqual(prepared.label, "Send as Magic"); XCTAssertFalse(prepared.enabled)
        XCTAssertTrue(slot("Hello", effect: "Magic").enabled)
        XCTAssertEqual(slot(staged: true), .attachment); XCTAssertEqual(slot(recording: true), .recording)
    }
    func testBusyActionsDescribeTheirOwnWorkAndCannotActivate() {
        for (value, label) in [(slot(savingEdit: true), "Saving edit"), (slot(sendingVoice: true), "Sending voice note"),
                               (slot(uploading: true), "Preparing attachment"), (slot(cooling: true), "Slow mode, wait to send")] {
            XCTAssertEqual(value.label, label); XCTAssertFalse(value.enabled)
        }
    }
}
