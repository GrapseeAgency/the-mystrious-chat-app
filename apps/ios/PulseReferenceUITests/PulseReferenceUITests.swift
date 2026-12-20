import Foundation
import UIKit
import XCTest

/// Starts the installed, normal Pulse app; there is no evidence-only UI tree.
final class PulseReferenceUITests: XCTestCase {
    @MainActor
    private func launch(launchOverrides: [String] = []) throws -> XCUIApplication {
        continueAfterFailure = false
        let app = XCUIApplication()
        if app.state != .notRunning { app.terminate() }

        // Each process gets a new in-memory fixture store. Prevent only the
        // synthetic owner's cached navigation from reopening a prior test's
        // room. NSArgumentDomain shadows that Data value with a String for
        // this launch; no persistent preferences or other accounts are cleared.
        let fixtureOwnerKey = try JSONEncoder().encode(["https://pulse-reference.invalid", "reference-owner"])
            .base64EncodedString()
        app.launchArguments += [
            "--pulse-reference-evidence", "-AppleLanguages", "(en)", "-AppleLocale", "en_US",
            "-ui.mirrorAudit", "NO", "-chats.listFilter", "all", "-chat.photoDownload", "any",
            "-pulse.roompath.v1.<\(fixtureOwnerKey)>", "fresh-ui-test-launch"
        ]
        // Additional preferences are process arguments for this synthetic app
        // launch only, not writes to the simulator or a persistent user domain.
        app.launchArguments += launchOverrides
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
    private func capture(_ app: XCUIApplication, name: String, ids: [String],
                         readiness: [String: Bool] = [:]) throws {
        // These are ordinary accessibility measurements and the unmodified
        // XCTest screenshot of the installed app. Record them independently
        // of xcresult finalization on slow simulators, never via screen scraping.
        let out = try XCTUnwrap(FileManager.default.urls(for: .documentDirectory,
                                                          in: .userDomainMask).first)
            .appendingPathComponent("NativeQA", isDirectory: true)
        try FileManager.default.createDirectory(at: out, withIntermediateDirectories: true)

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
            "elements": elements,
            "readiness": readiness
        ]
        let bytes = try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
        let geometry = XCTAttachment(data: bytes, uniformTypeIdentifier: "public.json")
        geometry.name = name + "-geometry"
        geometry.lifetime = .keepAlways
        try bytes.write(to: out.appendingPathComponent(name + "-geometry.json"), options: .atomic)
        add(geometry)

        let original = app.screenshot()
        try original.pngRepresentation.write(to: out.appendingPathComponent(name + ".png"), options: .atomic)
        let attachment = XCTAttachment(screenshot: original)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    @MainActor
    private func openRoom(_ app: XCUIApplication, row: String, name: String) -> XCUIElement {
        let item = control(app, "native-chat-row-" + row)
        require(item, "The fixture row must be in the real inbox.")
        item.tap()
        let header = control(app, "native-chat-room-identity")
        // Keep room entry a hard prerequisite, but distinguish a navigation failure
        // from a missing header accessibility identity on the installed app.
        if !header.waitForExistence(timeout: 14) {
            let back = control(app, "native-chat-back").exists
            let editor = control(app, "native-chat-composer-editor").exists
            let fixtureRow = item.exists
            XCTFail("Expected the room identity after tapping \(row); back=\(back), editor=\(editor), inboxRow=\(fixtureRow), appState=\(app.state.rawValue).")
            return header
        }
        XCTAssertTrue(header.label.contains(name), "Expected \(name); saw \(header.label).")
        return header
    }

    @MainActor
    func testInboxSearchClearIsDistinctFromCancel() throws {
        let app = try launch()
        let open = control(app, "native-inbox-search-open")
        require(open)
        open.tap()
        let editor = control(app, "native-inbox-search-editor")
        let clear = control(app, "native-inbox-search-clear")
        let cancel = control(app, "native-inbox-search-cancel")
        require(editor)
        require(cancel)
        XCTAssertTrue(editor.isHittable)
        editor.tap()
        editor.typeText("ivy")
        require(clear)
        XCTAssertTrue(clear.isHittable && cancel.isHittable)
        XCTAssertNotEqual(clear.label, cancel.label)
        for action in [clear, cancel] {
            XCTAssertGreaterThanOrEqual(action.frame.width, 44)
            XCTAssertGreaterThanOrEqual(action.frame.height, 44)
        }
        XCTAssertLessThanOrEqual(clear.frame.intersection(cancel.frame).width, 1)

        clear.tap()
        let cleared = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: clear)
        XCTAssertEqual(XCTWaiter.wait(for: [cleared], timeout: 6), .completed)
        XCTAssertTrue(editor.isHittable)
        // Clearing edits the query in place; it never dismisses the native editor.
        editor.typeText("ivy")
        require(clear)
        cancel.tap()
        require(open)
        XCTAssertTrue(open.isHittable)
    }

