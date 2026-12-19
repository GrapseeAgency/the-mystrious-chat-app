import SwiftUI

// Pulse - Wave 3 native call overlay (full-screen, in-app; NO CallKit this
// wave - documented hardware-gated next step alongside ringtone/background
// ring). Behavioral spec: web call-overlay.tsx.
//
//   incoming ring  → accept (emerald) / decline (rose)
//   outgoing ring  → cancel (rose)
//   connecting     → spinner + end
//   connected      → mute / speaker / live duration / end
//   ended          → summary chip, auto-dismiss (~2.5s, engine-driven)
//   mic denied     → honest glass error card (+ Close that still logs the
//                    unanswered attempt for outgoing calls)
//
// The overlay renders from PulseCallEngine's published state only - no local
// call logic lives here (single source of truth: the engine's machine).

/// Hosted by RootView (topmost ZStack layer) - mounts the overlay whenever
/// the engine is not idle. 3-d - no double-ring: while CallKit presents the
/// incoming call (PulseCallKitCoordinator), the in-app INCOMING ring stays
/// hidden; every other state (connecting/connected/ended, and the fallback
/// when CallKit refuses the report) renders normally.
@MainActor
struct CallOverlayHostView: View {
    @ObservedObject var engine: PulseCallEngine
    @ObservedObject private var callKit = PulseCallKitCoordinator.shared
    private var motion = CallMotionPreferences()

    init(engine: PulseCallEngine) { self.engine = engine }

    private var suppressedIncoming: Bool {
        callKit.ownsIncomingPresentation && engine.state == .incomingRinging
    }

    var body: some View {
        ZStack {
            if engine.state != .idle, !suppressedIncoming {
                CallView(engine: engine)
                    .transition(motion.quiet ? .identity : .move(edge: .bottom).combined(with: .opacity))
                    .zIndex(10)
            }
        }
        .animation(motion.quiet ? nil : .easeInOut(duration: 0.24), value: engine.state != .idle && !suppressedIncoming)
    }
}

