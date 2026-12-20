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
        for i in 0..<(scroll ? 5 : 1) {
            let ok=XCTNSPredicateExpectation(predicate:NSPredicate(format:"hittable == true AND enabled == true"),object:item)
            if XCTWaiter.wait(for:[ok],timeout:scroll ? 3 : 14) == .completed && safeVisible(item,app,inset:2){
                item.tap();return
            }
            if scroll && i<4 { app.swipeUp() }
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
    private func waitHittable(_ e:XCUIElement,_ label:String)throws {
        _=try must(e,label,30)
        let hit=XCTNSPredicateExpectation(predicate:NSPredicate(format:"hittable == true"),object:e)
        guard XCTWaiter.wait(for:[hit],timeout:14) == .completed else{throw Missing(label+" was never hittable")}
    }
    private func settleKeyboard(_ app:XCUIApplication)throws {
        // On a first installation iOS 18 can cover the actual keyboard with Apple's
        // QuickPath introduction. Dismiss only that named introduction on this disposable simulator.
        let spring=XCUIApplication(bundleIdentifier:"com.apple.springboard")
        let pred=NSPredicate(format:"label CONTAINS[c] %@ OR label CONTAINS[c] %@","Speed up your typing","sliding your finger across the letters")
        for os in [app,spring] {
            let tour=os.descendants(matching:.any).matching(pred).firstMatch
            if tour.exists {
                let next=os.buttons["Continue"].firstMatch;try waitHittable(next,"Native QuickPath tutorial Continue")
                next.tap();let gone=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false"),object:tour)
                guard XCTWaiter.wait(for:[gone],timeout:15) == .completed else{throw Missing("iOS keyboard introduction remains visible")}
                break
            }
        }
        _=try must(app.keyboards.firstMatch,"Actual native keyboard",30)
    }

    private let valley="The last light found the valley before we did."
    private let studio="Two frames from the walk to the studio."
    private func publicDirectory()throws->XCUIApplication{
        let app=try feed();try prefs(app);try tap(app.buttons["Search public updates"],app:app)
        _=try must(app.textFields["Words or a phrase"],"Actual public search route");return app
    }
    private func bodyButton(_ app:XCUIApplication,_ author:String,_ body:String)->XCUIElement{
        app.buttons.matching(NSPredicate(format:"label CONTAINS %@ AND label CONTAINS %@",author,body)).firstMatch
    }
    func test73SubmittedSearchAndExactPublicResult()throws{
        let a=try publicDirectory(),f=a.textFields["Words or a phrase"]
        try tap(f,app:a);try settleKeyboard(a);f.typeText("valley")
        let value=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@","valley"),object:f)
        guard XCTWaiter.wait(for:[value],timeout:10) == .completed else{throw Missing("Exact submitted query not entered")}
        f.typeText("\n")
        let mira=bodyButton(a,"Mira Sen",valley);try waitHittable(mira,"Only signed matching public Mira result")
        XCTAssertFalse(bodyButton(a,"Nico Vale",studio).exists);try snap("73",a,mira);try tap(mira,app:a)
        _=try must(a.buttons["Back to results"],"Exact opened public result")
        _=try must(a.staticTexts["Mira Sen"],"Selected signed result author")
        let picture=a.buttons["Valley after dusk"].firstMatch;try waitHittable(picture,"Verified decoded image in selected public search item")
        XCTAssertTrue(a.staticTexts[valley].exists);try snap("74",a,picture)
    }
    func test75RisingListNatureAndExactPublicPost()throws{
        let a=try publicDirectory();try tap(a.buttons["Browse rising public topics"],app:a)
        try tap(a.buttons["Show rising topics"],app:a)
        let nature=a.buttons["Nature"],art=a.buttons["Art"];try waitHittable(nature,"Signed Nature in actual rising list")
        _=try must(art,"Signed Art in actual rising list");try snap("75",a,nature);try tap(nature,app:a)
        let mira=bodyButton(a,"Mira Sen",valley),nico=bodyButton(a,"Nico Vale",studio)
        try waitHittable(mira,"Actual topic-scoped first post");_=try must(nico,"Actual topic-scoped second post")
        try snap("76",a,mira);try tap(mira,app:a)
        _=try must(a.staticTexts[valley],"Exact topic post text")
        _=try must(a.staticTexts["Mira Sen"],"Verified exact public author")
        let picture=a.buttons["Valley after dusk"].firstMatch;try waitHittable(picture,"Signed chosen topic post image decoded")
        try snap("77",a,picture)
    }
    func test13PublishedPagedPhotoAndSecondLightbox()throws{
        let a=try feed(),pic=a.buttons["Indigo morning sky"].firstMatch
        let counter=a.staticTexts["01 / 02"].firstMatch,next=a.buttons["Next"].firstMatch
        func visible()->Bool{
            guard pic.exists,pic.isHittable,counter.exists,next.exists,next.isEnabled,
                  safeVisible(counter,a,inset:60),safeVisible(next,a,inset:60) else{return false}
            return a.frame.insetBy(dx:0,dy:100).intersection(pic.frame).height>=125
        }
        for _ in 0..<14 {
            if visible(){break}
            let start=a.coordinate(withNormalizedOffset:CGVector(dx:0.50,dy:0.68)),end=a.coordinate(withNormalizedOffset:CGVector(dx:0.50,dy:0.47))
            start.press(forDuration:0.18,thenDragTo:end)
        }
        guard visible() else{throw Missing("Native single-image pager with decoded first image and 01 / 02 was not fully onscreen")}
        try snap("13",a,pic);try tap(pic,app:a)
        _=try must(a.images["Indigo morning sky"].firstMatch,"Opened the actual first signed image")
        let button=a.buttons["Next"].firstMatch;try tap(button,app:a)
        let second=a.images["Rose evening sky"].firstMatch;_=try must(second,"Decoded exact second gallery image")
        XCTAssertFalse(a.images["Indigo morning sky"].exists);try snap("14",a,second)
    }
    func test65OwnerEditor()throws {
        let app=try feed()
        let ownerPost=app.staticTexts["Two things I want to remember about today."]
        for _ in 0..<5 {if safeVisible(ownerPost,app,inset:70){break};app.swipeUp()}
        _=try must(ownerPost,"Synthetic signed owned post")
        let controls=app.buttons.matching(identifier:"More update actions").allElementsBoundByIndex.filter{$0.isHittable && $0.frame.midY<ownerPost.frame.midY}
        guard let own=controls.sorted(by:{$0.frame.midY>$1.frame.midY}).first else{throw Missing("No visible owner action control")}
        try tap(own,app:app);try tap(app.buttons["Manage your update"],app:app)
        _=try must(app.navigationBars["Your update"],"Actual owner editor")
        try snap("65",app,app.buttons["Save changes"])
    }
    func test66LabelsAndSavedDraft()throws {
        let app=try feed();try bringTop(app);try tap(app.buttons["updates-feed-write"],app:app)
        try tap(app.buttons["Add language or topics"],app:app,scroll:true);try snap("66",app,app.buttons["Add Photography"])
        try tap(app.buttons["Cancel"],app:app);try tap(app.buttons["Saved draft"],app:app,scroll:true)
        try tap(app.buttons["Manage saved copy"],app:app,scroll:true);try snap("67",app,app.staticTexts["A note on the afternoon light."])
    }
}