    /// Intentionally separate from the reference screenshots. This fixture
    /// does not implement message-history search, so the query opens a known
    /// signed *inbox* match and the room-search surface is only opened/closed.
    @MainActor
    func testSignedInboxSearchRoomToolsAtLargeTypeWithReducedMotion() throws {
        let largeCategories: [UIContentSizeCategory] = [
            .extraLarge, .extraExtraLarge, .extraExtraExtraLarge, .accessibilityMedium,
            .accessibilityLarge, .accessibilityExtraLarge, .accessibilityExtraExtraLarge,
            .accessibilityExtraExtraExtraLarge,
        ]
        try XCTSkipUnless(largeCategories.contains(UIApplication.shared.preferredContentSizeCategory),
            "Boot a disposable simulator and set its genuine Dynamic Type to extra-large or above for this focused test.")
        let app = try launch(launchOverrides: [
            "-prefs.reducedMotion", "YES", "-ui.animationIntensity", "still",
            "-ui.textSizeFloor", "largest",
        ])

        let inboxSearch = control(app, "native-inbox-search-open")
        require(inboxSearch)
        inboxSearch.tap()
        let results = control(app, "native-inbox-search-results")
        let queryEditor = control(app, "native-inbox-search-editor")
        require(results)
        requireHittable(queryEditor)
        queryEditor.tap()
        queryEditor.typeText("Nora")
        XCTAssertEqual(queryEditor.value as? String, "Nora")
        let signedChat = control(app, "native-chat-row-reference-sticker")
        requireHittable(signedChat, "A known signed inbox match must remain actionable beside message search.")
        signedChat.tap()

        let identity = control(app, "native-chat-room-identity")
        require(identity)
        XCTAssertTrue(identity.label.contains("Nora Reed"))
        let river = control(app, "native-chat-room-river")
        require(river)
        require(app.staticTexts["On my way now"], "Open the fixture's real signed message river, not just its title.")

        // No room query is typed here: this fixture deliberately has no
        // server message search. The actual text field and exit still work.
        let roomOptions = control(app, "native-chat-room-options")
        requireHittable(roomOptions)
        roomOptions.tap()
        let startRoomSearch = app.descendants(matching: .any)
            .matching(NSPredicate(format: "label == %@", "Search messages")).firstMatch
        requireHittable(startRoomSearch)
        startRoomSearch.tap()
        let roomSearchField = app.textFields["Search this chat"]
        requireHittable(roomSearchField)
        roomOptions.tap()
        let closeRoomSearch = app.descendants(matching: .any)
            .matching(NSPredicate(format: "label == %@", "Close search")).firstMatch
        requireHittable(closeRoomSearch)
        closeRoomSearch.tap()
        let roomSearchClosed = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: roomSearchField)
        XCTAssertEqual(XCTWaiter.wait(for: [roomSearchClosed], timeout: 10), .completed)

