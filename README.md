# simple_query_build

Build and parse query strings while keeping repeated keys, using only the
Python standard library.

```python
from simple_query_build import build_query, parse_query

query = build_query([("tag", "b"), ("tag", "a"), ("q", "a b")])
assert query == "tag=b&tag=a&q=a+b"

assert parse_query(query) == [("tag", "b"), ("tag", "a"), ("q", "a b")]

# A leading '?' is accepted, and blank values survive by default.
assert parse_query("?a=&b=2") == [("a", ""), ("b", "2")]
```

## Why this exists

`urllib.parse.urlencode` and `parse_qsl` already handle repeated keys, but
`urlencode` wants a sequence of pairs and `parse_qsl` silently drops blank
values unless you remember `keep_blank_values=True`.  Wrapping them in a
mapping (the obvious alternative) throws repeated keys away, which is exactly
the case that matters for things like `tag=a&tag=b` or multi-select forms.

So this library models a query as an ordered list of `(key, value)` string
tuples.  That is the one decision: no dict, no coercion, no magic.  Values are
never converted to numbers or booleans, because there is no reliable inverse
for strings like `"01"` or `"true"`.

## API

- `build_query(pairs)` -> `str`
  Encodes an iterable of `(key, value)` pairs.  Order and duplicates are kept.
  Returns the string without a leading `?`; an empty input returns `""`.
- `parse_query(query, keep_blank_values=True)` -> `list[tuple[str, str]]`
  Parses a `str` or `bytes` query string.  A leading `?` is optional.
  Repeated keys become repeated tuples in source order.
- `QueryBuildError`
  Subclass of `ValueError` raised for malformed input, such as a bare string
  where a pair is expected or a non-string key/value.

## The awkward edge

The default for `keep_blank_values` is `True`, which is the opposite of
`urllib.parse.parse_qsl`.  A builder that drops `a=` changes the meaning of a
request, and `parse_query(build_query(pairs)) == pairs` only holds with blanks
kept.  If you want the stdlib default, pass `keep_blank_values=False`.

Also note that `build_query` rejects a bare string element like `"ab"`
rather than treating it as the pair `("a", "b")`; that silent split is a
common source of confusion.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

