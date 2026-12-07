def calculate_discount(price, reference_price):

    if not price or not reference_price:
        return None

    if reference_price <= 0:
        return None

    return (
        reference_price - price
    ) / reference_price


def calculate_price_drop(
    old_price,
    new_price
):

    if old_price <= 0:
        return None

    return (
        old_price - new_price
    ) / old_price
