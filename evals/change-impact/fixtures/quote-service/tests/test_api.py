from app.api import price


def test_price() -> None:
    assert price(10) == 21
