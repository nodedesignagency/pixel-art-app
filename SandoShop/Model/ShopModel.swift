import Observation

/// Everything the screen reacts to: the sandwich, the open menu tab, and what the shopkeeper is up to.
@MainActor
@Observable
final class ShopModel {
    enum Phase: Equatable {
        case building
        case served(ticket: Int)
    }

    private(set) var sandwich = Sandwich()
    private(set) var phase = Phase.building
    var category = Ingredient.Category.bread

    private(set) var speech = Speech(id: 0, text: "HI! WHAT'LL IT BE?")
    /// Goes up each time something is thrown onto the board. Drives the arm, crumbs and haptics.
    private(set) var tosses = 0
    private(set) var refusals = 0
    private var ticketsServed = 0

    struct Speech: Equatable {
        var id: Int
        var text: String
    }

    var isServed: Bool { phase != .building }

    func tap(_ item: Ingredient) {
        guard !isServed else { return }
        switch sandwich.toggle(item) {
        case .added:
            tosses += 1
            say(item.quip)
        case .removed:
            say("NO \(item.name), GOT IT.")
        case .full:
            refusals += 1
            say("ANY TALLER AND IT TIPS OVER!")
        case .unchanged:
            break
        }
    }

    func clear() {
        guard !isServed, !sandwich.fillings.isEmpty else { return }
        sandwich.clear()
        say("CLEAN SLATE!")
    }

    /// Closes the sandwich and rings it up. This is the place to send the order to a real backend.
    func order() {
        guard !isServed else { return }
        guard !sandwich.fillings.isEmpty else {
            refusals += 1
            say("JUST BREAD? ADD SOMETHING!")
            return
        }
        ticketsServed += 1
        tosses += 1
        phase = .served(ticket: ticketsServed)
        say("ORDER UP! ENJOY!")
    }

    func startOver() {
        sandwich = Sandwich()
        category = .bread
        phase = .building
        tosses += 1
        say("WHO'S NEXT?")
    }

    private func say(_ text: String) {
        speech = Speech(id: speech.id + 1, text: text)
    }
}
