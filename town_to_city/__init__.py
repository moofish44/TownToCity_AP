from worlds.AutoWorld import World

from .Items import TownToCityItem, item_table, item_classifications, item_counts
from .Locations import location_table
from .Regions import create_regions
from .Options import TownToCityOptions

class TownToCityWorld(World):
    game = "Town to City"

    options_dataclass = TownToCityOptions
    options: TownToCityOptions

    item_name_to_id = item_table
    location_name_to_id = location_table

    def create_item(self, name):
        return TownToCityItem(
            name,
            item_classifications[name],
            item_table[name],
            self.player
        )
    def create_items(self):
        for name, count in item_counts.items():
            for _ in range(count):
                item = self.create_item(name)
                self.multiworld.itempool.append(item)

    def create_regions(self):
        create_regions(self)

    def get_filler_item_name(self):
        return "Test Filler"

    def set_rules(self):
        self.multiworld.completion_condition[self.player] = (
            lambda state: state.has("Covered Picnic Table", self.player)
        )
        