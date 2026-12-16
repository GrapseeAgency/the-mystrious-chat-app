import Foundation

/// Local PCM conversion; no external decoder, audio upload or provider operation.
enum ProfileSoundtrackWav {
    static let maxInput = 8 * 1024 * 1024
    private static let outputRate = 16_000

    static func loopBlendFrames(_ count: Int) -> Int {
        max(0, min(1_200, (count - 44) / 2 - outputRate / 2))
    }

    static func softenLoopJoin(_ source: Data) throws -> Data {
        enum Invalid: Error { case preview }
        guard (16_044...480_044).contains(source.count), source.count.isMultiple(of: 2) else { throw Invalid.preview }
        return try source.withUnsafeBytes { (bytes: UnsafeRawBufferPointer) in
            func u16(_ index: Int) -> Int { Int(bytes[index]) | (Int(bytes[index + 1]) << 8) }
            func u32(_ index: Int) -> Int { u16(index) | (u16(index + 2) << 16) }
            func tag(_ index: Int, _ code: String) -> Bool {
                code.utf8.enumerated().allSatisfy { bytes[index + $0.offset] == $0.element }
            }
            guard tag(0, "RIFF"), tag(8, "WAVEfmt "), tag(36, "data"), u32(4) == source.count - 8,
                  u32(16) == 16, u16(20) == 1, u16(22) == 1, u32(24) == outputRate,
                  u32(28) == outputRate * 2, u16(32) == 2, u16(34) == 16,
                  u32(40) == source.count - 44 else { throw Invalid.preview }
            let overlap = loopBlendFrames(source.count)
            guard overlap >= 320 else { throw Invalid.preview }
            let end = (source.count - 44) / 2 - overlap
            // Retain the interior. The final sample precedes what was the tail,
            // and the overlap naturally rejoins the original head.
            var result = Data(bytes.prefix(44 + end * 2))
            func store(_ value: Int, at index: Int, count: Int) {
                for j in 0..<count { result[index + j] = UInt8(truncatingIfNeeded: value >> (8 * j)) }
            }
            let count = result.count
            store(count - 8, at: 4, count: 4)
            store(count - 44, at: 40, count: 4)
            for n in 0..<overlap {
                let tail = Double(Int16(bitPattern: UInt16(u16(44 + 2 * (end + n)))))
                let head = Double(Int16(bitPattern: UInt16(u16(44 + 2 * n))))
                let mix = (1.0 - cos(Double.pi * Double(n) / Double(overlap - 1))) * 0.5
                store(Int(floor(tail + (head - tail) * mix + 0.5)), at: 44 + 2 * n, count: 2)
            }
            return result
        }
    }

    static func normalize(_ source: Data) throws -> Data {
        enum Invalid: Error { case wav }
        guard (44...maxInput).contains(source.count) else { throw Invalid.wav }
        return try source.withUnsafeBytes { (bytes: UnsafeRawBufferPointer) in
            func u16(_ i: Int) -> Int { Int(bytes[i]) | (Int(bytes[i+1]) << 8) }
            func u32(_ i: Int) -> Int { u16(i) | (u16(i+2) << 16) }
            func tag(_ i: Int, _ label: String) -> Bool {
                label.utf8.enumerated().allSatisfy { bytes[i + $0.offset] == $0.element }
            }
            guard tag(0, "RIFF"), tag(8, "WAVE"), u32(4) + 8 == bytes.count else { throw Invalid.wav }
            var rate = 0, channels = 0, block = 0, start = -1, length = 0, offset = 12, chunks = 0
            while offset < bytes.count {
                chunks += 1
                guard chunks <= 96, offset <= bytes.count - 8 else { throw Invalid.wav }
                let first = offset + 8, count = u32(offset + 4)
                guard count <= bytes.count - first else { throw Invalid.wav }
                if tag(offset, "fmt ") {
                    guard rate == 0, count >= 16, u16(first) == 1, u16(first + 14) == 16 else { throw Invalid.wav }
                    rate = u32(first + 4); channels = u16(first + 2); block = u16(first + 12)
                    guard (8_000...96_000).contains(rate), (1...2).contains(channels),
                          block == channels * 2, u32(first + 8) == rate * block else { throw Invalid.wav }
                } else if tag(offset, "data") {
                    guard start < 0 else { throw Invalid.wav }
                    start = first; length = count
                }
                offset = first + count + (count & 1)
                guard offset <= bytes.count else { throw Invalid.wav }
            }
            guard rate > 0, start >= 0, length % block == 0 else { throw Invalid.wav }
            let frames = length / block
            guard frames * 2 >= rate, frames <= rate * 15 else { throw Invalid.wav }
            let outFrames = frames * outputRate / rate
            var output = Data(capacity: 44 + 2 * outFrames)
            func append(_ n: Int, count: Int) {
                for i in 0..<count { output.append(UInt8(truncatingIfNeeded: n >> (8 * i))) }
            }
            func ascii(_ s: String) { output.append(contentsOf: s.utf8) }
            ascii("RIFF"); append(36 + 2 * outFrames, count: 4); ascii("WAVEfmt ")
            append(16, count: 4); append(1, count: 2); append(1, count: 2); append(outputRate, count: 4)
            append(outputRate * 2, count: 4); append(2, count: 2); append(16, count: 2)
            ascii("data"); append(2 * outFrames, count: 4)
            func sample(_ index: Int) -> Double {
                let pos = start + min(index, frames - 1) * block
                let left = Double(Int16(bitPattern: UInt16(u16(pos))))
                return channels == 1 ? left : (left + Double(Int16(bitPattern: UInt16(u16(pos + 2))))) * 0.5
            }
            let step = Double(rate) / Double(outputRate)
            for i in 0..<outFrames {
                let left = Double(i) * step
                let base = Int(left.rounded(.down))
                let value: Double
                if step <= 1 {
                    let mix = left - Double(base)
                    value = (1 - mix) * sample(base) + mix * sample(base + 1)
                } else {
                    let right = min(Double(frames), left + step)
                    var cursor = left, total = 0.0
                    while cursor < right {
                        let k = Int(cursor.rounded(.down))
                        let next = min(right, Double(k + 1))
                        total += sample(k) * (next - cursor)
                        cursor = next
                    }
                    value = total / (right - left)
                }
                append(min(32767, max(-32768, Int(value.rounded()))), count: 2)
            }
            return output
        }
    }
}
