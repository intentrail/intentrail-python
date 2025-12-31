"""Tests for canonicalization."""

import pytest
from intentrail.canonicalize import canonicalize, canonicalize_manifest


class TestCanonicalize:
    def test_null(self):
        assert canonicalize(None) == "null"

    def test_booleans(self):
        assert canonicalize(True) == "true"
        assert canonicalize(False) == "false"

    def test_numbers(self):
        assert canonicalize(42) == "42"
        assert canonicalize(3.14) == "3.14"
        assert canonicalize(-100) == "-100"
        assert canonicalize(0) == "0"

    def test_strings(self):
        assert canonicalize("hello") == '"hello"'
        assert canonicalize("") == '""'
        assert canonicalize('with "quotes"') == '"with \\"quotes\\""'
        assert canonicalize("new\nline") == '"new\\nline"'

    def test_arrays(self):
        assert canonicalize([]) == "[]"
        assert canonicalize([1, 2, 3]) == "[1,2,3]"
        assert canonicalize(["a", "b"]) == '["a","b"]'

    def test_objects_sorted_keys(self):
        assert canonicalize({}) == "{}"
        assert canonicalize({"a": 1}) == '{"a":1}'
        assert canonicalize({"b": 2, "a": 1}) == '{"a":1,"b":2}'
        assert canonicalize({"z": 1, "a": 2, "m": 3}) == '{"a":2,"m":3,"z":1}'

    def test_nested(self):
        assert canonicalize({"a": {"b": 1}}) == '{"a":{"b":1}}'
        assert canonicalize({"a": [1, {"b": 2}]}) == '{"a":[1,{"b":2}]}'

    def test_consistent(self):
        obj = {"b": 2, "a": 1, "c": [3, {"e": 5, "d": 4}]}
        result = canonicalize(obj)
        assert result == canonicalize(obj)
        assert result == '{"a":1,"b":2,"c":[3,{"d":4,"e":5}]}'

    def test_invalid_numbers(self):
        with pytest.raises(ValueError):
            canonicalize(float("inf"))
        with pytest.raises(ValueError):
            canonicalize(float("nan"))

