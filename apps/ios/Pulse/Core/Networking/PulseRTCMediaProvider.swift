import Foundation
import AVFoundation
import Network
import UIKit
import WebRTC

// Pulse - Wave 3 REAL WebRTC media provider (stasel/WebRTC binary
// distribution, SPM product "WebRTC").
//
// Wave R1-W2D - REAL video: a kind 'video' offer (checked on the WIRE kind
// AND the offer SDP's m=video line) is answered WITH a real camera track
// (RTCCameraVideoCapturer, front camera default) instead of audio-only
// (defect D21 fixed). No usable camera / denied permission ⇒ the audio-only
// fallback keeps the call alive (web call-overlay.tsx parity). The capture
// pipeline itself is a HARDWARE gate (Wave 3-HW stays OPEN).
//
// Audio-only media path (kind 'voice' fully implemented):
//
// Actor-isolation map (kept boring on purpose - no local compile):
//   • PulseCallMediaProviding is @MainActor (engine + provider both live on
//     the main actor).
//   • PulseCallPeerConnecting / PulseCallPeerDelegate are PLAIN protocols -
//     the RTCPeerConnection adapter is a nonisolated NSObject (its Obj-C
//     delegate callbacks fire on WebRTC threads), so actor-qualifying the
//     protocol would poison the conformance.
//   • Every WebRTC callback is converted to plain values FIRST, then hops
//     to the main actor via Task { @MainActor in ... } before touching the
//     delegate (which the engine owns).

/// One-time SSL bootstrap (process-wide, idempotent).
enum PulseRTCBootstrap {
    static let initialize: Void = {
        _ = RTCInitializeSSL()
    }()
}

/// ICE/PC state as the engine's state machine understands it (plain values -
/// safe to carry across actor boundaries).
public enum PulseCallConnectionState: Equatable, Sendable {
    case connecting
    case connected
    case disconnected
    case failed
    case closed
}

/// Delegate the peer adapter notifies (always invoked ON the main actor).
public protocol PulseCallPeerDelegate: AnyObject {
    /// Trickle ICE - one local candidate per callback (plain values only).
    func peerDidProduceLocalCandidate(candidate: String, sdpMid: String?, sdpMLineIndex: Int32?)
    /// ICE connection state mapping (see PulseRTCPeerAdapter.mapIceState).
    func peerConnectionStateDidChange(_ state: PulseCallConnectionState)
    /// Remote video track arrived over the negotiated m=video line
    /// (default no-op - only the call engine cares).
    func peerDidReceiveRemoteVideoTrack(_ track: RTCVideoTrack)
}

public extension PulseCallPeerDelegate {
    func peerDidReceiveRemoteVideoTrack(_ track: RTCVideoTrack) {}
}

/// The engine's view of one live peer connection (fake-able in tests).
public protocol PulseCallPeerConnecting: AnyObject {
    func createOffer() async throws -> String
    func createAnswer() async throws -> String
    func setLocalDescription(sdp: String) async throws
    func setRemoteDescription(sdp: String, type: String) async throws
    func addRemoteCandidate(candidate: String, sdpMid: String?, sdpMLineIndex: Int32?) async throws
    /// Mute = audio track enabled toggle (web parity: track.enabled).
    @MainActor func enableVoiceQuality(withinBudget: @escaping @MainActor () -> Bool)
    func setAudioEnabled(_ enabled: Bool)
    func applyAudioEnabled(_ enabled:Bool)->Bool
    /// Wave R1-W2D - REAL camera path. Creates + attaches a front-camera
    /// RTCCameraVideoCapturer track (1280×720@30 preferred) BEFORE the SDP
    /// dance. Returns false when no usable camera exists → audio-only.
    func enableLocalVideoCapture() -> Bool
    @MainActor func enableLocalVideoCapture(quality: PulseVideoQualityLease?) -> Bool
    /// Camera (video) toggle - RTCVideoTrack.isEnabled flip (web parity).
    func setVideoEnabled(_ enabled: Bool)
    /// Front ⇄ back camera flip.
    func switchCamera()
    /// The local camera track once capture is live (nil = audio-only).
    func localVideoTrack() -> RTCVideoTrack?
    /// The remote video track once it arrives (nil = not yet / audio-only).
    func remoteVideoTrack() -> RTCVideoTrack?
    func close()
}

public extension PulseCallPeerConnecting {
    func applyAudioEnabled(_ enabled:Bool)->Bool { false }
    @MainActor func enableVoiceQuality(withinBudget: @escaping @MainActor () -> Bool) {}
    @MainActor func enableLocalVideoCapture(quality: PulseVideoQualityLease?) -> Bool { enableLocalVideoCapture() }
}

/// The engine's view of the media layer: mic/camera permission + peer
/// connection factory (fake-able in tests). The AVAudioSession lifecycle
/// lives in PulseCallAudioSession (engine-owned, MainActor → MainActor).
@MainActor
public protocol PulseCallMediaProviding: AnyObject {
    func prepareVideoQuality() async -> PulseVideoQualityLease?
    func requestMicPermission() async -> Bool
    /// Wave R1-W2D - camera permission (requests when .notDetermined).
    func requestCameraPermission() async -> Bool
    /// Sync capability probe: camera authorized AND ≥1 capture device.
    func canCaptureVideo() -> Bool
    /// Peer connection with the local mic track attached (video rides its
    /// own m-line once enableLocalVideoCapture() runs on the connection).
    func makePeerConnection(delegate: (any PulseCallPeerDelegate)?) -> (any PulseCallPeerConnecting)?
}

public extension PulseCallMediaProviding {
    func prepareVideoQuality() async -> PulseVideoQualityLease? { nil }
}

// 3-d - GROUP mesh media surface

/// One mesh peer connection: the 1:1 surface (PulseCallPeerConnecting)
/// PLUS the ability to attach the ONE shared local track. The mesh engine
/// attaches the same acquired track to every peer connection (web parity:
/// one local MediaStream feeding all RTCPeerConnections -
/// group-call-overlay.tsx ensurePeerConnection :239-240).
public protocol PulseGroupCallPeerConnecting: PulseCallPeerConnecting {
    /// Attach one SHARED local track to this peer connection. The same
    /// RTCAudioTrack/RTCVideoTrack instance may be attached to every mesh
    /// peer - one acquisition, N connections (track-level enabled flips
    /// then affect all peers at once, exactly like the web stream).
    @MainActor func attachSharedTrack(_ track: RTCMediaStreamTrack, streamId: String)
}

