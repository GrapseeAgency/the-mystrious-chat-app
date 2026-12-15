import SwiftUI

/// Only the sizing bit travels to the parent row. Neither glyphs nor the source
/// message leave their existing, continuously checked private message view.
struct ExplosiveStageWidthKey: PreferenceKey {
    static var defaultValue: Bool { false }
    static func reduce(value: inout Bool, nextValue: () -> Bool) { value = nextValue() || value }
}

/// In-thread interaction only. The data is always the recipient's real text;
/// authored Three.js path samples move the existing glyphs without a web scene.
@MainActor
struct AnuxeveExplosiveReveal: View {
    let content: String
    let mine: Bool
    let expiresAt: String?
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var phase
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    private var reduced: Bool { systemReduced || appReduced || intensity == .still }
    @State private var retiredExpiry: String?
    private var inTime: Bool { (expiresAt == nil || retiredExpiry != expiresAt) && PulseRemediationLogic.isAlive(expiresAt) }
    private var active: Bool { phase == .active && inTime }
    private var flightDuration: Double { ExplosiveFlight.duration * (intensity == .gentle ? 0.64 : 0.78) }
    @State private var opened = false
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
    @State private var strokeAt: TimeInterval?
    @Environment(\.pulseRaisedContrast) private var raised
    private var mayStamp: Bool { active && !reduced && intensity == .standard && !raised }

