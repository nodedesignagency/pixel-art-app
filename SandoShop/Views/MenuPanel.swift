import SwiftUI

/// Tabs, option cards and the till.
struct MenuPanel: View {
    let model: ShopModel
    let layout: ScreenLayout

    var body: some View {
        VStack(spacing: 0) {
            VStack(spacing: 0) {
                tabs
                board
            }
            .padding(.top, 4.px)
            OrderBar(model: model)
                .frame(height: 26.px)
                .padding(.vertical, 4.px)
        }
        .padding(.horizontal, 5.px)
        .padding(.bottom, layout.bottomInset)
        .background(alignment: .top) {
            Color.maroon
                .overlay(alignment: .top) {
                    VStack(spacing: 0) {
                        Color.ink.frame(height: 1.px)
                        Color.wood.frame(height: 1.px)
                        Color.woodDark.frame(height: 1.px)
                    }
                }
        }
    }

    private var tabs: some View {
        HStack(spacing: 1.px) {
            ForEach(Ingredient.Category.allCases) { category in
                TabButton(category: category, isOpen: model.category == category && !model.isServed) {
                    model.category = category
                }
            }
        }
        .frame(height: 23.px)
        .disabled(model.isServed)
    }

    private var boardHeight: CGFloat { layout.cardHeight * 2 + 21.px }

    private var board: some View {
        Group {
            if case .served(let ticket) = model.phase {
                Receipt(sandwich: model.sandwich, ticket: ticket, height: boardHeight - 6.px)
                    .padding(.horizontal, 14.px)
                    .padding(.vertical, 3.px)
            } else {
                VStack(spacing: 0) {
                    HStack(spacing: 0) {
                        PixelText(model.category.prompt)
                            .foregroundStyle(Color.woodDark)
                        Spacer(minLength: 0)
                        FillingMeter(count: model.sandwich.fillings.count)
                    }
                    .frame(height: 11.px)
                    .padding(.horizontal, 1.px)
                    cards
                }
                .padding(.horizontal, 4.px)
                .padding(.top, 1.px)
            }
        }
        .frame(maxWidth: .infinity)
        .frame(height: boardHeight, alignment: .top)
        .background { PixelBox(fill: .parchment, shade: .parchmentShade, shadeHeight: 2) }
    }

    private var cards: some View {
        let items = model.category.items
        return VStack(spacing: 3.px) {
            ForEach(0..<2, id: \.self) { row in
                HStack(spacing: 3.px) {
                    ForEach(items.dropFirst(row * 3).prefix(3)) { item in
                        OptionCard(item: item, isOn: model.sandwich.contains(item)) {
                            model.tap(item)
                        }
                    }
                }
                .frame(height: layout.cardHeight)
            }
        }
    }
}

private struct TabButton: View {
    let category: Ingredient.Category
    let isOpen: Bool
    let action: @MainActor () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 0) {
                Sprite("tab_\(category.rawValue)", 13, 11)
                PixelText(category.title)
                    .foregroundStyle(isOpen ? Color.ink : Color.parchmentShade)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(alignment: .bottom) {
                PixelBox(
                    fill: isOpen ? .parchment : .woodDark,
                    light: isOpen ? .cream : .wood,
                    notch: 2
                )
                .padding(.top, isOpen ? 0 : 2.px)
                // The open tab runs into the page below it.
                .padding(.bottom, isOpen ? -3.px : 0)
            }
            .offset(y: isOpen ? 0 : 1.px)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .zIndex(isOpen ? 1 : 0)
        .accessibilityLabel(category.rawValue)
        .accessibilityAddTraits(isOpen ? .isSelected : [])
    }
}

/// Eight slots that fill up as the stack grows.
private struct FillingMeter: View {
    let count: Int

    var body: some View {
        HStack(spacing: 1.px) {
            ForEach(0..<Sandwich.maxFillings, id: \.self) { slot in
                PixelBox(
                    fill: slot < count ? .orange : .parchmentShade,
                    line: .woodDark,
                    light: slot < count ? .orangeLight : nil,
                    notch: 0
                )
                .frame(width: 5.px, height: 6.px)
            }
        }
        .accessibilityElement()
        .accessibilityLabel("\(count) of \(Sandwich.maxFillings) fillings")
    }
}
