# HomeTrack — Household Inventory, Decluttering & Restock Manager

A Python CLI application designed to digitize household item storage, identify long-unused items for decluttering, and alert users when essential supplies drop below their reorder threshold. Built with clean object-oriented design, data structures, file persistence, exception handling, and automated unit tests aligned with **Foothill College C S 3A**.

## Features & C S 3A Concept Mapping

- **Object-Oriented Design & Data Abstraction (`models.py`):** `HomeItem` and `HomeInventory` encapsulate item attributes, usage history, restock rules, and declutter eligibility.
- **Core Data Structures:** Uses `dict` for O(1) item lookup by ID, `list` for ordered listings and filtered alerts, and `tuple` for structured operation outcomes and summary metrics.
- **File I/O & Exception Handling (`storage.py`):** UTF-8 JSON persistence with safe fallback handling for missing or malformed files.
- **CLI & String Processing (`main.py`):** Case-insensitive keyword search across item names, categories, and storage locations.
- **Unit Testing (`tests/test_home_track.py`):** Automated `unittest` suite covering restock threshold triggers, decluttering date calculations, search, and file error recovery.

## Run & Test

```bash
python3 main.py
python3 -m unittest discover -s tests -v# home_track
