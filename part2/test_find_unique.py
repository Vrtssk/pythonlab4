import pytest
from find_unique import find_unique


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 2, 2, 3, 4, 3, 5], [1, 4, 5]),
        ([10, 20, 30], [10, 20, 30]),
        ([1, 1, 2, 2], []),
        ([], []),
        ([42], [42]),
        (["a", "b", "a", "c"], ["b", "c"]),
    ],
)
def test_find_unique(items, expected):
    assert find_unique(items) == expected
