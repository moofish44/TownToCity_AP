import asyncio
import websockets
import json
from location_tracker import get_completed_locations

item_names = {
    900000: "Covered Picnic Table",
    900001: "Test Filler"
}

location_ids = {
    "Playing Cupid 1": 910000,
    "Playing Cupid 2": 910001,
    "Pet Rock 1": 910002,
    "Pet Rock 2": 910003,
    "Pet Rock 3": 910004,
    "Reading Spot 1": 910005,
    "Buy Baguette": 910006
}

async def connect():
    processed_items = set()
    completed_locations = get_completed_locations()
    completed_ids = []

    for location in completed_locations:
        completed_ids.append(location_ids[location])

    async with websockets.connect("ws://localhost:38281") as websocket:
        print("Connected to Archipelago!")

        message = await websocket.recv()
        packets = json.loads(message)

        for packet in packets:
            print(packet["cmd"])
            print(packet["seed_name"])
        
        connect_packet = {
            "cmd": "Connect",
            "name": "MasonTTC",
            "game": "Town to City",
            "password": None,
            "uuid": "TTC-Development",
            "version": {
                "major": 0,
                "minor": 6,
                "build": 8,
                "class": "Version"
            },
            "items_handling": 7,
            "tags": ["AP"],
            "slot_data": True

        }

        await websocket.send(json.dumps([connect_packet]))

        while True:
            message = await websocket.recv()
            packets = json.loads(message)

            for packet in packets:
                if packet["cmd"] == "Connected":
                    missing_locations = packet["missing_locations"]
                    new_checks = []

                    for location_id in completed_ids:
                        if location_id in missing_locations:
                            new_checks.append(location_id)

                    print("New checks to send:", new_checks)

                    if new_checks:
                        check_packet = {
                            "cmd": "LocationChecks",
                            "locations": new_checks
                        }

                        await websocket.send(json.dumps([check_packet]))
                        print("Reported Locations:", new_checks)

                elif packet["cmd"] == "ReceivedItems":
                    print("Items Received!")
                    print("Starting Index:", packet["index"])

                    item_index = packet["index"]

                    for item in packet["items"]:
                        item_id = item["item"]

                        if item_index not in processed_items:
                            print("New item:", item_index, item_names[item_id])
                            processed_items.add(item_index)
                        else:
                            print("Already processed:", item_index)

                        item_index += 1

                else:
                    print(packet)

            
                             

if __name__ == "__main__":
    asyncio.run(connect())
