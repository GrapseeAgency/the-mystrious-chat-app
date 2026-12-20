import Foundation
import UIKit
import XCTest

/// Simulator-only synthetic HTTP responses exercise production SwiftUI views;
/// screenshots from this suite do not claim production service integration.
final class UpdatesSocialReferenceUITests:XCTestCase {
    @MainActor private func openFeed(ownStory:Bool=false,stableStory:Bool=false)throws->XCUIApplication {
        continueAfterFailure=false
        let app=XCUIApplication();app.launchArguments += ["--pulse-reference-evidence","-AppleLanguages","(en)","-AppleLocale","en_US"]
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"]="1";app.launchEnvironment["PULSE_UPDATES_QA"]="1"
        if stableStory {app.launchEnvironment["PULSE_UPDATES_STORY_REVIEW_QA"]="1"}
        if ownStory {app.launchEnvironment["PULSE_HISTORY_OWN"]="1"}
        for i in [1,5,6,7,8,9,10] {app.launchEnvironment["PULSE_REFERENCE_IMAGE_"+String(i)]=try XCTUnwrap(ReferenceSamplePhotos.jpeg(i)).base64EncodedString()}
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
        // Wait until the signed root image really decodes: its height can push
        // this row below the safe tap area on a 393-point iPhone.
        XCTAssertTrue(app.buttons["Sunlit coastal path"].firstMatch.waitForExistence(timeout:20))
        let original=app.buttons["updates-reply-original-updates-qa-one"]
        let interior=app.frame.insetBy(dx:0,dy:54)
        func ready()->Bool {original.exists && original.isHittable && interior.contains(original.frame)}
        for _ in 0..<3 {
            if ready(){break}
            app.swipeUp()
        }
        XCTAssertTrue(ready(),"Scroll the verified Reply to original post row fully above the system gesture area.")
        XCTAssertEqual(original.label,"Reply to original post");original.tap()
        let draft=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(draft.waitForExistence(timeout:8));draft.tap();draft.typeText("Joining the original discussion.")
        let send=app.buttons["updates-confirm-part"];XCTAssertTrue(send.isEnabled);send.tap()
        // This synthetic service accepts post/quote roots only. A write to the
        // reply ID would fail and could never appear in the root's verified page.
        XCTAssertTrue(app.staticTexts["Joining the original discussion."].waitForExistence(timeout:12))
        XCTAssertTrue(app.navigationBars["Post"].exists)
    }
    @MainActor func testSignedHistoryAndStoryViewerFromUpdates()throws {
        let app=try openFeed(stableStory:true)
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
        XCTAssertTrue(close.waitForExistence(timeout:45))
        XCTAssertTrue(app.buttons["Resume story playback"].waitForExistence(timeout:12))
        let decoded=app.descendants(matching:.any)["story-rendered-photo-reference-story-1"]
        XCTAssertTrue(decoded.waitForExistence(timeout:30),"The selected Maya photo must pass the signed lease and actually decode.")
        XCTAssertTrue(app.staticTexts["Maya Chen"].exists)
        XCTAssertFalse(app.staticTexts["Photo unavailable"].exists)
        capture(app,"updates-native-open-story")
        close.tap()
        XCTAssertTrue(app.buttons["Add a story"].waitForExistence(timeout:10))
    }
    @MainActor func testHistoryReplaysOwnStoryAndReturnsToVerifiedOwnRow()throws {
        let app=try openFeed(ownStory:true,stableStory:true)
        app.buttons["updates-live-stories"].tap()
        let history=app.buttons["stories-history"];XCTAssertTrue(history.waitForExistence(timeout:10));history.tap()
        let own=app.buttons["history-story-reference-story-owned"]
        XCTAssertTrue(own.waitForExistence(timeout:12));own.tap()
        let close=app.buttons["Close stories"]
        XCTAssertTrue(close.waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["My live update."].exists);close.tap()
        XCTAssertEqual(XCTWaiter.wait(for:[XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false"),object:close)],timeout:12),.completed)
        XCTAssertTrue(own.waitForExistence(timeout:12))
        XCTAssertTrue(app.segmentedControls.buttons["Yours"].isSelected)
    }
    @MainActor func testViewedHistoryReplaysExactSecondStory()throws {
        let app=try openFeed(ownStory:true,stableStory:true)
        app.buttons["updates-live-stories"].tap()
        let history=app.buttons["stories-history"];XCTAssertTrue(history.waitForExistence(timeout:10));history.tap()
        let viewed=app.segmentedControls.buttons["Viewed"];XCTAssertTrue(viewed.waitForExistence(timeout:10));viewed.tap()
        XCTAssertEqual(XCTWaiter.wait(for:[XCTNSPredicateExpectation(predicate:NSPredicate(format:"selected == true"),object:viewed)],timeout:8),.completed)
        let close=app.buttons["Close stories"]
        let second=app.buttons["history-story-reference-story-3-second"]
        XCTAssertTrue(second.waitForExistence(timeout:10));second.tap()
        XCTAssertTrue(close.waitForExistence(timeout:10))
        let caption=app.staticTexts["Elias after the rain."]
        XCTAssertTrue(caption.waitForExistence(timeout:8))
        // Validator starts only the synthetic Story paused; exact content and
        // the return to the correct live history lane are still real UI.
        XCTAssertTrue(app.buttons["Resume story playback"].waitForExistence(timeout:12))
        XCTAssertTrue(caption.exists)
        capture(app,"updates-native-exact-history-replay")
        close.tap();XCTAssertTrue(second.waitForExistence(timeout:10))
    }
    @MainActor func testMediaSourceChoiceIsExplicitAndCancellingKeepsDraft()throws {
        let app=try openFeed();app.buttons["updates-feed-write"].tap()
        let body=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(body.waitForExistence(timeout:8));body.tap();body.typeText("Still a draft.")
        let add=app.buttons["Add photos or video"];XCTAssertTrue(add.waitForExistence(timeout:8))
        if !add.isHittable{app.swipeUp()};add.tap()
        XCTAssertTrue(app.buttons["Choose from Photos"].waitForExistence(timeout:6))
        XCTAssertTrue(app.buttons["Browse Files"].exists)
        app.buttons["Cancel"].tap()
        XCTAssertEqual(body.value as? String,"Still a draft.")
        XCTAssertTrue(app.buttons["updates-confirm-part"].isEnabled)
    }
    @MainActor func testInlineDraftReviewsAndPublishesOneVerifiedPost()throws {
        let app=try openFeed()
        let inline=app.descendants(matching:.any)["updates-feed-inline-body"];XCTAssertTrue(inline.waitForExistence(timeout:10))
        inline.tap();inline.typeText("Review this exact draft.")
        let review=app.buttons["updates-feed-review"];XCTAssertTrue(review.waitForExistence(timeout:8));review.tap()
        let body=app.descendants(matching:.any)["updates-draft-body"];XCTAssertTrue(body.waitForExistence(timeout:8))
        XCTAssertEqual(body.value as? String,"Review this exact draft.")
        // Merely opening the full editor has not created a post or a reply.
        XCTAssertFalse(app.navigationBars["Post"].exists)
        let send=app.buttons["updates-confirm-part"];XCTAssertTrue(send.isEnabled);send.tap()
        XCTAssertTrue(app.navigationBars["Post"].waitForExistence(timeout:12))
        XCTAssertTrue(app.staticTexts["Review this exact draft."].waitForExistence(timeout:12))
        capture(app,"updates-native-reviewed-inline-publication")
        app.buttons["Close"].firstMatch.tap();XCTAssertTrue(inline.waitForExistence(timeout:8))
        XCTAssertFalse(app.buttons["updates-feed-review"].exists)
    }

    @MainActor func testFeedMediaEntryUsesTheSameEditorAfterSystemFilesCancellation()throws {
        let app=try openFeed()
        let media=app.buttons["updates-feed-media"];XCTAssertTrue(media.waitForExistence(timeout:8));media.tap()
        let body=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(body.waitForExistence(timeout:8));body.tap();body.typeText("Keep my caption.")
        let browse=app.buttons["Browse Files"];XCTAssertTrue(browse.waitForExistence(timeout:8));browse.tap()
        // The feed entry itself never opens a provider or stages bytes. A
        // second explicit choice opened the system's real document picker.
        // The presented DocumentsUI control is exposed to Pulse as an
        // AX Other; the real Button in the same tree belongs to its remote
        // stock provider. Wait for a hittable labeled control in either form.
        let candidates=app.descendants(matching:.any).matching(NSPredicate(format:"label == %@","Cancel"))
        XCTAssertTrue(candidates.firstMatch.waitForExistence(timeout:45))
        let cancel=try XCTUnwrap(candidates.allElementsBoundByIndex.first(where:{$0.isHittable}))
        cancel.tap()
        let closed=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false"),object:candidates.firstMatch)
        XCTAssertEqual(XCTWaiter.wait(for:[closed],timeout:18),.completed)
        XCTAssertTrue(body.waitForExistence(timeout:18));XCTAssertEqual(body.value as? String,"Keep my caption.")
        XCTAssertFalse(app.buttons["Browse Files"].exists)
        XCTAssertTrue(app.buttons["updates-confirm-part"].isEnabled)
        app.buttons["Close"].firstMatch.tap()
        let discard=app.buttons["Discard unsaved changes"];XCTAssertTrue(discard.waitForExistence(timeout:8));discard.tap()
        XCTAssertTrue(app.buttons["updates-feed-write"].waitForExistence(timeout:8))
        XCTAssertFalse(app.staticTexts["Keep my caption."].exists)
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
    @MainActor func testFocusedQueuedPartRemovalDoesNotRetargetAnotherDraft()throws {
        let app=try openFeed();app.buttons["updates-feed-write"].tap()
        let add=app.buttons["updates-add-part"];XCTAssertTrue(add.waitForExistence(timeout:8));add.tap();add.tap()
        let third=app.descendants(matching:.any)["updates-thread-draft-3"]
        XCTAssertTrue(third.waitForExistence(timeout:8));third.tap();third.typeText("Keep this draft.")
        let second=app.descendants(matching:.any)["updates-thread-draft-2"]
        second.tap();second.typeText("Remove me.")
        let remove=app.buttons["updates-remove-part-2"];XCTAssertTrue(remove.waitForExistence(timeout:8));remove.tap()
        XCTAssertTrue(second.waitForExistence(timeout:8));XCTAssertEqual(second.value as? String,"Keep this draft.")
        XCTAssertFalse(third.exists)
        let root=app.descendants(matching:.any)["updates-draft-body"]
        XCTAssertTrue(root.exists);XCTAssertFalse(app.buttons["updates-confirm-part"].isEnabled)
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
        XCTAssertTrue(next.waitForExistence(timeout:12));XCTAssertTrue(next.isEnabled)
        XCTAssertTrue(body.waitForExistence(timeout:8));XCTAssertEqual(body.value as? String,"And the second part.")
        XCTAssertFalse(second.exists,"The old queued field must be retired before part 2 can be sent.")
        capture(app,"updates-native-promoted-part-awaiting-confirmation")
        next.tap()
        XCTAssertTrue(app.staticTexts["A thought, in two parts."].waitForExistence(timeout:12))
        XCTAssertTrue(app.staticTexts["And the second part."].waitForExistence(timeout:12))
        capture(app,"updates-native-published-thread")
    }
}
