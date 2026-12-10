import Foundation

/// Decode (do not derive or repair) the public-account comparison string produced
/// by the server: twelve five-ASCII-digit groups separated by single ASCII spaces.
public enum PulseSafetyNumber {
    public static let digitCount = 60
    public static let groupSize = 5
    public static let groupCount = 12

    public static func groups(_ safetyNumber: String) -> [String] {
        let bytes = safetyNumber.utf8
        guard bytes.count == digitCount + groupCount - 1 else { return [] }
        for (index, byte) in bytes.enumerated() {
            if index % (groupSize + 1) == groupSize {
                guard byte == 32 else { return [] }
            } else {
                guard (48...57).contains(byte) else { return [] }
            }
        }
        return safetyNumber.split(separator: " ").map(String.init)
    }
}
