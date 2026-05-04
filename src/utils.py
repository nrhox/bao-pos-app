from src.constants import DISCOUNT_RULES, PPN_RATE


def currency(amount: int) -> str:
    return f"{amount:,.0f}".replace(",", ".")


def calculate_totals(cart_items, cash_paid):
    sub_total = sum(item["price"] * item["qty"] for item in cart_items.values())

    disc_pct_lbl, after_disc = "0%", 0
    for rule in DISCOUNT_RULES:
        if sub_total >= rule["threshold"]:
            disc_pct_lbl = rule["label"]
            after_disc = sub_total * rule["percent"]
            break

    vat_amount = int(sub_total * PPN_RATE)
    grand_total = sub_total + vat_amount - after_disc

    return {
        "vat_amount": vat_amount,
        "sub_total": sub_total,
        "disc_lbl": disc_pct_lbl,
        "grand_total": grand_total,
        "change": cash_paid - grand_total,
        "disc_total": after_disc,
    }
