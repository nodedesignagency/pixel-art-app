import SwiftUI

/// A rectangle with its corner pixels knocked out.
struct NotchedRectangle: Shape {
    var notch = 1

    func path(in rect: CGRect) -> Path {
        var path = Path()
        for step in 0...notch {
            let across = CGFloat(step) * PixelGrid.unit
            let down = CGFloat(notch - step) * PixelGrid.unit
            path.addRect(rect.insetBy(dx: across, dy: down))
        }
        return path
    }
}

/// Outlined box with an optional lit top edge and shaded bottom edge.
struct PixelBox: View {
    var fill: Color
    var line = Color.ink
    var light: Color?
    var shade: Color?
    var shadeHeight = 1
    var notch = 1

    var body: some View {
        NotchedRectangle(notch: notch)
            .fill(line)
            .overlay {
                Rectangle()
                    .fill(fill)
                    .overlay(alignment: .top) {
                        if let light { light.frame(height: 1.px) }
                    }
                    .overlay(alignment: .bottom) {
                        if let shade { shade.frame(height: shadeHeight.px) }
                    }
                    .clipShape(NotchedRectangle(notch: max(notch - 1, 0)))
                    .padding(1.px)
            }
    }
}

/// Gold brackets that hug a selected card.
struct CornerBrackets: View {
    var length = 6

    var body: some View {
        Canvas { context, size in
            let long = length.px
            for (color, weight, inset) in [(Color.ink, 3.px, CGFloat.zero), (Color.gold, 1.px, 1.px)] {
                let reach = long - inset * 2
                for x in [inset, size.width - inset - reach] {
                    for y in [inset, size.height - inset - weight] {
                        context.fill(Path(CGRect(x: x, y: y, width: reach, height: weight)), with: .color(color))
                    }
                }
                for x in [inset, size.width - inset - weight] {
                    for y in [inset, size.height - inset - reach] {
                        context.fill(Path(CGRect(x: x, y: y, width: weight, height: reach)), with: .color(color))
                    }
                }
            }
        }
        .allowsHitTesting(false)
    }
}

/// A chunky key: lit on top, thick shade below, sinks one pixel when pressed, fades when disabled.
struct PixelButtonStyle: ButtonStyle {
    @Environment(\.isEnabled) private var isEnabled

    var fill = Color.orange
    var light = Color.orangeLight
    var shade = Color.orangeDark

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .offset(y: configuration.isPressed ? 0 : -1.px)
            .background {
                PixelBox(
                    fill: fill,
                    light: configuration.isPressed ? shade : light,
                    shade: shade,
                    shadeHeight: configuration.isPressed ? 1 : 3,
                    notch: 2
                )
            }
            .opacity(isEnabled ? 1 : 0.35)
            .contentShape(Rectangle())
    }
}
