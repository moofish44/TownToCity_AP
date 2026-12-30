# Experimental quest tracker.
# Requires a local TrackerTest.zip campaign archive.
# Check reporting is simulated; no AP connection yet.

import os
from pathlib import Path
from ttc_save_tools import meta_member, campaign_properties, get_collection
import time

quest_locations = {
    "Default__DOQuest_PlayingCupid1_C": "Playing Cupid 1",
    "Default__DOQuest_PlayingCupid2_C": "Playing Cupid 2",
    "Default__DOQuest_PetRock1_C": "Pet Rock 1",
    "Default__DOQuest_PetRock2_C": "Pet Rock 2",
    "Default__DOQuest_PetRock3_C": "Pet Rock 3",
    "Default__DOQuest_ReadingSpot1_C": "Reading Spot 1",
    "Default__DOQuest_BuyBaguette_C": "Buy Baguette",
    "FakePotatoQuest": "The Potato of Legend"
}

sent_checks = set()

save_path = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames/"
    "TownToCityTempSave/Meta.sav"
)

def get_completed_locations():
    with open(save_path, "rb") as save:
        data = save.read()

    _, _, props = campaign_properties(data)

    quests = get_collection(props, "totalCompletedQuests")

    completed_locations = set()

    for quest in quest_locations:
        if quest in quests:
            completed_locations.add(quest_locations[quest])

    return completed_locations

def scan_locations():
    with open(save_path, "rb") as save:
        data = save.read()

    _, _, props = campaign_properties(data)

    quests = get_collection(props, "totalCompletedQuests")

    for quest in quest_locations:
        if quest in quests:
            if quest not in sent_checks:
                print("Sending check:", quest_locations[quest])
                sent_checks.add(quest)
            else:
                print("Already sent:", quest_locations[quest])
        else:
            print("Location Incomplete:", quest_locations[quest])
    print("Total sent checks:", len(sent_checks))

if __name__ == "__main__":
    while True:
        try:
            scan_locations()
        except (OSError, ValueError) as error:
            print("Unable to read save:", error)
        
        time.sleep(5)