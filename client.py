import asyncio
import websockets
import json
import os
from campaign_identity import(load_campaign_identity, verify_campaign_identity)
from location_tracker import get_completed_locations
from pathlib import Path
from state_manager import load_state, save_state
from reward_manager import get_unlocked_buildings, get_missing_buildings


save_root = Path(os.environ["LOCALAPPDATA"]) / (
    "TownToCity/Saved/SaveGames"
)

registered_marker = (
    save_root / "TownToCityCampaignSave"
    / "Campaign 1" / "ap_campaign_identity.json"
)

active_marker = (
    save_root / "TownToCityTempSave"
    / "ap_campaign_identity.json"
)

item_names = {
    900000: "Covered Picnic Table",
    900001: "Test Filler"
}

building_items = {
    900000: "DABuilding_PicnicclothTable"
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

async def scan_loop(checked_locations, valid_locations, websocket, expected_identity, entitled_buildings):
    while True:
        try:
            completed_locations = get_completed_locations()

            unlocked_buildings = get_unlocked_buildings(
                active_marker.parent / "Meta.sav"
            )

            active_identity = load_campaign_identity(active_marker)

            verify_campaign_identity(active_identity, expected_identity)

            missing_buildings = get_missing_buildings(
                entitled_buildings, unlocked_buildings
            )

            if missing_buildings:
                print("Pending building rewards:", missing_buildings)

            completed_ids = []

            for location in completed_locations:
                completed_ids.append(location_ids[location])

            new_checks = []

            for location_id in completed_ids:
                if location_id in valid_locations and location_id not in checked_locations:
                    new_checks.append(location_id)

            print("New checks detected:", new_checks)

            if new_checks:
                check_packet = {
                    "cmd": "LocationChecks",
                    "locations": new_checks
                }

                await websocket.send(json.dumps([check_packet]))
                print("Sent locations:", new_checks)

        except (OSError, ValueError) as error:
            print("Unable to read save:", error)

        await asyncio.sleep(5)

async def connect():
    processed_items = set()
    checked_locations = set()
    valid_locations = set()
    entitled_buildings = set()

    expected_identity = load_campaign_identity(registered_marker)
    print("Registered campaign:", expected_identity["campaign_id"])

    async with websockets.connect("ws://localhost:38281") as websocket:
        print("Connected to Archipelago!")

        message = await websocket.recv()
        packets = json.loads(message)

        for packet in packets:
            if packet["cmd"] == "RoomInfo":
                seed_name = packet["seed_name"]
                print("Seed:", seed_name)
        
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
                    team = packet["team"]
                    slot = packet["slot"]

                    if expected_identity["seed_name"] != seed_name:
                        raise ValueError("Campaign belongs to a different seed.")

                    if expected_identity["team"] != team:
                        raise ValueError("Campaign belongs to a different team.")

                    if expected_identity["slot"] != slot:
                        raise ValueError("Campaign belongs to a different slot.")

                    print("Campaign registration verified!")

                    print("Team:", team)
                    print ("Slot:", slot)

                    state_path = Path(f"received_{seed_name}_{team}_{slot}.json")
                    print("State file:", state_path)

                    processed_items = load_state(state_path)
                    print("Previously recorded items:", processed_items)

                    checked_locations.update(packet["checked_locations"])
                    valid_locations.update(packet["checked_locations"])
                    valid_locations.update(packet["missing_locations"])

                    print("Valid locations:", valid_locations)
                    
                    asyncio.create_task(
                        scan_loop(
                            checked_locations,
                            valid_locations,
                            websocket,
                            expected_identity,
                            entitled_buildings
                        )
                    )


                elif packet["cmd"] == "ReceivedItems":
                    print("Items Received!")
                    print("Starting Index:", packet["index"])

                    item_index = packet["index"]

                    for item in packet["items"]:
                        item_id = item["item"]

                        if item_id in building_items:
                            building = building_items[item_id]
                            entitled_buildings.add(building)

                        if item_index not in processed_items:
                            print("New item:", item_index, item_names[item_id])

                            if item_id in building_items:
                                building = building_items[item_id]
                                print("Building to unlock:", building)

                            processed_items.add(item_index)
                            save_state(state_path, processed_items)
                        else:
                            print("Already processed:", item_index)

                        item_index += 1

                    print("Entitled buildings:", entitled_buildings)

                elif packet["cmd"] == "RoomUpdate":
                    if "checked_locations" in packet:
                        checked_locations.update(packet["checked_locations"])
                        print("Server confirmed checks updated!")

                else:
                    print(packet)

            
                             

if __name__ == "__main__":
    asyncio.run(connect())
