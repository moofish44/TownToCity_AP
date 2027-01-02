import os
import uuid
from pathlib import Path
from campaign_identity import load_campaign_identity

bridge_path = Path(os.environ["LOCALAPPDATA"]) / "TownToCityAP"

bridge_path.mkdir(exist_ok=True)

message_path = bridge_path / "message.txt"
temp_path = message_path.with_suffix(".tmp")

registered_marker = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames/"
    "TownToCityCampaignSave/Campaign 1/"
    "ap_campaign_identity.json"
)

identity = load_campaign_identity(registered_marker)
campaign_id = identity["campaign_id"]

action = "GRANT_BUILDING"
item_id = 900000
building = "DABuilding_PicnicclothTable"
request_id = str(uuid.uuid4())

message = f"{action}\n{item_id}\n{building}\n{campaign_id}\n{request_id}"

with open(temp_path, "w") as file:
    file.write(message)

temp_path.replace(message_path)