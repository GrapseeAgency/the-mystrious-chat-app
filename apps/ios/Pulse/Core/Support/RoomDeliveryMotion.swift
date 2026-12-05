import SwiftUI
import Combine

struct RoomMotionCarrier:Equatable {
    let id:String
    let at:Date
    let incoming:Bool
}
struct RoomMotionAck:Equatable {
    let id:String
    let localAt:Date
}
struct RoomMotionCue:Equatable {
    enum Direction:Equatable {case sent,received}
    let id:String
    let direction:Direction
    let at:Date
}

extension WireChatMessage {
    var allowsOrdinaryRoomMotion:Bool {
        deletedAt==nil && parentId==nil && viewOnce != true && anon != true && mask==nil &&
            viaAutomation != true && integrationLabel==nil && payload==nil &&
            ["text","image","audio","file","poll","sticker","location"].contains(kind)
    }
    static func roomMotionCarriers(_ messages:[WireChatMessage],viewer:String?) -> [RoomMotionCarrier] {
        messages.reversed().lazy.filter{!$0.id.hasPrefix("local_")}.prefix(24).compactMap{
            guard let at=PulseFormat.date($0.createdAt) else{return nil}
            return RoomMotionCarrier(id:$0.id,at:at,incoming:viewer != nil && $0.senderId != viewer && $0.allowsOrdinaryRoomMotion)
        }.reversed().map{$0}
    }
}

/** One foreground room/topic witness. No transition is emitted for the first snapshot. */
@MainActor
final class RoomDeliveryMotionState:ObservableObject {
    @Published private var sent:RoomMotionCue?
    @Published private var received:RoomMotionCue?
    private var scope:String?
    private var opened:Date?
    private var tail:RoomMotionCarrier?
    private var observedAt:Date?
    private var played:[String]=[]

    func observe(_ rows:[RoomMotionCarrier],scope current:String?) {
        let now=Date()
        if scope != current {
            scope=current;opened=current==nil ? nil:now
            tail=nil;observedAt=nil;sent=nil;received=nil;played=[]
        }
        guard current != nil else{return}
        let previous=tail,before=observedAt
        tail=rows.last;observedAt=now
        guard let previous,let before,now>=before,
              let index=rows.lastIndex(where:{$0.id==previous.id}),
              index<rows.count-1,rows.count-index-1<=12 else{return}
        let first=max(before.addingTimeInterval(-1.5),now.addingTimeInterval(-7.5))
        if let newest=rows.dropFirst(index+1).last(where:{
            $0.incoming && $0.at>=previous.at && $0.at>=first && $0.at<=now.addingTimeInterval(1.5)
        }){emit(newest.id,.received,at:now)}
    }

    func acknowledge(_ ack:RoomMotionAck,scope current:String?) {
        let now=Date()
        guard let current,current==scope,let opened,ack.localAt>=opened,
              ack.localAt>=now.addingTimeInterval(-12),ack.localAt<=now.addingTimeInterval(1.5) else{return}
        emit(ack.id,.sent,at:now)
    }

    func cue(for id:String,scope current:String?)->RoomMotionCue? {
        guard let current,current==scope else{return nil}
        let cue=sent?.id==id ? sent : (received?.id==id ? received : nil)
        return cue.flatMap{Date().timeIntervalSince($0.at)<0.5 ? $0:nil}
    }

    private func emit(_ id:String,_ direction:RoomMotionCue.Direction,at:Date){
        guard !played.contains(id) else{return}
        played.append(id)
        if played.count>128{played.removeFirst()}
        let cue=RoomMotionCue(id:id,direction:direction,at:at)
        switch direction{case .sent:sent=cue;case .received:received=cue}
        Task { [weak self] in
            try? await Task.sleep(nanoseconds:500_000_000)
            guard let self else{return}
            if sent==cue{sent=nil}
            if received==cue{received=nil}
        }
    }
}

struct RoomDeliveryInk:ViewModifier {
    let cue:RoomMotionCue?
    @State private var progress=1.0
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced=false

    func body(content:Content)->some View {
        let live=cue != nil && !systemReduced && !appReduced && intensity != .still
        let remaining=live ? (1-progress)*(intensity == .gentle ? 0.42 : 1) : 0
        let isSent=cue?.direction == .sent
        content
            .scaleEffect(x:CGFloat(1+(isSent ? 0.035*remaining:0)),y:CGFloat(1-(isSent ? 0.045*remaining:0)))
            .opacity(1-(isSent ? 0:0.20*remaining))
            .offset(y:CGFloat(isSent ? 0:6*remaining))
            .task(id:cue){
                guard live,let cue,(0...0.5).contains(Date().timeIntervalSince(cue.at))else{progress=1;return}
                progress=0
                do{try await Task.sleep(nanoseconds:16_000_000)}catch{progress=1;return}
                withAnimation(.easeOut(duration:0.30)){progress=1}
            }
    }
}
