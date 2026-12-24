import SwiftUI

/// Built from parts so he can breathe, blink, throw things and give a thumbs up.
struct Shopkeeper: View {
    let tosses: Int
    let isServed: Bool

    @State private var isTossing = false

    var body: some View {
        Ambient { tick in
            ZStack(alignment: .topLeading) {
                part("body")
                ZStack(alignment: .topLeading) {
                    part("head")
                    part("eyes_\(eyes(tick))")
                    if isServed { part("mouth_open") }
                }
                .at(0, tick % 8 < 4 ? 0 : 1)
                part("arm_left_rest")
                part("arm_right_\(rightArm)")
            }
        }
        .accessibilityElement()
        .accessibilityLabel(isServed ? "Shopkeeper, giving a thumbs up" : "Shopkeeper")
        .task(id: tosses) {
            guard tosses > 0 else { return }
            isTossing = true
            try? await Task.sleep(for: .milliseconds(420))
            guard !Task.isCancelled else { return }
            isTossing = false
        }
    }

    private var rightArm: String {
        if isTossing { "toss" } else if isServed { "cheer" } else { "rest" }
    }

    private func eyes(_ tick: Int) -> String {
        if isServed { return "happy" }
        if isTossing { return "look" }
        return switch tick % 23 {
        case 0: "closed"
        case 9...13: "look"
        default: "open"
        }
    }

    private func part(_ name: String) -> Sprite {
        Sprite("chef_\(name)", 88, 96)
    }
}
