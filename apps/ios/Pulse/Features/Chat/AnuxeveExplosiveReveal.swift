import SwiftUI

/// Only the sizing bit travels to the parent row. Neither glyphs nor the source
/// message leave their existing, continuously checked private message view.
struct ExplosiveStageWidthKey: PreferenceKey {
    static var defaultValue: Bool { false }
    static func reduce(value: inout Bool, nextValue: () -> Bool) { value = nextValue() || value }
}

private struct CompactExplosiveThreadKey: EnvironmentKey {
    static let defaultValue = false
}

extension EnvironmentValues {
    var pulseCompactExplosiveThread: Bool {
        get { self[CompactExplosiveThreadKey.self] }
        set { self[CompactExplosiveThreadKey.self] = newValue }
    }
}

/// The data is always the recipient's real text;
/// authored Three.js path samples move the existing glyphs without a web scene.
@MainActor
struct AnuxeveExplosiveReveal: View {
    let content: String
    let mine: Bool
    let expiresAt: String?
    private let requiresLiveRoomReader: Bool
    private let roomReaderSession: PulseSession?

    @Environment(\.pulseCompactExplosiveThread) private var compactThread
    @Environment(\.pulseThreadMagicReader) private var threadReader

    init(content: String, mine: Bool, expiresAt: String? = nil,
         requiresLiveRoomReader: Bool = false, roomReaderSession: PulseSession? = nil) {
        self.content = content
        self.mine = mine
        self.expiresAt = expiresAt
        self.requiresLiveRoomReader = requiresLiveRoomReader
        self.roomReaderSession = roomReaderSession
    }

    var body: some View {
        if compactThread && !mine {
            // Only mounted thread recipients bind to the signed reader. A
            // covered or replaced visit never keeps the letter field or its
            // selectable reading proof in the view tree.
            if let reader = threadReader, reader.shown, reader.stillCurrent() {
                ExplosiveLetterReader(content: content, mine: mine, expiresAt: expiresAt, threadReader: reader)
                    .id(reader.identity)
                    .transition(.identity)
            } else {
                Text(PulseRemediationLogic.isAlive(expiresAt) ? "Explosive letters covered" : "Explosive letters unavailable")
                    .font(.footnote)
                    .transition(.identity)
            }
        } else if requiresLiveRoomReader && !mine {
            if let roomReaderSession {
                RoomExplosiveRecipient(content: content, expiresAt: expiresAt, session: roomReaderSession)
            } else {
                RoomExplosiveRecipient.covered(expiresAt)
            }
        } else {
            ExplosiveLetterReader(content: content, mine: mine, expiresAt: expiresAt)
        }
    }
}

/// A covered room can stay mounted while SwiftUI still considers its scene active.
/// Apply the existing signed reader proof and visibility clock only to live recipients.
@MainActor
private struct RoomExplosiveRecipient: View {
    let content: String
    let expiresAt: String?
    let session: PulseSession

    @Environment(\.pulseThreadMagicReader) private var reader
    @State private var sampledReaderCurrent: Bool?
    @State private var mountedVisit = UUID()

    private var readerCurrent: Bool {
        reader?.shown == true && reader?.stillCurrent() == true
    }

    var body: some View {
        currentBody
            .onReceive(session.messageVisibilityClock) { _ in sampleReader() }
            .onChange(of: reader?.shown) { _, _ in sampleReader() }
            .onChange(of: reader?.identity) { _, _ in
                sampledReaderCurrent = nil
                mountedVisit = UUID()
            }
    }

    @ViewBuilder private var currentBody: some View {
        if let reader, sampledReaderCurrent != false, readerCurrent {
            // Losing proof unmounts the renderer, clearing selectable text,
            // letter geometry, and pending gather callbacks instead of pausing.
            ExplosiveLetterReader(content: content, mine: false, expiresAt: expiresAt, threadReader: reader)
                .id(reader.identity)
                .id(mountedVisit)
                .transition(.identity)
        } else {
            Self.covered(expiresAt)
        }
    }