/// The GROUP engine's media layer (fake-able in tests): bare peer
/// connections with NO local tracks + the ONE shared mic/camera acquisition.
@MainActor
public protocol PulseGroupCallMediaProviding: AnyObject {
    func prepareGroupVideoQuality() async -> PulseVideoQualityLease?
    func requestMicPermission() async -> Bool
    func requestCameraPermission() async -> Bool
    /// Sync capability probe: camera authorized AND ≥1 capture device.
    func canCaptureVideo() -> Bool
    /// A peer connection with NO local tracks - the engine attaches the
    /// shared tracks itself (attachSharedTrack) BEFORE the SDP dance.
    func makeMeshPeerConnection(delegate: (any PulseCallPeerDelegate)?) -> (any PulseGroupCallPeerConnecting)?
    /// The ONE shared mic track (lazily created once per acquisition).
    func makeSharedAudioTrack() -> RTCAudioTrack?
    /// Start the ONE shared camera capturer (front camera default). nil =
    /// no usable camera (web camera-unavailable degrade path).
    func startSharedVideoCapture() -> RTCVideoTrack?
    func startSharedVideoCapture(quality: PulseVideoQualityLease?, withinBudget: @escaping @MainActor () -> Bool) -> RTCVideoTrack?
    func refreshMeshVideoBudget()
    /// Stops + releases the shared camera (call teardown).
    func stopSharedVideoCapture()
    /// Track-level toggles - one flip feeds every mesh peer (web
    /// track.enabled parity on the single local stream).
    func setSharedAudioEnabled(_ enabled: Bool)
    func setSharedVideoEnabled(_ enabled: Bool)
    /// Front ⇄ back camera flip on the shared capturer.
    func switchSharedCamera()
}

public extension PulseGroupCallMediaProviding {
    func prepareGroupVideoQuality() async -> PulseVideoQualityLease? { nil }
    func startSharedVideoCapture(quality: PulseVideoQualityLease?, withinBudget: @escaping @MainActor () -> Bool) -> RTCVideoTrack? {
        startSharedVideoCapture()
    }
    func refreshMeshVideoBudget() {}
}

// real provider

/// The real provider - the ONE WebRTC factory for the whole process. It
/// feeds BOTH engines (3-d): the 1:1 engine through PulseCallMediaProviding
/// and the mesh group engine through PulseGroupCallMediaProviding (the
/// shared-track methods below satisfy the latter).
@MainActor
public final class PulseRTCMediaProvider: PulseCallMediaProviding, PulseGroupCallMediaProviding {
    private let factory: RTCPeerConnectionFactory

    // 3-d - shared mesh media state (ONE acquisition, N peer connections)
    private var sharedAudio: RTCAudioTrack?
    private var sharedVideoSource: RTCVideoSource?
    private var sharedVideoCapturer: RTCCameraVideoCapturer?
    private var sharedVideo: RTCVideoTrack?
    private var sharedDevice: AVCaptureDevice?
    fileprivate let qualityGate = PulseCallVideoQualityGate()
    private var sharedQualityTask: Task<Void, Never>?
    private var sharedBoostActive = false
    private var groupBudget: (@MainActor () -> Bool)?
    private var sharedCaps: [PulseVideoBitrateCap] = []
    private var sharedLinks: [PulseVideoLinkObserver] = []

    func setVideoQualityClient(_ client: @escaping @MainActor () -> PulseAPIClient?) {
        qualityGate.client = client
    }

    public func prepareVideoQuality() async -> PulseVideoQualityLease? { await qualityGate.fetch() }
    public func prepareGroupVideoQuality() async -> PulseVideoQualityLease? { await qualityGate.fetch() }

    public init() {
        PulseRTCBootstrap.initialize
        factory = RTCPeerConnectionFactory(
            encoderFactory: RTCDefaultVideoEncoderFactory(),
            decoderFactory: RTCDefaultVideoDecoderFactory(),
        )
    }

    public func requestMicPermission() async -> Bool {
        await PulseCallAudioSession.shared.requestMicPermission()
    }

    /// Camera permission - requests on first use, honest about denial.
    public func requestCameraPermission() async -> Bool {
        switch AVCaptureDevice.authorizationStatus(for: .video) {
        case .authorized:
            return true
        case .notDetermined:
            return await AVCaptureDevice.requestAccess(for: .video)
        default:
            return false
        }
    }

    /// Sync probe: authorized AND at least one real capture device exists.
    public func canCaptureVideo() -> Bool {
        guard AVCaptureDevice.authorizationStatus(for: .video) == .authorized else { return false }
        return !RTCCameraVideoCapturer.captureDevices().isEmpty
    }

    var nativeIceServers:[PulseIceServer]?
    var nativeGroupRelayRequired = false

    public func makePeerConnection(delegate: (any PulseCallPeerDelegate)?) -> (any PulseCallPeerConnecting)? {
        let adapter = PulseRTCPeerAdapter(factory: factory, delegate: delegate, attachLocalAudio:true, iceOverride:nativeIceServers)
        adapter?.qualityGate = qualityGate
        return adapter
    }

    // 3-d - PulseGroupCallMediaProviding

    public func makeMeshPeerConnection(delegate: (any PulseCallPeerDelegate)?) -> (any PulseGroupCallPeerConnecting)? {
        // Bare adapter - NO internal audio track; the engine attaches the
        // shared tracks (web addTrack-at-creation parity).
        let ice = nativeIceServers
        if nativeGroupRelayRequired, ice?.isEmpty != false { return nil }
        let adapter = PulseRTCPeerAdapter(factory: factory, delegate: delegate, attachLocalAudio: false,
            iceOverride: ice, relayOnly: nativeGroupRelayRequired)
        adapter?.qualityGate = qualityGate
        adapter?.sharedVideoSender = { [weak self] sender, peer in self?.limitSharedVideoSender(sender, peer: peer) }
        return adapter
    }

    public func makeSharedAudioTrack() -> RTCAudioTrack? {
        if let sharedAudio { return sharedAudio }
        let source = factory.audioSource(with: RTCMediaConstraints(mandatoryConstraints: nil, optionalConstraints: nil))
        let track = factory.audioTrack(with: source, trackId: "pulse-gaudio0")
        sharedAudio = track
        return track
    }

    public func startSharedVideoCapture() -> RTCVideoTrack? {
        startSharedVideoCapture(quality: nil, withinBudget: { true })
    }

