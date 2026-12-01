# Contact Book

A simple, menu-driven Python 3 contact book that persists contacts to a JSON file (`contacts.json`) across restarts.

## Features

- **Add, list, search, edit, and delete** contacts from a numbered menu.
- **Partial-name search**: Matches any substring of a contact's name, case-insensitively.
- **Safe JSON loading**: Starts cleanly with an empty contact list if `contacts.json` is missing, unreadable, contains invalid JSON, or does not hold a JSON array.
- **Persistence between runs**: Automatically saves changes after add, edit, delete, and exit.

## How to Run

Requires **Python 3.8+** (standard library only).

```bash
git clone https://github.com/pasularohinireddy-glitch/contact-book.git
cd contact-book
python contact_book.py
```

Optional custom JSON path:
```bash
python contact_book.py --file my_contacts.json
```

## Running Tests

```bash
python -m unittest test_contact_book.py -v
```

## Design Decisions

- **List of contact dictionaries in JSON**: Each contact is stored as `{"name": ..., "phone": ..., "email": ...}` inside a top-level JSON array, keeping the file human-readable and allowing duplicate names if needed.
- **Save on every mutation**: Writes `contacts.json` immediately after add, edit, and delete so data survives even if the terminal closes unexpectedly.
- **Graceful fallback on corrupt data**: `load_contacts` catches `OSError`, `UnicodeDecodeError`, and `json.JSONDecodeError`, returning `[]` rather than crashing.
