def calculate_discount(price, average):

    if not price or not average:
        return None

    if average <= 0:
        return None

    return (average - price) / average
