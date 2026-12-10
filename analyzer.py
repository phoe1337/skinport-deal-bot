def calculate_discount(
    price,
    reference_price
):

    if not reference_price:
        return 0

    return (
        reference_price - price
    ) / reference_price


def calculate_price_drop(
    old_price,
    new_price
):

    if not old_price:
        return 0

    return (
        old_price - new_price
    ) / old_price


def shorten_version(version):

    if not version:
        return "Std"

    conversions = {
        "Phase 1": "P1",
        "Phase 2": "P2",
        "Phase 3": "P3",
        "Phase 4": "P4"
    }

    return conversions.get(
        version,
        version
    )
