import Foundation
import UIKit
import XCTest

/// Starts the installed, normal Pulse app; there is no evidence-only UI tree.
final class PulseReferenceUITests: XCTestCase {
    @MainActor
    private func launch() throws -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication()
        app.launchArguments += ["--pulse-reference-evidence", "-AppleLanguages", "(en)",
                                "-AppleLocale", "en_US", "-ui.mirrorAudit", "NO"]
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"] = "1"
        var transportBytes = 0
        for index in 1...10 {
            let bytes = try XCTUnwrap(ReferenceSamplePhotos.jpeg(index), "Fixture photo \(index) failed to render")
            let encoded = bytes.base64EncodedString()
            XCTAssertLessThan(bytes.count, 40_000)
            transportBytes += encoded.utf8.count
            app.launchEnvironment["PULSE_REFERENCE_IMAGE_\(index)"] = encoded
        }
        XCTAssertLessThan(transportBytes, 140_000, "Keep launch data well below the simulator process limit.")
        XCUIDevice.shared.orientation = .portrait
        app.launch()
        return app
    }

    @MainActor
    private func control(_ app: XCUIApplication, _ id: String) -> XCUIElement {
        app.descendants(matching: .any).matching(identifier: id).firstMatch
    }

    @MainActor
    private func require(_ element: XCUIElement, _ description: String = "",
                         file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(element.waitForExistence(timeout: 14), description, file: file, line: line)
    }

    @MainActor
    private func capture(_ app: XCUIApplication, name: String, ids: [String]) throws {
        let attachment = XCTAttachment(screenshot: app.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)

        func rect(_ frame: CGRect) -> [String: CGFloat]? {
            guard !frame.isEmpty, !frame.isInfinite, !frame.isNull,
                  [frame.minX, frame.minY, frame.width, frame.height].allSatisfy(\.isFinite) else { return nil }
            return ["x": frame.minX, "y": frame.minY, "width": frame.width, "height": frame.height]
        }
        var elements: [String: [String: CGFloat]] = [:]
        for id in ids {
            let element = control(app, id)
            if element.exists, let frame = rect(element.frame) { elements[id] = frame }
        }
        let window = try XCTUnwrap(rect(app.frame), "The installed app must have an actual simulator viewport.")
        let report: [String: Any] = [
            "scene": name,
            "unit": "logical points",
            "viewport": window,
            "orientationRawValue": XCUIDevice.shared.orientation.rawValue,
            "preferredContentSizeCategory": UIApplication.shared.preferredContentSizeCategory.rawValue,
            "reduceMotion": UIAccessibility.isReduceMotionEnabled,
            "elements": elements
        ]
        let bytes = try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
        let geometry = XCTAttachment(data: bytes, uniformTypeIdentifier: "public.json")
        geometry.name = name + "-geometry"
        geometry.lifetime = .keepAlways
        add(geometry)
    }

    @MainActor
    func testReferenceRoutesAndCapture() throws {
        let app = try launch()
        let albumRow = control(app, "native-chat-row-reference-album")
        let mayaRow = control(app, "native-chat-row-reference-maya-room")
        let stickerRow = control(app, "native-chat-row-reference-sticker")
        let contact = control(app, "native-chat-room-identity")
        let composerOptions = control(app, "native-chat-composer-features")

        require(albumRow, "The seeded group album must be in the real inbox.")
        require(mayaRow)
        require(stickerRow)
        for (mark, label) in [("message", "Instant Chat"), ("call", "Call"), ("updates", "Updates"),
                              ("explore", "Explore"), ("profile", "Profile")] {
            let item = control(app, "native-chat-dock-" + mark)
            require(item, label)
            XCTAssertEqual(item.label, label)
        }
        require(app.buttons.matching(NSPredicate(format: "label == %@", "Maya Chen - new status")).firstMatch,
            "Story rail must be backed by the normal signed feed.")
        let explore = control(app, "native-chat-dock-explore").frame
        let detachedProfile = control(app, "native-chat-dock-profile").frame
        XCTAssertGreaterThanOrEqual(detachedProfile.minX, explore.maxX - 2, "Profile must be detached right of the other destinations.")
        try capture(app, name: "reference-01-home", ids: [
            "native-chat-dock-message", "native-chat-dock-call", "native-chat-dock-updates",
            "native-chat-dock-explore", "native-chat-dock-profile",
            "native-chat-row-reference-album", "native-chat-row-reference-maya-room", "native-chat-row-reference-sticker"
        ])
        albumRow.tap()

        require(contact)
        XCTAssertTrue(contact.label.contains("Weekend Crew"), contact.label)
        XCTAssertTrue(contact.label.contains("Maya Chen"), "The group header should expose real participant names.")
        require(app.buttons["Start group video call"])
        require(app.buttons["Start group voice call"])
        require(control(app, "native-chat-composer-camera"))
        require(composerOptions)
        let stack = control(app, "native-chat-album")
        require(stack, "Consecutive real photo messages must form a single stack.")
        XCTAssertTrue(stack.label.contains("4"), stack.label)
        XCTAssertFalse(control(app, "native-chat-dock-profile").exists, "The floating dock is not shown inside a chat.")
        expectValue("3 thumbnails loaded", on: stack)
        let camera = control(app, "native-chat-composer-camera").frame
        let mic = control(app, "native-chat-composer-voice-send").frame
        XCTAssertGreaterThanOrEqual(mic.minX, camera.maxX - 2, "Camera stays in the field, left of the detached record/send slot.")
        XCTAssertGreaterThan(stack.frame.width, app.frame.width * 0.38)
        XCTAssertLessThan(stack.frame.width, app.frame.width * 0.80)
        XCTAssertLessThan(stack.frame.midX, app.frame.midX + 6, "A member's group album stays on the incoming side.")
        try capture(app, name: "reference-02-album", ids: [
            "native-chat-room-header", "native-chat-room-identity", "native-chat-album",
            "native-chat-composer-features", "native-chat-composer-camera", "native-chat-composer-voice-send"
        ])

        stack.tap()
        let expanded = control(app, "native-chat-photo-reference-album-message-7")
        require(expanded, "Expanding reveals a decoded individual photo message.")
        XCTAssertFalse(stack.exists, "The fan should give way to the regular photo timeline.")

        let back = control(app, "native-chat-back")
        require(back)
        back.tap()
        require(mayaRow)
        mayaRow.tap()
        require(contact)
        XCTAssertTrue(contact.label.contains("Maya Chen"), contact.label)
        require(app.buttons["Start video call"])
        require(app.buttons["Start voice call"])
        require(control(app, "native-chat-album"), "Maya's direct thread has its own four photo messages.")
        contact.tap()
        require(control(app, "native-chat-contact-back"))
        let profileIdentity = control(app, "native-chat-contact-identity")
        require(profileIdentity)
        XCTAssertTrue(profileIdentity.label.contains("@maya"), profileIdentity.label)
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH[c] %@", "Media and photos")).firstMatch)
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH[c] %@", "Notifications")).firstMatch)
        for index in 5...8 {
            let thumbnail = control(app, "native-chat-preview-reference-maya-room-message-\(index)")
            require(thumbnail)
            expectValue("Photo loaded", on: thumbnail)
        }
        XCTAssertEqual(profileIdentity.frame.midX, app.frame.midX, accuracy: 8, "DM identity should be centered.")
        try capture(app, name: "reference-03-contact", ids: [
            "native-chat-contact-info", "native-chat-contact-identity"
        ] + (5...8).map { "native-chat-preview-reference-maya-room-message-\($0)" })
        control(app, "native-chat-contact-back").tap()

        require(back)
        back.tap()
        require(stickerRow)
        stickerRow.tap()
        require(control(app, "native-chat-sticker"), "The seeded stamp must use the real native sticker renderer.")
        require(app.staticTexts["See you there!"])
        try capture(app, name: "reference-04-sticker", ids: [
            "native-chat-room-header", "native-chat-sticker", "native-chat-composer-features",
            "native-chat-composer-camera", "native-chat-composer-voice-send"
        ])

        let voiceSend = control(app, "native-chat-composer-voice-send")
        require(voiceSend)
        let editor = app.textViews.matching(NSPredicate(format: "label == %@", "Message")).firstMatch
        require(editor)
        expectLabel("Record voice note", on: voiceSend)
        editor.tap()
        let draft = "QA draft"
        editor.typeText(draft)
        expectLabel("Send message", on: voiceSend)
        editor.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: draft.count))
        expectLabel("Record voice note", on: voiceSend)

        require(composerOptions)
        composerOptions.tap()
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "Photo Library")).firstMatch,
            "The left composer glyph must open the real attachment menu.")
    }

    @MainActor
    private func expectLabel(_ label: String, on element: XCUIElement,
                             file: StaticString = #filePath, line: UInt = #line) {
        let condition = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label == %@", label), object: element)
        XCTAssertEqual(XCTWaiter.wait(for: [condition], timeout: 8), .completed,
                       "Expected \(label); saw \(element.label).", file: file, line: line)
    }

    @MainActor
    private func expectValue(_ value: String, on element: XCUIElement,
                             file: StaticString = #filePath, line: UInt = #line) {
        let condition = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value == %@", value), object: element)
        XCTAssertEqual(XCTWaiter.wait(for: [condition], timeout: 12), .completed,
                       "Expected \(value); saw \(String(describing: element.value)).", file: file, line: line)
    }

    @MainActor
    func testDockRoutesSelectActualDestinations() throws {
        let app = try launch()
        let albumRow = control(app, "native-chat-row-reference-album")
        require(albumRow)
        for (mark, label) in [("call", "Call"), ("updates", "Updates"), ("explore", "Explore"), ("profile", "Profile")] {
            let item = control(app, "native-chat-dock-" + mark)
            require(item, label)
            item.tap()
            let selected = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in item.isSelected }, object: item)
            XCTAssertEqual(XCTWaiter.wait(for: [selected], timeout: 5), .completed, "\(label) did not select.")
            XCTAssertFalse(albumRow.exists, "\(label) still shows the inbox.")
            switch mark {
            case "call":
                require(app.navigationBars["Calls"])
                require(app.staticTexts["No direct calls yet"])
            case "updates":
                require(app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "For You")).firstMatch)
            case "explore":
                require(app.navigationBars["Contacts"])
            case "profile":
                require(app.staticTexts["Sam Rivera"])
            default: XCTFail("Unrecognized dock destination")
            }
        }
        let chats = control(app, "native-chat-dock-message")
        require(chats)
        chats.tap()
        require(albumRow)
    }
}
