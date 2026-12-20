import XCTest
@testable import Pulse

final class UpdateThreadPlanTests:XCTestCase {
    func testOrdinaryPostNeverInventsThread(){var p=UpdateThreadPlan();XCTAssertEqual(p.confirmed("post"),.finished(nil))}
    func testNoRootFromStatusAlone(){
        var p=UpdateThreadPlan();p.add();p.waiting[0].text="keep"
        XCTAssertEqual(p.confirmed(nil),.needsRoot);XCTAssertEqual(p.confirmed(""),.needsRoot)
        XCTAssertEqual(p.waiting.first?.text,"keep")
    }
    func testImmutableRootAndExplicitParts(){
        var p=UpdateThreadPlan();p.add();p.add();p.waiting[0].text="two";p.waiting[1].text="three"
        XCTAssertEqual(p.confirmed("server-post"),.next("two"));XCTAssertEqual(p.current,2);XCTAssertEqual(p.total,3)
        XCTAssertEqual(p.confirmed("reply"),.next("three"));XCTAssertEqual(p.root,"server-post")
        XCTAssertEqual(p.confirmed(nil),.finished("server-post"))
    }
    func testBoundsAndUnicode(){
        var p=UpdateThreadPlan();p.add();XCTAssertFalse(p.valid)
        for text in [" \n ","x\0",String(repeating:"x",count:5001)] {p.waiting[0].text=text;XCTAssertFalse(p.valid)}
        p.waiting[0].text=String(repeating:"😀",count:5000);XCTAssertTrue(p.valid)
        for _ in 0..<18 {p.add()};XCTAssertEqual(p.total,8)
        _=p.confirmed("real");XCTAssertFalse(p.canAppend);XCTAssertEqual(p.total,8)
    }
    func testEmojiPublicationLimitCountsScalarsWithoutTruncation(){
        XCTAssertEqual(appendUpdateEmoji("Hi","👩🏽‍💻"),"Hi👩🏽‍💻")
        XCTAssertNotNil(appendUpdateEmoji(String(repeating:"😀",count:4998),"❤️"))
        XCTAssertNil(appendUpdateEmoji(String(repeating:"😀",count:4999),"❤️"))
        XCTAssertNil(appendUpdateEmoji("kept",""));XCTAssertNil(appendUpdateEmoji("kept","\0"))
    }

    func testLateKeyboardCallbacksCannotAccessRemovedOrPromotedPart()throws {
        let owner=UUID(),key="first";var plan=UpdateThreadPlan();plan.add();plan.add()
        let removed=plan.waiting[0].id,other=plan.waiting[1].id
        let field=UpdateDraftField(epoch:owner,editor:key,part:removed)
        XCTAssertTrue(plan.editQueued(removed,text:"Promote exactly this"));XCTAssertTrue(plan.editQueued(other,text:"Keep this"))
        XCTAssertEqual(field.text(epoch:owner,editor:key,body:"Root",plan:plan),"Promote exactly this")
        XCTAssertEqual(plan.confirmed("signed-root"),.next("Promote exactly this"))
        XCTAssertNil(field.text(epoch:owner,editor:key,body:"Promote exactly this",plan:plan))
        XCTAssertNil(field.edit("late",epoch:owner,editor:key,editable:true,plan:plan))
        XCTAssertFalse(plan.editQueued(removed,text:"late"));XCTAssertEqual(plan.queuedText(other),"Keep this")
        // Removed while the keyboard still retains a native binding, then a
        // visually identical new field appears in the same row.
        plan.removeQueued(other);plan.add()
        let departed=UpdateDraftField(epoch:owner,editor:key,part:other)
        XCTAssertNil(departed.edit("stale",epoch:owner,editor:key,editable:true,plan:plan))
        XCTAssertEqual(plan.waiting.first?.text,"")
    }
    func testPrimaryAndRemainingFieldsCannotWriteAcrossReceiptOrEditorTransitions() {
        var plan=UpdateThreadPlan();plan.add()
        let owner=UUID(),queued=plan.waiting[0].id
        for id in [nil,Optional(queued)] {
            let field=UpdateDraftField(epoch:owner,editor:"one",part:id)
            XCTAssertNil(field.edit("x",epoch:owner,editor:"one",editable:false,plan:plan))
            XCTAssertNil(field.edit("x",epoch:UUID(),editor:"one",editable:true,plan:plan))
            XCTAssertNil(field.text(epoch:owner,editor:"next",body:"untouched",plan:plan))
            XCTAssertNil(field.edit("x",epoch:owner,editor:"next",editable:true,plan:plan))
        }
        let live=UpdateDraftField(epoch:owner,editor:"next",part:queued)
        XCTAssertEqual(live.edit("legitimate edit",epoch:owner,editor:"next",editable:true,plan:plan),.queued(queued,"legitimate edit"))
        let root=UpdateDraftField(epoch:owner,editor:"next",part:nil)
        XCTAssertEqual(root.edit("hello",epoch:owner,editor:"next",editable:true,plan:plan),.body("hello"))
    }

