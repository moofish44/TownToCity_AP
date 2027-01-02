import os
from pathlib import Path

bridge_path = Path(os.environ["LOCALAPPDATA"]) / "TownToCityAP"

message_path = bridge_path / "message.txt"

with open(message_path, "r") as file:
    request_lines = file.read().splitlines()
    
if len(request_lines) != 5:
    raise ValueError("Invalid request format.")

request_id = request_lines[4]

response_path = bridge_path / f"response_{request_id}.txt"

if not response_path.exists():
    print("Waiting for response!")
    raise SystemExit

with open(response_path, "r") as file:
    response_lines = file.read().splitlines()

if len(response_lines) != 2:
    raise ValueError("Invalid response format.")

responseid = response_lines[0]
status = response_lines[1]

request_id = request_lines[4]
response_id = response_lines[0]
status = response_lines[1]

if request_id == response_id:
    print("Response verified:", status)
else:
    print("Stale response detected!")