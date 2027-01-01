import os
from pathlib import Path
from campaign_identity import (
    create_campaign_identity,
    save_campaign_identity,
    load_campaign_identity
)

campaign_path = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames/"
    "TownToCityCampaignSave/Campaign 1"
)

marker_path = campaign_path / "ap_campaign_identity.json"

print("Campaign path:", campaign_path)
print("Folder exists:", campaign_path.exists())
print("Meta.sav exists:", (campaign_path / "Meta.sav").is_file())

if not (campaign_path / "Meta.sav").is_file():
    raise ValueError("Campaign save not found.")

identity = create_campaign_identity("90314598711493032104", 0, 1)

save_campaign_identity(marker_path, identity)

print("Campaign registered!")
print(load_campaign_identity(marker_path))