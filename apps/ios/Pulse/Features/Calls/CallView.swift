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
    @Environment(\.colorScheme) private var scheme

    var body: some View {
        ZStack {
            // Ambient emerald wash - web overlay gradient parity.
            if PulseTheme.activeUiTheme.seasonalAppearance != nil {
                PulseSeasonalBackdrop().ignoresSafeArea()
            } else {
                LinearGradient(
                    colors: [Color.black, PulseTheme.zinc(925), Color.black],
                    startPoint: .top,
                    endPoint: .bottom,
                )
                .overlay(
                    RadialGradient(
                        colors: [PulseTheme.emerald.opacity(0.28), .clear],
                        center: .top,
                        startRadius: 40,
                        endRadius: 520,
                    )
                    .allowsHitTesting(false)
                )
                .ignoresSafeArea()
            }

            // Wave R1-W2D - REAL remote video full-bleed behind the UI
            // (renders only when the peer's m=video track actually arrives).
            if engine.state == .connecting || engine.state == .connected {
                RemoteVideoLayer(engine: engine)
            }

            if let peer = engine.activePeer {
                VStack(spacing: 0) {
                    Spacer(minLength: 0)
                    identityBlock(peer)
                    if let error = engine.errorText {
                        errorCard(error)
                    } else if let summary = engine.summary {
                        summaryChip(summary)
                    }
                    Spacer(minLength: 0)
                    controls
                }
                .padding(.horizontal, 24)
                .padding(.bottom, 26)
            } else {
                // No peer (defensive - engine always has one when not idle).
                ProgressView().tint(.white)
            }

            // Wave R1-W2D - local camera PiP (web bottom-28 trailing parity).
            if engine.state == .connecting || engine.state == .connected {
                LocalVideoPipLayer(engine: engine)
            }
        }
        .environment(\.colorScheme, season.seasonalAppearance != nil ? .dark : scheme)
    }

    private var callCardMaterial: AnyShapeStyle {
        if PulseTheme.activeUiTheme.seasonalAppearance != nil {
            return AnyShapeStyle(PulseTheme.emberChrome.opacity(0.94))
        }
        return AnyShapeStyle(Material.ultraThinMaterial)
    }

    // identity + status

    private func identityBlock(_ peer: CallPeer) -> some View {
        VStack(spacing: 14) {
            AvatarHalo(ring: engine.state == .outgoingRinging || engine.state == .incomingRinging) {
                PulseAvatar(
                    name: peer.name,
                    color: PulseTheme.color(named: peer.color),
                    photoURL: PulseTheme.photoURL(peer.avatar),
                    online: false,
                    size: 112,
                )
            }
            Text(peer.name)
                .font(.system(size: 26, weight: .bold, design: .rounded))
                .foregroundStyle(.white)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
            Text(statusLine)
                .font(.footnote.weight(.medium))
                .foregroundStyle(engine.state == .incomingRinging ? PulseTheme.emerald500 : Color(white: 0.72))
                .monospacedDigit()
        }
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
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity, minHeight: 40)
                    .background(Capsule().fill(PulseTheme.emerald))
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
                .lineLimit(1)
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .background(
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .fill(callCardMaterial)
        )
        .padding(.top, 22)
    }

    // controls

    @ViewBuilder
    private var controls: some View {
        if engine.errorText != nil {
            EmptyView()
        } else {
            switch engine.state {
            case .incomingRinging:
                HStack(spacing: 56) {
                    CallActionButton(
                        label: "Decline",
                        icon: "phone.down.fill",
                        tone: .danger,
                        size: 72,
                    ) {
                        engine.declineIncoming()
                    }
                    CallActionButton(
                        label: "Accept",
                        icon: "phone.fill",
                        tone: .accept,
                        size: 72,
                    ) {
                        engine.acceptIncoming()
                    }
                }
            case .outgoingRinging:
                CallActionButton(label: "Cancel", icon: "phone.down.fill", tone: .danger, size: 72) {
                    engine.endCall()
                }
            case .connecting:
                VStack(spacing: 14) {
                    ProgressView().tint(.white)
                    CallActionButton(label: "End", icon: "phone.down.fill", tone: .danger, size: 64) {
                        engine.endCall()
                    }
                }
            case .connected:
                VStack(spacing: 14) {
                    // Wave R1-W2D - video controls ONLY when a camera is
                    // REALLY attached (audio-only fallback keeps the voice UI).
                    if engine.videoCaptureActive {
                        HStack(spacing: 26) {
                            CallActionButton(
                                label: engine.cameraEnabled ? "Camera" : "Camera off",
                                icon: engine.cameraEnabled ? "video.fill" : "video.slash.fill",
                                tone: engine.cameraEnabled ? .neutral : .dangerSoft,
                                size: 60,
                            ) {
                                engine.toggleCamera()
                            }
                            CallActionButton(
                                label: "Flip",
                                icon: "arrow.triangle.2.circlepath.camera.fill",
                                tone: .neutral,
                                size: 60,
                            ) {
                                engine.flipCamera()
                            }
                        }
                    }
                    HStack(spacing: 26) {
                        CallActionButton(
                            label: engine.micEnabled ? "Mute" : "Unmute",
                            icon: engine.micEnabled ? "mic.fill" : "mic.slash.fill",
                            tone: engine.micEnabled ? .neutral : .dangerSoft,
                            size: 60,
                        ) {
                            engine.toggleMute()
                        }
                        CallRouteButton(route:engine.audioRoute) { engine.toggleSpeaker() }
                        CallActionButton(label: "End", icon: "phone.down.fill", tone: .danger, size: 72) {
                            engine.endCall()
                        }
                    }
                }
            case .ended:
                EmptyView()
            case .idle:
                EmptyView()
            }
        }
    }
}

