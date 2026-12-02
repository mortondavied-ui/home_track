"""Core domain models and business logic for HomeTrack."""

from datetime import date
from typing import Dict, List, Optional, Tuple


class HomeItem:
    """Represents a household item with location, usage tracking, and restock rules."""

    def __init__(
        self,
        item_id: str,
        name: str,
        category: str,
        location: str,
        quantity: int = 1,
        is_essential: bool = False,
        reorder_threshold: int = 1,
        last_used: Optional[str] = None,
    ) -> None:
        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")
        if reorder_threshold < 0:
            raise ValueError("Reorder threshold cannot be negative.")

        self.item_id: str = item_id.strip()
        self.name: str = name.strip()
        self.category: str = category.strip() or "General"
        self.location: str = location.strip() or "Unassigned"
        self.quantity: int = int(quantity)
        self.is_essential: bool = bool(is_essential)
        self.reorder_threshold: int = int(reorder_threshold)
        # ISO format YYYY-MM-DD
        self.last_used: str = last_used.strip() if last_used else date.today().isoformat()

    def record_usage(self, amount: int = 1, used_date: Optional[str] = None) -> Tuple[bool, str]:
        """Record item usage, update last_used date, and decrement stock if consumable."""
        if amount <= 0:
            return False, "Usage amount must be positive."
        if amount > self.quantity:
            return False, f"Insufficient stock for '{self.name}' (available: {self.quantity})."

        if self.is_essential:
            self.quantity -= amount
        self.last_used = used_date.strip() if used_date else date.today().isoformat()

        warning = " [LOW STOCK - RESTOCK NEEDED]" if self.needs_restock() else ""
        return True, f"Updated '{self.name}' (remaining: {self.quantity}, last used: {self.last_used}).{warning}"

    def restock(self, amount: int) -> Tuple[bool, str]:
        """Increase item quantity after restocking."""
        if amount <= 0:
            return False, "Restock amount must be positive."
        self.quantity += amount
        return True, f"Restocked '{self.name}'. Current quantity: {self.quantity}."

    def needs_restock(self) -> bool:
        """Return True if the item is an essential item at or below its reorder threshold."""
        return self.is_essential and self.quantity <= self.reorder_threshold

    def days_unused(self, reference_date: Optional[str] = None) -> int:
        """Calculate days elapsed since last_used relative to reference_date (YYYY-MM-DD)."""
        ref = date.fromisoformat(reference_date) if reference_date else date.today()
        last = date.fromisoformat(self.last_used)
        return max(0, (ref - last).days)

    def is_declutter_candidate(self, threshold_days: int = 180, reference_date: Optional[str] = None) -> bool:
        """Return True if a non-essential item has been unused for at least threshold_days."""
        return (not self.is_essential) and self.days_unused(reference_date) >= threshold_days

    def to_dict(self) -> Dict[str, object]:
        """Serialize HomeItem into a dictionary for JSON persistence."""
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "location": self.location,
            "quantity": self.quantity,
            "is_essential": self.is_essential,
            "reorder_threshold": self.reorder_threshold,
            "last_used": self.last_used,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "HomeItem":
        """Reconstruct a HomeItem instance from a dictionary."""
        return cls(
            item_id=str(data["item_id"]),
            name=str(data["name"]),
            category=str(data.get("category", "General")),
            location=str(data.get("location", "Unassigned")),
            quantity=int(data.get("quantity", 1)),
            is_essential=bool(data.get("is_essential", False)),
            reorder_threshold=int(data.get("reorder_threshold", 1)),
            last_used=str(data.get("last_used", date.today().isoformat())),
        )

    def __str__(self) -> str:
        tag = "Essential" if self.is_essential else "Regular"
        alert = " [RESTOCK]" if self.needs_restock() else ""
        return (
            f"[{self.item_id}] {self.name} ({self.category}) | Location: {self.location} | "
            f"Qty: {self.quantity} | Type: {tag} | Last Used: {self.last_used}{alert}"
        )


class HomeInventory:
    """Manages a collection of HomeItem objects with dictionary indexing and filtering."""

    def __init__(self, items: Optional[List[HomeItem]] = None) -> None:
        self._items: Dict[str, HomeItem] = {}
        if items:
            for item in items:
                self._items[item.item_id] = item

    def add_item(self, item: HomeItem) -> Tuple[bool, str]:
        """Add a new HomeItem if item_id is unique."""
        if not item.item_id or not item.name:
            return False, "Item ID and name are required."
        if item.item_id in self._items:
            return False, f"Item ID '{item.item_id}' already exists."
        self._items[item.item_id] = item
        return True, f"Added '{item.name}' (ID: {item.item_id}) at {item.location}."

    def remove_item(self, item_id: str) -> Tuple[bool, str]:
        """Remove an item (e.g., after decluttering/disposal)."""
        clean_id = item_id.strip()
        if clean_id not in self._items:
            return False, f"Item ID '{clean_id}' not found."
        removed = self._items.pop(clean_id)
        return True, f"Removed '{removed.name}' (ID: {clean_id})."

    def get_item(self, item_id: str) -> Optional[HomeItem]:
        """Look up an item by exact ID."""
        return self._items.get(item_id.strip())

    def list_all(self) -> List[HomeItem]:
        """Return all items sorted by item_id."""
        return [self._items[key] for key in sorted(self._items.keys())]

    def search(self, keyword: str) -> List[HomeItem]:
        """Case-insensitive search across name, category, and storage location."""
        query = keyword.strip().lower()
        if not query:
            return self.list_all()
        return [
            item
            for item in self.list_all()
            if query in item.name.lower()
            or query in item.category.lower()
            or query in item.location.lower()
        ]

    def get_restock_alerts(self) -> List[HomeItem]:
        """Return all essential items that need restocking."""
        return [item for item in self.list_all() if item.needs_restock()]

    def get_declutter_candidates(
        self, threshold_days: int = 180, reference_date: Optional[str] = None
    ) -> List[HomeItem]:
        """Return non-essential items unused for at least threshold_days."""
        return [
            item
            for item in self.list_all()
            if item.is_declutter_candidate(threshold_days, reference_date)
        ]

    def summary_stats(
        self, threshold_days: int = 180, reference_date: Optional[str] = None
    ) -> Tuple[int, int, int]:
        """Return (total_items, restock_alert_count, declutter_candidate_count)."""
        total = len(self._items)
        restock_count = len(self.get_restock_alerts())
        declutter_count = len(self.get_declutter_candidates(threshold_days, reference_date))
        return total, restock_count, declutter_count
