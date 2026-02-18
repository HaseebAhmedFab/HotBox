# allocation_utils.py

from typing import List, Dict, Any


def compute_basket_allocation_status(assignments: List[Dict[str, Any]]) -> str:
    """
    Decide overall basket_allocation_status based on item-level fits.

    - "success" -> all items fit
    - "partial" -> some fit, some do not
    - "failed"  -> no items fit
    """
    if not assignments:
        # No items => treat as failed basket
        return "failed"

    fits_values = [bool(a.get("fits")) for a in assignments]

    all_fit = all(fits_values)     # are all True?
    any_fit = any(fits_values)     # at least one True?

    if all_fit:
        return "success"
    elif any_fit:
        return "partial"
    else:
        return "failed"


def add_basket_allocation_status(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Takes the raw AI result dict and injects a basket_allocation_status field.
    Returns the same dict (for chaining).
    """
    assignments = result.get("assignments", [])
    basket_status = compute_basket_allocation_status(assignments)
    result["basket_allocation_status"] = basket_status
    return result


def compute_locker_usage(assignments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Compute how many items have been placed into each locker.

    Returns a list like:
    [
        { "locker_id": "MEDIUM_COLD_1", "items": 3 },
        { "locker_id": "SMALL_AMBIENT_1", "items": 3 }
    ]

    Items where chosen_space_id is null / None are ignored
    (because they didn't fit in any locker).
    """
    usage: Dict[str, int] = {}

    for item in assignments:
        locker_id = item.get("chosen_space_id")

        # Ignore items that did not get a locker
        if not locker_id:
            continue

        usage[locker_id] = usage.get(locker_id, 0) + 1

    # Convert dict -> list[dict] in required format
    return [
        {"locker_id": locker_id, "items": count}
        for locker_id, count in usage.items()
    ]


def add_locker_usage(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Takes the raw AI result dict and injects a locker_usage summary.
    Returns the same dict (for chaining).
    """
    assignments = result.get("assignments", [])
    locker_usage = compute_locker_usage(assignments)
    result["locker_usage"] = locker_usage
    return result


def add_remaining_capacity(result, basket, locker_spaces):
    """
    Har assignment ke andar remaining_space_after_allocation add karta hai.
    Simple implementation, directly based on:
    - locker.volume_litres
    - locker.weight_capacity ("20kg" style)
    - item length/width/height + weight_grams
    """

    assignments = result.get("assignments", [])

    # 1) Locker capacities -> remaining map
    remaining = {}

    for locker in locker_spaces:
        space_id = locker.get("space_id")
        if not space_id:
            continue

        # volume in cm3
        volume_litres = locker.get("volume_litres") or 0
        total_volume_cm3 = float(volume_litres) * 1000.0

        # weight_capacity string like "20kg"
        cap_raw = locker.get("weight_capacity") or "0"
        s = str(cap_raw).strip().lower()
        if s.endswith("kg"):
            s = s[:-2]
        try:
            cap_kg = float(s)
        except ValueError:
            cap_kg = 0.0
        total_weight_g = cap_kg * 1000.0

        remaining[space_id] = {
            "volume_cm3": total_volume_cm3,
            "weight_g": total_weight_g,
        }

    # 2) Item lookup by barcode
    item_lookup = {
        item["barcode"]: item
        for item in basket.get("basket_items", [])
        if item.get("barcode")
    }

    # 3) Loop assignments in order and subtract usage
    for assignment in assignments:
        locker_id = assignment.get("chosen_space_id")
        barcode = assignment.get("barcode")

        # agar item ko locker nahi mila, ya locker map me nahi, skip
        if not locker_id or locker_id not in remaining or barcode not in item_lookup:
            continue

        item = item_lookup[barcode]

        length = item.get("length_cm") or 0
        width = item.get("width_cm") or 0
        height = item.get("height_cm") or 0
        weight_grams = item.get("weight_grams") or 0

        item_volume_cm3 = float(length) * float(width) * float(height)
        item_weight_g = float(weight_grams)

        # subtract from remaining
        remaining[locker_id]["volume_cm3"] -= item_volume_cm3
        remaining[locker_id]["weight_g"] -= item_weight_g

        # negative se bachne ke liye max(0, ...)
        rem_volume = max(0.0, remaining[locker_id]["volume_cm3"])
        rem_weight_g = max(0.0, remaining[locker_id]["weight_g"])
        rem_weight_kg = rem_weight_g / 1000.0

        assignment["remaining_space_after_allocation"] = {
            "remaining_volume_liters": round(rem_volume / 1000.0, 2),  # cm³ → liters
            "remaining_weight_kg": round(rem_weight_kg, 2)
            }
    return result
