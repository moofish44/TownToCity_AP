"""Town to City save experiment tools (Python 3.10+, standard library only).

Works on copied campaign ZIP archives with the UE 5.7.4 metadata layout we
have observed. Does not edit live saves. Never overwrites an output file.
"""
import argparse
from copy import copy
from pathlib import Path
import struct
from zipfile import ZipFile, ZIP_DEFLATED

TABLE = "DABuilding_PicnicclothTable"
QUEST = "Default__DOQuest_PlayingCupid1_C"
MAP = "unlockedBuildings"
SET = "globalCampaignUnlockedBuildings"
UNLOCKED = "EBuildingUnlockState::Unlocked"


# Binary files store numbers as bytes. "<I" means a little-endian uint32.
def number(data, offset):
    if offset < 0 or offset + 4 > len(data):
        raise ValueError("Truncated integer")
    return struct.unpack_from("<I", data, offset)[0]


def pack_number(value):
    return struct.pack("<I", value)


# Unreal serializes these observed strings as: length, text, zero byte.
def pack_string(value):
    raw = value.encode("utf-8") + b"\0"
    return pack_number(len(raw)) + raw


def read_string(data, offset):
    size = number(data, offset)
    end = offset + 4 + size
    if not 1 <= size <= 10000 or end > len(data) or data[end - 1] != 0:
        raise ValueError(f"Unsupported string at offset {offset}")
    return data[offset + 4:end - 1].decode("utf-8"), end


def read_type(data, offset, depth=0):
    """Read Unreal's nested type description, e.g. Map<String, Enum>."""
    if depth > 16:
        raise ValueError("Unsupported nested type")
    name, offset = read_string(data, offset)
    count = number(data, offset)
    offset += 4
    if count > 32:
        raise ValueError("Unexpected property type")
    children = []
    for _ in range(count):
        child, offset = read_type(data, offset, depth + 1)
        children.append(child)
    return (name, tuple(children)), offset


def read_property(data, start):
    """Return (name, type, size_offset, payload_start, payload_end)."""
    name, offset = read_string(data, start)
    kind, offset = read_type(data, offset)
    size_offset = offset
    size = number(data, offset)
    offset += 4
    if offset >= len(data) or data[offset] != 0:
        raise ValueError(f"Unsupported property flags: {name}")
    offset += 1
    if offset + size > len(data):
        raise ValueError(f"Truncated property: {name}")
    return name, kind, size_offset, offset, offset + size


def campaign_properties(data):
    """Locate the campaign struct; read its top-level property tags."""
    if data[:4] != b"GVAS" or data[16:22] != struct.pack("<HHH", 5, 7, 4):
        raise ValueError("Unsupported save version; this tool was tested on UE 5.7.4")
    marker = pack_string("CampaignSaveStatus") + pack_string("StructProperty")
    if data.count(marker) != 1:
        raise ValueError("Cannot uniquely locate CampaignSaveStatus")
    root = read_property(data, data.index(marker))
    _, _, _, start, end = root
    payload = data[start:end]
    props = {}
    offset = 0
    while payload[offset:] != pack_string("None"):
        name, kind, size_pos, value_start, value_end = read_property(payload, offset)
        if name in props:
            raise ValueError(f"Duplicate property: {name}")
        props[name] = (kind, payload[value_start:value_end], offset,
                       size_pos, value_start, value_end)
        offset = value_end
    return root, payload, props


# Both collections start with a removed-entry count and an entry count.
# A map contains key/value pairs; a set contains only keys.
def read_collection(payload, paired):
    if number(payload, 0) != 0:
        raise ValueError("Unsupported collection with deleted entries")
    count = number(payload, 4)
    offset = 8
    entries = {}
    for _ in range(count):
        key, offset = read_string(payload, offset)
        value = True
        if paired:
            value, offset = read_string(payload, offset)
        if key in entries:
            raise ValueError(f"Duplicate collection key: {key}")
        entries[key] = value
    if offset != len(payload):
        raise ValueError("Collection length mismatch")
    return entries


def write_collection(entries, paired):
    result = [pack_number(0), pack_number(len(entries))]
    for key, value in entries.items():
        result.append(pack_string(key))
        if paired:
            result.append(pack_string(value))
    return b"".join(result)


def get_collection(properties, name, paired=False):
    kind, payload, *_ = properties[name]
    expected = "MapProperty" if paired else "SetProperty"
    if kind[0] != expected:
        raise ValueError(f"{name} is not a {expected}")
    return read_collection(payload, paired)


