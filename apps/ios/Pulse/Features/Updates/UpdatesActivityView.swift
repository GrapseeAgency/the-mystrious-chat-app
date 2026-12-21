import SwiftUI

struct UpdatesActivityView:View {
    @ObservedObject var session:PulseSession
    @Environment(\.dismiss) private var dismiss
    @State private var unread=false
    @State private var cursors:[String]=[]
    @State private var open:UpdateActivityEvent?
    var body:some View{NavigationStack{
        if let open{
            ActivityEvidenceView(session:session,item:open,back:{self.open=nil}).id(open.id)
        }else{
            ActivityWindowView(session:session,unread:unread,before:cursors.last,
                setFilter:{unread=$0;cursors=[]},older:{cursors.append($0)},newer:{if !cursors.isEmpty{cursors.removeLast()}},
                open:{open=$0},close:{dismiss()}).id((unread ? "u:" : "a:")+(cursors.last ?? ""))
        }
    }}
}

/// Reading and marking are different operations. A read can refresh the current
/// signed window without taking away the user's navigation or local selection.
private enum ActivityWindowOperation {
    case idle, reading, marking

    var allowsReadOnlyInteraction: Bool { self != .marking }
    var allowsRequest: Bool { self == .idle }
}

private struct ActivityWindowView:View {
    @ObservedObject var session:PulseSession
    let unread:Bool,before:String?
    let setFilter:(Bool)->Void,older:(String)->Void,newer:()->Void,open:(UpdateActivityEvent)->Void,close:()->Void
    @State private var rows:[UpdateActivityEvent]=[]
    @State private var selected=Set<String>()
    @State private var next:String?
    @State private var note:String?
    @State private var operation = ActivityWindowOperation.idle
    @State private var loaded=false
    @State private var loadFailed=false
    @State private var job:Task<Void,Never>?
    var body:some View{List{
        Section{
            Text("Replies, quotes and reposts from the last 30 days. Opening an event doesn’t mark it read.").font(.footnote)
            Toggle("Unread only",isOn:Binding(get:{unread},set:setFilter))
                .disabled(!operation.allowsReadOnlyInteraction)
            if operation == .reading && !loaded {
                ProgressView().accessibilityLabel("Checking activity")
            }
            if operation == .marking {
                ProgressView().accessibilityLabel("Marking selected activity read")
            }
            if let note{Text(note).font(.footnote)}
            if !selected.isEmpty{Button("Mark selected read (\(selected.count))"){mark()}.disabled(!operation.allowsRequest)}
        }
        if loaded && rows.isEmpty {Text(unread ? "No unread activity on this page." : "No activity on this page.")}
        ForEach(rows){row in
            HStack(spacing:8){
                if row.readAt==nil{
                    Button{if selected.contains(row.id){selected.remove(row.id)}else{selected.insert(row.id)}}label:{
                        Image(systemName:selected.contains(row.id) ? "checkmark.circle.fill" : "circle").frame(minWidth:44,minHeight:44).contentShape(Rectangle())
                    }.buttonStyle(.borderless).disabled(!operation.allowsReadOnlyInteraction)
                    .accessibilityLabel("Select unread event: \(row.actor.name) \(row.actionLabel)")
                    .accessibilityAddTraits(selected.contains(row.id) ? [.isSelected] : [])
                }
                Button{open(row)}label:{VStack(alignment:.leading,spacing:3){
                    Text(row.actor.name).font(.body.weight(.semibold))
                    Text(row.actionLabel).font(.subheadline)
                    Text([row.readAt==nil ? "Unread" : nil,activityStamp(row.createdAt)].compactMap{$0}.joined(separator:" · ")).font(.caption).foregroundStyle(.secondary)
                }.frame(maxWidth:.infinity,minHeight:44,alignment:.leading).contentShape(Rectangle())}
                .buttonStyle(.borderless).disabled(!operation.allowsReadOnlyInteraction)
            }
        }
        if before != nil || next != nil{Section{HStack{
            if before != nil{Button("Newer",action:newer).buttonStyle(.borderless)}
            Spacer()
            if let next{Button("Older"){older(next)}.buttonStyle(.borderless)}
        }.disabled(!operation.allowsReadOnlyInteraction)}}
    }.navigationTitle("Activity on your updates").toolbar{
        ToolbarItem(placement:.cancellationAction){Button("Close",action:close)}
        ToolbarItem(placement:.primaryAction){Button("Refresh"){note=nil;load()}.disabled(!operation.allowsRequest)}
    }.task{load();while !Task.isCancelled{do{try await Task.sleep(nanoseconds:30_000_000_000)}catch{return};load()}}
    .onDisappear{job?.cancel()}}
    private func load(){
        let c=session.api,e=session.sessionGeneration;guard operation.allowsRequest,session.ownsForegroundSignIn(c,epoch:e) else{return}
        operation = .reading
        job=Task{@MainActor in defer{operation = .idle}
            do{let page=try await c.readUpdateActivity(unread:unread,before:before)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                if loadFailed{note=nil;loadFailed=false}
                rows=page.items;next=page.nextBefore;loaded=true
                selected.formIntersection(Set(rows.filter{$0.readAt==nil}.map(\.id)))
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                rows=[];selected=[];next=nil;loaded=false;loadFailed=true;note="Activity is unavailable. Refresh to check again."
            }}
        }
    }
    private func mark(){
        let c=session.api,e=session.sessionGeneration,wanted=selected
        guard operation.allowsRequest,!wanted.isEmpty,session.ownsForegroundSignIn(c,epoch:e) else{return}
        operation = .marking
        job=Task{@MainActor in
            defer { if operation == .marking { operation = .idle } }
            do{let confirmed=try await c.markUpdateActivityRead(wanted)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                note=confirmed.count==wanted.count ? "Selected activity marked read." : "Some selected activity is no longer available."
            }catch{
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                note="The change wasn’t confirmed. Check current activity."
            }
            rows=[];selected=[];next=nil;loaded=false;operation = .idle;load()
        }
    }
}

