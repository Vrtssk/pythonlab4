import pytest
from is_palindrome import is_palindrome


@pytest.mark.parametrize(
    "value, expected",
    [
        ("radar", True),
        ("Level", True),
        ("Шалаш", True),
        ("python", False),
        (12321, True),
        (12345, False),
        (-121, False),
        ("a", True),
        (7, True),
        ("", True),
    ],
)
def test_is_palindrome(value, expected):
    assert is_palindrome(value) is expected