struct CallView: View {
    @ObservedObject var engine: PulseCallEngine
    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.dynamicTypeSize) private var textSize

    var body: some View {
        GeometryReader { frame in
            ZStack {
                CallBackdrop()

                // Keep the same independently mounted remote video surface.
                if engine.state == .connecting || engine.state == .connected {
                    RemoteVideoLayer(engine: engine)
                }

                if let peer = engine.activePeer {
                    ScrollView {
                        VStack(spacing: 13) {
                            Spacer(minLength: frame.size.height < 500 ? 12 : 26)
                            identityBlock(peer, size: frame.size.height < 500 || textSize.isAccessibilitySize ? 72 : 98)
                            if let error = engine.errorText {
                                errorCard(error)
                            } else if let summary = engine.summary {
                                summaryChip(summary)
                            }
                            Spacer(minLength: 10)
                            if engine.state == .connecting || engine.state == .connected {
                                // PiP has a measured slot above the controls, never their hit area.
                                LocalVideoPipLayer(engine: engine, inline: true)
                            }
                            connectedControls
                        }
                        .frame(maxWidth: 560)
                        .padding(.horizontal, 14)
                        .padding(.vertical, 14)
                        .frame(maxWidth: .infinity)
                    }
                    .safeAreaInset(edge: .bottom, spacing: 0) {
                        if engine.errorText == nil && engine.state != .idle {
                            terminalControls
                                .padding(.horizontal, 14)
                                .padding(.vertical, 8)
                                .frame(maxWidth: .infinity)
                        }
                    }
                } else {
                    ProgressView().tint(.white)
                }
            }
        }
        .environment(\.colorScheme, .dark)
    }

    private var callCardMaterial: Color {
        season == .glass ? PulseSoftSurface.panel : PulseTheme.emberChrome
    }

    // identity + status

    private func identityBlock(_ peer: CallPeer, size: CGFloat) -> some View {
        VStack(spacing: 14) {
            AvatarHalo(ring: engine.state == .outgoingRinging || engine.state == .incomingRinging) {
                PulseAvatar(
                    name: peer.name,
                    color: PulseTheme.color(named: peer.color),
                    photoPath: peer.avatar,
                    online: false,
                    size: size, subject: peer.id,
                )
            }
            Text(peer.name)
                .font(.title2.weight(.semibold))
                .foregroundStyle(.white)
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
                .accessibilityAddTraits(.isHeader)
            Text(statusLine)
                .font(.footnote.weight(.medium))
                .foregroundStyle(Color.white.opacity(0.86))
                .multilineTextAlignment(.center)
                .monospacedDigit()
        }
        .padding(9)
        .background(Color.black.opacity(0.64), in: RoundedRectangle(cornerRadius: 20))
    }

    private var statusLine: String {
        switch engine.state {
        case .incomingRinging:
            return engine.activePeer != nil && isVideoKind ? "Incoming video call" : "Incoming voice call"
        case .outgoingRinging:
            return isVideoKind ? "Video call…" : "Calling…"
        case .connecting:
            return "Connecting…"
        case .connected:
            return CallFormat.duration(engine.durationSec)
        case .ended(let end):
            if let summary = engine.summary { return summary }
            return end.outcome == .completed
                ? "Call ended · \(CallFormat.duration(end.durationSec))"
                : "Call ended"
        case .idle:
            return ""
        }
    }

    /// Web parity: the status line says what the WIRE carried - an incoming
    /// 'video' offer rings as "Incoming video call". Wave R1-W2D: the answer
    /// now carries a REAL camera track (audio-only fallback stays honest).
    private var isVideoKind: Bool { engine.activeKind == .video }

    private func errorCard(_ text: String) -> some View {
        VStack(spacing: 12) {
            Image(systemName: "mic.slash.fill")
                .font(.system(size: 20, weight: .medium))
                .foregroundStyle(PulseTheme.rose500)
                .frame(width: 40, height: 40)
                .background(Circle().fill(PulseTheme.rose500.opacity(0.16)))
            Text(text)
                .font(.footnote.weight(.semibold))
                .foregroundStyle(.white.opacity(0.9))
                .multilineTextAlignment(.center)
            Button {
                engine.dismissError()
            } label: {
                Text("Close")
                    .font(.footnote.weight(.bold))
                    .foregroundStyle(CallActionButton.Tone.accept.ink)
                    .frame(maxWidth: .infinity, minHeight: 44)
                    .background(CallActionButton.Tone.accept.solidFill, in: RoundedRectangle(cornerRadius: 14))
            }
            .buttonStyle(CallPressStyle())
        }
        .padding(18)
        .background(
            RoundedRectangle(cornerRadius: 24, style: .continuous)
                .fill(callCardMaterial)
                .overlay(RoundedRectangle(cornerRadius: 24, style: .continuous).strokeBorder(Color.white.opacity(0.08)))
        )
        .frame(maxWidth: 320)
        .padding(.top, 22)
    }

    private func summaryChip(_ text: String) -> some View {
        HStack(spacing: 10) {
            Image(systemName: text.hasPrefix("Call ended") ? "phone.down.fill" : "phone.badge.xmark")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(text.hasPrefix("Call ended") ? PulseTheme.emerald500 : PulseTheme.rose500)
            Text(text)
                .font(.footnote.weight(.semibold))
                .foregroundStyle(.white.opacity(0.92))
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .background(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .fill(callCardMaterial)
        )
        .padding(.top, 22)
    }

    // Terminal actions are outside the scrolling identity/media/utility layer.
    @ViewBuilder private var terminalControls: some View {
        switch engine.state {
        case .incomingRinging:
            AdaptiveCallBar {
                CallActionButton(label: "Decline", spokenLabel: "Decline call",
                                 icon: "phone.down.fill", tone: .danger, size: 64) {
                    engine.declineIncoming()
                }
                CallActionButton(label: "Accept", spokenLabel: "Accept call",
                                 icon: "phone.fill", tone: .accept, size: 64) {
                    engine.acceptIncoming()
                }
            }
        case .outgoingRinging:
            CallActionButton(label: "Cancel call", icon: "phone.down.fill", tone: .danger, size: 64) {
                engine.endCall()
            }
        case .connecting, .connected:
            CallActionButton(label: "End call", icon: "phone.down.fill", tone: .danger, size: 64) {
                engine.endCall()
            }
        case .ended, .idle:
            EmptyView()
        }
    }

    @ViewBuilder private var connectedControls: some View {
        if engine.errorText == nil {
            if engine.state == .connecting {
                ProgressView().tint(.white)
            } else if engine.state == .connected {
                AdaptiveCallBar {
                    CallActionButton(
                        label: engine.micEnabled ? "Mute" : "Unmute",
                        spokenLabel: engine.micEnabled ? "Mute microphone" : "Unmute microphone",
                        icon: engine.micEnabled ? "mic.fill" : "mic.slash.fill",
                        tone: engine.micEnabled ? .neutral : .dangerSoft,
                        size: 56
                    ) { engine.toggleMute() }
                    CallRouteButton(route: engine.audioRoute) { engine.toggleSpeaker() }
                    if engine.videoCaptureActive {
                        CallActionButton(
                            label: engine.cameraEnabled ? "Camera off" : "Camera on",
                            spokenLabel: engine.cameraEnabled ? "Turn camera off" : "Turn camera on",
                            icon: engine.cameraEnabled ? "video.fill" : "video.slash.fill",
                            tone: engine.cameraEnabled ? .neutral : .dangerSoft,
                            size: 56
                        ) { engine.toggleCamera() }
                        CallActionButton(label: "Switch camera", icon: "arrow.triangle.2.circlepath.camera.fill",
                                         tone: .neutral, size: 56) {
                            engine.flipCamera()
                        }
                    }
                }
            }
        }
    }
}

