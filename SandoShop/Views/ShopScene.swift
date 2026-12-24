import SwiftUI

/// The shop itself. Positions are art pixels measured on `shop.png`.
struct ShopScene: View {
    let model: ShopModel
    /// Visible height of the shop, and how much of its top is under the status bar.
    let height: CGFloat
    let topInset: CGFloat

    /// Rows of ceiling above the wall, only seen on tall phones.
    private static let loft = 44
    /// Rows of `shop.png` kept; the menu panel covers the rest of the counter front.
    private static let counterEdge = 226

    /// Beside the shopkeeper's hat, or lower when a short screen crops the top of the shop.
    private var speechRow: Int {
        let firstClearRow = Self.counterEdge - Int((height - topInset) / PixelGrid.unit)
        return max(66, firstClearRow + 2)
    }

    var body: some View {
        ZStack(alignment: .topLeading) {
            Sprite("shop", 224, 294)
            ZStack(alignment: .topLeading) {
                Ambient { tick in
                    ZStack(alignment: .topLeading) {
                        Sprite("bulbs_\(tick / 3 % 2)", 224, 14).at(0, 34)
                        Sprite("cat_\(catFrame(tick))", 28, 24).at(184, 149)
                    }
                }
                Shopkeeper(tosses: model.tosses, isServed: model.isServed)
                    .at(24, 80)
                Sprite("bell_\(model.isServed ? 1 : 0)", 18, 14).at(40, 194)
                Sprite("board", 116, 72).at(82, 151)
                SandwichStack(sandwich: model.sandwich, isServed: model.isServed, tosses: model.tosses)
                    .at(82, 120)
                SpeechBubble(speech: model.speech, staysUp: model.isServed || model.speech.id == 0)
                    .at(88, speechRow)
            }
            .at(0, Self.loft)
        }
        .frame(width: 224.px, height: (Self.loft + Self.counterEdge).px, alignment: .topLeading)
        .clipped()
        .accessibilityElement(children: .contain)
    }

    private func catFrame(_ tick: Int) -> Int {
        switch tick % 26 {
        case 0: 1
        case 10, 11, 14, 15: 2
        default: 0
        }
    }
}

/// Pixel balloon that pops up when the shopkeeper talks, then gets out of the way.
/// The greeting and the farewell wait for the customer.
private struct SpeechBubble: View {
    let speech: ShopModel.Speech
    let staysUp: Bool

    @State private var isUp = true

    var body: some View {
        PixelText(speech.text)
            .foregroundStyle(Color.ink)
            .padding(.horizontal, 5.px)
            .padding(.vertical, 3.px)
            .background { PixelBox(fill: .cream, shade: .parchmentShade, notch: 2) }
            .overlay(alignment: .bottomLeading) { BubbleTail().at(5, 5) }
            .opacity(isUp ? 1 : 0)
            .offset(y: isUp ? 0 : 2.px)
            .animation(.easeOut(duration: 0.12), value: isUp)
            .accessibilityAddTraits(.updatesFrequently)
            .task(id: speech) {
                isUp = true
                guard !staysUp else { return }
                try? await Task.sleep(for: .seconds(2.4))
                guard !Task.isCancelled else { return }
                isUp = false
            }
            .onChange(of: speech) { AccessibilityNotification.Announcement(speech.text).post() }
    }
}

private struct BubbleTail: View {
    var body: some View {
        Canvas { context, _ in
            for (row, width) in [7, 6, 4, 3, 2].enumerated() {
                context.fill(Path(CGRect(x: 0, y: row.px, width: width.px, height: 1.px)), with: .color(.ink))
                if width > 2 {
                    let color: Color = row == 0 ? .parchmentShade : .cream
                    context.fill(Path(CGRect(x: 1.px, y: row.px, width: (width - 2).px, height: 1.px)), with: .color(color))
                }
            }
        }
        .frame(width: 8.px, height: 6.px)
    }
}
