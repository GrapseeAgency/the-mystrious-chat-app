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
    func test26InboxSearchResults()throws {
        let a=try start()
        try snap("26",a,any(a,"native-chat-row-reference-album"))
        try tap(any(a,"native-inbox-search-open"),app:a)
        let field=any(a,"native-inbox-search-editor");try tap(field,app:a)
        try snap("27",a,a.keyboards.firstMatch)
        field.typeText("Nora")
        _=try must(any(a,"native-inbox-search-results"),"Search results")
        try snap("28",a,any(a,"native-chat-row-reference-sticker"))
    }
    func test29DirectAndTools()throws {
        let a=try start();_=try room(a,"reference-maya-room","Maya Chen")
        try snap("29",a,any(a,"native-chat-composer-editor"))
        try tap(any(a,"native-chat-composer-features"),app:a)
        try snap("30",a,a.buttons["Stickers"])
    }
    func test31AlbumAndLightbox()throws {
        let a=try start();_=try room(a,"reference-album","Weekend Crew")
        let album=any(a,"native-chat-album")
        let decoded=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@","3 thumbnails loaded"),object:album)
        guard XCTWaiter.wait(for:[decoded],timeout:30) == .completed else {throw Missing("Unready album")}
        try snap("31",a,album);try tap(album,app:a)
        let individual=any(a,"native-chat-photo-reference-album-message-7")
        try snap("32",a,individual);try tap(individual,app:a,scroll:true)
        let close=a.buttons.matching(NSPredicate(format:"label BEGINSWITH[c] %@","Close")).firstMatch
        guard !any(a,"native-chat-composer-features").isHittable else {throw Missing("No modal media viewer")}
        try snap("33",a,close)
    }
    func test34StickerAndPalette()throws {
        let a=try start();_=try room(a,"reference-sticker","Nora Reed")
        let st=any(a,"native-chat-sticker");_=try must(st,"Actual sticker")
        try snap("34",a,st);try tap(any(a,"native-chat-composer-features"),app:a)
        try tap(a.buttons["Stickers"],app:a)
        _=try must(a.staticTexts["Send a stamp to Nora Reed"],"Current room owns this palette")
        try snap("35",a,a.buttons["Send the Rocket stamp from Signal"].firstMatch)
    }
    func test36ContactAndGallery()throws {
        let a=try start();try contact(a)
        let gallery=any(a,"native-chat-contact-media")
        let decoded=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@","4 of 4 shared photos loaded"),object:gallery)
        guard XCTWaiter.wait(for:[decoded],timeout:32) == .completed else {throw Missing("Protected, unready or unavailable contact media")}
        try snap("36",a,any(a,"native-chat-contact-identity"))
        let disclosure=any(a,"native-chat-gallery-disclosure");try tap(disclosure,app:a,scroll:true)
        let open=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@","Expanded"),object:disclosure)
        guard XCTWaiter.wait(for:[open],timeout:12) == .completed else {throw Missing("Expanded gallery not verified")}
        try snap("37",a,disclosure)
    }
    func test38ContactNotificationMenu()throws {
        let a=try start();try contact(a);try tap(a.buttons["Notifications"].firstMatch,app:a,scroll:true)
        try snap("38",a,a.buttons["Mute for 8 hours"].firstMatch)
    }
    func test39Bookmarks()throws {
        let a=try start();try contact(a);try tap(a.buttons["Bookmarked messages"].firstMatch,app:a,scroll:true)
        let saved=a.descendants(matching:.any).matching(NSPredicate(format:"label BEGINSWITH[c] %@","Saved")).firstMatch
        guard !any(a,"native-chat-contact-back").isHittable else {throw Missing("No bookmark sheet")}
        try snap("39",a,saved)
    }
    func test40GroupInfo()throws {
        let a=try start();let h=try room(a,"reference-album","Weekend Crew");try tap(h,app:a)
        try snap("40",a,a.navigationBars["Group info"])
    }
    func test41Calls()throws {
        let a=try start();try tap(any(a,"native-chat-dock-call"),app:a)
        try snap("41",a,a.staticTexts["No direct calls yet"])
    }
    func test42ArchivedInbox()throws {
        let a=try start();try tap(a.buttons["More options"],app:a);try tap(a.buttons["Archived"].firstMatch,app:a)
        _=try must(a.staticTexts["Archived"].firstMatch,"Actual archived inbox")
        try snap("42",a,any(a,"native-chat-row-reference-quiet-room"))
    }
    func test43NewChat()throws {
        let a=try start();try tap(a.buttons["More options"],app:a);try tap(a.buttons["New chat"].firstMatch,app:a)
        try snap("43",a,a.textFields["Search name or @handle"])
    }
    func test44Explore()throws {
        let a=try start();try tap(any(a,"native-chat-dock-explore"),app:a)
        try snap("44",a,a.navigationBars["Explore"])
    }
    func test45ProfileAndEditor()throws {
        let a=try start();try tap(any(a,"native-chat-dock-profile"),app:a)
        try snap("45",a,a.staticTexts["Sam Rivera"].firstMatch)
        try tap(a.buttons["Edit profile"].firstMatch,app:a,scroll:true)
        try snap("46",a,a.navigationBars["Edit profile"])
    }
    func test47Settings()throws {
        let a=try start();try settings(a)
        try snap("47",a,a.buttons["Jump to settings section"])
        try jumpSettings("Appearance",a)
        let ap=a.staticTexts.matching(NSPredicate(format:"label == %@","Appearance")).firstMatch
        guard ap.isHittable else{throw Missing("Appearance section did not scroll into view")}
        try snap("48",a,ap)
        try jumpSettings("Notifications",a)
        let no=a.staticTexts.matching(NSPredicate(format:"label == %@","Notifications")).firstMatch
        guard no.isHittable else{throw Missing("Notification section did not scroll into view")}
        try snap("49",a,no)
        try jumpSettings("Privacy & Security",a)
        let pr=a.staticTexts.matching(NSPredicate(format:"label == %@","Privacy & Security")).firstMatch
        guard pr.isHittable else{throw Missing("Privacy section did not scroll into view")}
        try snap("50",a,pr)
    }
}