    private func sampleReader() {
        let current = readerCurrent
        guard sampledReaderCurrent != current else { return }
        if !current { mountedVisit = UUID() }
        sampledReaderCurrent = current
    }

    static func covered(_ expiresAt: String?) -> some View {
        Text(PulseRemediationLogic.isAlive(expiresAt) ? "Explosive letters covered" : "Explosive letters unavailable")
            .font(.footnote)
            .transition(.identity)
    }
}

@MainActor
private struct ExplosiveLetterReader: View {
    let content: String
    let mine: Bool
    let expiresAt: String?
    private let threadReader: ThreadMagicReaderScope?
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @Environment(\.pulseCompactExplosiveThread) private var compactThread
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    private var reduced: Bool { systemReduced || appReduced || intensity == .still }
    @State private var retiredExpiry: String?
    private var inTime: Bool { (expiresAt == nil || retiredExpiry != expiresAt) && PulseRemediationLogic.isAlive(expiresAt) }
    private var readerCurrent: Bool { threadReader?.stillCurrent() != false }
    private var active: Bool { phase == .active && inTime && readerCurrent }
    @State private var acceptsThreadCallbacks = false
    private var ownsThreadCallbacks: Bool {
        threadReader == nil || (acceptsThreadCallbacks && readerCurrent)
    }
    private var flightDuration: Double { ExplosiveFlight.duration * (intensity == .gentle ? 0.64 : 0.78) }
    @State private var opened = false
    @State private var paused = false
    @State private var reading: Bool
    @State private var pageIndex = 0
    @State private var pass = 0
    @State private var gatheredByPage: [Int: Set<Int>] = [:]
    @State private var completedPages: Set<Int> = []
    @State private var indexedText: String?
    @State private var pageStart: [String.Index] = []
    @State private var glyphPage: [Character] = []
    @State private var orders: [Int: [Int]] = [:]
    @State private var flightStart: TimeInterval?

