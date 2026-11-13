"""Build and parse URL query strings, preserving repeated keys.

Design decision: a query string is modelled as an ordered sequence of
``(key, value)`` pairs rather than a mapping.  ``urllib.parse.parse_qsl``
and ``urlencode`` already work on sequences, and a mapping would silently
drop the repeated keys that are the whole point of this library.

Values are always strings.  ``parse_query`` never coerces, because there is
no reliable way to round-trip ``"01"``, ``"true"`` or ``""`` through a
number/bool guess.
"""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple, Union
from urllib.parse import parse_qsl, quote, urlencode

__all__ = ["QueryBuildError", "build_query", "parse_query"]


class QueryBuildError(ValueError):
    """Raised when input cannot be turned into a query string."""


# A pair may be a 2-tuple or a 2-element list; both are accepted.
Pair = Union[Tuple[str, str], List[str]]
Pairs = Iterable[Pair]


def _check_pair(pair: object, index: int) -> Tuple[str, str]:
    """Validate one pair and return it as a ``(str, str)`` tuple.

    Being strict here is deliberate: a bare string is iterable, so
    ``build_query(["ab"])`` would otherwise silently become ``a=b``.
    """
    if isinstance(pair, (str, bytes)):
        raise QueryBuildError(
            f"pair at index {index} is a string, not a (key, value) pair"
        )
    try:
        key, value = pair  # type: ignore[misc]
    except (TypeError, ValueError):
        raise QueryBuildError(
            f"pair at index {index} is not a 2-element sequence"
        ) from None
    if not isinstance(key, str) or not isinstance(value, str):
        raise QueryBuildError(
            f"pair at index {index} must contain two strings"
        )
    return key, value


def build_query(pairs: Pairs) -> str:
    """Encode ``pairs`` into a query string.

    ``pairs`` is any iterable of ``(key, value)`` sequences of two strings.
    Order is preserved and repeated keys are emitted once per occurrence.

    The returned string has no leading ``?``.  An empty input yields ``""``,
    which callers can append to a URL unconditionally.
    """
    if pairs is None:
        raise QueryBuildError("pairs must be an iterable, not None")
    normalised: List[Tuple[str, str]] = [
        _check_pair(pair, index) for index, pair in enumerate(pairs)
    ]
    # urlencode already quotes both keys and values with quote_plus.
    return urlencode(normalised)


def parse_query(
    query: Union[str, bytes],
    keep_blank_values: bool = True,
) -> List[Tuple[str, str]]:
    """Parse ``query`` into a list of ``(key, value)`` tuples.

    A leading ``?`` is stripped if present, so both ``"?a=1"`` and ``"a=1"``
    are accepted.  Repeated keys produce repeated tuples in source order.

    ``keep_blank_values`` defaults to ``True``, unlike
    ``urllib.parse.parse_qsl``.  A query builder that drops ``a=`` changes
    the meaning of the request, and the round trip
    ``parse_query(build_query(x)) == x`` is more useful than the stdlib
    default.  Pass ``False`` to get the stdlib behaviour.
    """
    if isinstance(query, bytes):
        query = query.decode("utf-8")
    elif not isinstance(query, str):
        raise QueryBuildError("query must be str or bytes")

    if query.startswith("?"):
        query = query[1:]
    if query == "":
        return []

    # parse_qsl returns a list of tuples in source order.
    return parse_qsl(query, keep_blank_values=keep_blank_values)
