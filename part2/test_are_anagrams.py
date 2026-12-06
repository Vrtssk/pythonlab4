import pytest
from are_anagrams import are_anagrams


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("listen", "silent", True),
        ("Listen", "Silent", True),
        ("кот", "ток", True),
        ("hello", "hello", False),
        ("Hello", "hello", False),
        ("", "", False),
        ("abc", "ab", False),
        ("aab", "abb", False),
    ],
)
def test_are_anagrams(a, b, expected):
    assert are_anagrams(a, b) is expected
