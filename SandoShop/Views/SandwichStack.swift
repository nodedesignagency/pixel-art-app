import SwiftUI

/// The sandwich being built. Each layer is a full sprite, raised by the height of what is under it.
struct SandwichStack: View {
    let sandwich: Sandwich
    let isServed: Bool
    let tosses: Int

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private struct Layer: Identifiable, Equatable {
        let id: String
        let lift: Int
    }

    private var layers: [Layer] {
        var lift = 0
        var result: [Layer] = []
        for item in sandwich.items {
            result.append(Layer(id: item.id, lift: lift))
            lift += item.height
        }
        if isServed {
            result.append(Layer(id: "top_\(sandwich.bread.id)", lift: lift))
        }
        return result
    }

    var body: some View {
        ZStack(alignment: .topLeading) {
            ForEach(Array(layers.enumerated()), id: \.element.id) { index, layer in
                Sprite("layer_\(layer.id)", 112, 96)
                    .modifier(Lift(points: -layer.lift.px))
                    .transition(toss)
                    .zIndex(Double(index))
            }
            if isServed {
                Sprite("pick", 16, 30)
                    .at(48, 27 - sandwich.height)
                    .transition(.asymmetric(
                        insertion: .offset(y: -40.px).combined(with: .opacity)
                            .animation(.easeIn(duration: 0.16).delay(0.55)),
                        removal: .identity
                    ))
                    .zIndex(100)
            }
        }
        .animation(.linear(duration: Toss.duration), value: layers)
        .keyframeAnimator(initialValue: Impact(), trigger: tosses) { stack, impact in
            stack
                .offset(y: PixelGrid.snap(impact.sink))
                .overlay(alignment: .topLeading) {
                    if impact.puff > 0 {
                        Sprite("crumbs_\(Int(impact.puff) - 1)", 120, 20)
                            .at(-4, 56 - topLift)
                    }
                }
        } keyframes: { _ in
            KeyframeTrack(\.sink) {
                LinearKeyframe(0, duration: Toss.duration)
                LinearKeyframe(2.px, duration: 0.05)
                LinearKeyframe(0, duration: 0.10)
            }
            KeyframeTrack(\.puff) {
                LinearKeyframe(0, duration: Toss.duration)
                MoveKeyframe(1)
                LinearKeyframe(1, duration: 0.07)
                MoveKeyframe(2)
                LinearKeyframe(2, duration: 0.07)
                MoveKeyframe(3)
                LinearKeyframe(3, duration: 0.07)
                MoveKeyframe(0)
            }
        }
        .accessibilityElement()
        .accessibilityLabel("Your sandwich")
        .accessibilityValue(sandwich.items.map(\.name).joined(separator: ", ").lowercased())
    }

    private var topLift: Int { layers.last?.lift ?? 0 }

    private var toss: AnyTransition {
        reduceMotion ? .opacity : AnyTransition(Toss())
    }

    /// What happens to the pile when something lands on it.
    private struct Impact {
        var sink: CGFloat = 0
        var puff: Double = 0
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
        let left = 1 - progress
        let rise = 44 * left + 120 * progress * left
        content
            .offset(x: PixelGrid.snap(-30.px * left), y: PixelGrid.snap(-CGFloat(rise) * PixelGrid.unit))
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
