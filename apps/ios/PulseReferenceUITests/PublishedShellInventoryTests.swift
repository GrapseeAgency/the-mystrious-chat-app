import XCTest
import UIKit

/// Opens only disposable iPhone simulators created for the in-process reference service.
/// Every attachment comes from native XCUI after its scene-specific gate. No replacement art.
@MainActor final class PublishedShellInventoryTests: XCTestCase {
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
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"]="1";app.launchEnvironment["PULSE_REFERENCE_ROUTE_TRACE"]="1"
        if own { app.launchEnvironment["PULSE_HISTORY_OWN"]="1" }
        for n in 1...10 { app.launchEnvironment["PULSE_REFERENCE_IMAGE_"+String(n)]=try XCTUnwrap(ReferenceSamplePhotos.jpeg(n)).base64EncodedString() }
        app.launchEnvironment["PULSE_SCREEN_INVENTORY"]="1";XCUIDevice.shared.orientation = .portrait;app.launch()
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
    private func room(_ app:XCUIApplication,_ id:String,_ name:String)throws -> XCUIElement {
        try tap(any(app,"native-chat-row-"+id),app:app,scroll:true)
        let h=try must(any(app,"native-chat-room-identity"),"Real room",26)
        guard h.label.contains(name) else {throw Missing("Wrong room")}
        return h
    }
    private func contact(_ app:XCUIApplication)throws {
        let h=try room(app,"reference-maya-room","Maya Chen");try tap(h,app:app)
        let card=try must(any(app,"native-chat-contact-identity"),"Contact identity",20)
        guard card.label.contains("@maya") else {throw Missing("Wrong contact")}
    }
    private func settings(_ app:XCUIApplication)throws {
        try tap(app.buttons["More options"].firstMatch,app:app)
        try tap(app.buttons["Settings"].firstMatch,app:app)
        _=try must(app.buttons["Jump to settings section"],"Real Settings")
    }
    private func jumpSettings(_ title:String,_ app:XCUIApplication)throws {
        try tap(app.buttons["Jump to settings section"],app:app)
        try tap(app.buttons[title].firstMatch,app:app)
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
    func test27RealSearchAfterKeyboardIntro()throws {
        let a=try start(),row=any(a,"native-chat-row-reference-sticker")
        try waitHittable(row,"Reference signed inbox");try tap(any(a,"native-inbox-search-open"),app:a)
        let field=any(a,"native-inbox-search-editor");try waitHittable(field,"Search field");field.tap()
        try settleKeyboard(a);try snap("27",a,field)
        field.typeText("Nora")
        let permits=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@","Nora"),object:field)
        guard XCTWaiter.wait(for:[permits],timeout:15) == .completed else{throw Missing("Exact expected four-character search was not entered")}
        _=try must(any(a,"native-inbox-search-results"),"Signed results");try waitHittable(row,"Matching Nora Reed room")
        let unmatched=any(a,"native-chat-row-reference-album")
        let removed=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false OR hittable == false"),object:unmatched)
        guard XCTWaiter.wait(for:[removed],timeout:12) == .completed else{throw Missing("Generic chat results still visible")}
        try snap("28",a,row)
    }
    func test33ActualChatPhoto()throws {
        let a=try start();_=try room(a,"reference-album","Weekend Crew")
        let fan=any(a,"native-chat-album");try waitHittable(fan,"Group photo fan")
        fan.tap()
        let individual=any(a,"native-chat-photo-reference-album-message-7");try waitHittable(individual,"Decoded photo")
        individual.coordinate(withNormalizedOffset:CGVector(dx:0.5,dy:0.55)).tap()
        let close=a.buttons["Close"].firstMatch;try waitHittable(close,"Native media viewer Close")
        let under=any(a,"native-chat-composer-features")
        let modal=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false OR hittable == false"),object:under)
        guard XCTWaiter.wait(for:[modal],timeout:10) == .completed else{throw Missing("Room is still interactive")}
        let spinner=a.descendants(matching:.any).matching(identifier:"Loading photo").firstMatch
        let decoded=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false"),object:spinner)
        guard XCTWaiter.wait(for:[decoded],timeout:24) == .completed else{throw Missing("Native viewer still loading")}
        XCTAssertFalse(a.staticTexts["Unavailable"].exists)
        try snap("33",a,close)
    }
    func test35NativeStampAndKeyboardDraft()throws {
        let a=try start();_=try room(a,"reference-sticker","Nora Reed")
        let editor=a.textViews["native-chat-composer-editor"];try waitHittable(editor,"Actual room editor");editor.tap()
        try settleKeyboard(a);editor.typeText("Keep this typed draft.")
        XCTAssertEqual(editor.value as? String,"Keep this typed draft.")
        let tool=any(a,"native-chat-composer-features");try waitHittable(tool,"Actual native composer menu");tool.tap()
        let stamp=a.buttons["Stickers"].firstMatch;try waitHittable(stamp,"Stickers menu item");stamp.tap()
        let identity=a.staticTexts["Send a stamp to Nora Reed"];_=try must(identity,"Signed destination-specific stamp palette",24)
        let rocket=a.buttons["Send the Rocket stamp from Signal"].firstMatch;try waitHittable(rocket,"Actual Rocket choice")
        try snap("35",a,rocket);rocket.tap()
        let echo=a.descendants(matching:.any).matching(NSPredicate(format:"identifier == %@ AND label == %@","native-chat-sticker","Rocket sticker")).firstMatch
        _=try must(echo,"Actual durable selected-stamp local echo",28);XCTAssertEqual(editor.value as? String,"Keep this typed draft.")
    }
    func test72ActualSwipeTray()throws {
        let a=try start(),row=any(a,"native-chat-row-reference-sticker"),archive=any(a,"native-chat-swipe-archive-reference-sticker")
        try waitHittable(row,"Signed Nora row");XCTAssertFalse(archive.exists);row.swipeLeft()
        try waitHittable(archive,"Real opened Archive action");try snap("72",a,archive)
        row.swipeRight();let absent=XCTNSPredicateExpectation(predicate:NSPredicate(format:"exists == false"),object:archive)
        XCTAssertEqual(XCTWaiter.wait(for:[absent],timeout:12),.completed)
    }
}
