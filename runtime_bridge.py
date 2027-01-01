import os
from pathlib import Path

bridge_path = Path(os.environ["LOCALAPPDATA"]) / "TownToCityAP"

bridge_path.mkdir(exist_ok=True)

message_path = bridge_path / "message.txt"

with open(message_path, "w") as file:
    file.write("Potato delivery incoming!")

    print("Message sent:", message_path)