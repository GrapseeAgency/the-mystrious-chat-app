/// Reveal controls are device-local because sensor hardware and microphone
/// permission are granted on this device, not by another signed-in device.
enum MagicGestureDeviceSettings {
    static let shake = "anuxeve.magic.showShake"
    static let blow = "anuxeve.magic.showBlow"
}
