import json
from pathlib import Path


def load_state(state_path):
    if state_path.exists():
        try:
            with open(state_path, "r") as file:
                saved_items = json.load(file)
        except json.JSONDecodeError:
            raise ValueError("Reward history is corrupted. Cannot safely continue.")
    else:
        saved_items = []

        with open(state_path, "w") as file:
            json.dump(saved_items, file)

    if not isinstance(saved_items, list):
        raise ValueError("Reward history must be a list.")

    for item_index in saved_items:
        if type(item_index) is not int or item_index < 0:
            raise ValueError("Invalid reward index.")
        
    return set(saved_items)

def save_state(state_path, processed_items):
    temp_path = state_path.with_suffix(".tmp")

    with open(temp_path, "w") as file:
        json.dump(sorted(processed_items), file)

    temp_path.replace(state_path)

if __name__ == "__main__":
    seed_a = Path("state_test.json")
    seed_b = Path("state_test_b.json")

    items_a = load_state(seed_a)
    items_b = load_state(seed_b)
    items_b.add(0)
    save_state(seed_b, items_b)

    print("Seed A:", items_a)
    print("Seed B:", items_b)