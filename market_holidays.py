"""Borsa İstanbul'un tam gün kapalı olduğu hafta içi günler.

Supabase'deki ``market_holidays`` tablosunun karşılığıdır; ikisi birlikte
güncellenmelidir. 2027 listesi resmi tatillerden hesaplandı ve Borsa
İstanbul'un 2027 duyurusu yayımlanınca karşılaştırılmalıdır. Arife gibi yarım
günlerde seans yapıldığı için bu günler listede yer almaz.
"""

from datetime import date


MARKET_HOLIDAYS = frozenset({
    date(2026, 1, 1),
    date(2026, 3, 20),
    date(2026, 4, 23),
    date(2026, 5, 1),
    date(2026, 5, 19),
    date(2026, 5, 27),
    date(2026, 5, 28),
    date(2026, 5, 29),
    date(2026, 7, 15),
    date(2026, 10, 29),
    date(2027, 1, 1),
    date(2027, 3, 9),
    date(2027, 3, 10),
    date(2027, 3, 11),
    date(2027, 4, 23),
    date(2027, 5, 17),
    date(2027, 5, 18),
    date(2027, 5, 19),
    date(2027, 7, 15),
    date(2027, 8, 30),
    date(2027, 10, 29),
})


def is_market_day(day: date) -> bool:
    """Return whether BIST holds a (full or half-day) session on ``day``."""
    return day.weekday() < 5 and day not in MARKET_HOLIDAYS
