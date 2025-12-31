"""Tests for hashing."""

from intentrail.hash import hash_bytes, bytes_to_hex, hex_to_bytes


class TestHash:
    def test_empty_hash(self):
        hash_val = hash_bytes(b"")
        hex_val = bytes_to_hex(hash_val)
        # SHA-256 of empty input
        assert hex_val == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

    def test_known_input(self):
        hash_val = hash_bytes(b"test")
        hex_val = bytes_to_hex(hash_val)
        # SHA-256 of "test"
        assert hex_val == "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"


class TestHexConversion:
    def test_bytes_to_hex(self):
        assert bytes_to_hex(bytes([0, 1, 15, 255])) == "00010fff"
        assert bytes_to_hex(b"") == ""

    def test_hex_to_bytes(self):
        assert hex_to_bytes("00010fff") == bytes([0, 1, 15, 255])
        assert hex_to_bytes("") == b""

    def test_roundtrip(self):
        original = bytes([10, 20, 30, 40, 50])
        hex_val = bytes_to_hex(original)
        restored = hex_to_bytes(hex_val)
        assert original == restored

