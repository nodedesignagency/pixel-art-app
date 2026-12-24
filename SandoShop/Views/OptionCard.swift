import SwiftUI

/// One item on the menu. Tap to add it, tap again to take it off.
struct OptionCard: View {
    let item: Ingredient
    let isOn: Bool
    let action: @MainActor () -> Void

    var body: some View {
        Button(action: action) { EmptyView() }
            .buttonStyle(CardStyle(item: item, isOn: isOn))
            .accessibilityLabel(item.name.lowercased())
            .accessibilityValue("\(item.price.asPrice), \(item.calories) calories")
            .accessibilityAddTraits(isOn ? .isSelected : [])
    }
}

private struct CardStyle: ButtonStyle {
    let item: Ingredient
    let isOn: Bool

    func makeBody(configuration: Configuration) -> some View {
        VStack(spacing: 0) {
            PixelText(item.name)
                .foregroundStyle(Color.cream)
                .frame(maxWidth: .infinity)
                .frame(height: 9.px)
                .background(isOn ? Color.orange : Color.olive)
                .overlay(alignment: .bottom) {
                    (isOn ? Color.orangeDark : Color.oliveDark).frame(height: 1.px)
                }
            Color.clear
                .overlay {
                    Sprite("icon_\(item.id)", 44, 30)
                        .offset(y: configuration.isPressed ? -3.px : -5.px)
                }
        }
        .padding(1.px)
        .overlay(alignment: .bottom) { price.padding(3.px) }
        .background { PixelBox(fill: isOn ? .cream : Color(hex: 0xF7E3B4), shade: .parchmentShade) }
        .overlay {
            if isOn { CornerBrackets().padding(-1.px) }
        }
        .contentShape(Rectangle())
        .offset(y: configuration.isPressed ? 1.px : 0)
    }

    private var price: some View {
        HStack(spacing: 2.px) {
            Sprite(isOn ? "check" : "coin", isOn ? 9 : 7, isOn ? 8 : 9)
            PixelText(item.price.asPrice)
                .foregroundStyle(Color.cream)
        }
        .frame(maxWidth: .infinity)
        .frame(height: 11.px)
        .background {
            PixelBox(
                fill: isOn ? .leaf : .orange,
                light: isOn ? .leafLight : .orangeLight,
                shade: isOn ? .leafDark : .orangeDark
            )
        }
    }
}