    init(content: String, mine: Bool, expiresAt: String?, threadReader: ThreadMagicReaderScope? = nil) {
        self.content = content
        self.mine = mine
        self.expiresAt = expiresAt
        self.threadReader = threadReader
        self._reading = State(initialValue: mine)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if !active || (opened && indexedText != content) {
                Text(inTime ? "Explosive letters" : "Explosive letters unavailable").font(.footnote)
            } else if reading {
                Text(content).font(.body).lineSpacing(3).textSelection(.enabled)
                action("Scatter letters") { open() }
                if !mine { action("Cover note") { closeInteraction() } }
            } else if paused {
                Text("Letter field covered").font(.caption)
                action("Resume gathering") { resumeGathering() }
                action("Read full message") { closeInteraction(); reading = true }
            } else if !opened {
                if reduced {
                    action("Read message") { flightStart = nil; reading = true }
                    action("Gather letters without motion") { open() }
                } else {
                    action("Open explosive message") { open() }
                    action("Read without animation") { flightStart = nil; reading = true }
                }
            } else {
                let pageCount = max(0, pageStart.count - 1)
                let renderedPage = pageIndex
                let renderedPass = pass
                let page = glyphPage
                let gathered = gatheredByPage[pageIndex] ?? []
                let order = orders[pageIndex] ?? []
                let available = order.filter { !gathered.contains($0) }
                Text("EXPLOSIVE LETTERS")
                    .font(.caption2.weight(.semibold)).tracking(1.9)
                    .accessibilityAddTraits(.isHeader)
                Text(pageCount > 0 && completedPages.count == pageCount ? "Whole note gathered"
                    : available.isEmpty ? "Page gathered" : flightStart == nil || reduced
                    ? "\(order.count - available.count) of \(order.count) gathered" : "Letters settling")
                    .font(.caption)
                if available.isEmpty {
                    proof(String(page), complete: true)
                } else {
                    TimelineView(.animation(minimumInterval: intensity == .gentle ? 1.0 / 30 : 1.0 / 60,
                                            paused: flightStart == nil || reduced || !active)) { _ in
                        let fraction = reduced || !active ? 1 : flightStart.map {
                            min(1, max(0, (ProcessInfo.processInfo.systemUptime - $0) / flightDuration))
                        } ?? 1
                        let currentPage: () -> Bool = {
                            self.ownsThreadCallbacks && self.active && self.opened && !self.reading &&
                                self.indexedText == self.content && self.pageIndex == renderedPage && self.pass == renderedPass
                        }
                        ExplosiveLetterField(page: page, order: order, gathered: gathered, fraction: fraction,
                                             active: active, motion: !reduced, gentle: intensity == .gentle,
                                             compactThread: compactThread,
                                             mayInteract: threadReader == nil ? nil : currentPage) { index in
                            guard currentPage(), order.contains(index) else { return }
                            if gatheredByPage[renderedPage, default: []].insert(index).inserted {
                                if (gatheredByPage[renderedPage]?.count ?? 0) == order.count { completedPages.insert(renderedPage) }
                            }
                        }
                        .id("\(renderedPass):\(renderedPage)")
                    }
                    proof(page.enumerated().map { index, letter in
                        gathered.contains(index) || letter.isWhitespace ? String(letter) : "·"
                    }.joined(), complete: false)
                    if flightStart == nil || reduced {
                        Text(compactThread ? "Tap a letter or slide it into the tray beside it." :
                            "Tap a letter or drag it to the tray.").font(.caption)
                        action("Gather the rest of this page") {
                            guard active, opened, !reading, indexedText == content, pageIndex == renderedPage, pass == renderedPass else { return }
                            gatheredByPage[renderedPage] = Set(order)
                            completedPages.insert(renderedPage)
                        }
                    }
                }
                if pageCount > 1 {
                    ViewThatFits(in: .horizontal) {
                        HStack(spacing: 10) { pager(pageCount) }
                        VStack(alignment: .leading, spacing: 3) { pager(pageCount) }
                    }
                }
                if pageCount > 1, flightStart == nil || reduced,
                   let next = (1..<pageCount).lazy.map({ (renderedPage + $0) % pageCount })
                    .first(where: { !self.completedPages.contains($0) }) {
                    action("Next unfinished page") { changePage(by: next - pageIndex) }
                }
                action("Read full message") { closeInteraction(); reading = true }
                if !mine { action("Cover and pause gathering") { pauseGathering() } }
                else { action("Close letter field") { closeInteraction() } }
            }
        }
        .preference(key: ExplosiveStageWidthKey.self, value: active && opened && !reading && indexedText == content)
        .task(id: "\(expiresAt ?? ""):\(phase == .active):\(opened || reading || paused)") {
            guard phase == .active, opened || reading || paused,
                  let deadline = PulseRemediationLogic.expiryEpoch(expiresAt) else { return }
            // Also withdraw on a quiet connection with no page refresh. Privacy doesn't wait for art or incoming messages.
            while !Task.isCancelled {
                let left = deadline - Date().timeIntervalSince1970
                if left <= 0 { retiredExpiry = expiresAt; closeInteraction(); return }
                do { try await Task.sleep(nanoseconds: UInt64(min(left, 60) * 1_000_000_000)) }
                catch { return }
            }
        }
        .task(id: flightStart) {
            guard let start = flightStart else { return }
            do { try await Task.sleep(nanoseconds: UInt64(flightDuration * 1_000_000_000)) } catch { return }
            guard !Task.isCancelled, start == flightStart else { return }
            if ownsThreadCallbacks { flightStart = nil }
            else { closeInteraction() }
        }
        .onChange(of: reduced) { _, reduced in if reduced { flightStart = nil } }
        .onChange(of: intensity) { _, _ in flightStart = nil }
        .onChange(of: phase) { _, phase in if phase != .active { closeInteraction() } }
        .onChange(of: content) { _, _ in closeInteraction() }
        .onChange(of: compactThread) { _, _ in closeInteraction() }
        .onChange(of: expiresAt) { _, _ in closeInteraction() }
        .onAppear { if threadReader != nil { acceptsThreadCallbacks = true } }
        .onDisappear {
            if threadReader != nil { acceptsThreadCallbacks = false }
            closeInteraction()
        }
    }

    private func closeInteraction() {
        pass &+= 1; flightStart = nil; opened = false; paused = false; reading = mine; pageIndex = 0
        indexedText = nil; gatheredByPage.removeAll(); completedPages.removeAll(); orders.removeAll(); pageStart.removeAll(); glyphPage.removeAll()
    }

    private func pauseGathering() {
        guard active, opened, !reading, indexedText == content else { return }
        // No visible text, glyph array, caret, or animation survives while covered.
        // Only the mounted row's page index and gathered slot numbers are retained.
        pass &+= 1; paused = true; opened = false; flightStart = nil
        indexedText = nil; pageStart.removeAll(); glyphPage.removeAll()
    }

    private func resumeGathering() {
        guard active, paused else { return }
        indexPages()
        pass &+= 1; paused = false; opened = true; reading = false
        showPage(pageIndex)
    }

    private func indexPages() {
        // Keep boundaries, not copies of every unvisited glyph and permutation.
        // Index only for an explicit open or resume; never while covered.
        var start = content.startIndex
        var boundaries = [start]
        let pageLength = compactThread ? 2 : 12
        while start != content.endIndex {
            start = content.index(start, offsetBy: pageLength, limitedBy: content.endIndex) ?? content.endIndex
            boundaries.append(start)
        }
        indexedText = content
        pageStart = boundaries
    }

    private func open() {
        guard active else { return }
        indexPages()
        pass &+= 1
        paused = false
        gatheredByPage.removeAll()
        completedPages.removeAll()
        orders.removeAll()
        showPage(0)
        reading = false
        opened = true
        flightStart = reduced ? nil : ProcessInfo.processInfo.systemUptime
    }

    private func changePage(by delta: Int) {
        guard active, opened, !reading, indexedText == content else { return }
        showPage(min(max(0, pageIndex + delta), max(0, pageStart.count - 2)))
        // Only an explicit opening scatters the letters.
        flightStart = nil
    }

    private func showPage(_ index: Int) {
        guard let indexedText, indexedText == content, index >= 0, index + 1 < pageStart.count else {
            pageIndex = 0; glyphPage.removeAll(); return
        }
        pageIndex = index
        let page = Array(indexedText[pageStart[index]..<pageStart[index + 1]])
        glyphPage = page
        if page.allSatisfy(\.isWhitespace) { completedPages.insert(index) }
        if orders[index] == nil {
            var slots = page.indices.filter { !page[$0].isWhitespace }
            if slots.count > 1 {
                for i in stride(from: slots.count - 1, through: 1, by: -1) {
                    slots.swapAt(i, Int.random(in: 0..<i))
                }
            }
            orders[index] = slots
        }
    }

    private func proof(_ text: String, complete: Bool) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(complete ? "SET TYPE · PAGE READABLE" : "PAGE PROOF")
                .font(.caption2.weight(.semibold)).tracking(1.2)
            if complete { Text(text).font(.body).lineSpacing(3).textSelection(.enabled) }
            else { Text(text).font(.body).lineSpacing(3) }
        }.frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 11).padding(.vertical, 8)
            .background(RoundedRectangle(cornerRadius: 7).fill(.primary.opacity(0.06)))
            .overlay(RoundedRectangle(cornerRadius: 7).strokeBorder(.primary.opacity(0.27)).allowsHitTesting(false))
    }

    @ViewBuilder private func pager(_ count: Int) -> some View {
        if pageIndex > 0 { action("Back") { changePage(by: -1) } }
        Text("\(pageIndex + 1) / \(count)").font(.caption).fixedSize()
            .accessibilityLabel("Page \(pageIndex + 1) of \(count)")
        if pageIndex + 1 < count { action("Next") { changePage(by: 1) } }
    }

    private func action(_ title: String, activate: @escaping () -> Void) -> some View {
        let renderedPass = pass
        return Button {
            if threadReader != nil {
                guard ownsThreadCallbacks, active, pass == renderedPass else { return }
            }
            activate()
        } label: {
            Text(title).font(.caption.weight(.semibold)).frame(minHeight: 44)
                .contentShape(Rectangle())
        }.buttonStyle(.plain).disabled(!active)
    }
}