def inspect(data, building):
    _, _, props = campaign_properties(data)
    buildings = get_collection(props, MAP, paired=True)
    global_buildings = get_collection(props, SET)
    quests = get_collection(props, "totalCompletedQuests")
    print(f"Building: {building}")
    print(f"  Map state: {buildings.get(building, 'Absent')}")
    print(f"  Global set: {'Present' if building in global_buildings else 'Absent'}")
    print(f"  Playing Cupid 1 completed: {QUEST in quests}")
    print(f"  Total completed quest entries: {len(quests)}")


def modify(data, building, grant):
    """Change only the two catalogue collections, leaving quests unchanged."""
    root, payload, props = campaign_properties(data)
    buildings = get_collection(props, MAP, paired=True)
    global_buildings = get_collection(props, SET)

    # This is the core randomizer logic: give or take away an item!
    if grant:
        buildings[building] = UNLOCKED
        global_buildings[building] = True
    else:
        buildings.pop(building, None)
        global_buildings.pop(building, None)

    changes = {
        MAP: write_collection(buildings, paired=True),
        SET: write_collection(global_buildings, paired=False),
    }

    # Rebuild only the two modified properties. Each has a byte-size field.
    # Recalculate the enclosing struct's byte size too.
    modified_payload = payload
    for name in sorted(changes, key=lambda n: props[n][2], reverse=True):
        _, _, start, size_at, value_start, end = props[name]
        replacement = changes[name]
        modified_payload = (
            modified_payload[:size_at] + pack_number(len(replacement))
            + modified_payload[size_at + 4:value_start] + replacement
            + modified_payload[end:]
        )
    _, _, size_at, value_start, end = root
    result = (data[:size_at] + pack_number(len(modified_payload))
              + data[size_at + 4:value_start] + modified_payload + data[end:])

    # Verify the result rather than assuming it worked.
    _, _, parsed = campaign_properties(result)
    if props.keys() != parsed.keys():
        raise ValueError("Property names changed")
    for name in props:
        expected = changes.get(name, props[name][1])
        if parsed[name][:2] != (props[name][0], expected):
            raise ValueError(f"Unexpected change in {name}")
    if get_collection(parsed, MAP, paired=True) != buildings:
        raise ValueError("Building map did not round-trip")
    if get_collection(parsed, SET) != global_buildings:
        raise ValueError("Global building set did not round-trip")
    return result


def meta_member(archive):
    matches = [n for n in archive.namelist() if n.endswith("/Meta.sav") or n == "Meta.sav"]
    if len(matches) != 1 or len(set(archive.namelist())) != len(archive.namelist()):
        raise ValueError("Expected one campaign and no duplicate ZIP members")
    return matches[0]


def make_archive(source, destination, building, grant):
    if source.resolve() == destination.resolve():
        raise ValueError("Source and output must be different")
    with ZipFile(source) as old:
        member = meta_member(old)
        metadata = modify(old.read(member), building, grant)
        # Exclusive creation prevents accidental overwrite.
        with ZipFile(destination, "x", compression=ZIP_DEFLATED) as new:
            for info in old.infolist():
                new.writestr(copy(info), metadata if info.filename == member else old.read(info))
        with ZipFile(destination) as new:
            if new.testzip() is not None or old.namelist() != new.namelist():
                raise ValueError("Archive validation failed")
            for name in old.namelist():
                expected = metadata if name == member else old.read(name)
                if new.read(name) != expected:
                    raise ValueError(f"Unexpected ZIP member change: {name}")
    print(f"Created: {destination}")
    inspect(metadata, building)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect_cmd = commands.add_parser("inspect", help="Read building and quest states")
    inspect_cmd.add_argument("source", type=Path)
    inspect_cmd.add_argument("--building", default=TABLE)
    for operation in ("grant", "remove"):
        command = commands.add_parser(operation, help=f"{operation.title()} a catalogue item")
        command.add_argument("source", type=Path)
        command.add_argument("destination", type=Path)
        command.add_argument("--building", default=TABLE)
    args = parser.parse_args()
    if args.command == "inspect":
        with ZipFile(args.source) as archive:
            inspect(archive.read(meta_member(archive)), args.building)
    else:
        make_archive(args.source, args.destination, args.building, args.command == "grant")


if __name__ == "__main__":
    main()
