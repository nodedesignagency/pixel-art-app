import SwiftUI

/// The till: running total, bin, and the big button.
struct OrderBar: View {
    let model: ShopModel

    var body: some View {
        HStack(spacing: 3.px) {
            total
            Button { model.clear() } label: { Sprite("trash", 11, 11) }
                .buttonStyle(PixelButtonStyle(fill: .olive, light: .parchmentShade, shade: .oliveDark))
                .frame(width: 24.px)
                .disabled(model.isServed)
                .accessibilityLabel("Clear the sandwich")
            if model.isServed {
                Button { model.startOver() } label: {
                    PixelText("NEXT!", .large).foregroundStyle(Color.cream)
                }
                .buttonStyle(PixelButtonStyle(fill: .leaf, light: .leafLight, shade: .leafDark))
                .accessibilityLabel("Start a new order")
            } else {
                Button { model.order() } label: {
                    PixelText("ORDER", .large).foregroundStyle(Color.cream)
                }
                .buttonStyle(PixelButtonStyle())
                .accessibilityLabel("Place order")
            }
        }
    }

    private var total: some View {
        VStack(spacing: 0) {
            HStack(spacing: 0) {
                PixelText("TOTAL")
                Spacer(minLength: 0)
                PixelText("\(model.sandwich.calories) KCAL")
            }
            .foregroundStyle(Color.parchmentShade)
            HStack(spacing: 3.px) {
                Sprite("coin", 7, 9)
                PixelText(model.sandwich.price.asPrice, .large)
                    .foregroundStyle(Color.goldLight)
                    .contentTransition(.identity)
                Spacer(minLength: 0)
            }
        }
        .padding(.horizontal, 5.px)
        .padding(.vertical, 2.px)
        .frame(width: 82.px)
        .frame(maxHeight: .infinity)
        .background { PixelBox(fill: .ink, line: .woodDark) }
        .accessibilityElement()
        .accessibilityLabel("Total \(model.sandwich.price.asPrice), \(model.sandwich.calories) calories")
    }
}

/// Paper ticket that replaces the cards once the order is in.
struct Receipt: View {
    let sandwich: Sandwich
    let ticket: Int

    var body: some View {
        VStack(spacing: 0) {
            PixelText("ORDER #\(ticket)", .large)
                .padding(.top, 2.px)
            dashes
            ForEach(sandwich.items) { item in
                row(item.name, item.price.asPrice)
            }
            dashes
            row("TOTAL", sandwich.price.asPrice)
            Spacer(minLength: 0)
        }
        .foregroundStyle(Color.ink)
        .padding(.horizontal, 8.px)
        .frame(maxHeight: .infinity)
        .background { TornPaper() }
        .transition(.opacity)
        .accessibilityElement(children: .combine)
    }

    private func row(_ name: String, _ price: String) -> some View {
        HStack(spacing: 0) {
            PixelText(name)
            Spacer(minLength: 0)
            PixelText(price)
        }
        .frame(height: 8.px)
    }

    private var dashes: some View {
        Canvas { context, size in
            for x in stride(from: 0, to: size.width, by: 4.px) {
                context.fill(Path(CGRect(x: x, y: 1.px, width: 2.px, height: 1.px)), with: .color(.parchmentShade))
            }
        }
        .frame(height: 3.px)
    }
}

/// White paper with a zig-zag bottom edge.
private struct TornPaper: View {
    var body: some View {
        Canvas { context, size in
            let body = CGRect(x: 0, y: 0, width: size.width, height: size.height - 4.px)
            for (dx, color) in [(1.px, Color.parchmentShade), (CGFloat.zero, Color(hex: 0xFFFAF0))] {
                context.fill(Path(body.offsetBy(dx: dx, dy: dx)), with: .color(color))
                for x in stride(from: CGFloat.zero, to: size.width, by: 6.px) {
                    for (step, inset) in [0, 1, 2].enumerated() {
                        let tooth = CGRect(x: x + inset.px + dx, y: body.maxY + step.px + dx, width: (6 - inset * 2).px, height: 1.px)
                        context.fill(Path(tooth.intersection(CGRect(origin: .zero, size: size))), with: .color(color))
                    }
                }
            }
        }
    }
}