        let editor = app.textViews["native-chat-composer-editor"]
        let tools = control(app, "native-chat-composer-features")
        let camera = control(app, "native-chat-composer-camera")
        let voiceSend = control(app, "native-chat-composer-voice-send")
        for control in [editor, tools, camera, voiceSend] { requireHittable(control) }
        assertSeparateComposerTargets(editor: editor, actions: [tools, camera, voiceSend])
        let emptyHeight = editor.frame.height
        expectLabel("Record voice note", on: voiceSend)
        editor.tap()
        let draft = "QA draft\nSecond line"
        editor.typeText(draft)
        XCTAssertEqual(editor.value as? String, draft)
        expectLabel("Send message", on: voiceSend)
        let sendButton = app.buttons["native-chat-composer-voice-send"]
        requireHittable(sendButton, "Text mode uses the native cancellable button.")
        // Moving away from Send is not consent to enqueue. The synthetic
        // draft must be left exactly as entered; this test never opens the mic.
        let press = sendButton.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        let away = press.withOffset(CGVector(dx: -120, dy: -90))
        press.press(forDuration: 0.15, thenDragTo: away)
        XCTAssertEqual(editor.value as? String, draft, "Cancelling a press must preserve the full draft.")
        expectLabel("Send message", on: voiceSend)
        XCTAssertGreaterThan(editor.frame.height, emptyHeight + 4, "The native editor grows for the second line.")
        assertSeparateComposerTargets(editor: editor, actions: [tools, camera, voiceSend])

