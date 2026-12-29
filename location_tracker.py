# Experimental quest tracker.
# Requires a local TrackerTest.zip campaign archive.
# Check reporting is simulated; no AP connection yet.

from zipfile import ZipFile
from ttc_save_tools import meta_member, campaign_properties, get_collection
import time

quest_locations = {
    "Default__DOQuest_PlayingCupid1_C": "Playing Cupid 1",
    "Default__DOQuest_PetRock1_C": "Pet Rock 1",
    "Default__DOQuest_PetRock2_C": "Pet Rock 2",
    "Default__DOQuest_PetRock3_C": "Pet Rock 3",
    "Default__DOQuest_ReadingSpot1_C": "Reading Spot 1",
    "FakePotatoQuest": "The Potato of Legend"
}

sent_checks = set()

def scan_locations():
    with ZipFile("TrackerTest.zip") as archive:
        data = archive.read(meta_member(archive))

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
        scan_locations()
        time.sleep(5)