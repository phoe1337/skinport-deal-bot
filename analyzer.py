def calculate_discount(price, reference_price):

    if not price or not reference_price:
        return None

    if reference_price <= 0:
        return None

    return (reference_price - price) / reference_price