    func testInlineAndExpandedEditorShareBodyAndPublicationKeyWithoutStaleInput() {
        let epoch=UUID();var draft=UpdatePostDraft(owner:epoch);let key=draft.key,first=draft.field
        XCTAssertTrue(draft.editInline("from the feed",epoch:epoch,key:key,field:first,visible:true))
        draft.handOff();XCTAssertEqual(draft.key,key);XCTAssertEqual(draft.text,"from the feed")
        XCTAssertFalse(draft.editInline("old keyboard",epoch:epoch,key:key,field:first,visible:true))
        XCTAssertFalse(draft.editInline("covered",epoch:epoch,key:key,field:draft.field,visible:false))
        XCTAssertFalse(draft.editInline("wrong account",epoch:UUID(),key:key,field:draft.field,visible:true))
        XCTAssertFalse(draft.editInline(String(repeating:"😀",count:5001),epoch:epoch,key:key,field:draft.field,visible:true))
        XCTAssertEqual(draft.text,"from the feed")
        draft=UpdatePostDraft(owner:epoch);XCTAssertNotEqual(draft.key,key);XCTAssertTrue(draft.text.isEmpty)
        XCTAssertFalse(draft.editInline("late",epoch:epoch,key:key,field:first,visible:true))
    }
    func testOnlyConfirmedServerIDsCanOpenAnOriginalPostAfterPublishing() {
        XCTAssertEqual(confirmedUpdateDestination(threadRoot:nil,signedID:"post-id",originalPost:true),"post-id")
        XCTAssertEqual(confirmedUpdateDestination(threadRoot:"root",signedID:"child",originalPost:true),"root")
        XCTAssertNil(confirmedUpdateDestination(threadRoot:nil,signedID:nil,originalPost:true))
        XCTAssertNil(confirmedUpdateDestination(threadRoot:nil,signedID:"",originalPost:true))
        XCTAssertNil(confirmedUpdateDestination(threadRoot:nil,signedID:"reply-id",originalPost:false))
    }

    func testOnlyTheSameCleanConfirmedDurableDraftCanRetireItsInlineScratch() {
        let owner=UUID();var draft=UpdatePostDraft(owner:owner);draft.text="Saved with media"
        let saved=UpdateDurableDraftVisit(owner:owner,key:draft.key,field:draft.field,revision:7)
        func exit(_ active:UpdatePostDraft,epoch:UUID?,revision:Int64?,proof:UpdateDurableDraftVisit?)->UpdateEditorExit {
            decideUpdateEditorExit(dirty:false,durable:proof,draft:active,epoch:epoch,revision:revision,journalReady:true,pending:false)
        }
        XCTAssertEqual(exit(draft,epoch:owner,revision:7,proof:saved),.retireInline)
        XCTAssertEqual(exit(draft,epoch:UUID(),revision:7,proof:saved),.leave)
        XCTAssertEqual(exit(draft,epoch:nil,revision:7,proof:saved),.leave)
        var otherOwner=UpdatePostDraft(owner:UUID());otherOwner.key=draft.key
        XCTAssertEqual(exit(otherOwner,epoch:owner,revision:7,proof:saved),.leave)
        var otherKey=draft;otherKey.key="other-publication"
        XCTAssertEqual(exit(otherKey,epoch:owner,revision:7,proof:saved),.leave)
        var otherField=draft;otherField.handOff()
        XCTAssertEqual(exit(otherField,epoch:owner,revision:7,proof:saved),.leave)
        XCTAssertEqual(exit(draft,epoch:owner,revision:8,proof:saved),.leave)
        XCTAssertEqual(exit(draft,epoch:owner,revision:nil,proof:saved),.leave)
        XCTAssertEqual(exit(draft,epoch:owner,revision:7,proof:nil),.leave)
    }

    func testDirtyEditsAndUnresolvedPublicationCannotRetireTheScratch() {
        let owner=UUID();var draft=UpdatePostDraft(owner:owner);draft.text="Saved caption"
        let saved=UpdateDurableDraftVisit(owner:owner,key:draft.key,field:draft.field,revision:7)
        var changed=draft;changed.text="Still editing this"
        XCTAssertEqual(decideUpdateEditorExit(dirty:changed.text != draft.text,durable:saved,draft:changed,
            epoch:owner,revision:7,journalReady:true,pending:false),.confirmDiscard)
        XCTAssertEqual(decideUpdateEditorExit(dirty:true,durable:saved,draft:changed,
            epoch:owner,revision:7,journalReady:false,pending:true),.confirmDiscard)
        XCTAssertEqual(decideUpdateEditorExit(dirty:false,durable:saved,draft:draft,
            epoch:owner,revision:7,journalReady:true,pending:true),.reviewReceipt)
        XCTAssertEqual(decideUpdateEditorExit(dirty:false,durable:saved,draft:draft,
            epoch:owner,revision:7,journalReady:false,pending:false),.reviewReceipt)
        XCTAssertEqual(changed.text,"Still editing this")
        XCTAssertEqual(draft.text,"Saved caption")
    }
}
