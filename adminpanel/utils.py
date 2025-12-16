from decimal import Decimal, InvalidOperation

def is_valid_price(price_str):
    try:
        price = Decimal(price_str)

        if price <= 0:
            return False, "Price must be greater than 0"

        # allow max 2 decimal places
        if price.as_tuple().exponent < -2:
            return False, "Price can have only 2 decimal places (e.g. 12.99)"

        return True, price

    except (InvalidOperation, TypeError):
        return False, "Enter a valid price (e.g. 99.99)"
