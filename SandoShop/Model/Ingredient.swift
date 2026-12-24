/// One thing you can put in a sandwich.
///
/// `id` doubles as the sprite key: `layer_<id>` on the sandwich, `icon_<id>` on the menu card.
struct Ingredient: Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let category: Category
    /// Price in cents.
    let price: Int
    let calories: Int
    /// How many art pixels it raises whatever is stacked on top of it.
    let height: Int
    /// What the shopkeeper says when it goes on. Keep it under 22 letters or so to fit the bubble.
    let quip: String

    enum Category: String, CaseIterable, Identifiable, Sendable {
        case bread, main, cheese, veg, sauce

        var id: Self { self }
        var title: String { rawValue.uppercased() }

        var prompt: String {
            switch self {
            case .bread: "PICK YOUR BREAD"
            case .main: "PICK A FILLING"
            case .cheese: "SAY CHEESE"
            case .veg: "GO ON, EAT YOUR GREENS"
            case .sauce: "GET SAUCY"
            }
        }

        var items: [Ingredient] { Ingredient.menu.filter { $0.category == self } }
    }
}

extension Ingredient {
    /// To add an item, add a row here and draw its layer and icon in `Art/`.
    static let menu: [Ingredient] = [
        .init(id: "white", name: "WHITE", category: .bread, price: 400, calories: 160, height: 8, quip: "SOFT AND SIMPLE!"),
        .init(id: "wheat", name: "WHEAT", category: .bread, price: 420, calories: 150, height: 8, quip: "GOOD AND HEARTY!"),
        .init(id: "rye", name: "DARK RYE", category: .bread, price: 450, calories: 140, height: 8, quip: "MY GRANDPA'S RYE!"),
        .init(id: "sourdough", name: "SOURDOUGH", category: .bread, price: 480, calories: 170, height: 8, quip: "BAKED AT 5 AM!"),
        .init(id: "grilled", name: "GRILLED", category: .bread, price: 450, calories: 190, height: 8, quip: "HOT OFF THE GRILL!"),
        .init(id: "seeded", name: "SEEDED", category: .bread, price: 460, calories: 180, height: 8, quip: "SESAME ALL OVER!"),

        .init(id: "ham", name: "HAM", category: .main, price: 200, calories: 120, height: 5, quip: "SLICED TO ORDER!"),
        .init(id: "turkey", name: "TURKEY", category: .main, price: 220, calories: 110, height: 5, quip: "SLOW ROASTED!"),
        .init(id: "bacon", name: "BACON", category: .main, price: 250, calories: 160, height: 4, quip: "HEAR THAT SIZZLE?"),
        .init(id: "egg", name: "FRIED EGG", category: .main, price: 150, calories: 90, height: 4, quip: "SUNNY SIDE UP!"),
        .init(id: "lox", name: "LOX", category: .main, price: 350, calories: 130, height: 4, quip: "FRESH THIS MORNING!"),
        .init(id: "katsu", name: "KATSU", category: .main, price: 380, calories: 280, height: 7, quip: "EXTRA CRUNCHY!"),

        .init(id: "cheddar", name: "CHEDDAR", category: .cheese, price: 100, calories: 110, height: 2, quip: "SHARP CHOICE!"),
        .init(id: "swiss", name: "SWISS", category: .cheese, price: 110, calories: 100, height: 2, quip: "HOLES ARE FREE!"),
        .init(id: "mozza", name: "MOZZA", category: .cheese, price: 140, calories: 90, height: 4, quip: "MELTS LIKE A DREAM!"),
        .init(id: "brie", name: "BRIE", category: .cheese, price: 160, calories: 100, height: 4, quip: "OOH, FANCY!"),
        .init(id: "pepperjack", name: "PEP JACK", category: .cheese, price: 120, calories: 110, height: 2, quip: "THAT ONE BITES BACK!"),
        .init(id: "blue", name: "BLUE", category: .cheese, price: 150, calories: 100, height: 4, quip: "BOLD. I LIKE IT!"),

        .init(id: "lettuce", name: "LETTUCE", category: .veg, price: 50, calories: 5, height: 4, quip: "CRUNCH!"),
        .init(id: "tomato", name: "TOMATO", category: .veg, price: 60, calories: 10, height: 4, quip: "RIPE AND JUICY!"),
        .init(id: "cucumber", name: "CUCUMBER", category: .veg, price: 50, calories: 5, height: 3, quip: "COOL AS YOU!"),
        .init(id: "avocado", name: "AVOCADO", category: .veg, price: 180, calories: 80, height: 4, quip: "PERFECTLY RIPE. PHEW!"),
        .init(id: "onion", name: "RED ONION", category: .veg, price: 40, calories: 10, height: 3, quip: "I'M NOT CRYING!"),
        .init(id: "pickles", name: "PICKLES", category: .veg, price: 50, calories: 5, height: 3, quip: "KIND OF A BIG DILL!"),

        .init(id: "mayo", name: "MAYO", category: .sauce, price: 30, calories: 90, height: 1, quip: "MADE IN HOUSE!"),
        .init(id: "mustard", name: "MUSTARD", category: .sauce, price: 30, calories: 10, height: 1, quip: "A LITTLE KICK!"),
        .init(id: "ketchup", name: "KETCHUP", category: .sauce, price: 30, calories: 20, height: 1, quip: "A CLASSIC!"),
        .init(id: "pesto", name: "PESTO", category: .sauce, price: 70, calories: 80, height: 1, quip: "BASIL FROM THE ROOF!"),
        .init(id: "bbq", name: "BBQ", category: .sauce, price: 40, calories: 40, height: 1, quip: "SMOKY!"),
        .init(id: "sriracha", name: "SRIRACHA", category: .sauce, price: 40, calories: 15, height: 1, quip: "CAREFUL, IT'S HOT!"),
    ]
}

extension Int {
    /// Cents as a menu price, for example `$1.50`.
    var asPrice: String {
        let cents = self % 100
        return "$\(self / 100).\(cents < 10 ? "0" : "")\(cents)"
    }
}