    public func startSharedVideoCapture(quality: PulseVideoQualityLease?, withinBudget: @escaping @MainActor () -> Bool) -> RTCVideoTrack? {
        if let sharedVideo { return sharedVideo }
        let devices = RTCCameraVideoCapturer.captureDevices()
        let device = devices.first(where: { $0.position == .front })
            ?? devices.first(where: { $0.position == .back })
            ?? devices.first
        guard let device else { return nil }
        let enhanced = quality.map { qualityGate.valid($0) && withinBudget() } == true
            ? PulseRTCVideoFormats.enhanced(for: device) : nil
        guard let format = enhanced ?? PulseRTCVideoFormats.best(for: device) else { return nil }
        let source = factory.videoSource()
        let capturer = RTCCameraVideoCapturer(delegate: source)
        let track = factory.videoTrack(with: source, trackId: "pulse-gvideo0")
        sharedDevice = device
        sharedVideoSource = source
        sharedVideoCapturer = capturer
        sharedVideo = track
        let fps = enhanced != nil ? 24 : PulseRTCVideoFormats.standardFPS(format)
        capturer.startCapture(with: device, format: format, fps: fps) { [weak self] error in
            if let error {
                NSLog("[gcall] shared startCapture failed: %@", error.localizedDescription)
                Task { @MainActor [weak self] in
                    guard let self, self.sharedVideoCapturer === capturer, self.sharedDevice === device else { return }
                    self.retireSharedBoost(restart: true)
                }
            }
        }
        if enhanced != nil, let quality {
            sharedBoostActive = true
            groupBudget = withinBudget
            sharedQualityTask = qualityGate.observe(quality, current: { [weak self] in
                self?.sharedVideoCapturer === capturer && self?.sharedBoostActive == true
            }, budget: { [weak self] in
                guard let self else { return false }
                return withinBudget() && !self.sharedLinks.contains { $0.congested && $0.peer?.connectionState != .closed }
            }, downshift: { [weak self] in self?.retireSharedBoost(restart: true) })
        }
        return track
    }

    public func stopSharedVideoCapture() {
        retireSharedBoost(restart: false)
        sharedVideoCapturer?.stopCapture()
        sharedVideoCapturer = nil
        sharedVideoSource = nil
        sharedVideo = nil
        sharedDevice = nil
    }

    public func setSharedAudioEnabled(_ enabled: Bool) {
        sharedAudio?.isEnabled = enabled
    }

    public func setSharedVideoEnabled(_ enabled: Bool) {
        sharedVideo?.isEnabled = enabled
    }

    public func switchSharedCamera() {
        // Same flip mechanism as the 1:1 adapter: stop, then re-start the
        // capturer on the opposite-position device.
        guard let capturer = sharedVideoCapturer else { return }
        let devices = RTCCameraVideoCapturer.captureDevices()
        let current = sharedDevice
        let next = devices.first(where: { $0.position == .front && current?.position != .front })
            ?? devices.first(where: { $0.position == .back && current?.position != .back })
        guard let device = next, let format = PulseRTCVideoFormats.best(for: device) else { return }
        retireSharedBoost(restart: false)
        sharedDevice = device
        capturer.stopCapture()
        let fps = max(1, min(Int(CallVideoConstants.targetFps), Int(PulseRTCVideoFormats.fpsCeiling(of: format))))
        capturer.startCapture(with: device, format: format, fps: fps) { error in
            if let error {
                NSLog("[gcall] shared camera flip failed: %@", error.localizedDescription)
            }
        }
    }

    public func refreshMeshVideoBudget() {
        if sharedBoostActive && groupBudget?() != true { retireSharedBoost(restart: true) }
    }

    private func limitSharedVideoSender(_ sender: RTCRtpSender, peer: RTCPeerConnection) {
        refreshMeshVideoBudget()
        guard sharedBoostActive else { return }
        sharedCaps.removeAll { $0.sender == nil }
        sharedLinks.removeAll {
            let dead = $0.peer == nil || $0.peer?.connectionState == .closed
            if dead { $0.stop() }
            return dead
        }
        sharedLinks.append(PulseVideoLinkObserver(peer))
        if let cap = PulseVideoBitrateCap(sender, maxBits: 1_600_000) { sharedCaps.append(cap) }
    }

    private func retireSharedBoost(restart: Bool) {
        guard sharedBoostActive else { return }
        sharedBoostActive = false
        sharedQualityTask?.cancel()
        sharedQualityTask = nil
        groupBudget = nil
        sharedCaps.forEach { $0.restore() }
        sharedCaps.removeAll()
        sharedLinks.forEach { $0.stop() }
        sharedLinks.removeAll()
        sharedVideoSource?.adaptOutputFormat(toWidth: 1280, height: 720, fps: 30)
        if restart, sharedVideo?.isEnabled == true, let capturer = sharedVideoCapturer,
           let device = sharedDevice, let format = PulseRTCVideoFormats.best(for: device) {
            capturer.stopCapture()
            capturer.startCapture(with: device, format: format, fps: PulseRTCVideoFormats.standardFPS(format)) { error in
                if let error { NSLog("[gcall] standard camera recovery failed: %@", error.localizedDescription) }
            }
        }
    }
}

// shared video-format selection (1:1 adapter + mesh provider)

/// Closest-to-target format + fps helpers extracted from the adapter so the
/// shared (mesh) capturer selects IDENTICAL formats (web ideal 1280×720@30).
enum PulseRTCVideoFormats {
    static func enhanced(for device: AVCaptureDevice) -> AVCaptureDevice.Format? {
        RTCCameraVideoCapturer.supportedFormats(for: device).first { format in
            let (width, height) = dimensions(format)
            return width == 1920 && height == 1080 &&
                format.videoSupportedFrameRateRanges.contains { $0.minFrameRate <= 24 && $0.maxFrameRate >= 24 }
        }
    }

    static func standardFPS(_ format: AVCaptureDevice.Format) -> Int {
        max(1, min(Int(CallVideoConstants.targetFps), Int(fpsCeiling(of: format))))
    }

    static func best(for device: AVCaptureDevice) -> AVCaptureDevice.Format? {
        let formats = RTCCameraVideoCapturer.supportedFormats(for: device)
        return formats.min { lhs, rhs in
            let (lw, lh) = dimensions(lhs)
            let (rw, rh) = dimensions(rhs)
            let dl = abs(lw - CallVideoConstants.targetWidth) + abs(lh - CallVideoConstants.targetHeight)
            let dr = abs(rw - CallVideoConstants.targetWidth) + abs(rh - CallVideoConstants.targetHeight)
            if dl != dr { return dl < dr }
            return abs(fpsCeiling(of: lhs) - Double(CallVideoConstants.targetFps))
                < abs(fpsCeiling(of: rhs) - Double(CallVideoConstants.targetFps))
        }
    }

    /// Highest frame rate the format supports (first range wins - all ranges
    /// of a live format share the ceiling in practice).
    static func fpsCeiling(of format: AVCaptureDevice.Format) -> Double {
        format.videoSupportedFrameRateRanges.first?.maxFrameRate ?? Double(CallVideoConstants.targetFps)
    }

