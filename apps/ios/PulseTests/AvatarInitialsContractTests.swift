import XCTest
@testable import Pulse

@MainActor
final class AvatarInitialsContractTests: XCTestCase {
    func testSharedAndMirrorDisplayTheSameWholeInitials() {
        let cases:[(String,String)] = [
            ("","?"),
            (" \t\u{0085}\u{202F}\u{3000}","?"),
            ("x","X"),
            ("hare","HA"),
            ("Ada Byron Lovelace","AL"),
            ("Q\u{0085}Middle\u{00A0}R","QR"),
            ("i ı","II"),
            ("ßine Adler","ßA"),
            ("e\u{0301}loise Roux","E\u{0301}R"),
            ("নূর কাব্য","নূকা"),
            ("هَدَى بن زَيْد","هَزَ"),
            ("\u{2067}ليلى\u{2069} حسن","لح"),
            ("\u{200F}\u{2067}\u{2069}","?"),
            ("𐐨x نور","𐐀ن"),
            ("👩🏾‍🚀 Noor","👩🏾‍🚀N"),
            ("👨‍👩‍👧‍👦🌙sun","👨‍👩‍👧‍👦🌙"),
            ("🇧🇩🇯🇵🇫🇷","🇧🇩🇯🇵"),
            ("1️⃣ bird","1️⃣B"),
        ]
        for (input,expected) in cases {
            // Compare encoded scalars too: canonically equivalent text is not permission
            // to normalize the owner's original composed or decomposed spelling.
            XCTAssertEqual(Array(PulseFormat.initials(of:input).utf8),Array(expected.utf8))
            XCTAssertEqual(Array(MirrorArt.initials(input).utf8),Array(expected.utf8))
        }
    }
}
