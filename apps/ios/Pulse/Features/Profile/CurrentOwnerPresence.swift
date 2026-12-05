import SwiftUI

enum CurrentProfilePresence: String {
    case available, away, dnd, offline, hidden, unknown

    var label: String {
        switch self {
        case .available: "Online"
        case .away: "Away"
        case .dnd: "Do not disturb"
        case .offline: "Offline"
        case .hidden: "Presence hidden"
        case .unknown: "Presence unavailable"
        }
    }

    var showsDot: Bool { self != .hidden && self != .unknown }
    var online: Bool { self == .available }
}

/// The native peer list never contains the viewer. Read the owner's exact
/// authorized profile for this badge; a read does not renew or share presence.
@MainActor
struct CurrentOwnerPresence<Content: View>: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    @Environment(\.scenePhase) private var phase
    @State private var observation: Observation?
    let content: (CurrentProfilePresence) -> Content

    private struct Scope: Equatable, Hashable {
        let owner: String
        let epoch: UUID
        let gateway: URL
        let mode: String
    }

    private struct Observation {
        let scope: Scope
        let status: CurrentProfilePresence
        let expires: TimeInterval
    }

    init(session: PulseSession, prefs: PulsePrefs, @ViewBuilder content: @escaping (CurrentProfilePresence) -> Content) {
        self.session = session
        self.prefs = prefs
        self.content = content
    }

    private var hidden: Bool { !prefs.lastSeenVisible || prefs.presenceMode == "invisible" }

    private var scope: Scope? {
        guard phase == .active, session.ready, !hidden, let owner = session.viewer?.id,
              owner == session.api.userId, owner == prefs.viewer?.id else { return nil }
        return Scope(owner: owner, epoch: session.sessionGeneration, gateway: session.api.baseURL, mode: prefs.presenceMode)
    }

    var body: some View {
        TimelineView(.periodic(from: .now, by: 4)) { _ in
            let fresh = observation.flatMap { item in
                item.scope == scope && ProcessInfo.processInfo.systemUptime < item.expires ? item.status : nil
            }
            content(hidden ? .hidden : (fresh ?? .unknown))
        }
        .task(id: scope) {
            observation = nil
            guard let requested = scope else { return }
            let client = session.api
            while !Task.isCancelled, scope == requested {
                do {
                    let user = try await client.user(requested.owner)
                    guard !Task.isCancelled, scope == requested else { return }
                    if user.id == requested.owner, let raw = user.availability,
                       let status = CurrentProfilePresence(rawValue: raw),
                       [.available, .away, .dnd, .offline].contains(status),
                       (requested.mode == "available" || status.rawValue == requested.mode || status == .offline) {
                        observation = Observation(scope: requested, status: status,
                                                  expires: ProcessInfo.processInfo.systemUptime + 15)
                    } else {
                        observation = nil
                    }
                } catch {
                    guard !Task.isCancelled, scope == requested else { return }
                    observation = nil
                }
                do { try await Task.sleep(for: .seconds(10)) } catch { return }
            }
        }
    }
}