// primitives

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
    let route:PulseCallRoute
    var size:CGFloat=60
    let onToggle:()->Void
    var body:some View{
        CallActionButton(label:route.output.rawValue,icon:route.output.icon,
            tone:route.output == .speaker ? .selected : .neutral,size:size,action:onToggle)
            .disabled(!route.canToggleSpeaker)
            .accessibilityLabel(route.accessibilityLabel)
    }
}

struct CallActionButton: View {
    enum Tone {
        case neutral
        case selected
        case danger
        case dangerSoft
        case accept
    }

    let label: String
    let icon: String
    let tone: Tone
    let size: CGFloat
    let action: () -> Void
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { PulseSeasonControl.color(.action, for: botanicalTheme) ?? .white }

    var body: some View {
        VStack(spacing: 8) {
            Button {
                PulseHaptics.tap()
                action()
            } label: {
                Image(systemName: icon)
                    .font(.system(size: size * 0.38, weight: .semibold))
                    .foregroundStyle(foreground)
                    .frame(width: size, height: size)
                    .background(Circle().fill(fill))
                    .overlay(Circle().strokeBorder(border, lineWidth: 1))
                    .shadow(color: shadowColor, radius: 12, y: 6)
            }
            .buttonStyle(CallPressStyle())
            .accessibilityLabel(label)
            .accessibilityAddTraits(tone == .selected ? .isSelected : [])
            Text(label)
                .font(.caption2.weight(.medium))
                .foregroundStyle(Color(white: 0.65))
        }
    }

    private var foreground: Color {
        tone == .selected ? Color(red: 0.15, green: 0.10, blue: 0.08) : .white
    }

    private var fill: Color {
        switch tone {
        case .neutral: return seasonal ? PulseTheme.emberChrome.opacity(0.86) : Color.white.opacity(0.14)
        case .selected: return accent
        case .danger: return PulseTheme.rose500.opacity(0.92)
        case .dangerSoft: return PulseTheme.rose500.opacity(0.30)
        case .accept: return PulseTheme.emerald.opacity(0.92)
        }
    }

    private var border: Color {
        switch tone {
        case .neutral: return seasonal ? accent.opacity(0.26) : Color.white.opacity(0.16)
        case .selected: return accent.opacity(0.58)
        case .danger: return PulseTheme.rose500.opacity(0.4)
        case .dangerSoft: return PulseTheme.rose500.opacity(0.4)
        case .accept: return PulseTheme.emerald500.opacity(0.4)
        }
    }

    private var shadowColor: Color {
        switch tone {
        case .danger: return PulseTheme.rose500.opacity(0.45)
        case .accept: return PulseTheme.emerald500.opacity(0.5)
        default: return .black.opacity(0.3)
        }
    }
}

/// Call-button press feedback (scale 0.9 spring, web whileTap parity).
struct CallPressStyle: ButtonStyle {
    private var motion = CallMotionPreferences()
    init() {}
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(!motion.quiet && configuration.isPressed ? 0.9 : 1)
            .opacity(motion.quiet && configuration.isPressed ? 0.82 : 1)
            // Section 15 reduced-motion: press state still applies, the bounce does not.
            .animation(motion.quiet ? nil : .spring(response: 0.25, dampingFraction: 0.6), value: configuration.isPressed)
    }
}
