import XCTest

final class Walkthrough: XCTestCase {
    let app = XCUIApplication()

    func shot(_ name: String) {
        let data = XCUIScreen.main.screenshot().pngRepresentation
        try? data.write(to: URL(fileURLWithPath: "/tmp/shots/\(name).png"))
    }

    func tap(_ label: String) {
        let button = app.buttons[label].firstMatch
        XCTAssertTrue(button.waitForExistence(timeout: 10), "missing \(label)")
        XCTAssertTrue(button.isHittable, "not hittable: \(label)")
        button.tap()
    }

    func add(_ tab: String, _ items: String...) {
        tap(tab)
        for item in items {
            tap(item)
            XCTAssertTrue(app.buttons[item].firstMatch.isSelected, "\(item) not selected")
        }
    }

    func testWalkthrough() {
        continueAfterFailure = true
        app.launch()
        sleep(2)
        shot("1-start")
        add("main", "ham")
        shot("2-ham")
        add("cheese", "cheddar")
        add("veg", "lettuce", "tomato")
        sleep(1)
        shot("3-veg")
        add("bread", "sourdough")
        add("main", "bacon")
        add("sauce", "mayo")
        sleep(1)
        shot("4-sauce")
        let sandwich = app.otherElements["Your sandwich"].firstMatch
        XCTAssertEqual(sandwich.value as? String, "sourdough, ham, cheddar, lettuce, tomato, bacon, mayo")
        tap("Place order")
        sleep(2)
        shot("5-served")
        tap("Start a new order")
        sleep(1)
        shot("6-next")
        tap("Place order")
        sleep(1)
        shot("7-only-bread")
        add("main", "katsu", "fried egg", "ham", "turkey", "bacon")
        add("veg", "avocado", "tomato", "lettuce")
        tap("cucumber")
        XCTAssertFalse(app.buttons["cucumber"].firstMatch.isSelected)
        sleep(1)
        shot("8-full")
        tap("tomato")
        XCTAssertFalse(app.buttons["tomato"].firstMatch.isSelected)
        tap("Place order")
        sleep(2)
        shot("9-full-served")
        tap("Start a new order")
        add("cheese", "brie")
        tap("Clear the sandwich")
        XCTAssertFalse(app.buttons["brie"].firstMatch.isSelected)
    }
}