    private static func dimensions(_ format: AVCaptureDevice.Format) -> (Int, Int) {
        // formatDescription is non-optional in the current SDK surface.
        let dims = CMVideoFormatDescriptionGetDimensions(format.formatDescription)
        return (Int(dims.width), Int(dims.height))
    }
}

// real peer adapter

/// Thread-safe weak delegate holder - WebRTC callbacks fire off-main; the
/// box is read there, the main-actor hop happens in the adapter methods.
final class PulseRTCDelegateBox: @unchecked Sendable {
    private let lock = NSLock()
    private weak var delegate: (any PulseCallPeerDelegate)?

    init(_ delegate: (any PulseCallPeerDelegate)?) {
        self.delegate = delegate
    }

    func current() -> (any PulseCallPeerDelegate)? {
        lock.lock()
        defer { lock.unlock() }
        return delegate
    }
}

enum PulseRTCError: Error {
    case sdpFailed
}

/// RTCPeerConnection adapter. Conformance methods are nonisolated by design:
/// they convert WebRTC objects into plain values FIRST, then hop to the main
/// actor before notifying the delegate. Candidate-generation implements BOTH
/// historical selector spellings (didGenerateIceCandidate: modern,
/// didGenerate: legacy) - whichever the pinned framework build declares, one
/// witness matches and neither can fail to compile (delegate members are
/// @optional Obj-C, extra methods are inert).
final class PulseRTCPeerAdapter: NSObject, RTCPeerConnectionDelegate, PulseCallPeerConnecting, PulseGroupCallPeerConnecting {
    private let pc: RTCPeerConnection
    private let factory: RTCPeerConnectionFactory
    private var audioTrack: RTCAudioTrack?
    private var voiceSender: RTCRtpSender?
    private var voiceTask: Task<Void,Never>?
    private var voiceBudget: (@MainActor () -> Bool)?
    private var voiceClosed = false
    private let box: PulseRTCDelegateBox

    // video handles (Wave R1-W2D - REAL camera path)
    private var videoSource: RTCVideoSource?
    private var videoCapturer: RTCCameraVideoCapturer?
    private var localVideo: RTCVideoTrack?
    private var remoteVideo: RTCVideoTrack?
    fileprivate weak var qualityGate: PulseCallVideoQualityGate?
    fileprivate var sharedVideoSender: (@MainActor (RTCRtpSender, RTCPeerConnection) -> Void)?
    private var directQualityTask: Task<Void, Never>?
    private var directCap: PulseVideoBitrateCap?
    private var directLink: PulseVideoLinkObserver?
    private var directBoostActive = false
    private var captureDevice: AVCaptureDevice?

    /// The device currently feeding the capturer (camera-flip bookkeeping;
    /// main-actor-confined call flow in practice).

    /// 1:1 call adapter - local mic track attached at creation (video rides
    /// enableLocalVideoCapture on the same connection). Delegates to the
    /// full initializer with the legacy attachLocalAudio: true behavior.
    convenience init?(factory: RTCPeerConnectionFactory, delegate: (any PulseCallPeerDelegate)?) {
        self.init(factory: factory, delegate: delegate, attachLocalAudio: true)
    }

    /// Full initializer. `attachLocalAudio: false` produces the BARE mesh
    /// adapter (3-d): no local tracks at construction - the group engine
    /// attaches the ONE shared audio/video track pair instead.
    init?(factory: RTCPeerConnectionFactory, delegate: (any PulseCallPeerDelegate)?, attachLocalAudio: Bool, iceOverride:[PulseIceServer]?=nil, relayOnly: Bool = false) {
        box = PulseRTCDelegateBox(delegate)
        self.factory = factory

        let config = RTCConfiguration()
        // ICE: deployment-manifest TURN override (Wave 3-HW) when adopted;
        // otherwise Web STUN parity (call-overlay.tsx STUN_SERVERS).
        if let iceOverride, !iceOverride.isEmpty {
            config.iceServers=iceOverride.map{RTCIceServer(urlStrings:$0.urls,username:$0.username ?? "",credential:$0.credential ?? "")}
        } else if let raw = PulseEndpoints.manifestIceJSON,
           let data = raw.data(using: .utf8),
           let parsed = try? JSONDecoder().decode([PulseIceServer].self, from: data),
           !parsed.isEmpty {
            config.iceServers = parsed.map { ice in
                RTCIceServer(
                    urlStrings: ice.urls,
                    username: ice.username ?? "",
                    credential: ice.credential ?? "",
                )
            }
        } else {
            config.iceServers = [
                RTCIceServer(urlStrings: ["stun:stun.l.google.com:19302", "stun:stun1.l.google.com:19302"]),
            ]
        }
        if relayOnly { config.iceTransportPolicy = .relay }
        config.sdpSemantics = .unifiedPlan

        let constraints = RTCMediaConstraints(mandatoryConstraints: nil, optionalConstraints: nil)
        guard let pc = factory.peerConnection(with: config, constraints: constraints, delegate: nil) else {
            return nil
        }
        self.pc = pc

        // Audio-only: one sendrecv audio transceiver carries the whole call
        // (the offer's m-line is sendrecv, so both sides both send + receive).
        // Mesh adapters (attachLocalAudio: false) skip this - the engine
        // attaches the shared track before the SDP dance.
        if attachLocalAudio {
            let source = factory.audioSource(with: RTCMediaConstraints(mandatoryConstraints: nil, optionalConstraints: nil))
            let track = factory.audioTrack(with: source, trackId: "pulse-audio0")
            voiceSender = pc.add(track, streamIds: ["pulse-stream0"])
            audioTrack = track
        }

        super.init()
        pc.delegate = self
    }

    // PulseCallPeerConnecting

