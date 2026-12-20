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
    private func feed(_ own:Bool=false)throws->XCUIApplication {
        let app=try start(own)
        try tap(any(app,"native-chat-dock-updates"),app:app)
        _=try must(app.buttons["updates-feed-write"],"Real feed composer",20)
        return app
    }
    private func snap(_ id:String,_ app:XCUIApplication,_ gate:XCUIElement)throws {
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
        print("INVENTORY_CAPTURE \(id)")
    }
    private func mediaEntry(_ app:XCUIApplication)throws {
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
    private func preferenceDestination(_ label:String)throws->XCUIApplication {
        let app=try feed();try prefs(app);try tap(app.buttons[label],app:app,scroll:true);_=try must(app.navigationBars[label],"Actual native destination "+label);return app
    }
    private func articleMenu(_ app:XCUIApplication,action:String)throws {
        try tap(app.buttons.matching(identifier:"More update actions").firstMatch,app:app,scroll:true)
        try tap(app.buttons[action],app:app)
    }
    func test55PeopleAndMuted()throws {
        let app=try preferenceDestination("Following and muted accounts")
        try snap("55",app,app.buttons["Unfollow"]);try tap(app.segmentedControls.buttons["Muted"],app:app)
        _=try must(app.staticTexts["Nora Reed"],"Signed muted account fixture")
        try snap("56",app,app.buttons["Unmute"])
    }
    func test57ActivityAndDetail()throws {
        let app=try preferenceDestination("Activity on your updates")
        let event=app.buttons.matching(NSPredicate(format:"label CONTAINS %@ AND label CONTAINS %@ AND NOT label BEGINSWITH %@","Nora Reed","replied to your update","Select unread event")).firstMatch
        try snap("57",app,event);try tap(event,app:app)
        try snap("58",app,app.staticTexts["The light shifted so quickly."])
    }
    func test59ReportReceipts()throws {
        let app=try preferenceDestination("Reports I filed");try snap("59",app,app.staticTexts["Reviewed"])
    }
    func test60CasesAndDetail()throws {
        let app=try preferenceDestination("My moderation cases")
        let held=app.buttons.matching(NSPredicate(format:"label CONTAINS %@","Eligible to appeal")).firstMatch
        try snap("60",app,held);try tap(held,app:app)
        _=try must(app.navigationBars["My update case"],"Verified case detail")
        try snap("61",app,app.buttons["Submit appeal"])
    }
    func test62RankingAndPrivacy()throws {
        let app=try preferenceDestination("Ranking and privacy")
        try snap("62",app,app.buttons.matching(NSPredicate(format:"label BEGINSWITH %@","Remove English")).firstMatch)
    }
    func test63FollowCard()throws {
        let app=try feed();try articleMenu(app,action:"Following options · Maya Chen")
        _=try must(app.staticTexts["Author of this update."],"Exact author scope");try snap("63",app,app.buttons["Unfollow in Updates"])
    }
    func test64ReportForm()throws {
        let app=try feed();try articleMenu(app,action:"Report update")
        _=try must(app.navigationBars["Report update"],"Native report editor")
        try snap("64",app,app.buttons["Send report"])
    }
    func test65OwnerEditor()throws {
        let app=try feed()
        let ownerPost=app.staticTexts["Two things I want to remember about today."]
        for _ in 0..<5 {if ownerPost.exists && ownerPost.isHittable{break};app.swipeUp()}
        _=try must(ownerPost,"Synthetic signed owned post")
        let controls=app.buttons.matching(identifier:"More update actions").allElementsBoundByIndex.filter{$0.isHittable && $0.frame.midY<ownerPost.frame.midY}
        guard let own=controls.sorted(by:{$0.frame.midY>$1.frame.midY}).first else{throw Missing("No visible owner action control")}
        try tap(own,app:app);try tap(app.buttons["Manage your update"],app:app)
        _=try must(app.navigationBars["Your update"],"Actual owner editor")
        try snap("65",app,app.buttons["Save changes"])
    }
    func test66LabelsAndSavedDraft()throws {
        let app=try feed();try tap(app.buttons["updates-feed-write"],app:app)
        try tap(app.buttons["Add language or topics"],app:app,scroll:true);try snap("66",app,app.buttons["Add Photography"])
        try tap(app.buttons["Cancel"],app:app);try tap(app.buttons["Saved draft"],app:app,scroll:true)
        try tap(app.buttons["Manage saved copy"],app:app,scroll:true);try snap("67",app,app.staticTexts["A note on the afternoon light."])
    }
}
