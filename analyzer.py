def calculate_discount(min_price, average_price):
    if average_price is None or average_price <= 0:
        return None
    return (average_price - min_price) / average_price