    func createOffer() async throws -> String {
        let constraints = RTCMediaConstraints(mandatoryConstraints: nil, optionalConstraints: nil)
        return try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<String, Error>) in
            pc.offer(for: constraints) { sdp, error in
                if let sdp = sdp?.sdp {
                    continuation.resume(returning: sdp)
                } else {
                    continuation.resume(throwing: error ?? PulseRTCError.sdpFailed)
                }
            }
        }
    }

    func createAnswer() async throws -> String {
        let constraints = RTCMediaConstraints(mandatoryConstraints: nil, optionalConstraints: nil)
        return try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<String, Error>) in
            pc.answer(for: constraints) { sdp, error in
                if let sdp = sdp?.sdp {
                    continuation.resume(returning: sdp)
                } else {
                    continuation.resume(throwing: error ?? PulseRTCError.sdpFailed)
                }
            }
        }
    }

    func setLocalDescription(sdp: String) async throws {
        // The local type follows the negotiation role: no remote offer yet
        // (caller) → local offer; remote offer seen (callee) → local answer.
        let type: RTCSdpType = pc.remoteDescription?.type == .offer ? .answer : .offer
        let description = RTCSessionDescription(type: type, sdp: sdp)
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            pc.setLocalDescription(description) { error in
                if let error {
                    continuation.resume(throwing: error)
                } else {
                    continuation.resume()
                }
            }
        }
    }

    func setRemoteDescription(sdp: String, type: String) async throws {
        let sdpType: RTCSdpType = type == "answer" ? .answer : .offer
        let description = RTCSessionDescription(type: sdpType, sdp: sdp)
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            pc.setRemoteDescription(description) { error in
                if let error {
                    continuation.resume(throwing: error)
                } else {
                    continuation.resume()
                }
            }
        }
    }

    func addRemoteCandidate(candidate: String, sdpMid: String?, sdpMLineIndex: Int32?) async throws {
        // ObjC import order: sdp → sdpMLineIndex → sdpMid.
        let ice = RTCIceCandidate(
            sdp: candidate,
            sdpMLineIndex: Int32(sdpMLineIndex ?? 0),
            sdpMid: sdpMid,
        )
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            pc.add(ice) { error in
                if let error {
                    continuation.resume(throwing: error)
                } else {
                    continuation.resume()
                }
            }
        }
    }

    /// 3-d - mesh attach: ONE shared local track onto THIS peer connection
    /// (the same track instance can be attached to every mesh peer).
    @MainActor func attachSharedTrack(_ track: RTCMediaStreamTrack, streamId: String) {
        let sender = pc.add(track, streamIds: [streamId])
        if track is RTCVideoTrack, let sender { sharedVideoSender?(sender, pc) }
        if track is RTCAudioTrack { voiceSender = sender }
    }

    @MainActor func enableVoiceQuality(withinBudget: @escaping @MainActor () -> Bool) { voiceBudget = withinBudget }

    @MainActor private func beginVoiceQuality() {
        guard !voiceClosed, voiceTask == nil, pc.connectionState == .connected, let gate = qualityGate,
              let sender = voiceSender, let budget = voiceBudget, budget() else { return }
        voiceTask = PulseVoiceHeadroom.start(peer: pc, sender: sender, gate: gate, open: { [weak self] in
            self?.voiceClosed == false && self?.voiceSender === sender
        }, budget: budget)
    }

    func setAudioEnabled(_ enabled: Bool) {
        _ = applyAudioEnabled(enabled)
    }

    func applyAudioEnabled(_ enabled:Bool)->Bool {
        guard let audioTrack else{return false}
        audioTrack.isEnabled=enabled
        return audioTrack.isEnabled==enabled
    }

    // REAL camera path (Wave R1-W2D)

    /// Creates + attaches a REAL front-camera video track (back camera as
    /// fallback, any device last). MUST run BEFORE the SDP dance so the
    /// unified-plan transceiver associates with the peer's m=video line
    /// (web callee parity: getUserMedia BEFORE setRemoteDescription).
    /// Returns false when no usable camera exists - audio-only fallback.
    func enableLocalVideoCapture() -> Bool { startLocalVideo(format: nil, quality: nil) }

    @MainActor func enableLocalVideoCapture(quality: PulseVideoQualityLease?) -> Bool {
        guard let quality, let gate = qualityGate, gate.valid(quality), localVideo == nil else {
            return enableLocalVideoCapture()
        }
        let devices = RTCCameraVideoCapturer.captureDevices()
        let first = devices.first(where: { $0.position == .front })
            ?? devices.first(where: { $0.position == .back }) ?? devices.first
        guard let first, let format = PulseRTCVideoFormats.enhanced(for: first) else { return enableLocalVideoCapture() }
        let attached = startLocalVideo(format: format, quality: quality)
        if attached, let capturer = videoCapturer {
            let link = PulseVideoLinkObserver(pc)
            directLink = link
            directQualityTask = gate.observe(quality, current: { [weak self] in
                self?.videoCapturer === capturer && self?.directBoostActive == true
            }, budget: { !link.congested }, downshift: { [weak self] in self?.retireDirectBoost(restart: true) })
        }
        return attached
    }

    private func startLocalVideo(format enhancedFormat: AVCaptureDevice.Format?, quality: PulseVideoQualityLease?) -> Bool {
        if localVideo != nil { return true }
        let devices = RTCCameraVideoCapturer.captureDevices()
        let device = devices.first(where: { $0.position == .front })
            ?? devices.first(where: { $0.position == .back })
            ?? devices.first
        guard let device else { return false }
        captureDevice = device
        guard let format = enhancedFormat ?? Self.bestVideoFormat(for: device) else { return false }
        let source = factory.videoSource()
        let capturer = RTCCameraVideoCapturer(delegate: source)
        let track = factory.videoTrack(with: source, trackId: "pulse-video0")
        guard let sender = pc.add(track, streamIds: ["pulse-stream0"]) else { return false }
        if quality != nil, enhancedFormat != nil {
            directBoostActive = true
            directCap = PulseVideoBitrateCap(sender, maxBits: 2_500_000)
        }
        localVideo = track
        videoSource = source
        videoCapturer = capturer
        // 30fps ceiling - the web profile is 1280×720 ideal; the chosen
        // format's own frame-rate range is respected when lower.
        // NOTE: RTCCameraVideoCapturer.startCapture takes (device, format, fps)
        // - fps as Int (stasel/WebRTC 125 ObjC bridge).
        let fps = enhancedFormat != nil ? 24 : PulseRTCVideoFormats.standardFPS(format)
        capturer.startCapture(with: device, format: format, fps: fps) { [weak self] error in
            if let error {
                NSLog("[call] startCapture failed: %@", error.localizedDescription)
                Task { @MainActor [weak self] in
                    guard let self, self.videoCapturer === capturer, self.captureDevice === device else { return }
                    self.retireDirectBoost(restart: true)
                }
            }
        }
        return true
    }

    func setVideoEnabled(_ enabled: Bool) {
        localVideo?.isEnabled = enabled
    }

    func switchCamera() {
        // RTCCameraVideoCapturer has no switchCamera in this build - flip =
        // stop, then re-start on the opposite-position device (same pipeline).
        guard let capturer = videoCapturer else { return }
        let devices = RTCCameraVideoCapturer.captureDevices()
        let current = captureDevice
        let next = devices.first(where: { $0.position == .front && current?.position != .front })
            ?? devices.first(where: { $0.position == .back && current?.position != .back })
        guard let device = next, let format = Self.bestVideoFormat(for: device) else { return }
        retireDirectBoost(restart: false)
        captureDevice = device
        capturer.stopCapture()
        let fps = max(1, min(Int(CallVideoConstants.targetFps), Int(Self.fpsCeiling(of: format))))
        capturer.startCapture(with: device, format: format, fps: fps) { error in
            if let error {
                NSLog("[call] camera flip failed: %@", error.localizedDescription)
            }
        }
    }

    func localVideoTrack() -> RTCVideoTrack? {
        localVideo
    }

    func remoteVideoTrack() -> RTCVideoTrack? {
        remoteVideo
    }

    /// Closest-to-target format (web ideal 1280×720), then closest fps (30).
    /// Delegates to the shared PulseRTCVideoFormats helpers (the mesh
    /// capturer selects identical formats).
    private static func bestVideoFormat(for device: AVCaptureDevice) -> AVCaptureDevice.Format? {
        PulseRTCVideoFormats.best(for: device)
    }

    private static func fpsCeiling(of format: AVCaptureDevice.Format) -> Double {
        PulseRTCVideoFormats.fpsCeiling(of: format)
    }

    private func retireDirectBoost(restart: Bool) {
        guard directBoostActive else { return }
        directBoostActive = false
        directQualityTask?.cancel()
        directQualityTask = nil
        directCap?.restore()
        directCap = nil
        directLink?.stop()
        directLink = nil
        videoSource?.adaptOutputFormat(toWidth: 1280, height: 720, fps: 30)
        if restart, localVideo?.isEnabled == true, let capturer = videoCapturer,
           let device = captureDevice, let format = PulseRTCVideoFormats.best(for: device) {
            capturer.stopCapture()
            capturer.startCapture(with: device, format: format, fps: PulseRTCVideoFormats.standardFPS(format)) { error in
                if let error { NSLog("[call] standard camera recovery failed: %@", error.localizedDescription) }
            }
        }
    }

    func close() {
        voiceClosed = true
        voiceTask?.cancel()
        voiceTask = nil
        voiceSender = nil
        voiceBudget = nil
        retireDirectBoost(restart: false)
        captureDevice = nil
        pc.delegate = nil
        // Stop the camera BEFORE the pc (capture thread must outlive nothing).
        if let capturer = videoCapturer {
            capturer.stopCapture()
        }
        videoCapturer = nil
        localVideo = nil
        remoteVideo = nil
        videoSource = nil
        pc.close()
    }

    // RTCPeerConnectionDelegate (off-main; hop with plain values)
    // Signatures verified against the PINNED binary's headers
    // (stasel/WebRTC 125.0.0): the nine pre-@optional methods are REQUIRED
    // and must match the ObjC selectors exactly - that mismatch was the
    // first CI round's conformance failure.

    // REQUIRED: peerConnection:didChangeSignalingState: → Swift drops the
    // RTCSignalingState type suffix from the label.
    func peerConnection(_ peerConnection: RTCPeerConnection, didChange stateChanged: RTCSignalingState) {
        // Signaling churn is not a state-machine input (offer/answer drive it).
    }

    // REQUIRED: peerConnection:didAddStream: (UnifiedPlan - inert)
    func peerConnection(_ peerConnection: RTCPeerConnection, didAdd stream: RTCMediaStream) {}

    // REQUIRED: peerConnection:didRemoveStream: (UnifiedPlan - inert)
    func peerConnection(_ peerConnection: RTCPeerConnection, didRemove stream: RTCMediaStream) {}

    // REQUIRED: peerConnectionShouldNegotiate:
    func peerConnectionShouldNegotiate(_ peerConnection: RTCPeerConnection) {
        // Renegotiation is not part of the Wave 3 flow; the machine's stale
        // timer is the honest backstop if the peer expects a renegotiation.
    }

    // REQUIRED: peerConnection:didChangeIceConnectionState:
    func peerConnection(_ peerConnection: RTCPeerConnection, didChange newState: RTCIceConnectionState) {
        emitConnectionState(Self.mapIceState(newState))
    }

    // REQUIRED: peerConnection:didChangeIceGatheringState:
    func peerConnection(_ peerConnection: RTCPeerConnection, didChange newState: RTCIceGatheringState) {
        // Gathering progress carries no machine input (trickle ICE already
        // streams candidates individually).
    }

    // REQUIRED: peerConnection:didGenerateIceCandidate:
    func peerConnection(_ peerConnection: RTCPeerConnection, didGenerate candidate: RTCIceCandidate) {
        emitLocalCandidate(candidate)
    }

    // REQUIRED: peerConnection:didRemoveIceCandidates:
    func peerConnection(_ peerConnection: RTCPeerConnection, didRemove candidates: [RTCIceCandidate]) {}

    // REQUIRED: peerConnection:didOpenDataChannel:
    func peerConnection(_ peerConnection: RTCPeerConnection, didOpen dataChannel: RTCDataChannel) {}

    // @optional - the richer UNIFIED_PLAN peer-connection state
    func peerConnection(_ peerConnection: RTCPeerConnection, didChange newState: RTCPeerConnectionState) {
        // Same truth as the ICE mapping, idempotent at the state machine
        // (ready-after-ready is a no-op).
        emitConnectionState(Self.mapPcState(newState))
    }

    func peerConnection(_ peerConnection: RTCPeerConnection, didChangeStandardizedIceConnectionState newState: RTCIceConnectionState) {
        // Covered by didChangeIceConnectionState - ignore to stay idempotent.
    }

    func peerConnection(_ peerConnection: RTCPeerConnection, didStartReceivingOn transceiver: RTCRtpTransceiver) {
        // UNIFIED_PLAN remote-track intake - video m-lines promote the
        // receiver's track into the render flow (engine publishes it).
        guard transceiver.mediaType == .video else { return }
        guard let track = transceiver.receiver.track as? RTCVideoTrack else { return }
        remoteVideo = track
        let box = self.box
        Task { @MainActor in
            box.current()?.peerDidReceiveRemoteVideoTrack(track)
        }
    }

    func peerConnection(_ peerConnection: RTCPeerConnection, didRemove receiver: RTCRtpReceiver) {}

    func peerConnection(_ peerConnection: RTCPeerConnection, didChange local: RTCIceCandidate, remoteCandidate remote: RTCIceCandidate) {}

    private func emitLocalCandidate(_ candidate: RTCIceCandidate) {
        let candidateString = candidate.sdp
        let mid = candidate.sdpMid
        let lineIndex = Int32(candidate.sdpMLineIndex)
        let box = self.box
        Task { @MainActor in
            box.current()?.peerDidProduceLocalCandidate(
                candidate: candidateString,
                sdpMid: mid,
                sdpMLineIndex: lineIndex,
            )
        }
    }

    private func emitConnectionState(_ state: PulseCallConnectionState) {
        let box = self.box
        Task { @MainActor [weak self] in
            box.current()?.peerConnectionStateDidChange(state)
            if state == .connected { self?.beginVoiceQuality() }
        }
    }

    /// RTCIceConnectionState → engine state (default = still negotiating).
    static func mapIceState(_ state: RTCIceConnectionState) -> PulseCallConnectionState {
        switch state {
        case .connected, .completed: return .connected
        case .disconnected: return .disconnected
        case .failed: return .failed
        case .closed: return .closed
        default: return .connecting
        }
    }

    /// RTCPeerConnectionState → engine state.
    static func mapPcState(_ state: RTCPeerConnectionState) -> PulseCallConnectionState {
        switch state {
        case .connected: return .connected
        case .disconnected: return .disconnected
        case .failed: return .failed
        case .closed: return .closed
        default: return .connecting
        }
    }
}