private struct ExplosiveLetterField: View {
    let page: [Character]
    let order: [Int]
    let gathered: Set<Int>
    let fraction: Double
    let active: Bool
    let motion: Bool
    let gentle: Bool
    let compactThread: Bool
    let mayInteract: (() -> Bool)?
    let gather: (Int) -> Void
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.layoutDirection) private var layoutDirection
    @ScaledMetric(relativeTo: .subheadline) private var rowHeight: CGFloat = 46
    @ScaledMetric(relativeTo: .caption2) private var trayHeight: CGFloat = 48
    @State private var pointerOwner: Int?
    @State private var dropX: CGFloat?
    @State private var impression: LetterImpression?
    private var overTray: Bool { dropX != nil }
    private var columns: Int { compactThread || textSize.isAccessibilitySize ? 2 : 3 }

    var body: some View {
        let rows = (order.count + columns - 1) / columns
        let trayTop = compactThread ? 0 : CGFloat(rows) * rowHeight + 8
        let trayDepth = compactThread ? rowHeight : trayHeight
        let ordered = order.sorted()
        GeometryReader { space in
            let tileWidth = space.size.width / CGFloat(columns + (compactThread ? 1 : 0))
            // Thread drops stay across one rail; they don't need to fight the
            // reply scroll view to reach a tray below the visible viewport.
            let trayLeft = compactThread ? tileWidth * CGFloat(columns) : 0
            let tray = CGRect(x: trayLeft, y: trayTop, width: space.size.width - trayLeft, height: trayDepth)
            ZStack(alignment: .topLeading) {
                RoundedRectangle(cornerRadius: 10)
                    .fill(.primary.opacity(overTray ? 0.13 : 0.055))
                    .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(.primary.opacity(raised || overTray ? 1 : 0.28), lineWidth: raised || overTray ? 2 : 1))
                    .overlay { trayInk(originX: trayLeft) }
                    .overlay { trayLabel }
                    .frame(width: tray.width, height: tray.height)
                    .position(x: tray.midX, y: tray.midY)
                    .allowsHitTesting(false)
                ForEach(Array(order.enumerated()), id: \.element) { destination, index in
                    if page.indices.contains(index), !gathered.contains(index), let source = ordered.firstIndex(of: index) {
                        let x = CGFloat(destination % columns) * tileWidth
                        let y = CGFloat(destination / columns) * rowHeight
                        let pose = Self.pose(index: index, fraction: fraction)
                        let flare = CGFloat(sin(.pi * fraction) * (gentle ? 0.32 : 0.74))
                        let tileRailWidth = compactThread ? trayLeft : space.size.width
                        let firstX = (tileRailWidth - tileWidth) * (0.14 + 0.72 * ((CGFloat(source) + 0.5) / CGFloat(ordered.count)))
                        let firstY = CGFloat(max(0, rows - 1)) * rowHeight * 0.44
                        let travel = (1 - pose.x) * (gentle ? 0.28 : 1)
                        let dx = (firstX - x) * travel
                        let dy = (firstY - y) * travel + pose.y * min(tileWidth, rowHeight) * (gentle ? 0.4 : 1)
                        let cell = CGRect(x:x,y:y,width:tileWidth,height:rowHeight)
                        ExplosiveLetter(letter: String(page[index]), cell:cell, ready: active && fraction >= 1,
                            tray:tray, flare:flare, motion: motion, gentle: gentle, raised: raised,
                            horizontalRail: compactThread, claim: {
                                guard mayInteract?() != false,
                                      pointerOwner == nil || pointerOwner == index else { return false }
                                pointerOwner = index
                                return true
                            }, hover: { position in
                                if mayInteract?() != false, pointerOwner == index { dropX = position }
                            }, release: {
                                if pointerOwner == index { pointerOwner = nil; dropX = nil }
                            }, gather: { drop, speed in
                                guard mayInteract?() != false,
                                      pointerOwner == nil || pointerOwner == index else { return }
                                if let drop, motion && !raised {
                                    impression = LetterImpression(x: drop, energy: speed, time: ProcessInfo.processInfo.systemUptime)
                                }
                                gather(index)
                            })
                            .zIndex(pointerOwner == index ? 1 : 0)
                            .scaleEffect(1 + 0.06 * flare)
                            .rotationEffect(.degrees(Double(pose.z) * 44 * (gentle ? 0.32 : 0.74)))
                            .position(
                                x: tileWidth / 2 + min(max(x + dx, 0), max(0, space.size.width - tileWidth)),
                                y: rowHeight / 2 + min(max(y + dy, 0), max(0, tray.maxY - rowHeight))
                            )
                    }
                }
            }
            .frame(width: space.size.width, height: tray.maxY, alignment: .topLeading)
            // The compact rail uses physical x coordinates. Leave the surrounding
            // thread and the reading proof in the reader's own layout direction.
            .environment(\.layoutDirection, compactThread ? .leftToRight : layoutDirection)
            .coordinateSpace(name: "anuxeve-letter-tray")
        }
        .frame(height: trayTop + trayDepth)
    }

    private func trayInk(originX: CGFloat) -> some View {
        TimelineView(.animation(minimumInterval: gentle ? 1.0 / 30 : 1.0 / 60, paused: impression == nil || !motion)) { _ in
            Canvas { context, size in
                let rail = size.height * 0.8
                var rule = Path()
                rule.move(to: CGPoint(x: 8, y: rail))
                rule.addLine(to: CGPoint(x: size.width - 8, y: rail))
                let divisions = compactThread ? 4 : 12
                for slot in 1..<divisions {
                    let x = size.width * CGFloat(slot) / CGFloat(divisions)
                    rule.move(to: CGPoint(x: x, y: rail))
                    rule.addLine(to: CGPoint(x: x, y: rail + 3))
                }
                context.stroke(rule, with: .color(.primary.opacity(0.34)), lineWidth: 1)
                if !raised, let imprint = impression, motion {
                    let age = min(1, max(0, (ProcessInfo.processInfo.systemUptime - imprint.time) / (gentle ? 0.17 : 0.30)))
                    let span = (6 + imprint.energy * 8) * CGFloat(0.55 + 0.45 * age)
                    let spread = (2 + imprint.energy * 4) * CGFloat(age)
                    let center = imprint.x - originX
                    let from = max(0, center - span)
                    let to = min(size.width, center + span)
                    for (shift, opacity) in [(-spread, 0.73), (spread, 0.18)] {
                        var ink = Path()
                        ink.move(to: CGPoint(x:from, y:rail + shift))
                        ink.addLine(to: CGPoint(x:to, y:rail + shift))
                        context.stroke(ink, with: .color(.primary.opacity(opacity * (1 - age))),
                                       style: StrokeStyle(lineWidth: 1.1, lineCap: .round))
                    }
                }
                if let dropX {
                    var cursor = Path()
                    cursor.move(to: CGPoint(x: dropX - originX, y: rail - 5))
                    cursor.addLine(to: CGPoint(x: dropX - originX, y: rail + 6))
                    context.stroke(cursor, with: .foreground, lineWidth: 2)
                }
            }
        }.accessibilityHidden(true)
            .task(id: impression?.id) {
                guard let selected = impression else { return }
                do { try await Task.sleep(for: .seconds(gentle ? 0.17 : 0.30)) } catch { return }
                if selected.id == impression?.id { impression = nil }
            }
            .onChange(of: motion) { _, enabled in if !enabled { impression = nil } }
    }

    private var trayLabel: some View {
        Text(compactThread ? (overTray ? "DROP" : "TRAY") : (overTray ? "RELEASE TO GATHER" : "LETTER TRAY"))
            .font(.caption2.weight(.semibold)).tracking(1.3)
    }

    private static func pose(index: Int, fraction: Double) -> (x: CGFloat, y: CGFloat, z: CGFloat) {
        let track = ExplosiveFlight.tracks[index % ExplosiveFlight.tracks.count]
        let frame = min(1, max(0, fraction)) * Double(ExplosiveFlight.sampleCount - 1)
        let left = Int(frame)
        let right = min(left + 1, ExplosiveFlight.sampleCount - 1)
        let mix = CGFloat(frame - Double(left))
        func channel(_ offset: Int) -> CGFloat {
            track[3 * left + offset] * (1 - mix) + track[3 * right + offset] * mix
        }
        return (channel(0), channel(1), channel(2))
    }
}

