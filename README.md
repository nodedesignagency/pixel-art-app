# Sando Shop

A one-screen SwiftUI app for ordering a sandwich, drawn entirely in pixel art. Pick bread, fillings, cheese, veg and sauce; the shopkeeper throws each one onto the board and you watch the sandwich stack up.

## Run it

Open `SandoShop.xcodeproj` in Xcode 16 or later and run on any iPhone simulator (iOS 17+). To run on your own phone, set your team and bundle identifier under Signing & Capabilities.

## Where things are

| Folder | What is in it |
| --- | --- |
| `SandoShop/Model` | The menu, the sandwich rules and the screen's state. Edit prices and names in `Ingredient.swift`. |
| `SandoShop/Views` | The shop, the shopkeeper, the sandwich, the menu cards and the till. |
| `SandoShop/Design` | The pixel grid (1 art pixel = 2 points), palette, fonts and boxes. |
| `Art` | Python scripts that draw every sprite. `python3 Art/build.py` redraws the asset catalog. |

Placing an order only updates the screen. To send it somewhere real, start from `ShopModel.order()`.

## Adding an ingredient

1. Draw its layer in `Art/layers.py` and its card icon in `Art/icons.py`, then run `python3 Art/build.py`.
2. Add a row to `Ingredient.menu`. Its `id` must match the sprite name, and `height` is how many pixels it lifts the layer above.

## Fonts

Tiny5 and Jersey 10, both under the SIL Open Font License (texts in `SandoShop/Fonts`).
