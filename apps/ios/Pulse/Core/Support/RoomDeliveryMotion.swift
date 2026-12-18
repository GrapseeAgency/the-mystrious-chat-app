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
@MainActor final class RoomMotionCue: Equatable {
    enum Direction: Equatable { case sent, received }
    let id: String
    let direction: Direction
    private let issued = ProcessInfo.processInfo.systemUptime
    private var claimed = false
    init(id: String, direction: Direction) { self.id = id; self.direction = direction }
    nonisolated static func == (lhs: RoomMotionCue, rhs: RoomMotionCue) -> Bool { lhs === rhs }
    var live: Bool { ProcessInfo.processInfo.systemUptime - issued < 0.68 }

    func claim() -> Bool {
        guard !claimed, ProcessInfo.processInfo.systemUptime - issued <= 0.19 else { return false }
        claimed = true
        return true
    }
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
        }){emit(newest.id,.received)}
    }

    func acknowledge(_ ack:RoomMotionAck,scope current:String?) {
        let now=Date()
        guard let current,current==scope,let opened,ack.localAt>=opened,
              ack.localAt>=now.addingTimeInterval(-12),ack.localAt<=now.addingTimeInterval(1.5) else{return}
        emit(ack.id,.sent)
    }

    func cue(for id:String,scope current:String?)->RoomMotionCue? {
        guard let current,current==scope else{return nil}
        let cue=sent?.id==id ? sent : (received?.id==id ? received : nil)
        return cue.flatMap { $0.live ? $0 : nil }
    }

    private func emit(_ id:String,_ direction:RoomMotionCue.Direction){
        guard !played.contains(id) else{return}
        played.append(id)
        if played.count>128{played.removeFirst()}
        let cue=RoomMotionCue(id:id,direction:direction)
        switch direction{case .sent:sent=cue;case .received:received=cue}
        Task { [weak self] in
            try? await Task.sleep(nanoseconds:680_000_000)
            guard let self else{return}
            if sent==cue{sent=nil}
            if received==cue{received=nil}
        }
    }
}

@MainActor
struct RoomDeliveryInk: ViewModifier {
    let cue: RoomMotionCue?
    @State private var progress = 1.0
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false

    private struct Presentation: Equatable {
        let cue: RoomMotionCue?
        let enabled: Bool
    }

    private var enabled: Bool {
        phase == .active && !systemReduced && !appReduced && intensity != .still
    }

    private struct Frame { let x: CGFloat; let y: CGFloat; let alpha: Double; let offset: CGFloat }

    private func frame(live: Bool) -> Frame {
        let isSent = cue?.direction == .sent
        let amplitude: Double = live ? (intensity == .gentle ? 0.35 : 1) : 0
        let settle: Double = (1 - progress) * (1 - progress) * amplitude
        let rebound: Double = progress < 0.64 ? pow(progress / 0.64, 2) : (1 - progress) / 0.36
        let lift: Double = min(1, max(0, rebound)) * amplitude
        let x: Double = isSent ? 1 - 0.038 * settle + 0.01 * lift : 1 - 0.026 * settle
        let y: Double = isSent ? 1 - 0.055 * settle + 0.014 * lift : 1 - 0.026 * settle
        return Frame(x: CGFloat(x), y: CGFloat(y), alpha: isSent ? 1 : 1 - 0.27 * settle,
                     offset: CGFloat(isSent ? 0 : 8 * settle))
    }

    private func animate(live: Bool) async {
        guard live, cue?.claim() == true else { progress = 1; return }
        progress = 0
        do { try await Task.sleep(for: .milliseconds(16)) } catch { return }
        withAnimation(.timingCurve(0.2, 0.72, 0.22, 1, duration: 0.16)) { progress = 0.64 }
        do { try await Task.sleep(for: .milliseconds(160)) } catch { return }
        withAnimation(.easeOut(duration: 0.26)) { progress = 1 }
    }

    func body(content: Content) -> some View {
        let live = enabled && cue != nil
        let values = frame(live: live)
        return content.scaleEffect(x: values.x, y: values.y)
            .opacity(values.alpha)
            .offset(y: values.offset)
            .task(id: Presentation(cue: cue, enabled: enabled)) { await animate(live: live) }
    }
}