private struct LetterImpression {
    let x: CGFloat
    let energy: CGFloat
    let time: TimeInterval
    let id = UUID()
}

private struct ExplosiveLetter: View {
    let letter: String
    let cell: CGRect
    let ready: Bool
    let tray: CGRect
    let flare: CGFloat
    let motion: Bool
    let gentle: Bool
    let raised: Bool
    let horizontalRail: Bool
    let claim: () -> Bool
    let hover: (CGFloat?) -> Void
    let release: () -> Void
    let gather: (CGFloat?, CGFloat) -> Void
    @GestureState private var down = false
    @State private var attempted = false
    @State private var dragVisit: UUID?
    @State private var ownsDrag = false
    @State private var drag: CGSize = .zero
    @State private var carriedFrom: CGSize = .zero
    @State private var kinetics: TouchKinetics?
    @State private var returning: ContactReturn?
    @State private var ignoreTapUntil: TimeInterval = 0

    var body: some View {
        Button {
            if ready && !attempted && returning == nil && ProcessInfo.processInfo.systemUptime >= ignoreTapUntil {
                gather(nil, 0)
            }
        } label: {
            TimelineView(.animation(minimumInterval: gentle ? 1.0 / 30 : 1.0 / 60,
                                    paused: !motion || (!ownsDrag && returning == nil))) { _ in
                let now = ProcessInfo.processInfo.systemUptime
                let displayed = displaced(at: now)
                let velocity = ownsDrag ? kinetics?.released(at: now) ?? .zero : returning.map {
                    let age = max(0, now - $0.started)
                    let factor = exp(-$0.rate * CGFloat(age))
                    return CGSize(width: $0.velocity.width * factor, height: $0.velocity.height * factor)
                } ?? .zero
                let tilt = motion ? min(10, max(-10, velocity.width / max(1, cell.height * 1.9))) * (gentle ? 0.42 : 1) : 0
                Text(letter)
                    .font(.system(.subheadline, design: .serif, weight: .medium))
                    .lineLimit(1)
                    .minimumScaleFactor(0.65)
                    .frame(minWidth: min(34, cell.width), minHeight: 32)
                    .background(RoundedRectangle(cornerRadius: 8).fill(
                        LinearGradient(colors: [.primary.opacity(0.15 + 0.08 * Double(flare)), .primary.opacity(0.05)],
                                       startPoint: .top, endPoint: .bottom)))
                    .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.primary.opacity(ownsDrag ? 0.49 : 0.26 + 0.18 * Double(flare))))
                    .overlay(alignment: .bottom) {
                        if ownsDrag && !raised {
                            GeometryReader { grip in
                                let shift = min(0.37, max(-0.37, velocity.width / max(1, cell.height * 18))) * grip.size.width
                                Capsule().fill(.primary.opacity(0.48))
                                    .frame(width: grip.size.width * 0.36, height: 1)
                                    .position(x: grip.size.width * 0.5 + shift, y: grip.size.height - 3)
                            }.allowsHitTesting(false).accessibilityHidden(true)
                        }
                    }
                    .scaleEffect(ownsDrag && motion ? (gentle ? 1.035 : 1.075) : 1)
                    .rotationEffect(.degrees(Double(tilt)))
                    .shadow(color: .black.opacity(ownsDrag && motion && !raised ? 0.19 : 0),
                            radius: 3, x: -tilt * 0.14, y: 2 + abs(tilt) * 0.12)
                    .frame(width: cell.width, height: cell.height)
                    .offset(displayed)
                    .frame(width: cell.width, height: cell.height)
                    .contentShape(Rectangle())
            }
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text("Gather " + letter))
        .disabled(!ready)
        .simultaneousGesture(DragGesture(minimumDistance: 8, coordinateSpace: .named("anuxeve-letter-tray"))
            .updating($down) { _, held, _ in held = true }
            .onChanged { value in
                guard ready else { return }
                let now = ProcessInfo.processInfo.systemUptime
                if !attempted {
                    let rest = displaced(at: now)
                    attempted = true; dragVisit = UUID()
                    if horizontalRail, abs(value.translation.width) <= 1.18 * abs(value.translation.height) { return }
                    ownsDrag = claim()
                    if ownsDrag {
                        carriedFrom = rest; returning = nil
                        kinetics = TouchKinetics(point: value.startLocation, at: now - 0.016)
                    }
                }
                guard ownsDrag else { return }
                drag = clipped(CGSize(width: carriedFrom.width + value.translation.width,
                                      height: carriedFrom.height + value.translation.height))
                _ = kinetics?.move(value.location, at: now, limit: cell.height * 22)
                hover(tray.contains(value.location) ? value.location.x : nil)
            }
            .onEnded { value in
                let now = ProcessInfo.processInfo.systemUptime
                if horizontalRail && ownsDrag {
                    drag = clipped(CGSize(width: carriedFrom.width + value.translation.width,
                                          height: carriedFrom.height + value.translation.height))
                    if kinetics?.point != value.location {
                        _ = kinetics?.move(value.location, at: now, limit: cell.height * 22)
                    }
                }
                let speed = kinetics?.released(at: now) ?? .zero
                if ready && ownsDrag && tray.contains(value.location) {
                    let strength = min(1, hypot(speed.width, speed.height) / max(1, cell.height * 13))
                    gather(value.location.x, strength)
                    finishTouch(settle: false)
                } else { finishTouch(settle: true, velocity: speed) }
            })
        .task(id: returning?.id) {
            guard let selected = returning else { return }
            do { try await Task.sleep(for: .seconds(0.43)) } catch { return }
            if returning?.id == selected.id { returning = nil }
        }
        .onChange(of: down) { _, pressed in
            if !pressed, let visit = dragVisit {
                // SwiftUI can reset GestureState in the same transaction as onEnded.
                // Give the exact release handler first claim; canceled gestures fall back here.
                Task { @MainActor in
                    await Task.yield()
                    if dragVisit == visit && attempted && !down { finishTouch(settle: true) }
                }
            }
        }
        .onChange(of: cell) { _, _ in cancelUntilLift() }
        .onChange(of: tray) { _, _ in cancelUntilLift() }
        .onChange(of: motion) { _, on in if !on { returning = nil } }
        .onDisappear { finishTouch(settle: false) }
    }

    private func clipped(_ offset: CGSize) -> CGSize {
        CGSize(width: min(max(offset.width, -cell.minX), tray.maxX - cell.maxX),
               height: min(max(offset.height, -cell.minY), tray.maxY - cell.maxY))
    }

    private func displaced(at now: TimeInterval) -> CGSize {
        if ownsDrag { return drag }
        if motion, let returning { return clipped(returning.displacement(at: now)) }
        return .zero
    }

    private func cancelUntilLift() {
        if ownsDrag { release() }
        ownsDrag = false; drag = .zero; returning = nil; kinetics = nil
    }

    private func finishTouch(settle: Bool, velocity: CGSize = .zero) {
        let now = ProcessInfo.processInfo.systemUptime
        if attempted { ignoreTapUntil = now + 0.2 }
        let back = settle && motion && ownsDrag && hypot(drag.width, drag.height) > 1 ?
            ContactReturn(from: drag, velocity: velocity, started: now, rate: gentle ? 24 : 18) : nil
        cancelUntilLift()
        returning = back
        attempted = false; dragVisit = nil
    }
}
