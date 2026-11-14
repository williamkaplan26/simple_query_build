import unittest

from simple_query_build import QueryBuildError, build_query, parse_query


class BuildQueryTests(unittest.TestCase):
    def test_empty_input_is_empty_string(self):
        self.assertEqual(build_query([]), "")

    def test_single_pair(self):
        self.assertEqual(build_query([("a", "1")]), "a=1")

    def test_repeated_keys_are_preserved_in_order(self):
        self.assertEqual(
            build_query([("tag", "b"), ("tag", "a"), ("tag", "c")]),
            "tag=b&tag=a&tag=c",
        )

    def test_spaces_use_plus_and_reserved_chars_are_quoted(self):
        self.assertEqual(
            build_query([("q", "a b"), ("sym", "&")]),
            "q=a+b&sym=%26",
        )

    def test_empty_value_is_kept(self):
        self.assertEqual(build_query([("a", "")]), "a=")

    def test_accepts_lists_as_pairs(self):
        self.assertEqual(build_query([["a", "1"]]), "a=1")

    def test_accepts_a_generator(self):
        gen = ((k, v) for k, v in (("a", "1"), ("b", "2")))
        self.assertEqual(build_query(gen), "a=1&b=2")

    def test_bare_string_pair_is_rejected(self):
        with self.assertRaises(QueryBuildError):
            build_query(["ab"])

    def test_non_string_value_is_rejected(self):
        with self.assertRaises(QueryBuildError):
            build_query([("a", 1)])  # type: ignore[list-item]

    def test_wrong_arity_pair_is_rejected(self):
        with self.assertRaises(QueryBuildError):
            build_query([("a", "1", "2")])  # type: ignore[list-item]

    def test_none_is_rejected(self):
        with self.assertRaises(QueryBuildError):
            build_query(None)  # type: ignore[arg-type]


class ParseQueryTests(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(parse_query(""), [])

    def test_leading_question_mark_is_stripped(self):
        self.assertEqual(parse_query("?a=1"), [("a", "1")])

    def test_repeated_keys_are_preserved_in_order(self):
        self.assertEqual(
            parse_query("tag=b&tag=a&tag=c"),
            [("tag", "b"), ("tag", "a"), ("tag", "c")],
        )

    def test_blank_values_are_kept_by_default(self):
        self.assertEqual(parse_query("a=&b=2"), [("a", ""), ("b", "2")])

    def test_blank_values_can_be_dropped(self):
        self.assertEqual(
            parse_query("a=&b=2", keep_blank_values=False),
            [("b", "2")],
        )

    def test_plus_decodes_to_space_and_percent_is_decoded(self):
        self.assertEqual(
            parse_query("q=a+b&sym=%26"),
            [("q", "a b"), ("sym", "&")],
        )

    def test_bytes_input_is_accepted(self):
        self.assertEqual(parse_query(b"a=1"), [("a", "1")])

    def test_non_string_input_is_rejected(self):
        with self.assertRaises(QueryBuildError):
            parse_query(123)  # type: ignore[arg-type]


class RoundTripTests(unittest.TestCase):
    def test_round_trip_preserves_pairs(self):
        pairs = [("tag", "b"), ("tag", "a"), ("q", "a b"), ("empty", "")]
        self.assertEqual(parse_query(build_query(pairs)), pairs)

    def test_round_trip_of_empty(self):
        self.assertEqual(parse_query(build_query([])), [])


if __name__ == "__main__":
    unittest.main()
