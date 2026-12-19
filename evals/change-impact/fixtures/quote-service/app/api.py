from app.core import quote


def price(total: int) -> int:
    return quote(total) + 1
