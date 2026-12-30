from BaseClasses import Region
from .Locations import TownToCityLocation, location_table

def create_regions(world):
    menu = Region("Menu", world.player, world.multiworld)
    town = Region("Starting Town", world.player, world.multiworld)

    world.multiworld.regions.extend([menu, town])

    menu.connect(town)
    
    for location_name, location_id in location_table.items():
        location = TownToCityLocation(
            world.player,
            location_name,
            location_id,
            town
        )

        town.locations.append(location)