/// A relative server lease pinned to the initiating credentials and a monotonic clock.
public struct PulseVideoQualityLease {
    fileprivate let client: PulseAPIClient
    fileprivate let deadline: ContinuousClock.Instant
}

@MainActor
fileprivate final class PulseCallVideoQualityGate {
    var client: @MainActor () -> PulseAPIClient? = { nil }
    private let monitor = NWPathMonitor()
    init() {
        monitor.start(queue: DispatchQueue(label: "app.pulse.calls.video-quality"))
    }

    deinit { monitor.cancel() }

    private var environmentPermitsBoost: Bool {
        let path = monitor.currentPath
        return path.status == .satisfied && !path.isExpensive && !path.isConstrained &&
            (path.usesInterfaceType(.wifi) || path.usesInterfaceType(.wiredEthernet)) &&
            UIApplication.shared.applicationState == .active &&
            !ProcessInfo.processInfo.isLowPowerModeEnabled && ProcessInfo.processInfo.thermalState == .nominal
    }

    private func owns(_ original: PulseAPIClient) -> Bool {
        guard let current = client(), !original.userId.isEmpty, original.authToken?.isEmpty == false else { return false }
        return original.userId == current.userId && original.baseURL == current.baseURL &&
            original.authToken == current.authToken
    }

    func valid(_ proof: PulseVideoQualityLease) -> Bool {
        environmentPermitsBoost && owns(proof.client) && ContinuousClock().now < proof.deadline
    }

    func fetch(voice: Bool = false) async -> PulseVideoQualityLease? {
        guard !Task.isCancelled, environmentPermitsBoost, let api = client(), owns(api) else { return nil }
        let start = ContinuousClock().now
        guard let duration = try? await api.nativeVideoQualityLeaseMillis(voice: voice), duration > 0, !Task.isCancelled else { return nil }
        let result = PulseVideoQualityLease(client: api, deadline: start.advanced(by: .milliseconds(duration)))
        return valid(result) ? result : nil
    }

    func observe(_ initial: PulseVideoQualityLease, current: @escaping @MainActor () -> Bool,
                 budget: @escaping @MainActor () -> Bool, downshift: @escaping @MainActor () -> Void) -> Task<Void, Never> {
        Task { @MainActor [weak self] in
            var proof = initial
            while !Task.isCancelled, current(), let self, self.valid(proof), budget() {
                if ContinuousClock().now.duration(to: proof.deadline) <= .seconds(10) {
                    guard let fresh = await self.fetch(), current(), self.valid(proof),
                          fresh.client.userId == initial.client.userId && fresh.client.baseURL == initial.client.baseURL &&
                          fresh.client.authToken == initial.client.authToken else { break }
                    proof = fresh
                }
                let remaining = ContinuousClock().now.duration(to: proof.deadline)
                if remaining <= .zero { break }
                do { try await Task.sleep(for: min(.milliseconds(1500), remaining)) } catch { return }
            }
            if !Task.isCancelled && current() { downshift() }
        }
    }
}

