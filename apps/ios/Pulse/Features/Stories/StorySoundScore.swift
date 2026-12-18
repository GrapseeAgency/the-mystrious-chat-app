import SwiftUI

/// The score and PCM writer use the same pitches, phase weights and five-second envelope.
struct StoryScoreMotif: Sendable {
    let pitches: [Double]
    let pace: Double
    let overtone: Bool

    nonisolated private init(_ pitches: [Double], _ pace: Double = 1, _ overtone: Bool = false) {
        self.pitches = pitches; self.pace = pace; self.overtone = overtone
    }
    nonisolated static func named(_ id: String) -> Self? {
        switch id {
        case "dawn": return .init([130.8128,164.8138,195.9977,261.6256])
        case "tide": return .init([110,146.8324,164.8138,220])
        case "starlight": return .init([146.8324,185,220,293.6648])
        case "rainlight": return .init([174.6141,261.6256,293.6648,349.2282],1.30)
        case "emberwood": return .init([98,146.8324,196,246.9417],0.65,true)
        default: return nil
        }
    }
    nonisolated func envelope(_ t: Double) -> Double { max(0, min(1, t / 0.6, (5 - t) / 0.8)) }
    nonisolated func voiceWeight(_ n: Int, _ t: Double) -> Double {
        0.5 + 0.5 * sin(2 * Double.pi * (0.18 + Double(n) * 0.07) * t * pace)
    }
    nonisolated func midi(_ n: Int) -> Int { Int((69 + 12 * log2(pitches[n] / 440)).rounded()) }
    nonisolated func name(_ n: Int) -> String {
        let names = ["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]
        let p = midi(n)
        return "\(names[p % 12])\(p / 12 - 1)"
    }
    nonisolated var names: String { pitches.indices.map { name($0) }.joined(separator: " · ") }
    nonisolated func strongest(_ t: Double) -> String {
        name(pitches.indices.max { voiceWeight($0,t) < voiceWeight($1,t) } ?? 0)
    }
}

private struct StoryScoreRibbon {
    let y: Double
    let body: Path
    let crest: Path
}

@MainActor
struct StoryScoreControl: View {
    let id: String
    let motif: StoryScoreMotif
    let start: Int
    let readAt: Double
    let sounding: Bool
    let enabled: Bool
    let choose: (Int) -> Void

    // Derive the engravings once, not for each playback-position sample.
    private static let plates: [String:[StoryScoreRibbon]] = {
        var result: [String:[StoryScoreRibbon]] = [:]
        for id in ["dawn","tide","starlight","rainlight","emberwood"] {
            guard let motif = StoryScoreMotif.named(id) else { continue }
            result[id] = motif.pitches.indices.map { n in
                let y = 57 - Double(motif.midi(n) - 43) * 2.13
                var body = Path(), crest = Path()
                func point(_ i: Int, _ sign: Double) -> CGPoint {
                    let t = Double(i)/16, r = 2.24 * motif.envelope(t) * motif.voiceWeight(n,t)
                    return CGPoint(x:12 + Double(i)*3.2, y:y + sign*r)
                }
                for i in 0...80 {
                    let p = point(i,-1)
                    if i == 0 { body.move(to:p); crest.move(to:p) } else { body.addLine(to:p); crest.addLine(to:p) }
                }
                for i in (0...80).reversed() { body.addLine(to:point(i,1)) }
                body.closeSubpath()
                return StoryScoreRibbon(y:y,body:body,crest:crest)
            }
        }
        return result
    }()

    nonisolated private static func ink(_ rgb: UInt32) -> Color {
        Color(red: Double((rgb >> 16) & 255)/255, green: Double((rgb >> 8) & 255)/255, blue: Double(rgb & 255)/255)
    }

    var body: some View {
        let voices = Self.plates[id] ?? []
        VStack(alignment: .leading, spacing: 4) {
            Text("Five-second score").font(.subheadline.weight(.medium))
            Text(motif.names).font(.caption.monospaced()).foregroundStyle(Self.ink(0xB8CEC7))
                .accessibilityLabel(Text("Pitches: \(motif.names.replacingOccurrences(of: "♯", with: " sharp "))"))
            Canvas { context, size in
                var g = context
                g.scaleBy(x:size.width/280,y:size.height/68)
                func line(_ x: Double,_ y: Double,_ x2: Double,_ y2: Double,_ color: UInt32,_ width: CGFloat) {
                    var p = Path(); p.move(to:CGPoint(x:x,y:y)); p.addLine(to:CGPoint(x:x2,y:y2))
                    g.stroke(p, with:.color(Self.ink(color)), lineWidth:width)
                }
                for i in 0...10 {
                    let x = 12 + Double(i)*25.6
                    line(x,62,x,i%2 == 0 ? 65.5 : 63.7,0x45545A,0.8)
                }
                for v in voices {
                    line(12,v.y,268,v.y,0x455B60,0.55)
                    g.fill(v.body,with:.color(Self.ink(0x86A8A1)))
                    g.stroke(v.crest,with:.color(Self.ink(0xE0D8B6)),lineWidth:0.7)
                }
                let x = 12 + 256 * min(1,max(0,readAt / 5))
                let pin: UInt32 = sounding ? 0xFFDAA3 : 0xE8B98A
                line(x-1,6,x-1,62,0x0C141A,1.7); line(x,6,x,62,pin,0.85)
                let contact: UInt32 = sounding ? 0xFFE7BB : 0xB9CEBF
                for (n, v) in voices.enumerated() {
                    let gain = motif.envelope(readAt) * motif.voiceWeight(n,readAt)
                    let y = v.y - 2.24*gain, end = max(12,x-1.4), r = 0.6 + 0.5*gain
                    line(max(12,end-1.4-6*gain),y,end,y,contact,r)
                    g.fill(Path(ellipseIn:CGRect(x:x-r,y:y-r,width:2*r,height:2*r)),with:.color(Self.ink(contact)))
                }
                var p = Path(); p.move(to:.init(x:x-2.8,y:3)); p.addLine(to:.init(x:x+2.8,y:3))
                p.addLine(to:.init(x:x,y:7)); p.closeSubpath(); g.fill(p,with:.color(Self.ink(pin)))
            }.frame(height:68).allowsHitTesting(false).accessibilityHidden(true)
            Group {
                if start == 0 { Text("At 0s, all four voices fade in together.") }
                else { Text("At \(start)s, the mix gives \(motif.strongest(Double(start)).replacingOccurrences(of: "♯", with: " sharp ")) the most weight.") }
            }.font(.caption).foregroundStyle(Self.ink(0xB8CEC7))
            Text("Preview from · the posted Story keeps the whole track").font(.caption)
            Picker("Start preview at",selection:Binding(get:{start}, set:choose)) {
                ForEach([0,2,4],id:\.self) { cue in
                    Text("\(cue)s").tag(cue).accessibilityLabel(Text("\(cue) seconds"))
                }
            }.pickerStyle(.segmented).disabled(!enabled)
        }.padding(12).frame(maxWidth:.infinity,alignment:.leading)
            .foregroundStyle(Self.ink(0xEEF0EA))
            .background(Self.ink(0x152029),in:RoundedRectangle(cornerRadius:12))
    }
}
