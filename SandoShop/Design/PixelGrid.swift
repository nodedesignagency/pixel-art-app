import SwiftUI

/// The whole screen sits on one grid. Art, type, spacing and motion all move in these steps,
/// which is what keeps it looking like one picture instead of sprites pasted on an app.
enum PixelGrid {
    static let unit: CGFloat = 2

    static func snap(_ value: CGFloat) -> CGFloat {
        (value / unit).rounded() * unit
    }
}

extension Int {
    /// Art pixels to points.
    var px: CGFloat { CGFloat(self) * PixelGrid.unit }
}

extension Color {
    init(hex: UInt32) {
        self.init(
            red: Double((hex >> 16) & 0xFF) / 255,
            green: Double((hex >> 8) & 0xFF) / 255,
            blue: Double(hex & 0xFF) / 255
        )
    }

    static let ink = Color(hex: 0x2A1216)
    static let loft = Color(hex: 0x1B0C0D)
    static let maroon = Color(hex: 0x3A1A18)
    static let woodDark = Color(hex: 0x6B3420)
    static let wood = Color(hex: 0xB2602B)
    static let woodLight = Color(hex: 0xF0AC66)
    static let cream = Color(hex: 0xFBECCB)
    static let parchment = Color(hex: 0xF2DFA9)
    static let parchmentShade = Color(hex: 0xD9BC7C)
    static let olive = Color(hex: 0x86703F)
    static let oliveDark = Color(hex: 0x5F4D2A)
    static let orange = Color(hex: 0xE2531F)
    static let orangeLight = Color(hex: 0xFF8A4A)
    static let orangeDark = Color(hex: 0xA83412)
    static let gold = Color(hex: 0xFDBB38)
    static let goldLight = Color(hex: 0xFFE694)
    static let leaf = Color(hex: 0x3F8A2C)
    static let leafLight = Color(hex: 0x7CC93C)
    static let leafDark = Color(hex: 0x235A1E)
}

/// A bitmap from the asset catalog, blown up with hard edges. Size is in art pixels.
struct Sprite: View {
    private let name: String
    private let width: Int
    private let height: Int

    init(_ name: String, _ width: Int, _ height: Int) {
        self.name = name
        self.width = width
        self.height = height
    }

    var body: some View {
        Image(decorative: name)
            .interpolation(.none)
            .resizable()
            .frame(width: width.px, height: height.px)
    }
}

extension View {
    /// Places a sprite by its top-left corner, in art pixels.
    func at(_ x: Int, _ y: Int) -> some View {
        offset(x: x.px, y: y.px)
    }
}

/// Text in one of the two bitmap fonts, sized so one font pixel is one art pixel.
struct PixelText: View {
    enum Face {
        /// Five pixels tall. Labels.
        case small
        /// Ten pixels tall. Titles and prices.
        case large

        var font: Font {
            switch self {
            case .small: .custom("Tiny5-Regular", fixedSize: 8 * PixelGrid.unit)
            case .large: .custom("Jersey10-Regular", fixedSize: 1400 / 75 * PixelGrid.unit)
            }
        }
    }

    private let text: String
    private let face: Face

    init(_ text: String, _ face: Face = .small) {
        self.text = text
        self.face = face
    }

    var body: some View {
        Text(text)
            .font(face.font)
            .lineLimit(1)
            .fixedSize()
            .frame(height: face == .small ? 9.px : 12.px)
    }
}

/// Slow shared clock for idle motion, four ticks a second like an old sprite sheet.
struct Ambient<Content: View>: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @ViewBuilder var content: (_ tick: Int) -> Content

    var body: some View {
        TimelineView(.animation(minimumInterval: 0.25, paused: reduceMotion)) { context in
            content(reduceMotion ? 1 : Int(context.date.timeIntervalSinceReferenceDate * 4))
        }
    }
}