/// Reversible ceiling on an existing video sender; never sets a minimum and does not change audio/SDP.
fileprivate final class PulseVideoBitrateCap {
    weak var sender: RTCRtpSender?
    private let previous: [NSNumber?]
    private let cap: Int

    init?(_ sender: RTCRtpSender, maxBits: Int) {
        let params = sender.parameters
        guard !params.encodings.isEmpty else { return nil }
        previous = params.encodings.map(\.maxBitrateBps)
        cap = maxBits
        self.sender = sender
        for encoding in params.encodings {
            encoding.maxBitrateBps = NSNumber(value: min(encoding.maxBitrateBps?.intValue ?? maxBits, maxBits))
        }
        sender.parameters = params
    }

    func restore() {
        guard let sender else { return }
        let params = sender.parameters
        guard params.encodings.count == previous.count else { return }
        for (index, encoding) in params.encodings.enumerated() {
            if encoding.maxBitrateBps?.intValue == min(previous[index]?.intValue ?? cap, cap) {
                encoding.maxBitrateBps = previous[index]
            }
        }
        sender.parameters = params
    }
}

/// Reads the selected ICE path only, no media, raw addresses, or telemetry leaves the device.
fileprivate final class PulseVideoLinkObserver {
    weak var peer: RTCPeerConnection?
    private let lock = NSLock()
    private var samples = 0
    private var last = 0
    private var task: Task<Void, Never>?
    var congested: Bool { lock.withLock { samples >= 2 } }

    @MainActor init(_ peer: RTCPeerConnection) {
        self.peer = peer
        task = Task { @MainActor [weak self] in
            var sampleID = 0
            while !Task.isCancelled, let peer = self?.peer, peer.connectionState != .closed {
                sampleID += 1
                let currentID = sampleID
                peer.statistics { [weak self] report in
                    let reports = report.statistics
                    let pressure = reports.values.contains { transport in
                        guard transport.type == "transport",
                              let id = transport.values["selectedCandidatePairId"] as? String,
                              let pair = reports[id], pair.type == "candidate-pair" else { return false }
                        let rate = (pair.values["availableOutgoingBitrate"] as? NSNumber)?.doubleValue ?? 0
                        let delay = (pair.values["currentRoundTripTime"] as? NSNumber)?.doubleValue ?? 0
                        return (rate.isFinite && rate > 0 && rate < 950_000) || (delay.isFinite && delay >= 0.45)
                    }
                    guard let self else { return }
                    self.lock.withLock {
                        if currentID > self.last {
                            self.samples = pressure ? (currentID == self.last + 1 ? min(2, self.samples + 1) : 1) : 0
                            self.last = currentID
                        }
                    }
                }
                do { try await Task.sleep(for: .seconds(3)) } catch { return }
            }
        }
    }

    func stop() { task?.cancel(); task = nil }
    deinit { task?.cancel() }
}