    init(content: String, mine: Bool, expiresAt: String? = nil) {
        self.content = content
        self.mine = mine
        self.expiresAt = expiresAt
        self._reading = State(initialValue: mine)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if !active || (opened && indexedText != content) {
                Text(inTime ? "Explosive letters" : "Explosive letters unavailable").font(.footnote)
            } else if reading {
                Text(content).font(.body).lineSpacing(3).textSelection(.enabled)
                action("Scatter letters") { open() }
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
                        ExplosiveLetterField(page: page, order: order, gathered: gathered, fraction: fraction,
                                             active: active, gentle: intensity == .gentle, strokeAt:strokeAt, mayStamp:mayStamp) { index in
                            guard active, opened, indexedText == content, pageIndex == renderedPage, pass == renderedPass, !reading,
                                  order.contains(index) else { return }
                            if gatheredByPage[renderedPage, default: []].insert(index).inserted {
                                strokeAt = mayStamp ? ProcessInfo.processInfo.systemUptime : nil
                                if (gatheredByPage[renderedPage]?.count ?? 0) == order.count { completedPages.insert(renderedPage) }
                            }
                        }
                        .id("\(renderedPass):\(renderedPage)")
                    }
                    proof(page.enumerated().map { index, letter in
                        gathered.contains(index) || letter.isWhitespace ? String(letter) : "·"
                    }.joined(), complete: false)
                    if flightStart == nil || reduced {
                        Text("Tap a letter or drag it to the tray.").font(.caption)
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
                action("Read full message") { closeInteraction(); reading = true }
                action("Close letter field") { closeInteraction() }
            }
        }
        .preference(key: ExplosiveStageWidthKey.self, value: active && opened && !reading && indexedText == content)
        .task(id: "\(expiresAt ?? ""):\(phase == .active):\(opened || reading)") {
            guard phase == .active, opened || reading, let deadline = PulseRemediationLogic.expiryEpoch(expiresAt) else { return }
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
            if start == flightStart { flightStart = nil }
        }
        .onChange(of: reduced) { _, reduced in if reduced { flightStart = nil } }
        .onChange(of: intensity) { _, _ in flightStart = nil }
        .onChange(of: phase) { _, phase in if phase != .active { closeInteraction() } }
        .onChange(of: content) { _, _ in closeInteraction() }
        .onDisappear { closeInteraction() }
    }

    private func closeInteraction() {
        pass &+= 1; flightStart = nil; strokeAt = nil; opened = false; reading = mine; pageIndex = 0
        indexedText = nil; gatheredByPage.removeAll(); completedPages.removeAll(); orders.removeAll(); pageStart.removeAll(); glyphPage.removeAll()
    }

    private func open() {
        guard active else { return }
        // Keep boundaries, not copies of every unvisited glyph and permutation. This runs
        // only for an explicit scattering gesture; reading the plain text never starts it.
        var start = content.startIndex
        var boundaries = [start]
        while start != content.endIndex {
            start = content.index(start, offsetBy: 12, limitedBy: content.endIndex) ?? content.endIndex
            boundaries.append(start)
        }
        indexedText = content
        pageStart = boundaries
        pass &+= 1
        gatheredByPage.removeAll()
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
        strokeAt = nil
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
        Button(action: activate) {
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
    let gentle: Bool
    let strokeAt: TimeInterval?
    let mayStamp: Bool
    let gather: (Int) -> Void
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.dynamicTypeSize) private var textSize
    @ScaledMetric(relativeTo: .subheadline) private var rowHeight: CGFloat = 46
    @ScaledMetric(relativeTo: .caption2) private var trayHeight: CGFloat = 48
    @State private var pointerOwner: Int?
    @State private var dropX: CGFloat?
    private var overTray: Bool { dropX != nil }
    private var columns: Int { textSize.isAccessibilitySize ? 2 : 3 }

    var body: some View {
        let rows = (order.count + columns - 1) / columns
        let trayTop = CGFloat(rows) * rowHeight + 8
        let ordered = order.sorted()
        GeometryReader { space in
            let tileWidth = space.size.width / CGFloat(columns)
            let tray = CGRect(x: 0, y: trayTop, width: space.size.width, height: trayHeight)
            ZStack(alignment: .topLeading) {
                ExplosiveLetterStage(fraction: fraction, gentle: gentle)
                    .allowsHitTesting(false)
                    .accessibilityHidden(true)
                if fraction < 1 && !gentle && !raised && !textSize.isAccessibilitySize {
                    CinderFilm(cue: .impact)
                        .frame(width: min(space.size.width, 180), height: 110)
                        .position(x: space.size.width / 2, y: 52)
                }
                RoundedRectangle(cornerRadius: 10)
                    .fill(.primary.opacity(overTray ? 0.13 : 0.055))
                    .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(.primary.opacity(raised || overTray ? 1 : 0.28), lineWidth: raised || overTray ? 2 : 1))
                    .overlay {
                        if overTray || (!raised && !textSize.isAccessibilitySize) {
                            Canvas { context, size in
                                let rail = size.height * 0.8
                                var rule = Path()
                                rule.move(to: CGPoint(x: 8, y: rail))
                                rule.addLine(to: CGPoint(x: size.width - 8, y: rail))
                                for slot in 1...11 {
                                    let x = size.width * CGFloat(slot) / 12
                                    rule.move(to: CGPoint(x: x, y: rail))
                                    rule.addLine(to: CGPoint(x: x, y: rail + 3))
                                }
                                context.stroke(rule, with: .color(.primary.opacity(0.34)), lineWidth: 1)
                                if let dropX {
                                    var cursor = Path()
                                    cursor.move(to: CGPoint(x: dropX, y: rail - 5))
                                    cursor.addLine(to: CGPoint(x: dropX, y: rail + 6))
                                    context.stroke(cursor, with: .foreground, lineWidth: 2)
                                }
                            }.accessibilityHidden(true)
                        }
                    }
                    .overlay {
                        ViewThatFits(in: .horizontal) {
                            if !raised && !textSize.isAccessibilitySize {
                                HStack(spacing:6) {
                                    ExplosiveTypeLock(strokeAt:strokeAt,mayMove:mayStamp)
                                    trayLabel
                                }.fixedSize(horizontal:true,vertical:false)
                            }
                            trayLabel
                        }
                    }
                    .frame(width: tray.width, height: tray.height)
                    .position(x: tray.midX, y: tray.midY)
                    .allowsHitTesting(false)
                ForEach(Array(order.enumerated()), id: \.element) { destination, index in
                    if page.indices.contains(index), !gathered.contains(index), let source = ordered.firstIndex(of: index) {
                        let x = CGFloat(destination % columns) * tileWidth
                        let y = CGFloat(destination / columns) * rowHeight
                        let pose = Self.pose(index: index, fraction: fraction)
                        let flare = CGFloat(sin(.pi * fraction) * (gentle ? 0.32 : 0.74))
                        let firstX = (space.size.width - tileWidth) * (0.14 + 0.72 * ((CGFloat(source) + 0.5) / CGFloat(ordered.count)))
                        let firstY = CGFloat(max(0, rows - 1)) * rowHeight * 0.44
                        let travel = (1 - pose.x) * (gentle ? 0.28 : 1)
                        let dx = (firstX - x) * travel
                        let dy = (firstY - y) * travel + pose.y * min(tileWidth, rowHeight) * (gentle ? 0.4 : 1)
                        let cell = CGRect(x:x,y:y,width:tileWidth,height:rowHeight)
                        ExplosiveLetter(letter: String(page[index]), cell:cell, ready: active && fraction >= 1,
                            tray:tray, flare:flare, material: mayStamp && !textSize.isAccessibilitySize, claim: {
                                guard pointerOwner == nil || pointerOwner == index else { return false }
                                pointerOwner = index
                                return true
                            }, hover: { position in
                                if pointerOwner == index { dropX = position }
                            }, release: {
                                if pointerOwner == index { pointerOwner = nil; dropX = nil }
                            }, gather: {
                                if pointerOwner == nil || pointerOwner == index { gather(index) }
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
            .coordinateSpace(name: "anuxeve-letter-tray")
        }
        .frame(height: trayTop + trayHeight)
    }

    private var trayLabel:some View {
        Text(overTray ? "RELEASE TO SET TYPE" : "SET TYPE HERE").font(.caption2.weight(.semibold)).tracking(1.3)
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

private struct ExplosiveLetter: View {
    let letter: String
    let cell: CGRect
    let ready: Bool
    let tray: CGRect
    let flare: CGFloat
    let material: Bool
    let claim: () -> Bool
    let hover: (CGFloat?) -> Void
    let release: () -> Void
    let gather: () -> Void
    @GestureState private var down = false
    @State private var attempted = false
    @State private var ownsDrag = false
    @State private var drag: CGSize = .zero
    @State private var ignoreTapUntil: TimeInterval = 0

    var body: some View {
        Button {
            if ready && !attempted && ProcessInfo.processInfo.systemUptime >= ignoreTapUntil { gather() }
        } label: {
            Text(letter)
                .font(.system(.subheadline, design: .serif, weight: .medium))
                .lineLimit(1)
                .minimumScaleFactor(0.65)
                .frame(minWidth: min(34, cell.width), minHeight: 32)
                .background(RoundedRectangle(cornerRadius: 8).fill(
                    LinearGradient(colors: [.primary.opacity(0.15 + 0.08 * Double(flare)), .primary.opacity(0.05)],
                                   startPoint: .top, endPoint: .bottom)))
                .background {
                    if material {
                        let tone = !ownsDrag || abs(drag.width) < 2 ? PressroomCells.typeRest :
                            drag.width < 0 ? PressroomCells.typeLeft : PressroomCells.typeRight
                        let travel = min(1.0, Double(hypot(drag.width, drag.height) / max(1, cell.height)))
                        PressroomMaterial(cell: tone, light: ownsDrag ? 0.37 + 0.18 * travel : 0.35) { EmptyView() }
                            .scaleEffect(1.20)
                            .clipShape(RoundedRectangle(cornerRadius: 8))
                    }
                }
                .background {
                    if ownsDrag {
                        GeometryReader { grip in
                            let shift = min(0.4, max(-0.4, drag.width / cell.width)) * grip.size.width
                            Capsule().fill(.primary.opacity(0.52)).frame(width: grip.size.width * 0.36, height: 1)
                                .position(x: grip.size.width * 0.5 + shift, y: grip.size.height - 3)
                        }.allowsHitTesting(false).accessibilityHidden(true)
                    }
                }
                .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.primary.opacity(0.26 + 0.18 * Double(flare))))
                .frame(width: cell.width, height: cell.height)
                .offset(drag)
                .frame(width: cell.width, height: cell.height)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text("Gather " + letter))
        .disabled(!ready)
        .simultaneousGesture(DragGesture(minimumDistance: 8, coordinateSpace: .named("anuxeve-letter-tray"))
            .updating($down) { _, held, _ in held = true }
            .onChanged { value in
                guard ready else {return}
                if !attempted { attempted = true; ownsDrag = claim() }
                guard ownsDrag else {return}
                drag = CGSize(width:min(max(value.translation.width, -cell.minX), tray.maxX-cell.maxX),
                              height:min(max(value.translation.height, -cell.minY), tray.maxY-cell.maxY))
                hover(tray.contains(value.location) ? value.location.x : nil)
            }
            .onEnded { value in
                if ready && ownsDrag && tray.contains(value.location) { gather() }
                finishTouch()
            })
        .onChange(of: down) { _, pressed in if !pressed { finishTouch() } }
        .onChange(of: cell) { _, _ in cancelUntilLift() }
        .onChange(of: tray) { _, _ in cancelUntilLift() }
        .onDisappear { finishTouch() }
    }

    private func cancelUntilLift() {
        if ownsDrag { release() }
        ownsDrag = false; drag = .zero
    }

    private func finishTouch() {
        if attempted { ignoreTapUntil = ProcessInfo.processInfo.systemUptime + 0.2 }
        cancelUntilLift()
        attempted = false
    }

}

/// Editable, local vector artwork. The curves are engraved guides, not particles or emoji.
private struct ExplosiveLetterStage: View {
    let fraction: Double
    let gentle: Bool

    var body: some View {
        Canvas { context, size in
            let w = size.width, h = size.height
            guard w > 0, h > 0 else { return }
            let phase = min(1, max(0, fraction))
            let flare = sin(.pi * phase) * (gentle ? 0.3 : 1)
            let x = w * CGFloat(0.22 + 0.56 * phase)
            let gold = Color(red: 0.867, green: 0.690, blue: 0.443)
            let panel = Path(roundedRect: CGRect(origin: .zero, size: size), cornerRadius: 12)
            context.fill(panel, with: .radialGradient(
                Gradient(colors: [gold.opacity(0.1 + 0.1 * flare), .primary.opacity(0.055), .clear]),
                center: CGPoint(x: x, y: h * 0.35), startRadius: 0, endRadius: max(w, h) * 0.83))
            for i in 0..<3 {
                let y = h * (0.24 + CGFloat(i) * 0.16)
                var arc = Path()
                arc.move(to: CGPoint(x: w * 0.07, y: y + h * 0.12))
                arc.addCurve(to: CGPoint(x: w * 0.93, y: y - h * 0.08),
                             control1: CGPoint(x: w * 0.29, y: y - h * 0.19),
                             control2: CGPoint(x: w * 0.71, y: y + h * 0.17))
                context.stroke(arc, with: .color(.primary.opacity(0.075 + 0.055 * flare)), lineWidth: 0.7)
            }
            if flare > 0.001 {
                context.fill(Path(ellipseIn: CGRect(x: x - 1.65, y: h * 0.32 - 1.65, width: 3.3, height: 3.3)),
                             with: .color(gold.opacity(0.55 * flare)))
            }
        }
    }
}
