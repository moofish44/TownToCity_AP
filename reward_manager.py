from ttc_save_tools import campaign_properties, get_collection, modify
import os
from pathlib import Path


def get_unlocked_buildings(save_path):
    with open(save_path, "rb") as save:
        data = save.read()

    _, _, props = campaign_properties(data)

    buildings = get_collection(
        props, "unlockedBuildings", paired=True
    )

    global_buildings = get_collection(
        props, "globalCampaignUnlockedBuildings"
    )

    unlocked_buildings = set()

    for building in buildings:
        if buildings[building] == "EBuildingUnlockState::Unlocked":
            if building in global_buildings:
                unlocked_buildings.add(building)

    return unlocked_buildings

def get_missing_buildings(entitled_buildings, unlocked_buildings):
    return entitled_buildings - unlocked_buildings

def apply_building_rewards(data, missing_buildings):
    for building in sorted(missing_buildings):
        data = modify(data, building, True)

    return data

def write_reward_save(destination, data):
    with open(destination, "xb") as save:
        save.write(data)

if __name__ == "__main__":
    save_path = Path(os.environ["LOCALAPPDATA"]) / (
        "TownToCity/Saved/SaveGames/"
        "TownToCityTempSave/Meta.sav"
    )

    unlocked = get_unlocked_buildings(save_path)

    print("Total unlocked buildings:", len(unlocked))

    print(
        "Picnic table unlocked",
        "DABuilding_PicnicclothTable" in unlocked
    )

    entitled = {"DABuilding_PicnicclothTable"}

    missing = get_missing_buildings(entitled, unlocked)

    print("Missing building rewards:", missing)

    with open(save_path, "rb") as save:
        original_data = save.read()

    modified_data = apply_building_rewards(original_data, missing)

    print("Original save size:", len(original_data))
    print("Modified save size:", len(modified_data))

    _, _, modified_props = campaign_properties(modified_data)

    modified_buildings = get_collection(modified_props, "unlockedBuildings", paired=True)

    print("Modified picnic table state:", modified_buildings.get("DABuilding_PicnicclothTable"))

    destination = Path("Meta_AP_Reward_Test.sav")

    write_reward_save(destination, modified_data)

    print("Reward save created:", destination)

    verified_buildings = get_unlocked_buildings(destination)

    print("Remaining missing rewards:",
          get_missing_buildings(entitled, verified_buildings))