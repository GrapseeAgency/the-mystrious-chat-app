import SwiftUI
import ImageIO

/// The note stays selectable; the original Three.js line is only decorative.
@MainActor
struct AnuxeveWhisperlineView: View {
    let content: String
    let mine: Bool
    let expiresAt: String?
    var requiresLiveReader = false
    var readerSession: PulseSession? = nil

    @Environment(\.pulseThreadMagicReader) private var signedReader
    @State private var sampledReaderCurrent: Bool?
    @State private var readerVisit = UUID()

    private var readerCurrent: Bool {
        signedReader?.shown == true && signedReader?.stillCurrent() == true
    }

    var body: some View {
        if requiresLiveReader {
            if let readerSession {
                recipientNote
                    .onReceive(readerSession.messageVisibilityClock) { _ in
                        // UIKit-only covers may leave SwiftUI scenePhase unchanged.
                        // Admit callbacks against the live proof even before a tick.
                        let current = readerCurrent
                        if sampledReaderCurrent != current {
                            if !current { readerVisit = UUID() }
                            sampledReaderCurrent = current
                        }
                    }
                    .onChange(of: signedReader?.identity) { _, _ in
                        sampledReaderCurrent = nil
                        readerVisit = UUID()
                    }
            } else {
                coveredNote
            }
        } else {
            WhisperlineNote(content: content, mine: mine, expiresAt: expiresAt)
        }
    }

    @ViewBuilder private var recipientNote: some View {
        if let reader = signedReader, sampledReaderCurrent != false, readerCurrent {
            WhisperlineNote(content: content, mine: mine, expiresAt: expiresAt, reader: reader)
                .id(reader.identity)
                .id(readerVisit)
                .transition(.identity)
        } else {
            coveredNote
        }
    }

    private var coveredNote: some View {
        VStack(alignment: .leading, spacing: 5) {
            Text("WHISPERLINE").font(.caption2.weight(.semibold)).tracking(1.7)
            Text(PulseRemediationLogic.isAlive(expiresAt) ? "Private chat note" : "Private note unavailable").font(.caption)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(.primary.opacity(0.045), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.24), lineWidth: 1))
        .transition(.identity)
    }
}

@MainActor
private struct WhisperlineNote: View {
    let content: String
    let mine: Bool
    let expiresAt: String?
    var reader: ThreadMagicReaderScope? = nil

    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var poster: CGImage?
    @State private var frames: [CGImage] = []
    @ObservedObject private var seat = ChatArtworkPlaybackSeat.shared
    @State private var playID: UUID?
    @State private var tracePoint: Double?
    @State private var traceTicket: UUID?
    @GestureState private var traceDown = false
    @State private var claimedThisTouch = false
    @State private var ignoreTapUntil: TimeInterval = 0
    @State private var playSource: String?
    @State private var start: TimeInterval?
    @State private var retiredExpiry: String?
    @State private var mountedVisit: UUID?

    private nonisolated static let width = 180
    private nonisolated static let height = 36
    private nonisolated static let columns = 8
    private nonisolated static let rows = 4
    private var owns: Bool { playID != nil && seat.current == playID }
    private var duration: TimeInterval { intensity == .gentle ? 0.82 : 1.04 }
    private var inTime: Bool { (expiresAt == nil || retiredExpiry != expiresAt) && PulseRemediationLogic.isAlive(expiresAt) }
    private var visible: Bool {
        phase == .active && inTime && reader?.shown != false && reader?.stillCurrent() != false
    }
    private var enabled: Bool { visible && !systemReduced && !appReduced && intensity != .still }

    private func mayUseArtwork(_ visit: UUID?) -> Bool {
        enabled && (reader == nil || (visit != nil && visit == mountedVisit))
    }

