"""Unit tests for HomeTrack inventory, restock alerts, decluttering, and persistence."""

import tempfile
import unittest
from pathlib import Path

from models import HomeInventory, HomeItem
from storage import load_items, save_items


class TestHomeTrack(unittest.TestCase):
    """Test suite verifying C S 3A OOP, data structures, and file I/O concepts."""

    def setUp(self) -> None:
        self.inventory = HomeInventory()
        self.detergent = HomeItem(
            item_id="K001",
            name="Laundry Detergent",
            category="Cleaning",
            location="Laundry Cabinet",
            quantity=2,
            is_essential=True,
            reorder_threshold=1,
            last_used="2026-11-20",
        )
        self.fondue_pot = HomeItem(
            item_id="K002",
            name="Chocolate Fondue Pot",
            category="Kitchen",
            location="Top Shelf",
            quantity=1,
            is_essential=False,
            reorder_threshold=0,
            last_used="2026-01-10",
        )
        self.inventory.add_item(self.detergent)
        self.inventory.add_item(self.fondue_pot)

    def test_duplicate_id_prevented(self) -> None:
        ok, _ = self.inventory.add_item(
            HomeItem("K001", "Duplicate", "Cleaning", "Closet")
        )
        self.assertFalse(ok)

    def test_usage_triggers_restock_alert(self) -> None:
        self.assertFalse(self.detergent.needs_restock())
        ok, msg = self.detergent.record_usage(amount=1, used_date="2026-12-01")
        self.assertTrue(ok)
        self.assertEqual(self.detergent.quantity, 1)
        self.assertTrue(self.detergent.needs_restock())
        self.assertIn("RESTOCK NEEDED", msg)

        alerts = self.inventory.get_restock_alerts()
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0].item_id, "K001")

    def test_restock_clears_alert(self) -> None:
        self.detergent.record_usage(amount=1)
        self.assertTrue(self.detergent.needs_restock())
        ok, _ = self.detergent.restock(3)
        self.assertTrue(ok)
        self.assertEqual(self.detergent.quantity, 4)
        self.assertFalse(self.detergent.needs_restock())

    def test_declutter_candidate_detection(self) -> None:
        candidates = self.inventory.get_declutter_candidates(
            threshold_days=180, reference_date="2026-12-02"
        )
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].item_id, "K002")

    def test_search_by_location_and_name(self) -> None:
        by_location = self.inventory.search("top shelf")
        self.assertEqual(len(by_location), 1)
        self.assertEqual(by_location[0].item_id, "K002")

    def test_summary_stats_tuple(self) -> None:
        self.detergent.record_usage(amount=1)
        stats = self.inventory.summary_stats(
            threshold_days=180, reference_date="2026-12-02"
        )
        self.assertEqual(stats, (2, 1, 1))

    def test_persistence_and_corrupted_file_handling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = str(Path(tmp_dir) / "home.json")
            saved, _ = save_items(path, self.inventory.list_all())
            self.assertTrue(saved)

            loaded, _ = load_items(path)
            self.assertEqual(len(loaded), 2)

            bad_path = Path(tmp_dir) / "broken.json"
            bad_path.write_text("{invalid", encoding="utf-8")
            empty_items, warn_msg = load_items(str(bad_path))
            self.assertEqual(empty_items, [])
            self.assertIn("Warning", warn_msg)


if __name__ == "__main__":
    unittest.main()
