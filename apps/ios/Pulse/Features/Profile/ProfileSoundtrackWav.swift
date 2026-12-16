import Foundation

/// Local PCM conversion; no external decoder, audio upload or provider operation.
enum ProfileSoundtrackWav {
    static let maxInput = 8 * 1024 * 1024
    private static let outputRate = 16_000
    private static let excerptFrames = 15 * outputRate
    private static let stepFrames = outputRate / 4
    private static let maxSourceSeconds = 45

    /// Holds the normalized recording locally; only an at-most-15-second excerpt comes out.
    final class LocalSource: Sendable {
        private let pcm: Data

        fileprivate init(_ pcm: Data) { self.pcm = pcm }
        private var lastStart: Int { max(0, (pcm.count - 44) / 2 - ProfileSoundtrackWav.excerptFrames) }
        var maximumStep: Int { (lastStart + ProfileSoundtrackWav.stepFrames - 1) / ProfileSoundtrackWav.stepFrames }

        private func startFrame(_ step: Int) -> Int {
            min(step * ProfileSoundtrackWav.stepFrames, lastStart)
        }

        func startMillis(_ step: Int) -> Int {
            startFrame(step) * 1000 / ProfileSoundtrackWav.outputRate
        }

        func excerpt(_ step: Int) throws -> Data {
            guard (0...maximumStep).contains(step) else { throw CocoaError(.coderInvalidValue) }
            if maximumStep == 0 { return pcm }
            let length = ProfileSoundtrackWav.excerptFrames * 2
            let from = 44 + startFrame(step) * 2
            var clip = Data(pcm.prefix(44))
            clip.append(pcm.subdata(in: from..<(from + length)))
            for index in 0..<4 {
                clip[4 + index] = UInt8(truncatingIfNeeded: (36 + length) >> (8 * index))
                clip[40 + index] = UInt8(truncatingIfNeeded: length >> (8 * index))
            }
            return clip
        }
    }

    static func prepareSource(_ input: Data) throws -> LocalSource {
        LocalSource(try convert(input, maxSeconds: maxSourceSeconds))
    }

    static func durationMillis(_ bytes: Data) -> Int { max(0, (bytes.count - 44) / 2) * 1000 / outputRate }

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

    static func normalize(_ source: Data) throws -> Data { try convert(source, maxSeconds: 15) }

    private static func convert(_ source: Data, maxSeconds: Int) throws -> Data {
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
            guard frames * 2 >= rate, frames <= rate * maxSeconds else { throw Invalid.wav }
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
