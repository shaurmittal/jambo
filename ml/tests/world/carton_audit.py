"""Audit synthetic carton offers through receipts, supplier credits and net payments."""

import argparse
from collections import Counter
from datetime import date
from itertools import groupby
from statistics import median

from jambo_ml.simulate.world.billing import bill_for_receipt, billing_rules, scheduled_credit
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.cartons import (
    CartonQuote,
    carton_deliveries,
    carton_offer,
    compare_tiers,
)
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.finance import Posting

DAY = date(2026, 1, 5)


def settle_quote(seed: int, quote: CartonQuote, currency: str) -> Counter[str]:
    offer = quote.offer
    rules = billing_rules(seed, offer.supplier_id)
    book = PurchaseLedger(offer.store_id, currency, quote.total_cents)
    lines = {o.order_id: o for o in book.accept_cartons(quote, DAY, free_cents=quote.total_cents)}
    if book.reserved_cents != quote.total_cents:
        raise ValueError("reservation differs from quote")
    # Replay receipts, then credits and payments in chronological order.
    receipts = carton_deliveries(seed, quote, DAY)
    counts = Counter(quotes=1)
    postings: list[Posting] = []
    cancelled = 0
    for day, group in groupby(receipts, key=lambda row: row[1].due):
        # Bills due before this delivery are settled before processing it.
        for post in sorted(postings, key=lambda p: p.day):
            if post.day < day:
                book.post(post)
        postings = [p for p in postings if p.day >= day]
        for oid, event in group:
            cancelled += event.cancelled
            bill = bill_for_receipt(seed, offer.supplier_id, lines[oid], event, rules=rules)
            invoice = book.settle(oid, event, day=day, bill=bill)
            if invoice is None:
                continue
            if invoice.due is None:
                raise ValueError("missing due date")
            counts["invoices"] += 1
            ref = invoice.reference
            match = book.invoice_match(ref)
            counts["discrepancies"] += match.needs_review
            note = scheduled_credit(seed, invoice, match, rules=rules)
            if note:
                counts["credits"] += 1
                postings.append(note)
            postings.append(
                Posting(
                    "pay/" + event.event_id,
                    offer.store_id,
                    currency,
                    invoice.due,
                    "payment",
                    ref,
                    book.payable_cents(ref),
                )
            )
    for post in sorted(postings, key=lambda p: p.day):
        book.post(post)
    # Include paid lines whose due date preceded the last receipt.
    invoice_refs = [
        f"{offer.supplier_id}/receipt/{event.event_id}" for _, event in receipts if event.received
    ]
    held = sum(book.held_cents(key) for key in invoice_refs)
    if (
        book.reserved_cents
        or any(book.on_order(v) for v in quote.quantities)
        or book.cash_cents != cancelled * quote.unit_cents
        or book.due_through(date.max) != held
        or any(book.payable_cents(key) for key in invoice_refs)
    ):
        raise ValueError(f"unreconciled quote for {offer.store_id}")
    counts["open_holds"] = sum(book.held_cents(key) > 0 for key in invoice_refs)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stores", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.stores < 1:
        parser.error("positive store count required")
    counts: Counter[str] = Counter()
    extra = []
    increases = []
    for index in range(args.stores):
        store = business(args.seed, index)
        rows = catalog(args.seed, store, DAY, None)
        run = [v for v in rows if (v.style_id, v.color) == (rows[0].style_id, rows[0].color)]
        offer = carton_offer(args.seed, run)
        needs = {vid: n * 3 for vid, n in offer.contents}
        options = compare_tiers(offer, needs, free_cents=offer.quote(12).total_cents)
        if len(options) > 1:
            first, deal = options[:2]
            increases.append(deal.extra_cents * 100 / first.quote.total_cents)
            extra.append(sum(q for _, q in deal.excess))
        for option in options:
            counts.update(settle_quote(args.seed, option.quote, store.currency))
    if counts["discrepancies"] != counts["credits"] + counts["open_holds"]:
        raise ValueError("unexplained discrepancies")
    print(dict(counts))
    if increases:
        print(f"{len(extra)} breaks, {sum(v > 0 for v in increases)} raise the bill.")
        print(f"Median extra units {median(extra)}, median cash increase {median(increases):.2f}%.")


if __name__ == "__main__":
    main()
