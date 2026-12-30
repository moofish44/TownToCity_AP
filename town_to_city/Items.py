from BaseClasses import Item, ItemClassification

class TownToCityItem(Item):
    game = "Town to City"

item_table = {
    "Covered Picnic Table": 900000,
    "Test Filler": 900001
}

item_classifications = {
    "Covered Picnic Table": ItemClassification.progression,
    "Test Filler": ItemClassification.filler
}

item_counts = {
    "Covered Picnic Table": 1,
    "Test Filler": 6
}