// Visual-only primitives; call state, signaling and permission handlers stay in their owners.

struct CallBackdrop: View {
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    var body: some View {
        Group {
            if theme.seasonalAppearance != nil && theme != .glass {
                PulseSeasonalBackdrop(dark: true)
            } else if raised || contrast == .increased {
                PulseSoftSurface.floor
            } else {
                LinearGradient(colors: [PulseSoftSurface.shellTop, PulseSoftSurface.floor],
                               startPoint: .top, endPoint: .bottom)
            }
        }
        .background(Color.black)
        .ignoresSafeArea()
        .accessibilityHidden(true)
    }
}

struct AdaptiveCallBar<Content: View>: View {
    @Environment(\.dynamicTypeSize) private var textSize
    @ViewBuilder let content: Content

    var body: some View {
        ViewThatFits(in: .horizontal) {
            HStack(alignment: .top, spacing: 12) { content }
                .fixedSize(horizontal: true, vertical: false)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: textSize.isAccessibilitySize ? 112 : 78), spacing: 8)],
                      alignment: .center, spacing: 8) { content }
        }
        .padding(.horizontal, 8)
        .frame(maxWidth: .infinity)
    }
}



/// Lifecycle and both motion preferences apply to chrome only, never to ringing, audio or CallKit.
struct CallMotionPreferences: DynamicProperty {
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemStill
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.pulseRaisedContrast) private var raised
    @AppStorage(PulsePrefs.reducedMotionKey) private var appStill = false

    init() {}

    var quiet: Bool { phase != .active || systemStill || appStill || intensity == .still }
    var animatesRings: Bool { !quiet && intensity == .standard && !raised && contrast != .increased }
}

/// One view-owned clock. Removing a ring or entering the background removes the timeline;
/// neither the double halo nor the compact banner starts an asynchronous task.
struct CallRingingMarks: View {
    enum Format { case avatar, badge }
    let format: Format
    private var motion = CallMotionPreferences()
    @State private var started = Date()

    init(format: Format) { self.format = format }

    var body: some View {
        Group {
            if motion.animatesRings {
                TimelineView(.animation(minimumInterval: 1.0 / 20)) { clock in
                    let elapsed = max(0, clock.date.timeIntervalSince(started))
                    ZStack {
                        mark(elapsed, delay: 0, extent: format == .avatar ? 0.32 : 0.38)
                        if format == .avatar { mark(elapsed, delay: 0.60, extent: 0.53) }
                    }
                }.onAppear { started = Date() }
            } else {
                Circle().strokeBorder(PulseTheme.emerald500.opacity(0.55), lineWidth: 1.5)
                    .scaleEffect(1.08)
            }
        }
        .accessibilityHidden(true)
        .allowsHitTesting(false)
    }

