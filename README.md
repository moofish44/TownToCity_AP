# Town to City — Archipelago Randomizer

An unofficial Archipelago multiworld integration for Town to City, bringing randomized progression, building unlocks, research, and cross-game item sharing to the city-building experience.

## Development Status

**Working proof of concept — not yet ready for public gameplay.**

The core communication pipeline between Town to City and Archipelago has been successfully demonstrated. The client can automatically detect completed mayor quests during gameplay, report locations to an Archipelago server, receive randomized items, and persistently track received rewards.

Live building unlocks have been successfully demonstrated through UE4SS, allowing buildings to become available during gameplay without restarting the game or manually modifying save files. These unlocks persist through normal game saves and subsequent game restarts.

Bidirectional communication between the Python client and Lua runtime mod has also been successfully demonstrated.

Development is currently focused on connecting these systems to enable safe, automatic in-game reward delivery.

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
- [x] Persistent campaign identity markers
- [x] Campaign registration and identity validation
- [x] Building reward reconciliation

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
- [x] Persistent item reception tracking
- [x] Campaign identity validation during location scanning
- [x] Detection of missing building rewards
- [ ] Automatic live item application
- [ ] Full multiworld compatibility testing

### Live Game Integration

- [x] UE4SS integration
- [x] Custom Lua runtime mod
- [x] Runtime campaign manager discovery
- [x] Runtime building asset discovery
- [x] Runtime building unlock state detection
- [x] Successful live building unlocks
- [x] Runtime unlock persistence through normal game saves
- [x] Python-to-Lua communication
- [x] Lua-to-Python communication
- [ ] Structured reward communication protocol
- [ ] Runtime campaign identity validation
- [ ] Automatic runtime reward delivery
- [ ] Reward application acknowledgements
- [ ] Duplicate reward application prevention
- [ ] Prevention of unauthorized vanilla progression unlocks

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

### Archipelago Communication and Offline Reward Delivery

The following workflow has been successfully demonstrated:

1. Complete a mayor quest in Town to City.
2. Automatically detect quest completion through the game's save data.
3. Report the completed location to Archipelago.
4. Receive randomized items from the Archipelago server.
5. Apply a received building unlock to a copied campaign save.
6. Load the modified campaign and successfully place the unlocked building.

### Live Game Integration

The following workflow has been independently demonstrated:

1. Access the active campaign manager through UE4SS.
2. Locate a building's in-game data asset.
3. Read the building's current unlock state.
4. Unlock the building while the game is running.
5. Successfully place the newly unlocked building without restarting the game.
6. Save and restart the game.
7. Verify that the building remains unlocked and previously placed buildings remain intact.

### Python and Lua Communication

Bidirectional communication has been successfully demonstrated:

1. Python creates a message in a dedicated local communication directory.
2. The Lua runtime mod reads the message.
3. Lua writes a response.
4. Python successfully reads the response.

This communication bridge will serve as the foundation for automatic runtime reward delivery.

## Current Limitations

- Live building unlocks are currently triggered manually through an experimental runtime keybind.
- Automatic delivery of Archipelago rewards through the Lua runtime mod is not yet implemented.
- Runtime campaign identity validation and comprehensive campaign safety protections are still under development.
- Persistent item tracking currently records item reception rather than confirmed in-game application.
- The communication bridge currently uses experimental text messages rather than a complete reward delivery protocol.
- Save parsing has been tested against the observed Unreal Engine 5.7.4 save format.
- The APWorld currently contains a small experimental location and item pool.
- Vanilla progression restrictions and randomized progression logic are not yet implemented.
- The current implementation is intended for development and testing only.

**Do not use experimental save modification or runtime manipulation tools on important campaigns without backups.**

## AI Assistance Disclosure

**Archipelago AI Disclosure Classification: Moderate (self-assessed)**

This project is developed with assistance from OpenAI's ChatGPT. AI has been used for code generation, programming education, debugging, architectural planning, code review, and documentation.

Development is a collaborative, human-directed process that includes both AI-generated and independently human-written code. Gameplay research, design decisions, implementation, testing, and in-game verification are actively performed by the developer.

A secondary goal of this project is to learn Python and Archipelago development through practical experience, with an emphasis on understanding the implementation and writing reliable, maintainable code.

This classification may be updated as development progresses to accurately reflect the extent of AI involvement.

## Disclaimer

This is an unofficial fan project and is not affiliated with Galaxy Grove, the developers of Town to City, or the Archipelago project.