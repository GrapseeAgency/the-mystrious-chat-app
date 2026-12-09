import XCTest
@testable import Pulse

final class StoryStickerPlacementTests: XCTestCase {
    func testDragAndExportShareAnInverseForPortraitLandscapeAndSquarePhotos() {
        for image in [CGSize(width: 256, height: 1024), CGSize(width: 1152, height: 192), CGSize(width: 640, height: 640)] {
            for radius in [0.04, 0.09, 0.18] {
                let value = StoryStickerPlacement(x: 0.23, y: 0.74, size: radius)
                let mark = value.project(in: image)
                let returned = value.moving(to: mark.center, in: image)
                XCTAssertEqual(value.x, returned.x, accuracy: 0.00001)
                XCTAssertEqual(value.y, returned.y, accuracy: 0.00001)
                XCTAssertEqual(CGFloat(radius) * min(image.width, image.height), mark.radius, accuracy: 0.0001)
                let smaller = value.project(in: CGSize(width: image.width / 3, height: image.height / 3))
                XCTAssertEqual(mark.center.x / 3, smaller.center.x, accuracy: 0.0001)
                XCTAssertEqual(mark.center.y / 3, smaller.center.y, accuracy: 0.0001)
            }
        }
    }

    func testOutOfPhotoDragsClampAndInvalidGeometryIsInert() {
        let value = StoryStickerPlacement(x: 0.45, y: 0.65, size: 0.18)
        let image = CGSize(width: 320, height: 240)
        let clamped = value.moving(to: CGPoint(x: -500, y: 4000), in: image)
        XCTAssertEqual(clamped.x, 0)
        XCTAssertEqual(clamped.y, 1)
        let mark = clamped.project(in: image)
        XCTAssertEqual(mark.center.x, mark.radius * 1.35, accuracy: 0.0001)
        XCTAssertEqual(mark.center.y, image.height - mark.radius * 1.35, accuracy: 0.0001)
        XCTAssertEqual(value, value.moving(to: .zero, in: .zero))
        XCTAssertEqual(value, value.moving(to: CGPoint(x: CGFloat.nan, y: 10), in: image))
    }
}
