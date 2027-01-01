import uuid
import os
import json
from pathlib import Path

CAMPAIGN_PREFIX = "AP_Campaign_"

def create_campaign_marker():
    campaign_id = uuid.uuid4()
    campaign_marker = f"{CAMPAIGN_PREFIX}{campaign_id}"
    return campaign_marker

def find_campaign_marker(entries):
    markers = []
    for entry in entries:
        if entry.startswith(CAMPAIGN_PREFIX):
            markers.append(entry)
    return markers

def validate_campaign_marker(entries):
    markers = find_campaign_marker(entries)
    if len(markers) == 0:
        raise ValueError("No campaign marker found.")
    elif len(markers) > 1:
        raise ValueError("Multiple campaign markers found.")
    marker = markers[0]
    identifier = marker.removeprefix(CAMPAIGN_PREFIX)

    try:
        parsed_uuid = uuid.UUID(identifier)
    except ValueError:
        raise ValueError("Invalid campaign UUID.")

    if parsed_uuid.version != 4:
        raise ValueError("Invalid campaign UUID version.")

    if str(parsed_uuid) != identifier:
        raise ValueError("Invalid campaign UUID format.")

    return marker

def create_campaign_identity(seed_name, team, slot):
    campaign_marker = create_campaign_marker()

    identity = {
        "campaign_id": campaign_marker,
        "seed_name": seed_name,
        "team": team,
        "slot": slot
    }

    return identity

create_campaign_identity

def save_campaign_identity(marker_path, identity):
    with open(marker_path, "x") as file:
        json.dump(identity, file, indent=4)

def load_campaign_identity(marker_path):
    try:
        with open(marker_path, "r") as file:
            identity = json.load(file)

    except FileNotFoundError:
        raise ValueError("Campaign identity file not found.") from None

    except json.JSONDecodeError:
        raise ValueError("Campaign identity file is corrupted.") from None

    return validate_identity(identity)

def validate_identity(identity):
    required_keys = [
        "campaign_id",
        "seed_name",
        "team",
        "slot"
    ]

    if not isinstance(identity, dict):
        raise ValueError("Campaign identity must be a dictionary.")

    for key in required_keys:
        if key not in identity:
            raise ValueError(f"Missing identity key: {key}")

        if not isinstance(identity["campaign_id"], str):
            raise ValueError("Campaign ID must be a string.")

        validate_campaign_marker([identity["campaign_id"]])

        if not isinstance(identity["seed_name"], str):
            raise ValueError("Seed name must be a string.")

        if not identity["seed_name"].strip():
            raise ValueError("Seed name cannot be empty.")

        if type(identity["team"]) is not int or identity["team"] < 0:
            raise ValueError("Invalid team number.")

        if type(identity["slot"]) is not int or identity["slot"] < 1:
            raise ValueError("Invalid slot number.")

    return identity

def verify_campaign_identity(active_identity, expected_identity):
    validate_identity(active_identity)
    validate_identity(expected_identity)

    if active_identity != expected_identity:
        raise ValueError("Campaign identity does not match.")

    return True

if __name__ == "__main__":
    expected_identity = load_campaign_identity(
        Path("identity_test.json")
    )

    active_identity = expected_identity.copy()

    print(verify_campaign_identity(
        active_identity, expected_identity
    ))