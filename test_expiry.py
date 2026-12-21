from datetime import date
from card_expiry_checker import is_expired

TODAY = date(2026, 12, 21)

def test_future_card_valid():
    assert not is_expired(8, 2027, TODAY)

def test_current_month_still_valid():
    assert not is_expired(12, 2026, TODAY)

def test_last_month_expired():
    assert is_expired(11, 2026, TODAY)

def test_old_card_expired():
    assert is_expired(1, 2020, TODAY)