from zipfile import ZipFile, ZIP_DEFLATED
from ttc_save_tools import (
    meta_member, 
    campaign_properties,
    pack_string,
    pack_number,
    read_string
)
from campaign_identity import create_campaign_marker

with ZipFile("TownToCity_AP_Lock_Test.zip", "r") as archive:
    data = archive.read(meta_member(archive))

root, payload, props = campaign_properties(data)

property_data = props["lastPlayedLevel"]

print("Property information:", property_data)

property_start = property_data[2]
property_end = property_data[5]

raw_property = payload[property_start:property_end]

print("Raw property:", raw_property)
print("Property size:", len(raw_property))
print("Full save size:", len(data))
print("Campaign payload size:", len(payload))
print("Campaign root:", root)

marker = create_campaign_marker()
property_name = "ArchipelagoCampaignIdentity"

name_bytes = pack_string(property_name)
value_bytes = pack_string(marker)

print("Marker:", marker)
print("Name bytes:", name_bytes)
print("Value bytes:", value_bytes)

original_name = pack_string("lastPlayedLevel")

type_metadata = payload[
    property_start + len(original_name):property_data[3]
]

extra_metadata = payload[
    property_data[3] + 4:property_data[4]
]

new_property = (
    name_bytes
    + type_metadata
    + pack_number(len(value_bytes))
    + extra_metadata
    + value_bytes
)

print("New property:", new_property)
print("New property size:", len(new_property))

if property_name in props:
    raise ValueError("Campaign identity already exists.")

new_payload = (
    payload[:property_end]
    + new_property
    + payload[property_end:]
)

print("Original payload size:", len(payload))
print("New payload size:", len(new_payload))

root_size_offset = root[2]
root_payload_start = root[3]
root_payload_end = root[4]

new_data = (
    data[:root_size_offset]
    + pack_number(len(new_payload))
    + data[root_size_offset + 4:root_payload_start]
    + new_payload
    + data[root_payload_end:]
)

print("Original save size:", len(data))
print("New save size:", len(new_data))

_, _, new_props = campaign_properties(new_data)

print("Original property count:", len(props))
print("New property count:", len(new_props))
print("Custom property:", new_props[property_name])

for name in props:
    if name not in new_props:
        raise ValueError(f"Missing property: {name}")

    if props[name][:2] != new_props[name][:2]:
        raise ValueError(f"Modified property: {name}")

print("All original properties preserved!")

saved_marker, _ = read_string(new_props[property_name][1], 0)

if saved_marker != marker:
    raise ValueError("Campaign marker mismatch.")

print("Campaign marker verified:", saved_marker)

source = "TownToCity_AP_Lock_Test.zip"
destination = "TownToCity_AP_Identity_Test.zip"

with ZipFile(source, "r") as original:
    meta_name = meta_member(original)

    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as modified:
        for member in original.infolist():
            if member.filename == meta_name:
                modified.writestr(member, new_data)
            else:
                modified.writestr(member, original.read(member))

print("Created:", destination)

with ZipFile(source, "r") as original:
    with ZipFile(destination, "r") as modified:
        if modified.testzip() is not None:
            raise ValueError("Archive integrity check failed.")

        if original.namelist() != modified.namelist():
            raise ValueError("Archive members changed.")

        for name in original.namelist():
            expected = new_data if name == meta_name else original.read(name)

            if modified.read(name) != expected:
                raise ValueError(f"Unexpected contents: {name}")

print("Archive verification passed!")