import os
from pathlib import Path
from ttc_save_tools import campaign_properties, read_string

save_path = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames/"
    "TownToCityCampaignSave/Campaign 1/Meta.sav"
)

with open(save_path, "rb") as save:
    data = save.read()

_, _, props = campaign_properties(data)

property_name = "ArchipelagoCampaignIdentity"

if property_name in props:
    raw_value = props[property_name][1]
    marker, _ = read_string(raw_value, 0)
    print("Campaign marker found:", marker)
else:
    print("No campaign marker found.")