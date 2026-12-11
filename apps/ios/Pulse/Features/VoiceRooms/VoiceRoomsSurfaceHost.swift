import SwiftUI

// Pulse - W5-f voice rooms surface HOST + chat entry.
//
// Hosting (R2): the three room surfaces present through ONE
// fullScreenCover whose `item` is VoiceRoomSessionModel.surface -
// the session model's published surface state (open/closed + active
// kind) is the single driver, exactly like the call overlay is
// driven by engine state (RootView CallOverlayHostView) and the
// Stories covers are driven by presence state (ChatsView). Hosted at
// RootView level so membership survives navigation: closing the chat
// room, switching tabs or popping the stack can never tear the cover
// away from a live room.
//
// Closing (VR-1): the cover's close calls closeSurface() - voice
// membership SURVIVES (the "Voice · N live" pill reopens it), stage
// close = stage:leave (ST-7), space close = space:leave (SP-1); a
// transmitting PTT force-stops on close via PTTButton.onDisappear.
//
// Entry: the ChatRoomView header gains the room launcher (mic icon, tints
// active while any room of that conversation is joined - VR-1; the menu
// offers Voice room / Stage / Space, the web palette/tray parity) and the
// "Voice · N live" pill (voice joined + surface closed → tap to reopen).

/// fullScreenCover(item:) needs an Identifiable item - a local wrapper
/// carries the surface kind plus a stable id (kept OUT of the session
/// model so the @MainActor class gains no retroactive conformances).
private struct RoomsSurfaceItem: Identifiable {
    let id: Int
    let kind: VoiceRoomSessionModel.Surface

    init(kind: VoiceRoomSessionModel.Surface) {
        self.kind = kind
        switch kind {
        case .voice: id = 0
        case .stage: id = 1
        case .space: id = 2
        }
    }
}

/// Mounted by RootView next to CallOverlayHostView - renders nothing,
/// presents the cover whenever the model's surface state is open.
struct VoiceRoomsSurfaceHost: View {
    @ObservedObject var model: VoiceRoomSessionModel

    var body: some View {
        // Zero-footprint presenter: the cover is driven by the binding, not
        // by hit-testing (the shell underneath must stay interactive).
        Color.clear
            .frame(width: 0, height: 0)
            .fullScreenCover(item: surfaceItem) { item in
                VoiceRoomSurface(model: model, kind: item.kind)
            }
    }

    /// The session model owns the surface state (private(set)); the binding
    /// routes system-driven dismissals through closeSurface() so closing is
    /// NEVER interpreted as leaving the voice room.
    private var surfaceItem: Binding<RoomsSurfaceItem?> {
        Binding(
            get: { model.surface.map { RoomsSurfaceItem(kind: $0) } },
            set: { newValue in
                if let kind = newValue?.kind {
                    model.open(kind)
                } else {
                    model.closeSurface()
                }
            },
        )
    }
}

/// The presented surface: house page wash + a header with the honest close
/// affordance + the kind-selected room view (voice / stage / space).
struct VoiceRoomSurface: View {
    @ObservedObject var model: VoiceRoomSessionModel
    let kind: VoiceRoomSessionModel.Surface

    private var title: String {
        switch kind {
        case .voice: return "Voice room"
        case .stage: return "Stage"
        case .space: return "Space"
        }
    }

    private var icon: String {
        switch kind {
        case .voice: return "waveform"
        case .stage: return "crown.fill"
        case .space: return "map.fill"
        }
    }

    private var subtitle: String {
        switch kind {
        case .voice: return "Closing keeps the room running."
        case .stage: return "Closing leaves the stage."
        case .space: return "Closing leaves the room."
        }
    }

    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.colorScheme) private var scheme

    private var seasonal: Bool { season.seasonalAppearance != nil }
    private var headerInk: Color { PulseSeasonControl.color(.action, for: season) ?? PulseTheme.emerald500 }

    var body: some View {
        VStack(spacing: 0) {
            header
            content
        }
        .background {
            if seasonal {
                PulseSeasonalBackdrop().ignoresSafeArea()
            } else {
                PulseTheme.pageWash.ignoresSafeArea()
            }
        }
        .environment(\.colorScheme, seasonal ? .dark : scheme)
    }

    @ViewBuilder
    private var content: some View {
        let conversationId = model.surfaceConversationId ?? ""
        switch kind {
        case .voice:
            VoiceRoomView(model: model, conversationId: conversationId)
        case .stage:
            StageView(model: model, conversationId: conversationId)
        case .space:
            SpaceView(model: model, conversationId: conversationId)
        }
    }

    private var header: some View {
        HStack(spacing: 10) {
            Image(systemName: icon)
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(headerInk)
                .frame(width: 34, height: 34)
                .background(RoundedRectangle(cornerRadius: 12, style: .continuous).fill(headerInk.opacity(0.12)))
            VStack(alignment: .leading, spacing: 1) {
                Text(title)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(PulseTheme.titleOnPanel)
                Text(subtitle)
                    .font(.caption2)
                    .foregroundStyle(PulseTheme.textTertiary)
            }
            Spacer()
            Button {
                PulseHaptics.tap()
                model.closeSurface() // voice keeps running (VR-1)
            } label: {
                Image(systemName: "xmark")
                    .font(.footnote.weight(.bold))
                    .foregroundStyle(PulseTheme.textSecondary)
                    .frame(width: 30, height: 30)
                    .background(Circle().fill(PulseTheme.chipFill))
                    .frame(width: 44, height: 44).contentShape(Rectangle())
            }
            .buttonStyle(PulseButtonStyle())
            .accessibilityLabel("Close the room surface")
        }
        .padding(.horizontal, 16)
        .padding(.top, 10)
        .padding(.bottom, 8)
    }
}

