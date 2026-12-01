"""Unit tests for the JSON-backed Contact Book."""

import tempfile
import unittest
from pathlib import Path

from contact_book import (
    add_contact,
    delete_contact,
    edit_contact,
    load_contacts,
    save_contacts,
    search_contacts,
)


class ContactBookTests(unittest.TestCase):
    def test_starts_empty_when_file_missing_or_broken(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing = Path(tmp_dir) / "missing.json"
            self.assertEqual(load_contacts(missing), [])

            broken = Path(tmp_dir) / "broken.json"
            broken.write_text("{not valid json", encoding="utf-8")
            self.assertEqual(load_contacts(broken), [])

            wrong_type = Path(tmp_dir) / "object.json"
            wrong_type.write_text('{"name": "not a list"}', encoding="utf-8")
            self.assertEqual(load_contacts(wrong_type), [])

    def test_add_search_edit_delete_and_persist_across_restarts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            store = Path(tmp_dir) / "contacts.json"
            contacts = load_contacts(store)
            add_contact(contacts, "Alice Johnson", "555-0101", "alice@example.com")
            add_contact(contacts, "Bob Smith", "555-0102", "bob@example.com")
            save_contacts(contacts, store)

            # Simulate restart by loading from disk again
            reloaded = load_contacts(store)
            self.assertEqual(len(reloaded), 2)

            # Partial, case-insensitive name search
            matches = search_contacts(reloaded, "lic")
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0][1]["name"], "Alice Johnson")

            # Edit contact
            edit_contact(reloaded, 0, phone="555-9999")
            save_contacts(reloaded, store)
            after_edit = load_contacts(store)
            self.assertEqual(after_edit[0]["phone"], "555-9999")

            # Delete contact
            removed = delete_contact(after_edit, 1)
            self.assertEqual(removed["name"], "Bob Smith")
            save_contacts(after_edit, store)
            after_delete = load_contacts(store)
            self.assertEqual(len(after_delete), 1)
            self.assertEqual(after_delete[0]["name"], "Alice Johnson")

    def test_rejects_empty_name(self) -> None:
        contacts = []
        with self.assertRaises(ValueError):
            add_contact(contacts, "   ", "555-0000", "")


if __name__ == "__main__":
    unittest.main()
