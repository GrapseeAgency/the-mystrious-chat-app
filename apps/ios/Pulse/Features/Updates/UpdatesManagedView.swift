import SwiftUI

private struct ManagedCursor:Equatable{let after:String,revision:Int64}
struct UpdatesManagedView:View{
    @ObservedObject var session:PulseSession
    let onClose:(Bool)->Void
    @State private var kind=UpdateRelationKind.following
    @State private var history:[ManagedCursor]=[]
    @State private var epoch=UUID()
    @State private var notice:String?
    @State private var touched=false
    @State private var writing=false
    var body:some View{NavigationStack{
        ManagedWindowView(session:session,kind:kind,anchor:history.last,notice:notice,
            setKind:{kind=$0;first(nil)},older:{history.append($0)},newer:{if !history.isEmpty{history.removeLast()}},
            restart:{first($0)},markWrite:{writing=$0;if $0{touched=true}},close:{onClose(touched)})
            .id(kind.rawValue+":"+(history.last?.after ?? "")+":"+epoch.uuidString)
    }.interactiveDismissDisabled(touched || writing)}
    private func first(_ message:String?){notice=message;history=[];epoch=UUID()}
}
private struct ManagedWindowView:View{
    @ObservedObject var session:PulseSession
    let kind:UpdateRelationKind,anchor:ManagedCursor?,notice:String?
    let setKind:(UpdateRelationKind)->Void,older:(ManagedCursor)->Void,newer:()->Void,restart:(String?)->Void,markWrite:(Bool)->Void,close:()->Void
    @State private var page:UpdateManagedPage?
    @State private var selected:UpdateManagedAccount?
    @State private var busy=false
    @State private var failure:String?
    @State private var job:Task<Void,Never>?
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        ScrollView {
            LazyVStack(alignment: .leading, spacing: 14) {
                Text("Following and muted accounts")
                    .font(.title2.weight(.semibold))
                    .foregroundStyle(PulseSoftSurface.ink)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                relationshipSelector
                Text(kind == .following ? "People you follow in Updates. This is separate from your connections." : "Accounts you muted in Updates. Your blocks are separate.")
                    .font(.footnote)
                    .foregroundStyle(PulseSoftSurface.quiet)
                    .fixedSize(horizontal: false, vertical: true)
                if let notice { status(notice) }
                if let failure { status(failure) }
                if busy { ProgressView().accessibilityLabel("Checking Updates accounts") }
                if let page {
                    if page.items.isEmpty { status("No accounts on this page.") }
                    ForEach(page.items) { entry in accountRow(entry) }
                }
                if anchor != nil || page?.nextAfter != nil { pageControls }
                Button("First page") { restart(nil) }
                    .buttonStyle(ManagedQuietButton())
                    .disabled(busy)
            }
            .frame(maxWidth: 590, alignment: .leading)
            .padding(.horizontal, 16).padding(.vertical, 16)
            .frame(maxWidth: .infinity, alignment: .top)
        }
        .background(PulseSoftSurface.floor)
        .navigationTitle("Updates accounts")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .cancellationAction) {
                Button("Done", action: close).disabled(busy)
            }
        }
    .task{load();while !Task.isCancelled{do{try await Task.sleep(nanoseconds:30_000_000_000)}catch{return};if selected==nil{load()}}}
    .onDisappear{job?.cancel()}
    .confirmationDialog(kind == .following ? "Unfollow this account?" : "Unmute this account?",isPresented:Binding(get:{selected != nil},set:{if !$0{selected=nil}}),
        titleVisibility:.visible,presenting:selected){entry in
            Button(kind == .following ? "Unfollow in Updates" : "Unmute in Updates",role:.destructive){remove(entry)}
            Button("Cancel",role:.cancel){selected=nil}
        }message:{entry in Text(label(entry)+". "+(kind == .following ? "This only removes this entry from your Updates follows." : "Their eligible updates may appear again. Blocks and private audiences still apply."))}
    }

    private var relationshipSelector: some View {
        Group {
            if typeSize.isAccessibilitySize {
                stackedRelationshipSelector
            } else {
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 7) {
                        ForEach(UpdateRelationKind.allCases) { tab in
                            relationshipOption(tab).fixedSize(horizontal: true, vertical: false)
                        }
                        Spacer(minLength: 0)
                    }
                    stackedRelationshipSelector
                }
            }
        }
        .accessibilityElement(children: .contain)
        .accessibilityLabel("Relationship")
    }

    private var stackedRelationshipSelector: some View {
        VStack(alignment: .leading, spacing: 7) {
            ForEach(UpdateRelationKind.allCases) { tab in relationshipOption(tab) }
        }.frame(maxWidth: .infinity, alignment: .leading)
    }

    private func relationshipOption(_ tab: UpdateRelationKind) -> some View {
        Button {
            if kind != tab { setKind(tab) }
        } label: {
            chromeLabel(tab.label, symbol: tab == .following ? "person.2" : "speaker.slash")
        }
        .buttonStyle(ManagedQuietButton(selected: kind == tab))
        .disabled(busy)
        .accessibilityAddTraits(kind == tab ? .isSelected : [])
        .accessibilityIdentifier(tab == .following ? "updates-managed-following" : "updates-managed-muted")
    }

    @ViewBuilder private func accountRow(_ entry: UpdateManagedAccount) -> some View {
        Group {
            if typeSize.isAccessibilitySize {
                stackedAccountRow(entry)
            } else {
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 12) {
                        accountName(entry).fixedSize(horizontal: true, vertical: false)
                        Spacer(minLength: 0)
                        reviewAction(entry).fixedSize(horizontal: true, vertical: false)
                    }
                    stackedAccountRow(entry)
                }
            }
        }
        .padding(.horizontal, 12).padding(.vertical, 7)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 15, style: .continuous))
    }

    private func stackedAccountRow(_ entry: UpdateManagedAccount) -> some View {
        VStack(alignment: .leading, spacing: 7) {
            accountName(entry)
            reviewAction(entry)
        }.frame(maxWidth: .infinity, alignment: .leading)
    }

    private func accountName(_ entry: UpdateManagedAccount) -> some View {
        Text(verbatim: label(entry))
            .font(.body.weight(.semibold))
            .foregroundStyle(PulseSoftSurface.ink)
            .fixedSize(horizontal: false, vertical: true)
    }

    private func reviewAction(_ entry: UpdateManagedAccount) -> some View {
        Button(kind == .following ? "Unfollow" : "Unmute") { load(forId: entry.id) }
            .buttonStyle(ManagedQuietButton())
            .disabled(busy)
            .accessibilityHint("Reviews this change before applying it")
    }

    private var pageControls: some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 8) { pagingActions(ideal: true) }
            VStack(alignment: .leading, spacing: 7) { pagingActions(ideal: false) }
        }.disabled(busy)
    }

    @ViewBuilder private func pagingActions(ideal: Bool) -> some View {
        if anchor != nil {
            Button(action: newer) { chromeLabel("Previous", symbol: "chevron.backward") }
                .buttonStyle(ManagedQuietButton()).fixedSize(horizontal: ideal, vertical: false)
        }
        if let page, let next = page.nextAfter {
            Button { older(ManagedCursor(after: next, revision: page.revision)) } label: {
                chromeLabel("Next", symbol: "chevron.forward")
            }.buttonStyle(ManagedQuietButton()).fixedSize(horizontal: ideal, vertical: false)
        }
    }

    private func chromeLabel(_ title: String, symbol: String) -> some View {
        HStack(spacing: 7) {
            Image(systemName: symbol)
                .font(.system(size: 15, weight: .semibold))
                .frame(width: 22)
                .accessibilityHidden(true)
            Text(title).fixedSize(horizontal: false, vertical: true)
        }
    }

    private func status(_ text: String) -> some View {
        Text(text)
            .font(.subheadline).foregroundStyle(PulseSoftSurface.ink)
            .fixedSize(horizontal: false, vertical: true)
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 13, style: .continuous))
    }
    private func label(_ e:UpdateManagedAccount)->String{
        guard let p=e.profile else{return "Unavailable account"}
        return p.name.isEmpty ? (p.username ?? "Updates account") : p.name
    }
    private func load(forId:String?=nil){
        let c=session.api,e=session.sessionGeneration
        guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        selected=nil;busy=true;job=Task{@MainActor in defer{busy=false}
            do{let value=try await c.readUpdateManaged(kind:kind,after:anchor?.after,revision:anchor?.revision)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                page=value;failure=nil
                if let forId{selected=value.items.first{$0.id==forId};if selected==nil{failure="That entry is no longer on this page."}}
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                page=nil;failure="This list is unavailable or has changed. Open its first page to check again."
            }}
        }
    }
    private func remove(_ entry:UpdateManagedAccount){
        let c=session.api,e=session.sessionGeneration
        guard !busy,let prior=page,session.ownsForegroundSignIn(c,epoch:e) else{return}
        selected=nil;busy=true;markWrite(true)
        job=Task{@MainActor in
            let text:String
            do{try await c.removeUpdateManaged(kind:kind,page:prior,entry:entry);text=kind == .following ? "No longer in Following." : "No longer on your Updates mute list."}
            catch{text="Removal wasn’t confirmed. The list has been reloaded; nothing will be retried automatically."}
            guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
            markWrite(false);busy=false;page=nil;restart(text)
        }
    }
}

/// The same material and 44pt touch floor are used in both layout axes.
private struct ManagedQuietButton: ButtonStyle {
    var selected = false
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.isEnabled) private var enabled

    func makeBody(configuration: Configuration) -> some View {
        let shape = RoundedRectangle(cornerRadius: 14, style: .continuous)
        return configuration.label
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(PulseSoftSurface.ink)
            .padding(.horizontal, 11).padding(.vertical, 6)
            .frame(minWidth: 44, minHeight: 44, alignment: .leading)
            .background(selected || (enabled && configuration.isPressed)
                ? PulseSoftSurface.selected : PulseSoftSurface.control, in: shape)
            .overlay {
                if selected || contrast == .increased {
                    shape.strokeBorder(PulseSoftSurface.strongStroke, lineWidth: 1)
                        .allowsHitTesting(false).accessibilityHidden(true)
                }
            }
            .contentShape(shape)
    }
}