    private func mark(_ elapsed: Double, delay: Double, extent: CGFloat) -> some View {
        let progress = max(0, elapsed - delay).truncatingRemainder(dividingBy: 2.3) / 2.3
        return Circle()
            .strokeBorder(PulseTheme.emerald500, lineWidth: format == .avatar ? 1.5 : 1)
            .scaleEffect(1 + extent * CGFloat(progress))
            .opacity(elapsed < delay ? 0 : 0.56 * (1 - progress))
    }
}

private struct AvatarHalo<Content: View>: View {
    let ring: Bool
    @ViewBuilder let content: Content

    var body: some View {
        content.background {
            if ring { CallRingingMarks(format: .avatar) }
        }
    }
}

/// Round glass action button (web CallButton parity). Internal since 3-d -
/// the GroupCallView footer reuses the exact same control grammar.
struct CallRouteButton: View {
    let route: PulseCallRoute
    var size: CGFloat = 56
    let onToggle: () -> Void

    var body: some View {
        CallActionButton(label: route.output.rawValue, spokenLabel: route.accessibilityLabel,
                         icon: route.output.icon, tone: route.output == .speaker ? .selected : .neutral,
                         size: size, action: onToggle)
            .disabled(!route.canToggleSpeaker)
    }
}

struct CallActionButton: View {
    enum Tone {
        case neutral, selected, danger, dangerSoft, accept

        var solidFill: Color {
            switch self {
            case .neutral: return Color(red: 0.23, green: 0.20, blue: 0.23)
            case .selected: return Color(red: 0.94, green: 0.75, blue: 0.66)
            case .danger: return Color(red: 0.62, green: 0.15, blue: 0.23)
            case .dangerSoft: return Color(red: 0.36, green: 0.23, blue: 0.29)
            case .accept: return Color(red: 0.60, green: 0.84, blue: 0.70)
            }
        }

        var ink: Color {
            switch self {
            case .selected: return Color(red: 0.16, green: 0.09, blue: 0.09)
            case .accept: return Color(red: 0.07, green: 0.19, blue: 0.13)
            default: return .white
            }
        }
    }

    let label: String
    var spokenLabel: String? = nil
    let icon: String
    let tone: Tone
    let size: CGFloat
    let action: () -> Void
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.isEnabled) private var enabled

    var body: some View {
        let diameter = min(max(size, 48), 64)
        let themed = botanicalTheme != .glass && botanicalTheme.seasonalAppearance != nil
        let fill: Color = {
            if themed && tone == .neutral { return PulseTheme.emberChrome }
            if themed && tone == .selected {
                return PulseUiTheme.tokens(for: botanicalTheme, dark: true).accent.color
            }
            return tone.solidFill
        }()
        Button {
            PulseHaptics.tap()
            action()
        } label: {
            VStack(spacing: 4) {
                Image(systemName: icon)
                    .font(.system(size: diameter * 0.36, weight: .medium))
                    .foregroundStyle(tone.ink)
                    .frame(width: diameter, height: diameter)
                    .background(fill, in: Circle())
                    .overlay {
                        if raised || contrast == .increased {
                            Circle().strokeBorder(tone.ink.opacity(0.72), lineWidth: 1.5)
                                .allowsHitTesting(false)
                        }
                    }
                    .accessibilityHidden(true)
                Text(label)
                    .font(.caption.weight(tone == .danger || tone == .accept ? .semibold : .medium))
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
                    .foregroundStyle(Color.white.opacity(enabled ? 1 : 0.72))
                    .padding(.horizontal, 5)
                    .padding(.vertical, 3)
                    .background(Color.black.opacity(0.70), in: RoundedRectangle(cornerRadius: 8))
            }
            .frame(minWidth: 48, minHeight: 48)
            .contentShape(Rectangle())
        }
        .buttonStyle(CallPressStyle())
        .accessibilityLabel(spokenLabel ?? label)
        .accessibilityAddTraits(tone == .selected ? [.isSelected] : [])
    }
}

/// A change in opacity provides press feedback without moving any hit targets.
struct CallPressStyle: ButtonStyle {
    private var motion = CallMotionPreferences()
    init() {}
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .opacity(configuration.isPressed ? 0.83 : 1)
            .animation(motion.quiet ? nil : .easeOut(duration: 0.12), value: configuration.isPressed)
    }
}
