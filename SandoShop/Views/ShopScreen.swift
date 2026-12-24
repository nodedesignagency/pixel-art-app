import SwiftUI

/// The one screen: shop on top, menu underneath, sandwich growing on the counter in between.
struct ShopScreen: View {
    @State private var model = ShopModel()

    var body: some View {
        GeometryReader { proxy in
            let layout = ScreenLayout(proxy: proxy)
            VStack(spacing: 0) {
                ShopScene(model: model, height: layout.sceneHeight, topInset: proxy.safeAreaInsets.top)
                    .frame(width: layout.size.width, height: layout.sceneHeight, alignment: .bottom)
                    .clipped()
                MenuPanel(model: model, layout: layout)
                    .frame(height: layout.panelHeight)
            }
            .frame(width: layout.size.width, height: layout.size.height, alignment: .top)
            .background(Color.loft)
            .ignoresSafeArea()
        }
        .preferredColorScheme(.dark)
        .sensoryFeedback(.impact(weight: .medium), trigger: model.tosses)
        .sensoryFeedback(.warning, trigger: model.refusals)
    }
}

/// Splits the screen between shop and menu. The cards take up the slack so the shopkeeper
/// always fits, from an iPhone SE up to a Pro Max.
struct ScreenLayout {
    let size: CGSize
    let bottomInset: CGFloat
    let cardHeight: CGFloat

    /// Panel height without the two rows of cards.
    private static let chrome = 82.px
    /// Shop rows that should stay visible, from the sign down to the counter's edge.
    private static let shop = 186.px

    init(proxy: GeometryProxy) {
        let insets = proxy.safeAreaInsets
        size = CGSize(
            width: proxy.size.width + insets.leading + insets.trailing,
            height: proxy.size.height + insets.top + insets.bottom
        )
        bottomInset = max(PixelGrid.snap(insets.bottom - 1.px), 3.px)
        let spare = size.height - insets.top - Self.shop - Self.chrome - bottomInset
        cardHeight = PixelGrid.snap(min(max(spare / 2, 46.px), 66.px))
    }

    var panelHeight: CGFloat { Self.chrome + bottomInset + cardHeight * 2 }
    var sceneHeight: CGFloat { size.height - panelHeight }
}

#Preview {
    ShopScreen()
}