        editor.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: draft.count))
        expectLabel("Record voice note", on: voiceSend)
        XCTAssertFalse((editor.value as? String)?.contains("QA draft") ?? false)
        requireHittable(tools)
        tools.tap()
        let photoLibrary = app.descendants(matching: .any)
            .matching(NSPredicate(format: "label == %@", "Photo Library")).firstMatch
        requireHittable(photoLibrary, "The fold must open the real tools menu. The test does not open Photos or send.")
    }

    @MainActor
    private func requireHittable(_ element: XCUIElement, _ description: String = "",
                                 file: StaticString = #filePath, line: UInt = #line) {
        require(element, description, file: file, line: line)
        let active = XCTNSPredicateExpectation(
            predicate: NSPredicate { _, _ in element.isHittable }, object: element)
        XCTAssertEqual(XCTWaiter.wait(for: [active], timeout: 10), .completed, description, file: file, line: line)
    }

    @MainActor
    private func assertSeparateComposerTargets(editor: XCUIElement, actions: [XCUIElement],
                                                file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertGreaterThanOrEqual(editor.frame.height, 43.5, file: file, line: line)
        let frames = [editor.frame] + actions.map(\.frame)
        for action in frames.dropFirst() {
            XCTAssertGreaterThanOrEqual(action.width, 43.5, file: file, line: line)
            XCTAssertGreaterThanOrEqual(action.height, 43.5, file: file, line: line)
        }
        for (index, frame) in frames.enumerated() {
            for next in frames.dropFirst(index + 1) {
                let overlap = frame.intersection(next)
                XCTAssertTrue(overlap.isNull || overlap.width <= 1 || overlap.height <= 1,
                    "Native composer hit areas must remain distinct, even if the editor reflows onto another row.",
                    file: file, line: line)
            }
        }
    }

    @MainActor
    func testReference01Inbox() throws {
        let app = try launch()
        require(control(app, "native-chat-row-reference-album"), "The seeded group must be in the real inbox.")
        let stories = app.buttons.matching(NSPredicate(format: "label == %@", "Maya Chen - new status")).firstMatch
        let storyReady = stories.waitForExistence(timeout: 10)
        let maya = control(app, "native-chat-row-reference-maya-room")
        require(maya)
        let signedAvatarReady = waitForValue("Signed avatar loaded", on: maya)
        try capture(app, name: "reference-01-home", ids: [
            "native-chat-dock-message", "native-chat-dock-call", "native-chat-dock-updates",
            "native-chat-dock-explore", "native-chat-dock-profile",
            "native-chat-row-reference-album", "native-chat-row-reference-maya-room", "native-chat-row-reference-sticker"
        ], readiness: ["signedStoryRail": storyReady, "signedDMAvatarDecoded": signedAvatarReady])
        XCTAssertTrue(storyReady, "Story rail must be backed by the normal signed feed.")
        XCTAssertTrue(signedAvatarReady, "Maya's portrait must be signed for the current account and decoded; saw \(String(describing: maya.value)).")
        require(control(app, "native-chat-row-reference-sticker"))
        for (mark, label) in [("message", "Instant Chat"), ("call", "Call"), ("updates", "Updates"),
                              ("explore", "Explore"), ("profile", "Profile")] {
            let item = control(app, "native-chat-dock-" + mark)
            require(item, label)
            XCTAssertEqual(item.label, label)
        }
        let explore = control(app, "native-chat-dock-explore").frame
        let detachedProfile = control(app, "native-chat-dock-profile").frame
        XCTAssertGreaterThanOrEqual(detachedProfile.minX, explore.maxX - 2,
                                    "Profile must be detached right of the other destinations.")
    }

    @MainActor
    func testReference02GroupAlbum() throws {
        let app = try launch()
        let contact = openRoom(app, row: "reference-album", name: "Weekend Crew")
        let stack = control(app, "native-chat-album")
        let stackReady = stack.waitForExistence(timeout: 12)
        let imagesReady = stackReady && waitForValue("3 thumbnails loaded", on: stack)
        try capture(app, name: "reference-02-album", ids: [
            "native-chat-room-header", "native-chat-room-identity", "native-chat-album",
            "native-chat-composer-features", "native-chat-composer-camera", "native-chat-composer-voice-send"
        ], readiness: ["albumPresent": stackReady, "decodedAlbumThumbnails": imagesReady])

        XCTAssertTrue(contact.label.contains("Maya Chen"), "The group header should expose real participant names.")
        require(app.buttons["Start group video call"])
        require(app.buttons["Start group voice call"])
        let camera = control(app, "native-chat-composer-camera")
        let mic = control(app, "native-chat-composer-voice-send")
        require(camera)
        require(mic)
        require(control(app, "native-chat-composer-features"))
        XCTAssertFalse(control(app, "native-chat-dock-profile").exists, "The floating dock is not shown inside a chat.")
        XCTAssertTrue(stackReady, "Consecutive real photo messages must form a single stack.")
        XCTAssertTrue(stack.label.hasPrefix("3 shared photos"), stack.label)
        XCTAssertTrue(imagesReady, "Expected three signed, decoded thumbnails; saw \(String(describing: stack.value)).")
        XCTAssertGreaterThanOrEqual(mic.frame.minX, camera.frame.maxX - 2,
                                    "Camera stays in the field, left of the detached record/send slot.")
        XCTAssertGreaterThan(stack.frame.width, app.frame.width * 0.38)
        XCTAssertLessThan(stack.frame.width, app.frame.width * 0.80)
        XCTAssertLessThan(stack.frame.midX, app.frame.midX + 6, "A member’s group album stays on the incoming side.")

        stack.tap()
        require(control(app, "native-chat-photo-reference-album-message-7"),
                "Expanding reveals a decoded individual photo message.")
        XCTAssertFalse(stack.exists, "The fan should give way to the regular photo timeline.")
        let collapse = app.buttons["native-chat-album-collapse"]
        // Expansion changes content height. Reach the start of this album
        // through the actual native timeline rather than a synthetic route.
        let timeline = app.scrollViews["native-chat-room-river"]
        if !collapse.isHittable { timeline.swipeDown() }
        requireHittable(collapse)
        XCTAssertEqual(collapse.label, "Collapse 3 photos")
        collapse.tap()
        requireHittable(stack)
        XCTAssertTrue(stack.label.hasPrefix("3 shared photos"))


        let addOnRail = app.buttons["New topic"].firstMatch
        XCTAssertFalse(addOnRail.exists, "An empty group must not reserve a General-only topic strip.")
        let options = control(app, "native-chat-room-options")
        require(options)
        options.tap()
        let createTopic = app.buttons["Create topic"].firstMatch
        require(createTopic, "A group without topics still has a genuine first-topic action.")
        createTopic.tap()
        let topicName = app.textFields["Topic name"].firstMatch
        require(topicName, "The overflow action must open the actual topic form.")
        XCTAssertFalse(addOnRail.exists, "The first-topic form must not introduce an empty navigation strip.")
        let cancelTopic = app.buttons["Cancel topic creation"].firstMatch
        require(cancelTopic)
        cancelTopic.tap()
        XCTAssertFalse(topicName.exists, "Cancel closes the first-topic form without requesting a mutation.")
    }

    @MainActor
    func testReference03DirectContact() throws {
        let app = try launch()
        let contact = openRoom(app, row: "reference-maya-room", name: "Maya Chen")
        let hasPhone = app.buttons["Start voice call"].exists
        let hasVideo = app.buttons["Start video call"].exists
        let ownPhotos = control(app, "native-chat-album").waitForExistence(timeout: 8)
        contact.tap()

        let back = control(app, "native-chat-contact-back")
        let profileIdentity = control(app, "native-chat-contact-identity")
        require(back)
        require(profileIdentity)
        let hasHandle = profileIdentity.label.contains("@maya")
        let thumbnailIDs = (5...8).map { "native-chat-preview-reference-maya-room-message-\($0)" }
        let gallery = control(app, "native-chat-contact-media")
        // One accessibility snapshot per poll. Four concurrent XCUI
        // predicates reentered the same slow Intel runner AX query and
        // timed out even when the four decoded tiles were already drawn.
        let decodedGallery = XCTNSPredicateExpectation(
            predicate: NSPredicate(format: "value == %@", "4 of 4 shared photos loaded"), object: gallery)
        let galleryReady = XCTWaiter.wait(for: [decodedGallery], timeout: 28) == .completed
        try capture(app, name: "reference-03-contact", ids: [
            "native-chat-contact-info", "native-chat-contact-identity", "native-chat-contact-media"
        ] + thumbnailIDs, readiness: ["decodedContactGallery": galleryReady, "contactHandle": hasHandle])

        XCTAssertTrue(hasHandle, profileIdentity.label)
        XCTAssertTrue(hasPhone && hasVideo, "The originating DM has its own voice and video actions.")
        XCTAssertTrue(ownPhotos, "Maya’s direct thread has its own separate four-photo group.")
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH[c] %@", "Media and photos")).firstMatch)
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH[c] %@", "Notifications")).firstMatch)
        XCTAssertTrue(galleryReady, "The DM gallery must show four decoded signed photos. Saw: \(String(describing: gallery.value)).")
        XCTAssertEqual(profileIdentity.frame.midX, app.frame.midX, accuracy: 8, "DM identity should be centered.")
        XCTAssertFalse(control(app, "native-chat-back").isHittable, "The underlying chat is not interactive.")
        XCTAssertFalse(control(app, "native-chat-composer-features").isHittable, "The underlying composer is not interactive.")
        back.tap()
        require(contact)
    }

    @MainActor
    func testRoomOutboxReviewCancelAndRequeueOriginal() throws {
        let app = try launch(launchOverrides: ["--pulse-reference-queue"])
        _ = openRoom(app, row: "reference-sticker", name: "Nora Reed")
        let summary = app.buttons["native-chat-room-queue-summary"]
        requireHittable(summary); XCTAssertTrue(summary.label.contains("1 not sent")); summary.tap()
        let preview = app.buttons["Review original message"]
        requireHittable(preview)
        XCTAssertFalse(app.staticTexts["A note kept for later"].exists)
        XCTAssertFalse(app.staticTexts["Unrelated queue sentinel"].exists)
        preview.tap(); require(app.staticTexts["A note kept for later"])
        app.buttons["Keep without retrying"].tap()
        requireHittable(preview); preview.tap()
        app.buttons["Queue original message again"].tap()
        require(app.staticTexts["Original message queued for retry."])
        XCTAssertFalse(app.buttons["Queue original message again"].exists)
        app.buttons["Done"].tap()
        expectLabel("Outbox for this chat: 1 waiting", on: summary)
    }

    @MainActor
    func testReference04StickerAndComposer() throws {
        let app = try launch(launchOverrides: ["--pulse-reference-route-trace"])
        _ = openRoom(app, row: "reference-sticker", name: "Nora Reed")
        let sticker = control(app, "native-chat-sticker")
        let hasSticker = sticker.waitForExistence(timeout: 12)
        let hasText = app.staticTexts["See you there!"].waitForExistence(timeout: 6)
        let river = app.scrollViews["native-chat-room-river"]
        let latest = app.staticTexts["On my way now"]
        let latestVisible = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            guard river.exists, latest.exists else { return false }
            let viewport = river.frame, row = latest.frame
            return !row.isEmpty && viewport.insetBy(dx: -1, dy: -1).contains(row)
        }, object: app)
        let showsNewestOnEntry = XCTWaiter.wait(for: [latestVisible], timeout: 10) == .completed
        let olderPhoto = control(app, "native-chat-photo-reference-sticker-message-0")
        let olderPhotoNotWhole = river.exists &&
            (!olderPhoto.exists || olderPhoto.frame.minY < river.frame.minY - 1)
        try capture(app, name: "reference-04-sticker", ids: [
            "native-chat-room-header", "native-chat-room-river", "native-chat-sticker", "native-chat-composer-features",
            "native-chat-photo-reference-sticker-message-0", "native-chat-composer-camera", "native-chat-composer-editor",
            "native-chat-composer-voice-send"
        ], readiness: ["stickerPresent": hasSticker, "adjacentTextPresent": hasText,
                       "latestVisibleOnEntry": showsNewestOnEntry, "olderPhotoNotFullyVisible": olderPhotoNotWhole])
        XCTAssertTrue(hasSticker, "The seeded stamp must use the real native sticker renderer.")
        XCTAssertTrue(sticker.label.localizedCaseInsensitiveContains("paw"), "A payload-only paw must not become the fallback stamp.")
        XCTAssertTrue(hasText, "Regular text stays in the same live conversation.")
        XCTAssertTrue(showsNewestOnEntry, "The newest message must be within the live river on first open, without a swipe.")
        XCTAssertTrue(olderPhotoNotWhole, "The older received photo should be partly clipped or above this overflowing river.")
        XCTAssertFalse(control(app, "native-chat-dock-profile").exists, "The floating dock is not shown inside a chat.")

        let voiceSend = control(app, "native-chat-composer-voice-send")
        require(voiceSend)
        let editor = app.textViews["native-chat-composer-editor"]
        require(editor, "The editable Message area is an actual UIKit text view.")
        XCTAssertEqual(editor.label, "Message")
        XCTAssertTrue(editor.isHittable, "The Message field must be directly tappable, not a screenshot or proxy.")
        XCTAssertGreaterThanOrEqual(editor.frame.height, 43.5, "The whole editor has a 44pt native hit area.")
        let camera = control(app, "native-chat-composer-camera")
        XCTAssertFalse(editor.frame.intersects(camera.frame), "Camera and text input have separate hit areas.")
        expectLabel("Record voice note", on: voiceSend)
        editor.tap()
        let draft = "QA draft"
        editor.typeText(draft)
        XCTAssertEqual(editor.value as? String, draft)
        expectLabel("Send message", on: voiceSend)
        editor.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: draft.count))
        expectLabel("Record voice note", on: voiceSend)
        XCTAssertFalse((editor.value as? String)?.contains(draft) ?? false, "The draft was cleared through the same editor.")

        let composerOptions = control(app, "native-chat-composer-features")
        require(composerOptions)
        composerOptions.tap()
        require(app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "Photo Library")).firstMatch,
                "The left composer glyph must open the real attachment menu.")
    }

    /// A real, own signed fixture message. Clear and cancel; no edit or message is sent.
    @MainActor
    func testClearingOwnedEditIsNotARecordingControl() throws {
        let app = try launch()
        _ = openRoom(app, row: "reference-sticker", name: "Nora Reed")
        let original = "On my way now"
        let ownMessage = app.staticTexts[original]
        require(ownMessage)
        ownMessage.press(forDuration: 0.8)
        let edit = app.buttons["Edit"]
        require(edit); edit.tap()
        let editor = app.textViews["native-chat-composer-editor"]
        let action = control(app, "native-chat-composer-voice-send")
        expectLabel("Edit message", on: editor)
        XCTAssertEqual(editor.value as? String, original)
        expectLabel("Save edit", on: action)
        XCTAssertTrue(action.isEnabled)
        editor.tap()
        editor.typeKey(.rightArrow, modifierFlags: .command)
        editor.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: original.count))
        expectLabel("Save edit", on: action)
        XCTAssertFalse(action.isEnabled, "Clearing an edit must not expose a recording or a submit action.")
        XCTAssertFalse((editor.value as? String)?.contains(original) ?? false)
        let cancel = control(app, "native-chat-cancel-edit")
        require(cancel)
        XCTAssertGreaterThanOrEqual(cancel.frame.height, 44)
        cancel.tap()
        expectLabel("Message", on: editor)
        expectLabel("Record voice note", on: action)
        XCTAssertTrue(ownMessage.exists, "Cancel must leave the original message intact.")
    }

    /// Small, independent replay of the line-106 blocker. No geometry capture,
    /// keyboard, post send or repeated tap. A disabled/retained row must fail.
    @MainActor
    func testSingleInboxTapEntersSignedStickerRoomAndReturns() throws {
        let app = try launch(launchOverrides: ["--pulse-reference-route-trace"])
        let row = control(app, "native-chat-row-reference-sticker")
        requireHittable(row)
        let header = openRoom(app, row: "reference-sticker", name: "Nora Reed")
        XCTAssertTrue(header.isHittable)
        let editor = app.textViews["native-chat-composer-editor"]
        requireHittable(editor)
        XCTAssertFalse(control(app, "native-inbox-search-open").exists)
        let back = control(app, "native-chat-back")
        requireHittable(back)
        back.tap()
        requireHittable(row)
        XCTAssertFalse(header.exists)
    }

    /// The row remains a real button; a hidden swipe-action button must not
    /// be discoverable until its tray is actually revealed.
    @MainActor
    func testInboxSwipeActionRequiresAnOpenTray() throws {
        let app = try launch(launchOverrides: ["--pulse-reference-route-trace"])
        let row = control(app, "native-chat-row-reference-sticker")
        let archive = control(app, "native-chat-swipe-archive-reference-sticker")
        requireHittable(row)
        let pin = app.buttons["native-chat-swipe-pin-reference-sticker"]
        XCTAssertFalse(archive.exists, "A closed tray must not contain an archive element of any role.")
        XCTAssertFalse(pin.exists, "The closed pin action must not create an offstage Button.")
        row.swipeLeft()
        requireHittable(archive)
        requireHittable(pin)
        XCTAssertEqual(archive.elementType, .button)
        row.swipeRight()
        let closed = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: archive)
        XCTAssertEqual(XCTWaiter.wait(for: [closed], timeout: 8), .completed)
        XCTAssertTrue(row.isHittable)
    }

    /// An ordinary menu tap must preserve typed text and place the *chosen*
    /// non-paw stamp in the real message river. Never wait for a server ACK
    /// from the fixture: success here is the local durable queue/echo.
    @MainActor
    func testReviewedStampQueuesWithoutConsumingTypedText() throws {
        let app = try launch(launchOverrides: ["--pulse-reference-route-trace"])
        _ = openRoom(app, row: "reference-sticker", name: "Nora Reed")
        let editor = app.textViews["native-chat-composer-editor"]
        requireHittable(editor)
        editor.tap()
        let draft = "A separate typed draft"
        editor.typeText(draft)
        require(app.keyboards.firstMatch, "Exercise the native tools with the software keyboard actually open.")
        XCTAssertEqual(editor.value as? String, draft)
        let menu = control(app, "native-chat-composer-features")
        requireHittable(menu)
        menu.tap()
        let stickers = app.buttons["Stickers"]
        requireHittable(stickers)
        XCTAssertTrue(app.frame.contains(stickers.frame), "The direct Stickers action is completely on screen.")
        stickers.tap()
        let destination = app.staticTexts["Send a stamp to Nora Reed"]
        require(destination)
        let rocket = app.buttons["Send the Rocket stamp from Signal"].firstMatch
        requireHittable(rocket)
        rocket.tap()
        let queued = app.descendants(matching: .any).matching(NSPredicate(format:
            "identifier == %@ AND label == %@", "native-chat-sticker", "Rocket sticker")).firstMatch
        require(queued, "The real queue must yield a Rocket sticker rather than a generic fallback.")
        XCTAssertFalse(destination.exists)
        XCTAssertEqual(editor.value as? String, draft)
    }

    @MainActor
    private func expectLabel(_ label: String, on element: XCUIElement,
                             file: StaticString = #filePath, line: UInt = #line) {
        let condition = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label == %@", label), object: element)
        XCTAssertEqual(XCTWaiter.wait(for: [condition], timeout: 8), .completed,
                       "Expected \(label); saw \(element.label).", file: file, line: line)
    }

    @MainActor
    private func waitForValue(_ value: String, on element: XCUIElement) -> Bool {
        let condition = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value == %@", value), object: element)
        return XCTWaiter.wait(for: [condition], timeout: 12) == .completed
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
                require(app.navigationBars["Explore"])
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
