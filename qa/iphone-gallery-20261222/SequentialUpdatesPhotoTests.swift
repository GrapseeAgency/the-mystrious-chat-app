import XCTest
import UIKit

/// Opens only disposable iPhone simulators created for the in-process reference service.
/// Every attachment comes from native XCUI after its scene-specific gate. No replacement art.
@MainActor final class SequentialUpdatesPhotoTests: XCTestCase {
    struct Missing: LocalizedError { let why:String; init(_ why:String){self.why=why}; var errorDescription:String? { why } }
    private func must(_ x:XCUIElement,_ why:String,_ seconds:TimeInterval=15) throws -> XCUIElement {
        guard x.waitForExistence(timeout:seconds) else { throw Missing(why) }
        return x
    }
    private func any(_ app:XCUIApplication,_ id:String)->XCUIElement {
        app.descendants(matching:.any).matching(identifier:id).firstMatch
    }
    private func start()throws->XCUIApplication {
        continueAfterFailure=false
        let env=ProcessInfo.processInfo.environment
        let id=try XCTUnwrap(env["SIMULATOR_UDID"])
        try XCTSkipUnless(UUID(uuidString:id) != nil && env["SIMULATOR_DEVICE_NAME"]=="PulseUpdatesPhotoQA-"+id.uppercased(),"Disposable reference simulator required")
        let app=XCUIApplication()
        let key=try JSONEncoder().encode(["https://pulse-reference.invalid","reference-owner"]).base64EncodedString()
        app.launchArguments += ["--pulse-reference-evidence","-AppleLanguages","(en)","-AppleLocale","en_US","-ui.mirrorAudit","NO","-chats.listFilter","all","-chat.photoDownload","any","-pulse.roompath.v1.<\(key)>","fresh-ui-test-launch"]
        app.launchEnvironment["PULSE_REFERENCE_EVIDENCE"]="1";app.launchEnvironment["PULSE_UPDATES_QA"]="1"
        for n in 1...10 { app.launchEnvironment["PULSE_REFERENCE_IMAGE_"+String(n)]=try XCTUnwrap(ReferenceSamplePhotos.jpeg(n)).base64EncodedString() }
        app.launchEnvironment["PULSE_SCREEN_INVENTORY"]="1";XCUIDevice.shared.orientation = .portrait;app.launch()
        return app
    }
    private func feed()throws->XCUIApplication {
        let app=try start(),updates=any(app,"native-chat-dock-updates"),chat=any(app,"native-chat-dock-message")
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
    // This fixture has exactly one post containing these two uniquely labelled photos.
    private let bodyLabel = "Two colors, two skies."
    private let first = "Indigo morning sky", second = "Rose evening sky"

    private func matches(_ query:XCUIElementQuery,_ label:String)->[XCUIElement] {
        query.matching(NSPredicate(format:"label == %@",label)).allElementsBoundByAccessibilityElement
    }
    private func waitFor<T>(_ why:String, _ body:()->T?) async throws -> T {
        let limit=Date().addingTimeInterval(15)
        repeat {
            if let value=body(){ return value }
            try await Task.sleep(nanoseconds:150_000_000)
        } while Date()<limit
        throw Missing(why)
    }
    private func usable(_ e:XCUIElement, _ viewport:CGRect)->Bool {
        guard e.exists else { return false }
        let r=e.frame
        return !r.isEmpty && viewport.contains(CGPoint(x:r.midX,y:r.midY))
    }

    private struct Card { let image:XCUIElement, counter:XCUIElement, previous:XCUIElement, next:XCUIElement }
    private func card(_ app:XCUIApplication, _ index:Int)->Card? {
        // Scope controls geometrically to the decoded, uniquely labelled image: the card is a
        // SwiftUI VStack, not an accessibility container. Never use a global first "Next".
        let labels = [first,second], view = app.frame.insetBy(dx:0,dy:70)
        let bodies = matches(app.staticTexts,bodyLabel)
        let imgs = matches(app.buttons,labels[index]).filter { usable($0,view) && $0.isHittable }
        guard bodies.count==1, imgs.count==1 else {return nil}
        let img=imgs[0], f=img.frame, visible=view.intersection(f)
        guard !visible.isNull, visible.width>=128, visible.height>=96,
              bodies[0].frame.maxY <= f.minY+2, f.minY-bodies[0].frame.maxY <= 36 else {return nil}
        let counters=matches(app.staticTexts,index==0 ? "01 / 02" : "02 / 02").filter {
            usable($0,view) && $0.frame.midY >= f.maxY && $0.frame.midY-f.maxY <= 55
        }
        guard counters.count==1 else{return nil}
        let mid=counters[0].frame
        func pager(_ title:String, _ before:Bool)->[XCUIElement] {
            matches(app.buttons,title).filter { e in
                usable(e,view) && abs(e.frame.midY-mid.midY) < 16 &&
                (before ? e.frame.midX < mid.midX : e.frame.midX > mid.midX)
            }
        }
        let p=pager("Previous",true), n=pager("Next",false)
        guard p.count==1,n.count==1,p[0].isEnabled==(index==1),n[0].isEnabled==(index==0),
              (index==0 ? n[0] : p[0]).isHittable else{return nil}
        guard matches(app.buttons,labels[1-index]).filter({usable($0,view)}).isEmpty else{return nil}
        return Card(image:img,counter:counters[0],previous:p[0],next:n[0])
    }
    private func firstCard(_ app:XCUIApplication)throws->Card {
        for _ in 0..<17 {
            if let c=card(app,0){return c}
            // Once the post enters the viewport, give the async decoder time before more scrolling.
            let body=matches(app.staticTexts,bodyLabel).first
            if let body, usable(body,app.frame.insetBy(dx:0,dy:70)) {
                _ = app.buttons[first].firstMatch.waitForExistence(timeout:5)
                if let c=card(app,0){return c}
            }
            let place=app.coordinate(withNormalizedOffset:CGVector(dx:0.28,dy:0.72))
            let finish=app.coordinate(withNormalizedOffset:CGVector(dx:0.28,dy:0.59))
            place.press(forDuration:0.12,thenDragTo:finish)
        }
        throw Missing("The decoded Indigo photo and its own 01 / 02 pager never appeared together")
    }
    private func shot(_ name:String,_ app:XCUIApplication,_ element:XCUIElement)throws {
        guard usable(element,app.frame.insetBy(dx:0,dy:40)) else {throw Missing("Image left the visible viewport")}
        let a=XCTAttachment(screenshot:XCUIScreen.main.screenshot())
        a.name="iphone-original-"+name; a.lifetime = .keepAlways; add(a)
    }
    func testInlineDecodedPhotoPaging() async throws {
        let app=try feed(),c=try firstCard(app)
        try shot("13a-inline-indigo",app,c.image)
        c.next.tap()
        let rose=try await waitFor("No decoded Rose with the same post and 02 / 02") { card(app,1) }
        try shot("13b-inline-rose",app,rose.image)
    }
    func testFullscreenDecodedPhotoPaging() async throws {
        // Independent launch: a failure in inline paging cannot suppress these captures.
        let app=try feed(),c=try firstCard(app)
        c.image.tap()
        let nav=app.navigationBars["Photo"],close=nav.buttons["Close"]
        _=try must(close,"Native full-screen Photo navigation/Close")
        func witness(_ label:String,_ index:Int)->XCUIElement? {
            let view=app.frame.insetBy(dx:0,dy:40)
            let photos=matches(app.images,label).filter { usable($0,view) && view.intersection($0.frame).height >= 96 }
            let count=matches(app.staticTexts,index==0 ? "1 of 2" : "2 of 2").filter { usable($0,view) }
            let stale=matches(app.images,index==0 ? second:first).filter { usable($0,view) }
            guard close.exists,close.isHittable,photos.count==1,count.count==1,stale.isEmpty else{return nil}
            return photos[0]
        }
        let indigo=try await waitFor("Indigo did not decode in full-screen Photo at 1 of 2") { witness(first,0) }
        try shot("14a-full-indigo",app,indigo)
        let counter=try XCTUnwrap(matches(app.staticTexts,"1 of 2").filter{usable($0,app.frame)}.only)
        let next=try XCTUnwrap(matches(app.buttons,"Next").filter {
            $0.exists && $0.isEnabled && $0.isHittable && $0.frame.midX>counter.frame.midX && abs($0.frame.midY-counter.frame.midY)<16
        }.only)
        next.tap()
        let rose=try await waitFor("Rose did not decode in full-screen Photo at 2 of 2") { witness(second,1) }
        try shot("14b-full-rose",app,rose)
    }
}
private extension Array {
    var only:Element? { count==1 ? self[0] : nil }
}
