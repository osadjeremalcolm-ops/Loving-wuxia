"""Year labels around a local epoch. Year -1 immediately precedes year 1."""


def _integer(n: int) -> int:
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("year and interval must be integers")
    return n


def _offset(year: int) -> int:
    if _integer(year) == 0:
        raise ValueError("this calendar has no year zero")
    return year - 1 if year > 0 else year


def shift_year(year: int, years: int) -> int:
    """Move between year labels, crossing the epoch if needed."""
    offset = _offset(year) + _integer(years)
    return offset + 1 if offset >= 0 else offset


def years_between(start: int, end: int) -> int:
    """Signed interval between the same anniversary in two years."""
    return _offset(end) - _offset(start)