@MainActor
fileprivate enum PulseVoiceHeadroom {
    private static func localRoute() -> Bool {
        let session = AVAudioSession.sharedInstance()
        return session.sampleRate >= 48_000 &&
            session.currentRoute.inputs.contains { $0.portType == .builtInMic } &&
            !session.currentRoute.outputs.isEmpty &&
            session.currentRoute.outputs.allSatisfy { $0.portType == .builtInSpeaker || $0.portType == .builtInReceiver }
    }

    static func start(peer: RTCPeerConnection, sender: RTCRtpSender, gate: PulseCallVideoQualityGate,
                      open: @escaping @MainActor () -> Bool,
                      budget: @escaping @MainActor () -> Bool) -> Task<Void,Never> {
        Task { @MainActor in
            guard open(), budget(), localRoute(), var proof = await gate.fetch(voice: true) else { return }
            var before: Bool?
            var applied: Int?
            defer {
                if open(), let applied, let before, let (params, encoding) = supported(sender),
                   encoding.maxBitrateBps?.intValue == applied {
                    encoding.maxBitrateBps = nil
                    if readAdaptive(encoding) { encoding.setValue(NSNumber(value: before), forKey: "adaptiveAudioPacketTime") }
                    sender.parameters = params
                }
            }
            var consecutive: Int?
            for _ in 0..<10 {
                guard !Task.isCancelled, open(), budget(), localRoute(), gate.valid(proof) else { return }
                let measurement = await sample(peer)
                guard !Task.isCancelled, open(), budget(), localRoute(), gate.valid(proof) else { return }
                if let measurement, measurement == consecutive, let (params, encoding) = supported(sender),
                   encoding.maxBitrateBps == nil {
                    before = readAdaptive(encoding)
                    encoding.maxBitrateBps = NSNumber(value: measurement)
                    encoding.setValue(NSNumber(value: true), forKey: "adaptiveAudioPacketTime")
                    sender.parameters = params
                    applied = measurement
                    guard let (_, confirmed) = supported(sender), confirmed.maxBitrateBps?.intValue == measurement,
                          readAdaptive(confirmed) else { return }
                    break
                }
                consecutive = measurement
            }
            guard let applied else { return }
            while !Task.isCancelled, open(), budget(), localRoute(), gate.valid(proof) {
                do { try await Task.sleep(for: .milliseconds(500)) } catch { return }
                guard open(), budget(), localRoute(), gate.valid(proof), await sample(peer) == applied else { return }
                if ContinuousClock().now.duration(to: proof.deadline) <= .seconds(9) {
                    guard let renewed = await gate.fetch(voice: true), open(), budget(), gate.valid(proof) else { return }
                    proof = renewed
                }
            }
        }
    }

    private static func supported(_ sender: RTCRtpSender) -> (RTCRtpParameters, RTCRtpEncodingParameters)? {
        let params = sender.parameters
        guard params.encodings.count == 1, let e = params.encodings.first,
              e.responds(to: NSSelectorFromString("adaptiveAudioPacketTime")),
              e.responds(to: NSSelectorFromString("setAdaptiveAudioPacketTime:")) else { return nil }
        return (params,e)
    }

    private static func readAdaptive(_ encoding: RTCRtpEncodingParameters) -> Bool {
        (encoding.value(forKey: "adaptiveAudioPacketTime") as? NSNumber)?.boolValue == true
    }

    private final class Snapshot: @unchecked Sendable {
        let lock = NSLock()
        var value: Int?
    }
    private static func sample(_ peer: RTCPeerConnection) async -> Int? {
        guard peer.connectionState == .connected, let sdp = peer.remoteDescription?.sdp else { return nil }
        let answer = Snapshot()
        peer.statistics { report in
            let samples = report.statistics
            let outbound = samples.values.filter {
                $0.type=="outbound-rtp" && (($0.values["kind"] ?? $0.values["mediaType"]) as? String)=="audio"
            }
            guard outbound.count==1, let stream=outbound.first,
                  let codecID=stream.values["codecId"] as? String, let codec=samples[codecID],
                  (codec.values["mimeType"] as? String)?.lowercased()=="audio/opus",
                  (codec.values["clockRate"] as? NSNumber)?.intValue==48_000,
                  let pt=(codec.values["payloadType"] as? NSNumber)?.intValue,
                  let transportID=stream.values["transportId"] as? String,
                  let candidateID=samples[transportID]?.values["selectedCandidatePairId"] as? String,
                  let path=samples[candidateID], path.type=="candidate-pair",
                  let rate=(path.values["availableOutgoingBitrate"] as? NSNumber)?.doubleValue, rate.isFinite, rate>=550_000,
                  let rtt=(path.values["currentRoundTripTime"] as? NSNumber)?.doubleValue, rtt.isFinite, (0.001...0.20).contains(rtt) else { return }
            let limit = remoteBudget(sdp, payload: pt)
            answer.lock.withLock { answer.value = limit }
        }
        do { try await Task.sleep(for: .milliseconds(900)) } catch { return nil }
        guard peer.connectionState == .connected, peer.remoteDescription?.sdp == sdp else { return nil }
        return answer.lock.withLock { answer.value }
    }

    nonisolated private static func remoteBudget(_ sdp: String, payload: Int) -> Int? {
        guard (0...127).contains(payload), sdp.utf8.count <= 16_000 else { return nil }
        let text=sdp.replacingOccurrences(of:"\r\n",with:"\n")
        let sections=text.components(separatedBy:"\nm=").dropFirst().filter { section in
            let line=section.prefix(while:{$0 != "\n"}).split(separator:" ")
            return line.count>=4 && line[0]=="audio" && line[1] != "0" && line.dropFirst(3).contains(Substring("\(payload)"))
        }
        guard sections.count==1, let section=sections.first else { return nil }
        let lines=section.components(separatedBy:"\n").map{$0.trimmingCharacters(in:.whitespaces)}
        let rtpmap=lines.map{$0.lowercased()}.filter{$0.hasPrefix("a=rtpmap:\(payload) ")}
        guard rtpmap.count==1, let line=rtpmap.first, let format=line.split(separator:" ").last,
              ["opus/48000","opus/48000/1","opus/48000/2"].contains(String(format)) else { return nil }
        let attrs=lines.filter{$0.hasPrefix("a=fmtp:\(payload) ")}.flatMap{$0.split(separator:" ",maxSplits:1).last?.split(separator:";") ?? []}
        let declared=attrs.map{$0.trimmingCharacters(in:.whitespaces)}.filter{$0.lowercased().hasPrefix("maxaveragebitrate")}
        guard declared.count<=1 else { return nil }
        let limit: Int
        if let x=declared.first {
            guard let number=x.split(separator:"=",maxSplits:1).dropFirst().first,
                  let explicit=Int(number.trimmingCharacters(in:.whitespaces)) else { return nil }
            limit=min(explicit,48_000)
        } else { limit=48_000 }
        return limit>=40_000 ? limit : nil
    }
}