/// Admission is a neutral action, not a transmitting/hosting/presence indicator.
struct VoiceRoomAdmissionAction: ViewModifier {
    var retryTint: Bool = false
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme

    func body(content: Content) -> some View {
        let ink = PulseSeasonControl.color(.action, for: theme)
        let typeColor: Color = ink != nil && scheme == .dark ? Color(white: 0.06) : .white
        return content
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(typeColor)
            .multilineTextAlignment(.center)
            .padding(.horizontal, 12).padding(.vertical, 8)
            .frame(maxWidth: .infinity, minHeight: 48)
            .background {
                if let ink {
                    Capsule().fill(ink)
                } else if retryTint {
                    Capsule().fill(PulseTheme.rose500)
                } else {
                    Capsule().fill(PulseTheme.brandGradient)
                }
            }
            .contentShape(Capsule())
    }
}

/// ChatRoomView toolbar entry - the mic button + the live pill. Own
/// @ObservedObject so the header re-renders on room state changes even
/// though the parent only observes the session.
struct VoiceRoomChatEntry: View {
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @ObservedObject var model: VoiceRoomSessionModel
    let conversationId: String
    var optionsOnly = false

    private var inRoom: Bool {
        model.isInRoom(conversationId)
    }

    /// VR-1 - joined to THIS conversation's voice room and the surface is
    /// closed: the pill is the re-entry door (tap → reopen the surface).
    private var showPill: Bool {
        model.voice.status != .idle
            && model.voice.conversationId == conversationId
            && model.surface == nil
    }

    var body: some View {
        if optionsOnly {
            Menu {
                roomActions
            } label: {
                Label("Live rooms", systemImage: "waveform.circle")
            }
        } else {
            launcher
        }
    }

    private var launcher: some View {
        HStack(spacing: 10) {
            if showPill {
                Button {
                    PulseHaptics.tap()
                    model.open(.voice)
                } label: {
                    HStack(spacing: 5) {
                        Circle()
                            .fill(model.voice.status == .joined && model.voice.connected ? PulseTheme.emerald500 : .secondary)
                            .frame(width: 6, height: 6).accessibilityHidden(true)
                        Text("Voice · \(roomCaption)")
                            .font(.caption.weight(.semibold))
                    }
                    .foregroundStyle(botanicalTheme.seasonalAppearance == nil ? PulseTheme.emerald600 : PulseTheme.accent)
                    .padding(.horizontal, 9)
                    .padding(.vertical, 4)
                    .background(Capsule().fill((PulseSeasonControl.color(.action, for: botanicalTheme) ?? PulseTheme.emerald500).opacity(0.12)))
                    .frame(minHeight: 44).contentShape(Rectangle())
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Voice room: \(roomCaption). Reopen.")
            }

            // The room launcher - web parity for the tray/palette entries
            // (pulse:open-stage / pulse:open-space) + the header mic:
            // one item, three room kinds, tinted while in-room.
            Menu {
                roomActions
            } label: {
                Image(systemName: inRoom ? "waveform.circle.fill" : "waveform.circle")
                    .font(.body)
                    .foregroundStyle(inRoom ? PulseTheme.accent : PulseTheme.textSecondary)
                    .frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())
            }
            .accessibilityLabel(inRoom ? "Rooms - you're in one" : "Open a voice room, stage or space")
        }
    }

    @ViewBuilder
    private var roomActions: some View {
        Button(showPill ? "Voice · \(roomCaption)" : "Voice room", systemImage: "waveform", action: voiceTapped)
        Button("Stage", systemImage: "crown", action: stageTapped)
        Button("Space", systemImage: "map", action: spaceTapped)
    }

    // Never invent a person while joining, offline, or before the first roster.
    private var roomCaption: String {
        switch model.voice.status {
        case .idle: return "Standby"
        case .joining: return "Connecting"
        case .error: return "Unavailable"
        case .joined:
            if !model.voice.connected { return "Reconnecting" }
            let count = Set(model.voice.roster.map(\.id).filter { !$0.isEmpty }).count
            return count == 0 ? "Syncing roster" : "\(count) in room"
        }
    }

    private func voiceTapped() {
        PulseHaptics.tap()
        if model.voice.status != .idle {
            // Already in a voice room (this or another conversation) -
            // surface it instead of silently swallowing the tap.
            model.open(.voice)
        } else {
            // joinVoice opens the surface (VR-1) and runs permission →
            // engine → optimistic join + emit.
            model.joinVoice(conversationId: conversationId)
        }
    }

    private func stageTapped() {
        PulseHaptics.tap()
        if model.stage.joined {
            model.open(.stage)
        } else {
            model.joinStage(conversationId: conversationId) // ST-1 join-as-listener
        }
    }

    private func spaceTapped() {
        PulseHaptics.tap()
        if model.space.joined {
            model.open(.space)
        } else {
            model.joinSpace(conversationId: conversationId) // SP-1 join
        }
    }
}
