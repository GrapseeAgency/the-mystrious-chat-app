import SwiftUI

/// Displays only earned tokens returned by the authorized profile endpoint.
@MainActor
struct AnuxeveTrophyShelf: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @State private var shelf: TrophyShelfState?
    @State private var visitorUntil: ContinuousClock.Instant?
    @State private var editRevision: Int?
    @State private var visibility = "private"
    @State private var featured = ""
    @State private var inspected: String?
    @State private var turn = 0.0
    @State private var failure: String?
    @State private var loadFailed = false
    @State private var foreground = UUID()
    @State private var retry = 0
    @State private var saveTask: Task<Void, Never>?

    private var visibleShelf: TrophyShelfState? {
        guard phase == .active, session.isForeground, session.ready, let shelf,
              shelf.subjectId == subject, shelf.viewerId == session.viewer?.id else { return nil }
        if shelf.viewerId == subject { return shelf }
        guard shelf.dormant != true, shelf.visibility == "connections",
              let visitorUntil, visitorUntil > ContinuousClock().now else { return nil }
        return shelf
    }

    private func canTurn(_ id: String) -> Bool {
        guard let shelf = visibleShelf else { return false }
        return shelf.dormant != true && inspected == id && shelf.earned.contains(id)
    }

    private var reducesMotion: Bool { systemReduceMotion || PulseMotion.reduceMotion || intensity == .still }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if let shelf = visibleShelf {
                Text("Trophy shelf").font(.headline)
                if shelf.dormant==true{
                    if session.viewer?.id==subject{
                        Text("Your shelf is saved but inactive. Connections cannot see it.").font(.footnote).foregroundStyle(.secondary)
                        if shelf.visibility=="connections"{
                            Button(saveTask == nil ? "Keep shelf, make private" : "Updating privacy…"){
                                makePrivate(shelf)
                            }.disabled(saveTask != nil)
                        }else{
                            Text("Sharing is set to Only me.").font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                }else if shelf.earned.isEmpty {
                    Text("No trophies unlocked yet.").font(.footnote).foregroundStyle(.secondary)
                } else {
                    Text("Choose a medal to inspect it.").font(.footnote).foregroundStyle(.secondary)
                    let ordered = shelf.earned.filter { $0 == shelf.featured } +
                        shelf.earned.filter { $0 != shelf.featured }
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(ordered, id: \.self) { id in
                                trophy(id, featured: shelf.featured == id)
                            }
                        }
                        .padding(4)
                    }
                    if let inspected, shelf.earned.contains(inspected), let description = milestone(inspected) {
                        inspection(inspected, description: description, featured: shelf.featured == inspected)
                    }
                }
                if shelf.canEdit { ownerEditor(shelf) }
                if let failure { Text(failure).font(.footnote).foregroundStyle(.secondary) }
            } else if phase == .active, session.isForeground, session.viewer?.id == subject, loadFailed || failure != nil {
                Text(failure ?? "Trophy shelf unavailable.").font(.footnote).foregroundStyle(.secondary)
                Button("Refresh trophy shelf") { retry += 1 }.disabled(saveTask != nil)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome(showsContent: visibleShelf != nil || loadFailed || failure != nil))
        .onChange(of: phase) { _, next in if next != .active { clearForeground() } }
        .onChange(of: session.isForeground) { _, active in if !active { clearForeground() } }
        .onChange(of: session.ready) { _, ready in if !ready { clearForeground() } }
        .onChange(of: session.sessionGeneration) { _, _ in clearForeground() }
        .onChange(of: subject) { _, _ in clearForeground() }
        .task(id: visitorUntil) {
            guard let expiry = visitorUntil else { return }
            do { try await ContinuousClock().sleep(until: expiry, tolerance: .zero) } catch { return }
            if !Task.isCancelled, visitorUntil == expiry { clearDisplay() }
        }
        .task(id: "\(session.sessionGeneration):\(subject):\(phase):\(session.isForeground):\(session.ready):\(retry):\(saveTask != nil):\(foreground)") {
            guard phase == .active, session.isForeground, session.ready, saveTask == nil else { return }
            let generation = session.sessionGeneration
            let api = session.api
            let stamp = foreground, clock = ContinuousClock()
            let own = api.userId == subject
            while current(generation, api, stamp) {
                let started = clock.now
                do {
                    let reply = try await api.trophyShelf(subject: subject)
                    guard current(generation, api, stamp), saveTask == nil else { return }
                    // A delayed response cannot restart a 30-second display window on arrival.
                    let expiry = started.advanced(by: .seconds(30))
                    if !own, visitorUntil.map({ $0 <= clock.now }) ?? true { closeInspection() }
                    let loaded: TrophyShelfState?
                    if let reply, reply.subjectId == subject, reply.viewerId == api.userId,
                       own || (reply.dormant != true && reply.visibility == "connections" && expiry > clock.now) {
                        loaded = reply
                        visitorUntil = own ? nil : expiry
                        shelf = reply
                        if let inspected, reply.dormant == true || !reply.earned.contains(inspected) { closeInspection() }
                    } else {
                        loaded = nil
                        clearDisplay()
                    }
                    loadFailed = false
                    if failure != nil, let loaded, let editRevision, loaded.revision > editRevision,
                       loaded.visibility == visibility, loaded.featured == featured {
                        self.editRevision = nil
                        failure = "The saved arrangement matches your review."
                    } else if loaded?.canEdit != true { editRevision = nil }
                } catch {
                    guard current(generation, api, stamp), saveTask == nil else { return }
                    loadFailed = own
                    clearDisplay()
                }
                let next = own || visitorUntil == nil ? clock.now.advanced(by: .seconds(30))
                    : max(started.advanced(by: .seconds(24)), clock.now.advanced(by: .seconds(1)))
                do { try await clock.sleep(until: next, tolerance: .zero) } catch { return }
            }
        }
        .onDisappear { clearForeground() }
    }

    private func clearForeground() {
        foreground = UUID()
        saveTask?.cancel(); saveTask = nil
        editRevision = nil; failure = nil; loadFailed = false
        clearDisplay()
    }

    private func clearDisplay() {
        visitorUntil = nil
        shelf = nil
        closeInspection()
    }

    private func closeInspection() { inspected = nil; turn = 0 }

    private func trophy(_ id: String, featured: Bool) -> some View {
        let active = inspected == id
        let card = RoundedRectangle(cornerRadius: 13)
        return Button {
            guard let shelf = visibleShelf, shelf.dormant != true,
                  shelf.earned.contains(id), milestone(id) != nil, inspected != id else { return }
            inspected = id
            turn = 0
        } label: {
            VStack(spacing: 7) {
                TrophyMedallion(connected: id == "connections-100", degrees: 0)
                    .frame(width: 70, height: 70)
                    .accessibilityHidden(true)
                Text(name(id)).font(.subheadline.weight(.semibold))
                if featured { Text("Featured").font(.caption).foregroundStyle(.secondary) }
            }
            .multilineTextAlignment(.center)
            .frame(minWidth: 112, minHeight: 72)
            .padding(10)
            .background(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.09)), in: card)
            .overlay { card.strokeBorder(active || featured ? PulseTheme.emberGlowTop : PulseTheme.hairlineSoft,
                                         lineWidth: active ? 2 : 1).allowsHitTesting(false) }
            .contentShape(card)
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Inspect \(name(id))")
        .accessibilityValue(featured ? "Featured on this shelf" : "Earned")
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    // These are existing award conditions, not live account stats. The
    // authorized shelf response does not include dates or progress.
    private func milestone(_ id: String) -> String? {
        switch id {
        case "connections-100":
            return "Earned for reaching 100 accepted, unblocked connections. This isn’t a current connection count."
        case "loyalty-6-months":
            return "Earned for reaching six calendar months since account creation, not six months of paid membership."
        default: return nil
        }
    }

    private func inspection(_ id: String, description: String, featured: Bool) -> some View {
        let shape = RoundedRectangle(cornerRadius: 15)
        return VStack(alignment: .leading, spacing: 8) {
            Text("Medal inspection").font(.caption.weight(.medium)).foregroundStyle(.secondary)
            Text(name(id)).font(.headline).accessibilityAddTraits(.isHeader)
            Text(featured ? "Earned · Featured on this shelf" : "Earned")
                .font(.caption).foregroundStyle(.secondary)
            TrophyMedallion(connected: id == "connections-100", degrees: turn)
                .frame(width: 146, height: 146)
                .frame(maxWidth: .infinity)
                .accessibilityHidden(true)
            Text(description).font(.subheadline)
            Text(id == "connections-100" ? "The face is engraved with two overlapping rings."
                 : "The face is engraved with a rosette with six long rays.")
                .font(.caption).foregroundStyle(.secondary)
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 10) { inspectionAngles(id) }
                VStack(alignment: .leading, spacing: 4) { inspectionAngles(id) }
            }
            if !reducesMotion {
                let degrees = Int(turn.rounded())
                let angle = degrees < 0 ? "\(-degrees)° left" : degrees > 0 ? "\(degrees)° right" : "Front"
                Text("Viewing angle: \(angle)").font(.caption).foregroundStyle(.secondary)
                Slider(value: Binding(get: { turn }, set: { if canTurn(id) { turn = $0 } }), in: -66...66) {
                    Text("Turn \(name(id))")
                }
            }
            Button("Close inspection", action: closeInspection).buttonStyle(.borderless)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.09)), in: shape)
        .overlay { shape.strokeBorder(PulseTheme.hairlineSoft).allowsHitTesting(false) }
        .transaction { $0.animation = nil }
    }

    @ViewBuilder private func inspectionAngles(_ id: String) -> some View {
        angleButton("Front", 0, for: id)
        angleButton("Left angle", -66, for: id)
        angleButton("Right angle", 66, for: id)
    }

    private func angleButton(_ label: String, _ degrees: Double, for id: String) -> some View {
        Button(label) { if canTurn(id) { turn = degrees } }
            .buttonStyle(.bordered)
            .accessibilityAddTraits(turn == degrees ? .isSelected : [])
    }

    @ViewBuilder private func ownerEditor(_ model: TrophyShelfState) -> some View {
        Text(model.visibility == "connections" ? "Visible to your accepted connections." : "Only you can see this shelf.")
            .font(.footnote).foregroundStyle(.secondary)
        Button(editRevision == nil ? "Arrange shelf" : "Cancel arrangement") {
            failure = nil
            if editRevision == nil {
                editRevision = model.revision
                visibility = model.visibility
                featured = model.featured
            } else { editRevision = nil }
        }.disabled(saveTask != nil)
        if let revision = editRevision {
            let currentReview = revision == model.revision && (featured.isEmpty || model.earned.contains(featured))
            Picker("Audience", selection: $visibility) {
                Text("Only me").tag("private")
                Text("Connections").tag("connections")
            }
            .disabled(saveTask != nil || !currentReview)
            Picker("Featured trophy", selection: $featured) {
                Text("None").tag("")
                ForEach(model.earned, id: \.self) { id in Text(name(id)).tag(id) }
            }
            .disabled(saveTask != nil || !currentReview)
            Button(saveTask == nil ? "Save arrangement" : "Saving…") { save(model, revision: revision) }
                .disabled(saveTask != nil || !currentReview ||
                    (featured == model.featured && visibility == model.visibility))
            if !currentReview {
                Text("The shelf changed. Cancel and review the latest arrangement.").font(.footnote)
            }
        }
    }

    private func name(_ id: String) -> String {
        id == "connections-100" ? "100 Connections" : "Six-month loyalty"
    }

    private func current(_ generation: UUID, _ api: PulseAPIClient, _ stamp: UUID) -> Bool {
        !Task.isCancelled && phase == .active && session.isForeground && session.ready && foreground == stamp &&
        session.sessionGeneration == generation && session.viewer?.id == api.userId && session.api.baseURL == api.baseURL
    }

    private func stillShows(_ reviewed: TrophyShelfState) -> Bool {
        guard let shelf else { return false }
        return shelf.subjectId == reviewed.subjectId && shelf.viewerId == reviewed.viewerId &&
            shelf.revision == reviewed.revision && shelf.visibility == reviewed.visibility &&
            shelf.featured == reviewed.featured && shelf.earned == reviewed.earned &&
            shelf.canEdit == reviewed.canEdit && shelf.dormant == reviewed.dormant
    }

    private func makePrivate(_ reviewed: TrophyShelfState) {
        let generation = session.sessionGeneration, api = session.api, stamp = foreground
        guard saveTask == nil, current(generation, api, stamp), api.userId == subject,
              reviewed.dormant == true, reviewed.visibility == "connections", stillShows(reviewed) else { return }
        failure = nil
        saveTask = Task {
            defer { if session.sessionGeneration == generation && foreground == stamp { saveTask = nil } }
            guard current(generation, api, stamp), stillShows(reviewed) else { return }
            do {
                let next = try await api.makeTrophyShelfPrivate(subject: subject, revision: reviewed.revision)
                guard current(generation, api, stamp) else { return }
                shelf = next; editRevision = nil
            } catch {
                if current(generation, api, stamp) {
                    shelf = nil
                    closeInspection()
                    failure = "Privacy change wasn’t confirmed. Review the latest shelf before retrying."
                }
            }
        }
    }

    private func save(_ reviewed: TrophyShelfState, revision: Int) {
        let generation = session.sessionGeneration, api = session.api, stamp = foreground
        let audience = visibility, item = featured
        guard saveTask == nil, current(generation, api, stamp), api.userId == subject, stillShows(reviewed),
              reviewed.canEdit, reviewed.revision == revision, editRevision == revision,
              item.isEmpty || reviewed.earned.contains(item),
              item != reviewed.featured || audience != reviewed.visibility else { return }
        failure = nil
        saveTask = Task {
            defer { if session.sessionGeneration == generation && foreground == stamp { saveTask = nil } }
            guard current(generation, api, stamp), stillShows(reviewed), editRevision == revision,
                  audience == visibility, item == featured else { return }
            do {
                let confirmed = try await api.saveTrophyShelf(subject: subject, revision: revision, visibility: audience, featured: item)
                guard current(generation, api, stamp) else { return }
                shelf = confirmed; editRevision = nil; failure = nil
            } catch {
                guard current(generation, api, stamp) else { return }
                shelf = nil
                closeInspection()
                failure = "Shelf save wasn’t confirmed. Review the latest arrangement before retrying."
            }
        }
    }
}


