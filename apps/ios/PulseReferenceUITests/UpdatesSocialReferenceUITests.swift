import Foundation
import UIKit
import XCTest

/// Simulator-only synthetic HTTP responses exercise production SwiftUI views;
/// screenshots from this suite do not claim production service integration.
final class UpdatesSocialReferenceUITests:XCTestCase {
    @MainActor private func openFeed(ownStory:Bool=false)throws->XCUIApplication {
        continueAfterFailure=false
        let app=XCUIApplication();app.launchArguments += ["--pulse-reference-evidence","-AppleLanguages","(en)","-AppleLocale","en_US"]
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"]="1";app.launchEnvironment["PULSE_UPDATES_QA"]="1"
        if ownStory {app.launchEnvironment["PULSE_HISTORY_OWN"]="1"}
        for i in [1,5,6] {app.launchEnvironment["PULSE_REFERENCE_IMAGE_"+String(i)]=try XCTUnwrap(ReferenceSamplePhotos.jpeg(i)).base64EncodedString()}
        XCUIDevice.shared.orientation = .portrait;app.launch()
        let tab=app.descendants(matching:.any)["native-chat-dock-updates"]
        XCTAssertTrue(tab.waitForExistence(timeout:18));tab.tap()
        XCTAssertTrue(app.buttons["updates-feed-write"].waitForExistence(timeout:12))
        return app
    }
    @MainActor private func capture(_ app:XCUIApplication,_ name:String) {
        let evidence=XCTAttachment(screenshot:app.screenshot());evidence.name=name;evidence.lifetime = .keepAlways;add(evidence)
    }
    @MainActor func testFeedPresentationAndPrivateToggle()throws{
        let app=try openFeed()
        let body=app.staticTexts["The last blue patch before evening."]
        XCTAssertTrue(body.waitForExistence(timeout:14))
        let photo=app.descendants(matching:.any).matching(NSPredicate(format:"label == %@", "Sunlit coastal path")).firstMatch
        XCTAssertTrue(photo.waitForExistence(timeout:15),"Media must traverse the signed viewer/variant path and decode.")
        capture(app,"updates-native-feed")
        photo.tap()
        XCTAssertTrue(app.navigationBars["Photo"].waitForExistence(timeout:8))
        XCTAssertTrue(app.images["Sunlit coastal path"].firstMatch.waitForExistence(timeout:12))
        capture(app,"updates-native-reviewed-photo")
        app.buttons["Close"].firstMatch.tap()
        let button=app.buttons.matching(identifier:"updates-private-like").firstMatch
        XCTAssertTrue(button.waitForExistence(timeout:6));if !button.isHittable{app.swipeUp()}
        XCTAssertEqual(button.label,"Like privately");button.tap()
        XCTAssertEqual(XCTWaiter.wait(for:[XCTNSPredicateExpectation(predicate:NSPredicate(format:"label == %@", "Remove private like"),object:button)],timeout:6),.completed)
        button.tap()
        XCTAssertEqual(XCTWaiter.wait(for:[XCTNSPredicateExpectation(predicate:NSPredicate(format:"label == %@", "Like privately"),object:button)],timeout:6),.completed)
    }
    @MainActor func testVerifiedPostAndLiveStories()throws{
        let app=try openFeed()
        let detail=app.buttons.matching(identifier:"updates-open-detail").firstMatch
        XCTAssertTrue(detail.waitForExistence(timeout:12));if !detail.isHittable{app.swipeUp()};detail.tap()
        XCTAssertTrue(app.staticTexts["That light was worth waiting for."].waitForExistence(timeout:12))
        XCTAssertTrue(app.descendants(matching:.any).matching(NSPredicate(format:"label == %@", "Sunlit coastal path")).firstMatch.waitForExistence(timeout:12))
        capture(app,"updates-native-post-and-replies")
        app.buttons["Close"].firstMatch.tap()
        let stories=app.buttons["updates-live-stories"];XCTAssertTrue(stories.waitForExistence(timeout:8));stories.tap()
        XCTAssertTrue(app.buttons["Add a story"].waitForExistence(timeout:12));capture(app,"updates-native-live-stories")
    }
    @MainActor func testReplyRowOffersOnlyTheExplicitOriginalPostRoute()throws {
        let app=try openFeed()
        let detail=app.buttons.matching(identifier:"updates-open-detail").firstMatch
        XCTAssertTrue(detail.waitForExistence(timeout:12));if !detail.isHittable{app.swipeUp()};detail.tap()
        let actions=app.buttons["Reply actions"].firstMatch
        XCTAssertTrue(actions.waitForExistence(timeout:12));if !actions.isHittable{app.swipeUp()};actions.tap()
        let original=app.buttons["updates-reply-original"]
        XCTAssertTrue(original.waitForExistence(timeout:8))
        XCTAssertTrue(app.staticTexts["Replies go to the original post. Replies to individual replies aren’t supported."].exists)
        if !original.isHittable{app.swipeUp()};original.tap()
        let draft=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(draft.waitForExistence(timeout:8));draft.tap();draft.typeText("Joining the original discussion.")
        let send=app.buttons["updates-confirm-part"];XCTAssertTrue(send.isEnabled);send.tap()
        // This synthetic service accepts post/quote roots only. A write to the
        // reply ID would fail and could never appear in the root's verified page.
        XCTAssertTrue(app.staticTexts["Joining the original discussion."].waitForExistence(timeout:12))
        XCTAssertTrue(app.navigationBars["Post"].exists)
    }
    @MainActor func testSignedHistoryAndStoryViewerFromUpdates()throws {
        let app=try openFeed()
        app.buttons["updates-live-stories"].tap()
        let history=app.buttons["stories-history"]
        XCTAssertTrue(history.waitForExistence(timeout:12));history.tap()
        XCTAssertTrue(app.staticTexts["No live stories of your own."].waitForExistence(timeout:12))
        app.segmentedControls.buttons["Viewed"].tap()
        XCTAssertTrue(app.buttons["history-story-reference-story-3"].waitForExistence(timeout:12))
        XCTAssertFalse(app.buttons["history-story-reference-story-1"].exists, "An unviewed story must not enter history.")
        capture(app,"updates-native-stories-viewed")
        app.navigationBars["Story history"].buttons.element(boundBy:0).tap()
        let maya=app.buttons["Story from Maya Chen, 1 story"]
        XCTAssertTrue(maya.waitForExistence(timeout:12));maya.tap()
        let close=app.buttons["Close stories"]
        XCTAssertTrue(close.waitForExistence(timeout:8))
        XCTAssertTrue(app.staticTexts["Maya Chen"].waitForExistence(timeout:6))
        capture(app,"updates-native-open-story")
        close.tap()
        XCTAssertTrue(app.buttons["Add a story"].waitForExistence(timeout:10))
    }
    @MainActor func testHistoryReplaysExactSecondStoryAndOwnStory()throws {
        let app=try openFeed(ownStory:true)
        app.buttons["updates-live-stories"].tap()
        let history=app.buttons["stories-history"];XCTAssertTrue(history.waitForExistence(timeout:10));history.tap()
        let own=app.buttons["history-story-reference-story-owned"]
        XCTAssertTrue(own.waitForExistence(timeout:12));own.tap()
        let close=app.buttons["Close stories"]
        XCTAssertTrue(close.waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["My live update."].exists);close.tap()
        let viewed=app.segmentedControls.buttons["Viewed"]
        XCTAssertTrue(viewed.waitForExistence(timeout:10));viewed.tap()
        let second=app.buttons["history-story-reference-story-3-second"]
        XCTAssertTrue(second.waitForExistence(timeout:10));second.tap()
        XCTAssertTrue(close.waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["Elias after the rain."].exists)
        capture(app,"updates-native-exact-history-replay")
        close.tap();XCTAssertTrue(second.waitForExistence(timeout:10))
    }
    @MainActor func testNativeEmojiPickerAppendsOnlyToChosenPart()throws {
        let app=try openFeed();app.buttons["updates-feed-write"].tap()
        let draft=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(draft.waitForExistence(timeout:8));draft.tap();draft.typeText("First.")
        let add=app.buttons["updates-add-part"];if !add.isHittable{app.swipeUp()};add.tap()
        let second=app.descendants(matching:.any)["updates-thread-draft-2"]
        XCTAssertTrue(second.waitForExistence(timeout:8));second.tap();second.typeText("Second.")
        let picker=app.buttons["Append emoji to part 2"]
        XCTAssertTrue(picker.waitForExistence(timeout:8));if !picker.isHittable{app.swipeDown()};picker.tap()
        let search=app.textFields["Search emoji"];XCTAssertTrue(search.waitForExistence(timeout:6))
        search.tap();search.typeText("sparkles")
        let option=app.buttons["Sparkles"];XCTAssertTrue(option.waitForExistence(timeout:8));option.tap()
        XCTAssertEqual(second.value as? String,"Second.✨");XCTAssertEqual(draft.value as? String,"First.")
        let send=app.buttons["updates-confirm-part"];XCTAssertTrue(send.isEnabled);send.tap()
        let next=app.buttons.matching(NSPredicate(format:"label == %@","Post part 2")).firstMatch
        XCTAssertTrue(next.waitForExistence(timeout:12));next.tap()
        XCTAssertTrue(app.staticTexts["Second.✨"].waitForExistence(timeout:12))
    }
    @MainActor func testExplicitTwoPartPublication()throws{
        let app=try openFeed();app.buttons["updates-feed-write"].tap()
        let body=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(body.waitForExistence(timeout:8));body.tap();body.typeText("A thought, in two parts.")
        let addPart=app.buttons["updates-add-part"];XCTAssertTrue(addPart.waitForExistence(timeout:7));addPart.tap()
        let second=app.descendants(matching:.any)["updates-thread-draft-2"];XCTAssertTrue(second.waitForExistence(timeout:8))
        second.tap();second.typeText("And the second part.")
        let send=app.buttons["updates-confirm-part"];XCTAssertTrue(send.isEnabled);capture(app,"updates-native-thread-editor")
        send.tap()
        let next=app.buttons.matching(NSPredicate(format:"label == %@", "Post part 2")).firstMatch
        XCTAssertTrue(next.waitForExistence(timeout:12));XCTAssertTrue(next.isEnabled);next.tap()
        XCTAssertTrue(app.staticTexts["A thought, in two parts."].waitForExistence(timeout:12))
        XCTAssertTrue(app.staticTexts["And the second part."].waitForExistence(timeout:12))
        capture(app,"updates-native-published-thread")
    }
}
