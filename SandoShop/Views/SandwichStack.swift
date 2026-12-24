import SwiftUI

/// The sandwich being built. Each layer is a full sprite, raised by the height of what is under it.
struct SandwichStack: View {
    let sandwich: Sandwich
    let isServed: Bool
    let tosses: Int

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    /// Crumb frame showing right now, if something just landed.
    @State private var puff: Int?

    private struct Layer: Identifiable, Equatable {
        let id: String
        let order: Int
        let lift: Int
    }

    private var layers: [Layer] {
        var lift = 0
        var result: [Layer] = []
        for item in sandwich.items {
            result.append(Layer(id: item.id, order: result.count, lift: lift))
            lift += item.height
        }
        if isServed {
            result.append(Layer(id: "top_\(sandwich.bread.id)", order: result.count, lift: lift))
        }
        return result
    }

    var body: some View {
        ZStack(alignment: .topLeading) {
            pile
            if let puff {
                Sprite("crumbs_\(puff)", 120, 20)
                    .at(-4, 56 - topLift)
            }
        }
        .task(id: tosses) { await land() }
        .accessibilityElement()
        .accessibilityLabel("Your sandwich")
        .accessibilityValue(sandwich.items.map(\.name).joined(separator: ", ").lowercased())
    }

    private var pile: some View {
        ZStack(alignment: .topLeading) {
            ForEach(layers) { layer in
                Sprite("layer_\(layer.id)", 112, 96)
                    .modifier(Lift(points: -layer.lift.px))
                    .transition(toss)
                    .zIndex(Double(layer.order))
            }
            if isServed {
                Sprite("pick", 16, 30)
                    .at(48, 27 - sandwich.height)
                    .transition(pickDrop)
                    .zIndex(100)
            }
        }
        .animation(.linear(duration: Toss.duration), value: layers)
        // The pile sinks a pixel on the frame something hits it.
        .offset(y: puff == 0 ? 1.px : 0)
    }

    /// Waits for the lob to finish, then plays the three crumb frames.
    private func land() async {
        puff = nil
        guard tosses > 0 else { return }
        try? await Task.sleep(for: .seconds(Toss.duration))
        for frame in 0..<3 {
            guard !Task.isCancelled else { return }
            puff = frame
            try? await Task.sleep(for: .milliseconds(70))
        }
        guard !Task.isCancelled else { return }
        puff = nil
    }

    private var topLift: Int { layers.last?.lift ?? 0 }

    private var toss: AnyTransition {
        reduceMotion ? .opacity : AnyTransition(Toss())
    }

    private var pickDrop: AnyTransition {
        let drop = AnyTransition.offset(y: -40.px).combined(with: .opacity)
        return .asymmetric(
            insertion: drop.animation(.easeIn(duration: 0.16).delay(0.55)),
            removal: .identity
        )
    }
}

/// Lob from the shopkeeper's hand onto the stack; removed layers hop off.
private struct Toss: Transition {
    static let duration = 0.36

    func body(content: Content, phase: TransitionPhase) -> some View {
        content
            .modifier(Lob(progress: phase == .willAppear ? 0 : 1))
            .modifier(Lift(points: phase == .didDisappear ? -10.px : 0))
            .opacity(phase == .didDisappear ? 0 : 1)
    }
}

private struct Lob: ViewModifier, Animatable {
    var progress: Double

    nonisolated var animatableData: Double {
        get { progress }
        set { progress = newValue }
    }

    func body(content: Content) -> some View {
        let done = CGFloat(progress)
        let left: CGFloat = 1 - done
        let rise: CGFloat = 44.px * left + 120.px * done * left
        content
            .offset(x: PixelGrid.snap(-30.px * left), y: PixelGrid.snap(-rise))
            .opacity(progress < 0.06 ? 0 : 1)
    }
}

/// Vertical offset that animates in whole art pixels.
private struct Lift: ViewModifier, Animatable {
    var points: CGFloat

    nonisolated var animatableData: CGFloat {
        get { points }
        set { points = newValue }
    }

    func body(content: Content) -> some View {
        content.offset(y: PixelGrid.snap(points))
    }
}
