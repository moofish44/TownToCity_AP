import os
from pathlib import Path

bridge_path = Path(os.environ["LOCALAPPDATA"]) / "TownToCityAP"

response_path = bridge_path / "response.txt"

with open(response_path, "r") as file:
    response = file.read()

print("Message received!:", response)