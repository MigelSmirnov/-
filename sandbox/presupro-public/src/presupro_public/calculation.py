"""Fixed EUR net prices resolved by the server, with standard 21% IVA."""
from decimal import Decimal, ROUND_HALF_UP


from presupro_public.models import FixedLine


def calculate_fixed_estimate(zones: list[list[FixedLine]]) -> dict:
    """Calculate one revision, preserving the input order for line references."""
    cent = Decimal("0.01")
    net = iva = Decimal("0.00")
    unpriced = []
    for zone_index, zone in enumerate(zones):
        for item_index, line in enumerate(zone):
            if not line.quantity.is_finite() or line.quantity < 0:
                raise ValueError("Quantity must be finite and nonnegative")
            price = line.net_unit_price
            if price is None:
                unpriced.append({
                    "zone_index": zone_index,
                    "item_index": item_index,
                    "reason": "missing_price",
                })
                continue
            if not price.is_finite() or price < 0:
                raise ValueError("Price must be finite and nonnegative")
            line_net = (line.quantity * price).quantize(cent, rounding=ROUND_HALF_UP)
            net += line_net
            iva += (line_net * Decimal("0.21")).quantize(cent, rounding=ROUND_HALF_UP)
    return {
        "known_totals": {"currency": "EUR", "net": net, "iva": iva, "gross": net + iva},
        "complete": not unpriced,
        "unpriced_items": unpriced,
    }


def package_preview(slug, bounds, area_m2=None):
    """Indicative EUR only. Package tax basis is not declared in the seed."""
    per_m2 = slug.startswith("reforma-integral-")
    if per_m2 and area_m2 is None:
        return {"package": slug, "required": ["area_m2"]}
    quantity = Decimal(str(area_m2)) if per_m2 else Decimal(1)
    if not quantity.is_finite() or not 0 < quantity <= 100000:
        raise ValueError("Invalid area")

    def total(price):
        if price is None:
            return None
        return str((quantity * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return {"package": slug, "indicative": True, "currency": "EUR",
            "basis": "m2" if per_m2 else "bathroom", "quantity": str(quantity),
            "from": total(bounds[0]), "to": total(bounds[1]), "iva": "unconfirmed"}