/// Original dimensional engraving shown only inside a server-earned shelf entry.
private struct TrophyMedallion: View {
    let connected: Bool
    let degrees: Double

    var body: some View {
        Canvas { context, size in
            let a = degrees * .pi / 180
            let sa = sin(a), ca = cos(a)
            let u = min(size.width, size.height) * 0.32
            let center = CGPoint(x: size.width / 2, y: size.height / 2)
            let focal = 4.8, face = 0.13, back = -0.18
            let tau = 2 * Double.pi, count = 42
            func color(_ hex: UInt32) -> Color {
                Color(red: Double(hex >> 16) / 255, green: Double((hex >> 8) & 255) / 255, blue: Double(hex & 255) / 255)
            }
            let brightHex: UInt32 = connected ? 0xFFDEAA : 0xE9EBCB
            let darkHex: UInt32 = connected ? 0x472713 : 0x233B34
            let bright = color(brightHex), dark = color(darkHex)
            let body = color(connected ? 0xAA6B36 : 0x71866A)
            func alloy(_ share: Double) -> Color {
                let red = Double(darkHex >> 16) * (1 - share) + Double(brightHex >> 16) * share
                let green = Double((darkHex >> 8) & 255) * (1 - share) + Double((brightHex >> 8) & 255) * share
                let blue = Double(darkHex & 255) * (1 - share) + Double(brightHex & 255) * share
                return Color(red: red / 255, green: green / 255, blue: blue / 255)
            }
            func project(_ x: Double, _ y: Double, _ z: Double) -> CGPoint {
                let zView = -x * sa + z * ca
                let scale = focal / (focal - zView)
                return CGPoint(x: center.x + CGFloat((x * ca + z * sa) * scale) * u,
                               y: center.y + CGFloat(y * scale) * u)
            }
            func point(_ angle: Double, _ radius: Double, _ z: Double) -> CGPoint {
                project(cos(angle) * radius, sin(angle) * radius, z)
            }
            func polygon(_ points: [CGPoint]) -> Path {
                Path { path in
                    guard let first = points.first else { return }
                    path.move(to: first)
                    for point in points.dropFirst() { path.addLine(to: point) }
                    path.closeSubpath()
                }
            }
            func circle(_ steps: Int, _ radius: Double, _ z: Double) -> Path {
                polygon((0..<steps).map { point(Double($0) * tau / Double(steps), radius, z) })
            }
            func ridge(_ x: Double, _ radius: Double) -> Path {
                polygon((0..<30).map {
                    let angle = Double($0) * tau / 30
                    return project(x + cos(angle) * radius, sin(angle) * radius, face + 0.016)
                })
            }

            context.fill(circle(count, 1, back), with: .color(dark))
            for index in 0..<count {
                let start = Double(index) * tau / Double(count)
                let end = Double(index + 1) * tau / Double(count)
                let mid = (start + end) / 2
                guard -sa * cos(mid) > 0 else { continue }
                let lamp = 0.27 + 0.32 * (1 - sin(mid)) / 2 + Double(index % 3) * 0.067
                let section = polygon([point(start, 1, back), point(end, 1, back),
                                       point(end, 1, face), point(start, 1, face)])
                context.fill(section, with: .color(alloy(lamp)))
            }
            context.fill(circle(count, 1, face), with: .linearGradient(
                Gradient(colors: [bright, body, dark, bright]),
                startPoint: project(-1.1, -0.9, face), endPoint: project(0.88, 1.05, face)))
            context.fill(circle(count, 0.86, face + 0.008), with: .linearGradient(
                Gradient(colors: [body, dark, body]),
                startPoint: project(-0.72, -0.8, face), endPoint: project(0.87, 0.92, face)))
            context.stroke(circle(count, 0.76, face + 0.010), with: .color(bright.opacity(0.57)), lineWidth: u * 0.028)
            if connected {
                for x in [-0.20, 0.20] {
                    let cut = ridge(x, 0.30)
                    context.stroke(cut, with: .color(dark), lineWidth: u * 0.09)
                    context.stroke(cut, with: .color(bright), lineWidth: u * 0.046)
                }
            } else {
                let rosette = polygon((0..<24).map {
                    let radius: Double = $0 % 4 == 0 ? 0.56 : $0 % 2 == 0 ? 0.20 : 0.30
                    return point(Double($0) * tau / 24, radius, face + 0.016)
                })
                context.stroke(rosette, with: .color(dark), lineWidth: u * 0.078)
                context.stroke(rosette, with: .color(bright), lineWidth: u * 0.042)
                context.fill(circle(24, 0.12, face + 0.02), with: .color(bright.opacity(0.74)))
            }
        }
    }
}
