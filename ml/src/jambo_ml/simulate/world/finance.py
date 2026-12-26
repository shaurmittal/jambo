"""Single-store cash and payable ledger. No changes to physical inventory."""

from dataclasses import dataclass
from datetime import date
from typing import Literal

Kind = Literal["sale", "refund", "invoice", "credit", "payment"]


@dataclass(frozen=True, slots=True)
class Posting:
    event_id: str
    store_id: str
    currency: str
    day: date
    kind: Kind
    reference: str
    cents: int
    due: date | None = None


class Ledger:
    """Append in posting order. Duplicate event IDs fail before any mutation."""

    def __init__(self, store_id: str, currency: str, opening_cents: int = 0) -> None:
        if (
            not store_id
            or currency not in ("USD", "CAD")
            or type(opening_cents) is not int
        ):
            raise ValueError("invalid ledger")
        self.store_id = store_id
        self.currency = currency
        self.cash_cents = opening_cents
        self._ids: set[str] = set()
        self._sales: dict[str, int] = {}
        self._invoices: dict[str, int] = {}
        self._dates: dict[str, date] = {}
        self._last = date.min

    def balance(self, invoice_id: str) -> int:
        return self._invoices[invoice_id]

    def due_through(self, day: date) -> int:
        """Current unpaid amounts due on or before day, including arrears."""
        return sum(c for k, c in self._invoices.items() if self._dates[k] <= day)

    def post(self, p: Posting) -> None:
        if (p.store_id, p.currency) != (self.store_id, self.currency):
            raise ValueError("wrong store or currency")
        if not p.event_id or not p.reference or p.event_id in self._ids:
            raise ValueError("missing identity or duplicate event")
        if p.day < self._last or type(p.cents) is not int or p.cents <= 0:
            raise ValueError("invalid date order or amount")
        if p.kind != "invoice" and p.due is not None:
            raise ValueError("due dates belong to invoices")
        key = p.reference
        match p.kind:
            case "invoice":
                if key in self._invoices or p.due is None or p.due < p.day:
                    raise ValueError("duplicate invoice or invalid due date")
                self._invoices[key] = p.cents
                self._dates[key] = p.due
            case "payment" | "credit":
                if self._invoices.get(key, 0) < p.cents:
                    raise ValueError("unknown invoice or over-settlement")
                self._invoices[key] -= p.cents
                if p.kind == "payment":
                    self.cash_cents -= p.cents
            case "sale":
                if key in self._sales:
                    raise ValueError("duplicate sale")
                self._sales[key] = p.cents
                self.cash_cents += p.cents
            case "refund":
                if self._sales.get(key, 0) < p.cents:
                    raise ValueError("unknown sale or excessive refund")
                self._sales[key] -= p.cents
                self.cash_cents -= p.cents
            case _:
                raise ValueError("unknown event")
        self._ids.add(p.event_id)
        self._last = p.day
