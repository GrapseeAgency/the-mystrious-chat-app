import XCTest
import UIKit

/// Opens only disposable iPhone simulators created for the in-process reference service.
/// Every attachment comes from native XCUI after its scene-specific gate. No replacement art.
@MainActor final class PublishedUpdatesInventoryTests: XCTestCase {
    struct Missing: Error { let reason:String; init(_ why:String){reason=why} }
    private func must(_ x:XCUIElement,_ why:String,_ seconds:TimeInterval=15) throws -> XCUIElement {
        guard x.waitForExistence(timeout:seconds) else { throw Missing(why) }
        return x
    }
    private func tap(_ x:XCUIElement,app:XCUIApplication,scroll:Bool=false) throws {
        let item=try must(x,"Missing control \(x)")
        for i in 0..<(scroll ? 4 : 1) {
            if item.isHittable { item.tap();return }
            if scroll && i<3 { app.swipeUp() }
        }
        throw Missing("Not tappable: \(item)")
    }
    private func any(_ app:XCUIApplication,_ id:String)->XCUIElement {
        app.descendants(matching:.any).matching(identifier:id).firstMatch
    }
    private func start(_ own:Bool=false)throws->XCUIApplication {
        continueAfterFailure=false
        let env=ProcessInfo.processInfo.environment
        let id=try XCTUnwrap(env["SIMULATOR_UDID"])
        try XCTSkipUnless(UUID(uuidString:id) != nil && env["SIMULATOR_DEVICE_NAME"]=="PulseUpdatesPhotoQA-"+id.uppercased(),"Disposable reference simulator required")
        let app=XCUIApplication()
        let key=try JSONEncoder().encode(["https://pulse-reference.invalid","reference-owner"]).base64EncodedString()
        app.launchArguments += ["--pulse-reference-evidence","-AppleLanguages","(en)","-AppleLocale","en_US","-ui.mirrorAudit","NO","-chats.listFilter","all","-chat.photoDownload","any","-pulse.roompath.v1.<\(key)>","fresh-ui-test-launch"]
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"]="1";app.launchEnvironment["PULSE_UPDATES_QA"]="1"
        if own { app.launchEnvironment["PULSE_HISTORY_OWN"]="1" }
        for n in 1...10 { app.launchEnvironment["PULSE_REFERENCE_IMAGE_"+String(n)]=try XCTUnwrap(ReferenceSamplePhotos.jpeg(n)).base64EncodedString() }
        app.launchEnvironment["PULSE_SCREEN_INVENTORY"]="1";XCUIDevice.shared.orientation = .portrait;app.launch()
        return app
    }
    private func safeVisible(_ q:XCUIElement,_ app:XCUIApplication,inset:CGFloat=18)->Bool {
        q.exists && q.isHittable && app.frame.insetBy(dx:0,dy:inset).contains(CGPoint(x:q.frame.midX,y:q.frame.midY))
    }
    private func bringTop(_ app:XCUIApplication)throws {
        let editor=any(app,"updates-feed-inline-body")
        for _ in 0..<5 {
            if safeVisible(editor,app) && editor.frame.minY<app.frame.midY { return }
            app.swipeDown()
        }
        throw Missing("Inline writer did not scroll above the first article")
    }
    private func feed(_ own:Bool=false)throws->XCUIApplication {
        let app=try start(own),updates=any(app,"native-chat-dock-updates"),chat=any(app,"native-chat-dock-message")
        let signedRow=any(app,"native-chat-row-reference-album")
        _=try must(signedRow,"Signed fixture inbox rows did not arrive",60)
        _=try must(updates,"Visible native Updates destination",24)
        let expected=app.buttons["updates-feed-write"]
        for attempt in 0...1 {
            let enabled=XCTNSPredicateExpectation(predicate:NSPredicate(format:"hittable == true AND enabled == true"),object:updates)
            guard XCTWaiter.wait(for:[enabled],timeout:25) == .completed else{throw Missing("Dock not legitimately tappable")}
            updates.coordinate(withNormalizedOffset:CGVector(dx:0.48,dy:0.43)).tap()
            if expected.waitForExistence(timeout:22){return app}
            guard attempt==0,chat.exists,chat.isSelected,signedRow.exists,!updates.isSelected else {
                throw Missing("Actual Updates destination did not remain selected")
            }
            print("INVENTORY_FIRST_DOCK_TAP_NOT_RETAINED: retry only after confirming signed inbox remained onscreen")
        }
        throw Missing("Native Updates route failed")
    }
    private static var firstFeedCaptured=false
    private func snap(_ id:String,_ app:XCUIApplication,_ gate:XCUIElement)throws {
        if id=="01" && Self.firstFeedCaptured {return}
        _=try must(gate,"Scene \(id) verification",16)
        // Screen capture is performed only on this opt-in disposable OS fixture,
        // including for the genuine stock Files/Photos providers.
        let shot=XCTAttachment(screenshot:XCUIScreen.main.screenshot())
        shot.name="iphone-original-"+id;shot.lifetime = .keepAlways;add(shot)
        let stamp=try JSONSerialization.data(withJSONObject:["scene":id,"capturedUTC":ISO8601DateFormatter().string(from:Date()),
             "device":ProcessInfo.processInfo.environment["SIMULATOR_MODEL_IDENTIFIER"] ?? "iPhone 16 simulator",
             "os":UIDevice.current.systemVersion,"orientation":"portrait","appBundle":"app.pulse.chat"],options:[.sortedKeys])
        let receipt=XCTAttachment(data:stamp,uniformTypeIdentifier:"public.json")
        receipt.name="iphone-receipt-"+id;receipt.lifetime = .keepAlways;add(receipt)
        if id=="01" {Self.firstFeedCaptured=true}
        print("INVENTORY_CAPTURE \(id)")
    }
    private func mediaEntry(_ app:XCUIApplication)throws {
        if !safeVisible(app.buttons["updates-feed-media"],app) { try bringTop(app) }
        try tap(app.buttons["updates-feed-media"],app:app)
        _=try must(app.buttons["Choose from Photos"],"Genuine media editor")
    }
    private func story(_ app:XCUIApplication)throws {
        try tap(app.buttons["updates-live-stories"],app:app)
        _=try must(app.buttons["stories-history"],"Live Stories entry")
    }
    private func prefs(_ app:XCUIApplication)throws {
        let direct=app.buttons["Feed preferences"]
        if !direct.exists { try tap(app.buttons["Feed options"],app:app) }
        try tap(direct,app:app)
        _=try must(app.buttons["Search public updates"],"Feed preferences rendered")
    }
    private func rootPost(_ app:XCUIApplication)throws {
        try tap(app.buttons.matching(identifier:"updates-open-detail").firstMatch,app:app,scroll:true)
        _=try must(app.buttons["Sunlit coastal path"].firstMatch,"Signed post media")
    }
    func test01FeedAndFollowing()throws {
        let app=try feed()
        let first=app.buttons["Sunlit coastal path"].firstMatch
        try bringTop(app);_=try must(first,"Signed first post decoded",30)
        try snap("01",app,any(app,"updates-feed-inline-body"))
        try tap(app.buttons["Following"],app:app)
        let lane=app.buttons["Following"];XCTAssertTrue(lane.isSelected)
        try bringTop(app);try snap("02",app,first)
    }
    func test03PublicSearchAndPreferences()throws {
        let app=try feed();try prefs(app);try snap("51",app,app.navigationBars["Feed preferences"])
        try tap(app.buttons["Search public updates"],app:app)
        try snap("03",app,app.textFields["Words or a phrase"])
        try tap(app.buttons["Browse rising public topics"],app:app)
        try snap("52",app,app.navigationBars["Rising public topics"])
    }
    func test04InlineAndMediaEntry()throws {
        let app=try feed();try bringTop(app)
        let field=any(app,"updates-feed-inline-body");try tap(field,app:app);field.typeText("A quiet evening by the sea.")
        _=try must(app.buttons["updates-feed-review"],"Live reviewed draft")
        try snap("04",app,app.keyboards.firstMatch)
        try mediaEntry(app);try snap("05",app,app.buttons["Browse Files"])
    }
    func test06StoriesAndOpenedAuthor()throws {
        let app=try feed();try bringTop(app);_=try must(app.buttons["Sunlit coastal path"].firstMatch,"Decoded first feed photo",30);try snap("01",app,any(app,"updates-feed-inline-body"));try story(app)
        try snap("06",app,app.buttons["Story from Maya Chen, 1 story"])
        try tap(app.buttons["Story from Maya Chen, 1 story"],app:app)
        try tap(app.buttons["Pause story playback"],app:app)
        _=try must(app.staticTexts["Maya Chen"],"Exact selected author")
        XCTAssertFalse(app.staticTexts["Photo unavailable"].exists)
        try snap("07",app,app.buttons["Resume story playback"])
    }
    func test08ViewedAndSecondReplay()throws {
        let app=try feed(true);try story(app);try tap(app.buttons["stories-history"],app:app)
        let viewed=app.segmentedControls.buttons["Viewed"];try tap(viewed,app:app);XCTAssertTrue(viewed.isSelected)
        let second=app.buttons["history-story-reference-story-3-second"]
        try snap("09",app,second)
        try tap(second,app:app,scroll:true)
        let exact=app.staticTexts["Elias after the rain."]
        _=try must(exact,"Exact second story")
        try tap(app.buttons["Pause story playback"],app:app)
        try snap("08",app,exact)
    }
    func test10YoursAndStoryComposer()throws {
        let app=try feed(true);try story(app);try tap(app.buttons["stories-history"],app:app)
        XCTAssertTrue(app.segmentedControls.buttons["Yours"].isSelected)
        try snap("10",app,app.buttons["history-story-reference-story-owned"])
        try tap(app.navigationBars["Story history"].buttons.element(boundBy:0),app:app)
        try tap(app.buttons["Add a story"],app:app);let type=app.buttons.matching(NSPredicate(format:"label CONTAINS[c] %@","Text")).firstMatch
        try snap("53",app,type)
    }
    func test11DetailAndLightbox()throws {
        let app=try feed();try bringTop(app);_=try must(app.buttons["Sunlit coastal path"].firstMatch,"Decoded first feed photo",30);try snap("01",app,any(app,"updates-feed-inline-body"));try rootPost(app);try snap("11",app,app.navigationBars["Post"])
        try tap(app.buttons["Sunlit coastal path"].firstMatch,app:app)
        try snap("12",app,app.images["Sunlit coastal path"].firstMatch)
    }
    func test13MultipleActualPhotos()throws {
        let app=try feed()
        let first=app.buttons["Indigo morning sky"].firstMatch,second=app.buttons["Rose evening sky"].firstMatch
        let viewport=app.frame.insetBy(dx:0,dy:120)
        func pairVisible()->Bool{
            guard first.exists,second.exists else{return false}
            return viewport.intersection(first.frame).height>=64 && viewport.intersection(second.frame).height>=64
        }
        for _ in 0..<8 {
            if pairVisible(){break}
            let start=app.coordinate(withNormalizedOffset:CGVector(dx:0.45,dy:0.76))
            let finish=app.coordinate(withNormalizedOffset:CGVector(dx:0.45,dy:0.47))
            start.press(forDuration:0.13,thenDragTo:finish)
        }
        guard pairVisible() else {throw Missing("Both distinct gallery thumbnails must actually be visible")}
        try snap("13",app,first)
        try tap(first,app:app,scroll:true)
        let opening=app.images["Indigo morning sky"].firstMatch
        _=try must(opening,"First decoded gallery image")
        try tap(app.buttons["Next"],app:app)
        try snap("14",app,app.images["Rose evening sky"].firstMatch)
    }
    func test15PostActions()throws {
        let app=try feed();try tap(app.buttons.matching(identifier:"More update actions").firstMatch,app:app)
        try snap("15",app,app.buttons["Keep my place"])
    }
    func test16DiscussionAndReplyEditor()throws {
        let app=try feed();try rootPost(app)
        let exact=app.buttons["updates-reply-original-updates-qa-one"]
        for _ in 0..<3 {if exact.exists && exact.isHittable && app.frame.insetBy(dx:0,dy:48).contains(exact.frame){ break };app.swipeUp()}
        _=try must(app.staticTexts["That light was worth waiting for."],"Verified reply")
        guard exact.isHittable else{throw Missing("Reply row not onscreen")}
        try snap("16",app,exact);try tap(exact,app:app)
        try snap("17",app,any(app,"updates-draft-body"))
    }
    func test18RepostDraft()throws {
        let app=try feed();let repost=app.buttons.matching(NSPredicate(format:"label == %@ OR label == %@","Repost","Repost or quote")).firstMatch
        try tap(repost,app:app,scroll:true)
        let buttons=app.buttons.matching(NSPredicate(format:"label == %@","Repost")).allElementsBoundByAccessibilityElement
        guard let option=buttons.last(where:{$0.exists && $0.isHittable}) else{throw Missing("No enabled native Repost menu action")};option.tap()
        try snap("18",app,app.staticTexts["Share the original post with your audience."])
    }
    func test19QuoteDraft()throws {
        let app=try feed()
        try tap(app.buttons.matching(NSPredicate(format:"label == %@ OR label == %@","Repost","Repost or quote")).firstMatch,app:app,scroll:true)
        try tap(app.buttons["Quote"],app:app);let field=any(app,"updates-draft-body");try tap(field,app:app);field.typeText("This palette stayed with me.")
        try snap("19",app,app.buttons["updates-confirm-part"])
    }
    func test20SignedReaction()throws {
        let app=try feed();let like=app.buttons.matching(identifier:"updates-private-like").firstMatch
        try tap(like,app:app,scroll:true)
        let liked=app.buttons["Remove private like"].firstMatch
        try snap("20",app,liked)
    }
    func test21EditorPartAndEmoji()throws {
        let app=try feed();try bringTop(app);try tap(app.buttons["updates-feed-write"],app:app)
        let field=any(app,"updates-draft-body")
        _=try must(field,"Native post field")
        try snap("21",app,app.buttons["updates-add-part"])
        try tap(app.buttons["updates-add-part"],app:app,scroll:true)
        let part=any(app,"updates-thread-draft-2");try tap(part,app:app);part.typeText("Another side of the coast.")
        try snap("22",app,part)
        let em=app.buttons["Append emoji to part 2"];if !em.isHittable{app.swipeDown()};try tap(em,app:app);try snap("23",app,app.textFields["Search emoji"])
    }
    func test24StockPhotos()throws {
        let app=try feed();try mediaEntry(app);try tap(app.buttons["Choose from Photos"],app:app)
        try snap("24",app,app.navigationBars["Photos"])
    }
    func test25StockFiles()throws {
        let app=try feed();try mediaEntry(app);try tap(app.buttons["Browse Files"],app:app)
        let cancel=app.descendants(matching:.any).matching(NSPredicate(format:"label == %@","Cancel")).firstMatch
        _=try must(cancel,"Stock Files cancel")
        try snap("25",app,cancel)
    }
    func test54SavedAndActivity()throws {
        let app=try feed();try prefs(app);try tap(app.buttons["Open saved updates"],app:app)
        try snap("54",app,app.staticTexts["Saved updates"])
    }
}
