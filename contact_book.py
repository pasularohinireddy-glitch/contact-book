"""Menu-driven contact book backed by a JSON file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional

DEFAULT_CONTACTS_FILE = Path("contacts.json")


def load_contacts(file_path: Path = DEFAULT_CONTACTS_FILE) -> List[Dict[str, str]]:
    """Load contacts from JSON, returning an empty list if missing or broken."""
    if not file_path.exists():
        return []

    try:
        raw = file_path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return []

    if not isinstance(data, list):
        return []

    contacts: List[Dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).strip()
        phone = str(item.get("phone", "")).strip()
        email = str(item.get("email", "")).strip()
        if name:
            contacts.append({"name": name, "phone": phone, "email": email})
    return contacts


def save_contacts(
    contacts: List[Dict[str, str]],
    file_path: Path = DEFAULT_CONTACTS_FILE,
) -> Path:
    """Save the contact list to JSON with UTF-8 encoding."""
    if file_path.parent and str(file_path.parent) != ".":
        file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps(contacts, indent=2) + "\n", encoding="utf-8")
    return file_path


def add_contact(
    contacts: List[Dict[str, str]],
    name: str,
    phone: str = "",
    email: str = "",
) -> Dict[str, str]:
    """Validate and add a new contact dictionary to the list."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Contact name cannot be empty.")

    contact = {
        "name": clean_name,
        "phone": phone.strip(),
        "email": email.strip(),
    }
    contacts.append(contact)
    return contact


def search_contacts(
    contacts: List[Dict[str, str]],
    query: str,
) -> List[tuple[int, Dict[str, str]]]:
    """Return (index, contact) pairs whose name contains query (case-insensitive)."""
    needle = query.strip().lower()
    if not needle:
        return []
    return [
        (idx, contact)
        for idx, contact in enumerate(contacts)
        if needle in contact["name"].lower()
    ]


def edit_contact(
    contacts: List[Dict[str, str]],
    index: int,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
) -> Dict[str, str]:
    """Update fields of an existing contact at index."""
    if index < 0 or index >= len(contacts):
        raise IndexError("Contact index out of range.")

    contact = contacts[index]
    if name is not None:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Contact name cannot be empty.")
        contact["name"] = clean_name
    if phone is not None:
        contact["phone"] = phone.strip()
    if email is not None:
        contact["email"] = email.strip()
    return contact


def delete_contact(contacts: List[Dict[str, str]], index: int) -> Dict[str, str]:
    """Remove and return the contact at index."""
    if index < 0 or index >= len(contacts):
        raise IndexError("Contact index out of range.")
    return contacts.pop(index)


def format_contacts(indexed_contacts: List[tuple[int, Dict[str, str]]]) -> str:
    """Format (0-based index, contact) pairs as a readable table."""
    if not indexed_contacts:
        return "No contacts found."

    lines = [f"{'#':>3}  {'Name':<24}  {'Phone':<16}  {'Email'}", "-" * 70]
    for idx, contact in indexed_contacts:
        lines.append(
            f"{idx + 1:>3}  {contact['name']:<24}  {contact['phone']:<16}  {contact['email']}"
        )
    return "\n".join(lines)


def prompt_contact_number(contacts: List[Dict[str, str]], action: str) -> Optional[int]:
    """Prompt for a 1-based contact number and return its 0-based index."""
    if not contacts:
        print("No contacts available.")
        return None

    print(format_contacts(list(enumerate(contacts))))
    raw = input(f"Enter contact # to {action} (or Enter to cancel): ").strip()
    if not raw:
        return None
    if not raw.isdigit():
        print("Please enter a valid number.")
        return None

    idx = int(raw) - 1
    if idx < 0 or idx >= len(contacts):
        print(f"Number must be between 1 and {len(contacts)}.")
        return None
    return idx


def run_menu(file_path: Path = DEFAULT_CONTACTS_FILE) -> None:
    """Run the interactive menu-driven contact book."""
    contacts = load_contacts(file_path)
    print(f"Contact Book ({len(contacts)} contact(s) loaded from {file_path})")

    while True:
        print(
            "\n--- Contact Book Menu ---\n"
            "1. Add contact\n"
            "2. List contacts\n"
            "3. Search contacts\n"
            "4. Edit contact\n"
            "5. Delete contact\n"
            "6. Exit"
        )
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            name = input("Name: ")
            phone = input("Phone: ")
            email = input("Email: ")
            try:
                added = add_contact(contacts, name, phone, email)
            except ValueError as exc:
                print(f"Error: {exc}")
                continue
            save_contacts(contacts, file_path)
            print(f"Added '{added['name']}'.")

        elif choice == "2":
            print()
            print(format_contacts(list(enumerate(contacts))))

        elif choice == "3":
            query = input("Search name: ")
            matches = search_contacts(contacts, query)
            print()
            print(format_contacts(matches))

        elif choice == "4":
            idx = prompt_contact_number(contacts, "edit")
            if idx is None:
                continue
            current = contacts[idx]
            print("Press Enter to keep the existing value.")
            new_name = input(f"Name [{current['name']}]: ")
            new_phone = input(f"Phone [{current['phone']}]: ")
            new_email = input(f"Email [{current['email']}]: ")
            try:
                updated = edit_contact(
                    contacts,
                    idx,
                    name=new_name if new_name.strip() else None,
                    phone=new_phone if new_phone != "" else None,
                    email=new_email if new_email != "" else None,
                )
            except ValueError as exc:
                print(f"Error: {exc}")
                continue
            save_contacts(contacts, file_path)
            print(f"Updated '{updated['name']}'.")

        elif choice == "5":
            idx = prompt_contact_number(contacts, "delete")
            if idx is None:
                continue
            removed = delete_contact(contacts, idx)
            save_contacts(contacts, file_path)
            print(f"Deleted '{removed['name']}'.")

        elif choice == "6":
            save_contacts(contacts, file_path)
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse optional CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Menu-driven contact book persisted in a JSON file."
    )
    parser.add_argument(
        "--file",
        default=str(DEFAULT_CONTACTS_FILE),
        help="Path to the JSON contacts file (default: contacts.json).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Program entry point."""
    args = parse_args(argv)
    run_menu(Path(args.file))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
