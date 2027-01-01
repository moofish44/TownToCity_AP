import os
from pathlib import Path

save_path = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames/"
    "TownToCityCampaignSave/Campaign 1"
)

if not (save_path / "Meta.sav").is_file():
    raise ValueError("Campaign save not found.")

marker_path = save_path / "ap_marker_test.txt"

with open(marker_path, "x") as file:
    file.write("Potato Passport V2")

print("Marker created:", marker_path)