private func activityStamp(_ text:String)->String?{
    let parser=ISO8601DateFormatter();parser.formatOptions=[.withInternetDateTime,.withFractionalSeconds]
    guard let date=parser.date(from:text) ?? ISO8601DateFormatter().date(from:text) else{return nil}
    return date.formatted(date:.abbreviated,time:.shortened)
}

private struct ActivityEvidenceView:View{
    @ObservedObject var session:PulseSession
    let item:UpdateActivityEvent,back:()->Void
    @State private var value:UpdateActivityDetail?
    @State private var failed=false
    @State private var busy=false
    @State private var job:Task<Void,Never>?
    var body:some View{List{
        if busy{ProgressView()}
        if failed{Text("This activity couldn’t be confirmed. Its content is not shown.");Button("Retry"){load()}.disabled(busy)}
        if let v=value{
            Section{Text(v.event.author.name).bold();Text(item.actionLabel)
                if let date=activityStamp(v.event.createdAt){Text(date).font(.caption).foregroundStyle(.secondary)}
                if v.event.kind != "repost"{ActivityPostContent(session:session,note:v.event,showQuote:false)}
            }
            Section("Your update"){ActivityPostContent(session:session,note:v.subject,showQuote:true)}
        }
    }.navigationTitle("Activity detail").toolbar{ToolbarItem(placement:.cancellationAction){Button("Back to activity",action:back)}}
    .task{load();while !Task.isCancelled{do{try await Task.sleep(nanoseconds:20_000_000_000)}catch{return};load()}}
    .onDisappear{job?.cancel()}}
    private func load(){
        let c=session.api,e=session.sessionGeneration
        guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;job=Task{@MainActor in defer{busy=false}
            do{let detail=try await c.readUpdateActivityDetail(item)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                value=detail;failed=false
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){value=nil;failed=true}}
        }
    }
}
private struct ActivityPostContent:View{
    @ObservedObject var session:PulseSession
    let note:UpdateNote,showQuote:Bool
    var body:some View{VStack(alignment:.leading,spacing:6){
        if !note.body.isEmpty{Text(note.body)}
        if !note.media.isEmpty{UpdateImages(session:session,items:note.media)}
        if showQuote && note.kind=="quote"{
            if let original=note.original{Text(original.author.name).bold();if !original.body.isEmpty{Text(original.body)}}
            else{Text("Original unavailable.").foregroundStyle(.secondary)}
        }
    }}
}
