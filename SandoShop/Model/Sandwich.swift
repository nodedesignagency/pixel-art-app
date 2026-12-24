/// The sandwich on the board: always one bread, plus fillings in the order they were added.
struct Sandwich: Equatable, Sendable {
    static let maxFillings = 8

    private(set) var bread: Ingredient
    private(set) var fillings: [Ingredient] = []

    enum Change: Equatable, Sendable {
        case added, removed, full, unchanged
    }

    init(bread: Ingredient = Ingredient.menu[0]) {
        self.bread = bread
    }

    var isFull: Bool { fillings.count >= Self.maxFillings }
    var items: [Ingredient] { [bread] + fillings }
    var price: Int { items.reduce(0) { $0 + $1.price } }
    /// Two slices of bread, one of everything else.
    var calories: Int { items.reduce(bread.calories) { $0 + $1.calories } }
    /// Height of the open stack in art pixels.
    var height: Int { items.reduce(0) { $0 + $1.height } }

    func contains(_ item: Ingredient) -> Bool {
        item == bread || fillings.contains(item)
    }

    /// Bread swaps. Everything else goes on top, or comes off if it is already there.
    mutating func toggle(_ item: Ingredient) -> Change {
        if item.category == .bread {
            guard item != bread else { return .unchanged }
            bread = item
            return .added
        }
        if let index = fillings.firstIndex(of: item) {
            fillings.remove(at: index)
            return .removed
        }
        guard !isFull else { return .full }
        fillings.append(item)
        return .added
    }

    mutating func clear() {
        fillings.removeAll()
    }
}
