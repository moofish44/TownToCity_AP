# Town to City — Archipelago Randomizer

An unofficial Archipelago multiworld integration for Town to City, bringing randomized progression, building unlocks, research, and cross-game item sharing to the city-building experience.

## Development Status

**Working proof of concept — not yet ready for public gameplay.**

The core communication pipeline between Town to City and Archipelago has been successfully demonstrated. The client can automatically detect completed mayor quests during gameplay, report locations to an Archipelago server, receive randomized items, and apply building unlocks through offline save modification.

Development is currently focused on reliability, save protection, and live game integration.

## Planned Features

- Population milestone checks
- Mayor quest checks
- Science tree purchase checks
- First-time functional building construction checks
- Town progression milestone checks
- Randomized building unlocks
- Randomized science upgrades
- Randomized city access
- Configurable victory conditions
- Archipelago multiworld support

## Current Progress

### Core Infrastructure

- [x] Save file parsing
- [x] Building lock and unlock manipulation
- [x] Quest completion detection
- [x] Duplicate location check prevention
- [x] Automatic save scanning
- [x] Dynamic progression detection
- [x] Automatic detection through game autosaves

### Archipelago Integration

- [x] Prototype APWorld implementation
- [x] YAML generation
- [x] Successful seed generation
- [x] Archipelago server communication
- [x] Automatic location reporting
- [x] Randomized item reception
- [x] Session-based duplicate item detection
- [x] Item application through offline save modification
- [x] Successful in-game verification of an Archipelago building reward
- [ ] Persistent item tracking
- [ ] Campaign identification and validation
- [ ] Live item application
- [ ] Full multiworld compatibility testing

### Gameplay and Release

- [ ] Complete location pool
- [ ] Complete item pool
- [ ] Science tree randomization
- [ ] City access randomization
- [ ] Progression logic
- [ ] Configurable victory conditions
- [ ] Softlock prevention
- [ ] User-friendly client
- [ ] First playable release

## Verified Proof of Concept

The following workflow has been successfully demonstrated:

1. Complete a mayor quest in Town to City.
2. Automatically detect quest completion through the game's save data.
3. Report the completed location to Archipelago.
4. Receive randomized items from the Archipelago server.
5. Apply a received building unlock to a copied campaign save.
6. Load the modified campaign and successfully place the unlocked building.

## Current Limitations

- Item application currently requires offline save modification and campaign reloading.
- Save parsing has been tested against the observed Unreal Engine 5.7.4 save format.
- The APWorld currently contains a small experimental location and item pool.
- Persistent reward tracking and campaign validation are still under development.
- The current implementation is intended for development and testing only.

**Do not use experimental save modification tools on important campaigns without backups.**

## AI Assistance Disclosure

**Archipelago AI Disclosure Classification: Moderate (self-assessed)**

This project is developed with assistance from OpenAI's ChatGPT. AI has been used for code generation, programming education, debugging, architectural planning, code review, and documentation.

Development is a collaborative, human-directed process that includes both AI-generated and independently human-written code. Gameplay research, design decisions, implementation, testing, and in-game verification are actively performed by the developer.

A secondary goal of this project is to learn Python and Archipelago development through practical experience, with an emphasis on understanding the implementation and writing reliable, maintainable code.

This classification may be updated as development progresses to accurately reflect the extent of AI involvement.

## Disclaimer

This is an unofficial fan project and is not affiliated with Galaxy Grove, the developers of Town to City, or the Archipelago project.