    var body: some View {
        let renderedVisit = mountedVisit
        VStack(alignment: .leading, spacing: 5) {
            Text("WHISPERLINE").font(.caption2.weight(.semibold)).tracking(1.7)
            if visible {
                Text(mine ? "Private note you sent" : "Private note for this chat").font(.caption)
                Text(content).lineSpacing(3).textSelection(.enabled)
            } else {
                Text(inTime ? "Private chat note" : "Private note unavailable").font(.caption)
            }
            if visible, let poster {
                HStack(spacing: 5) {
                    if enabled {
                        Button {
                            guard mayUseArtwork(renderedVisit), !claimedThisTouch, traceTicket == nil,
                                  ProcessInfo.processInfo.systemUptime >= ignoreTapUntil else { return }
                            if owns { reset() } else { playSource = content; playID = seat.acquire() }
                        } label: {
                            artwork(poster).frame(width: 112, height: 44, alignment: .leading)
                                .overlay {
                                    if enabled && owns && traceTicket == playID && intensity == .standard, let tracePoint {
                                        Canvas { context, size in
                                            let x = size.width * tracePoint, y = size.height * 0.78
                                            let stronger = raised || contrast == .increased
                                            let nib: CGFloat = stronger ? 2.2 : 1.55
                                            var stroke = Path()
                                            stroke.move(to: CGPoint(x:max(0,x - 9),y:y + 1))
                                            stroke.addLine(to: CGPoint(x:x,y:y))
                                            context.stroke(stroke, with:.color(.primary.opacity(stronger ? 1 : 0.51)),
                                                           style:StrokeStyle(lineWidth:1,lineCap:.round))
                                            context.fill(Path(ellipseIn:CGRect(x:x-nib,y:y-nib,width:nib*2,height:nib*2)),with:.foreground)
                                        }.allowsHitTesting(false).accessibilityHidden(true)
                                    }
                                }
                                .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                        .simultaneousGesture(DragGesture(minimumDistance:10)
                            .updating($traceDown) { _, down, _ in down = true }
                            .onChanged { value in
                                guard mayUseArtwork(renderedVisit), intensity == .standard,
                                      abs(value.translation.width) > 1.25 * abs(value.translation.height) else {return}
                                if traceTicket == nil {
                                    // A displaced finger must not reclaim the newer artwork.
                                    guard !claimedThisTouch else { return }
                                    claimedThisTouch = true
                                    playSource=content
                                    let ticket=seat.acquire()
                                    traceTicket=ticket; playID=ticket
                                }
                                guard traceTicket == playID, seat.current == playID else{return}
                                ignoreTapUntil=ProcessInfo.processInfo.systemUptime+0.22
                                tracePoint=min(1,max(0,Double(value.location.x/112)))
                            }
                            .onEnded { _ in
                                if reader == nil || renderedVisit == mountedVisit { endTrace() }
                            }, including:intensity == .standard ? .all : .subviews)
                        .accessibilityLabel(owns ? "Stop Whisperline artwork" : "Play Whisperline artwork")
                    } else {
                        Image(decorative: poster, scale: 1).resizable().scaledToFit()
                            .frame(width: 112, height: 23)
                            .accessibilityHidden(true)
                    }
                }
                if enabled && intensity == .standard { Text("Tap to play · Slide to trace").font(.caption2) }
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(.primary.opacity(0.045), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.24), lineWidth: 1))
        .task {
            let image = await Studio.shared.poster()
            if !Task.isCancelled { poster = image }
        }
        .task(id: "\(expiresAt ?? ""):\(phase == .active)") {
            guard phase == .active, let deadline = PulseRemediationLogic.expiryEpoch(expiresAt) else { return }
            while !Task.isCancelled {
                let remaining = deadline - Date().timeIntervalSince1970
                if remaining <= 0 { retiredExpiry = expiresAt; reset(); return }
                do { try await Task.sleep(for: .seconds(min(remaining, 60))) } catch { return }
            }
        }
        .task(id: playID) {
            let visit = mountedVisit
            guard let request = playID, owns, playSource == content, mayUseArtwork(visit) else { return }
            let decoded = await Studio.shared.atlas()
            guard !Task.isCancelled, owns, playID == request, playSource == content else { return }
            guard mayUseArtwork(visit), !decoded.isEmpty else { reset(); return }
            frames = decoded
            if traceTicket == request { return }
            start = ProcessInfo.processInfo.systemUptime
            do { try await Task.sleep(for: .seconds(duration)) } catch { return }
            if !Task.isCancelled, playID == request { reset() }
        }
        .onChange(of: seat.current) { _, _ in if let playID, playID != seat.current { reset() } }
        .onChange(of: traceDown) { _, pressed in if !pressed {endTrace()} }
        .onChange(of: enabled) { _, active in if !active { reset() } }
        .onChange(of: intensity) { _, _ in reset() }
        .onChange(of: content) { _, _ in reset() }
        .onAppear { if reader != nil { mountedVisit = UUID() } }
        .onDisappear { mountedVisit = nil; claimedThisTouch = false; reset() }
    }

    @ViewBuilder private func artwork(_ poster: CGImage) -> some View {
        if let point = tracePoint, enabled, owns, traceTicket==playID, playSource==content, frames.indices.contains(Int(point * 31)) {
            let i = Int(point * 31)
            Image(decorative:frames[i],scale:1).resizable().scaledToFit().frame(height:23).accessibilityHidden(true)
        } else if let start, enabled, owns, playSource == content, !frames.isEmpty {
            TimelineView(.animation(minimumInterval: 1.0 / 30)) { _ in
                let elapsed = max(0, ProcessInfo.processInfo.systemUptime - start)
                let index = min(frames.count - 1, Int(elapsed / duration * Double(frames.count)))
                Image(decorative: frames[index], scale: 1).resizable().scaledToFit().frame(height: 23)
            }.accessibilityHidden(true)
        } else {
            Image(decorative: poster, scale: 1).resizable().scaledToFit().frame(height: 23)
                .accessibilityHidden(true)
        }
    }

    private func endTrace() {
        if claimedThisTouch { ignoreTapUntil = ProcessInfo.processInfo.systemUptime + 0.22 }
        claimedThisTouch = false
        if let traceTicket, traceTicket == playID { reset() }
    }
    private func reset() {
        seat.release(playID); playID = nil; playSource = nil; traceTicket=nil; tracePoint=nil; start = nil; frames = []
    }

    /// Exactly one shared poster and cropped atlas. No content or playback state in this actor.
    private actor Studio {
        static let shared = Studio()
        private var fixed: CGImage?
        private var tiles: [CGImage] = []
        func poster() -> CGImage? {
            if let fixed {return fixed}
            let image = WhisperlineNote.load(atlas:false); fixed=image; return image
        }
        func atlas() -> [CGImage] {
            if !tiles.isEmpty {return tiles}
            let result = WhisperlineNote.loadFrames()
            if !result.isEmpty {tiles=result}
            return result
        }
    }

    private nonisolated static func load(atlas: Bool) -> CGImage? {
        let name = atlas ? "whisperline-nacre" : "whisperline-nacre-still"
        guard let url = Bundle.main.url(forResource: name, withExtension: "webp"),
              let source = CGImageSourceCreateWithURL(url as CFURL, nil),
              let image = CGImageSourceCreateImageAtIndex(source, 0, nil),
              image.width == width * (atlas ? columns : 1),
              image.height == height * (atlas ? rows : 1) else { return nil }
        return image
    }

    private nonisolated static func loadFrames() -> [CGImage] {
        guard let atlas = load(atlas: true) else { return [] }
        var result: [CGImage] = []
        for frame in 0..<(columns * rows) {
            if Task.isCancelled { return [] }
            let crop = CGRect(x: CGFloat(frame % columns * width), y: CGFloat(frame / columns * height),
                              width: CGFloat(width), height: CGFloat(height))
            guard let image = atlas.cropping(to: crop) else { return [] }
            result.append(image)
        }
        return result
    }
}
