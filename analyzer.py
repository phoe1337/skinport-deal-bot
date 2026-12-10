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
