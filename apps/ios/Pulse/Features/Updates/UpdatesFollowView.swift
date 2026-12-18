import SwiftUI

struct UpdatesFollowView:View{
    @ObservedObject var session:PulseSession
    let target:UpdateFollowTarget,onClose:(Bool)->Void
    @State private var card:UpdateFollowCard?
    @State private var busy=false
    @State private var refresh=false
    @State private var note:String?
    @State private var job:Task<Void,Never>?
    var body:some View{NavigationStack{List{
        if let card{
            Section{
                Text(card.author.name.isEmpty ? (card.author.username ?? "Updates author") : card.author.name).bold()
                Text(target.role=="reposter" ? "Shared this repost." : "Author of this update.")
                Text(card.review.enabled ? "You follow this account in Updates." : "You don’t follow this account in Updates.")
            }
        }
        Text("This only changes your Following feed and recommendations. It doesn’t send a Spark or Flare or unlock private posts.").font(.footnote)
        if busy{ProgressView()}
        if let note{Text(note)}
        if let card{Button(card.review.enabled ? "Unfollow in Updates" : "Follow in Updates"){apply()}.disabled(busy)}
        else if !busy{Button("Review current state"){load()}}
    }.navigationTitle("Following in Updates").toolbar{ToolbarItem(placement:.cancellationAction){Button("Done"){onClose(refresh)}.disabled(busy)}}}
    .interactiveDismissDisabled(busy || refresh).task{load()}.onDisappear{job?.cancel()}}
    private func load(){
        let c=session.api,e=session.sessionGeneration;guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;card=nil;note=nil
        job=Task{@MainActor in defer{busy=false}
            do{let v=try await c.readUpdateFollow(target)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                card=v
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                if let status=(error as? PulseAPIClient.Failure)?.status,[401,403,404,410].contains(status){refresh=true}
                note="These following options are unavailable. Check the current update."
            }}
        }
    }
    private func apply(){
        let c=session.api,e=session.sessionGeneration;guard !busy,let prior=card,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;refresh=true;note=nil
        job=Task{@MainActor in defer{busy=false}
            do{let r=try await c.writeUpdateFollow(target,expected:prior.review,enabled:!prior.review.enabled)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                card=UpdateFollowCard(review:r,author:prior.author);note=r.enabled ? "Following in Updates." : "No longer following in Updates."
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                card=nil;note=(error as? PulseAPIClient.Failure)?.status==409 ? "This changed elsewhere. Review the current state before trying again." : "The change wasn’t confirmed. Review the current state."
            }}
        }
    }
}
