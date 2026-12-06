import pytest
from combine_dicts import combine_dicts


@pytest.mark.parametrize(
    "d1, d2, expected, expected_keys",
    [
        ({"a": 1, "b": 2}, {"c": 3}, {"a": 1, "b": 2, "c": 3}, ["a", "b", "c"]),
        ({"a": 1, "b": 2}, {"b": 20, "c": 3}, {"a": 1, "b": 20, "c": 3}, ["a", "b", "c"]),
        ({}, {"x": 10}, {"x": 10}, ["x"]),
        ({"x": 10}, {}, {"x": 10}, ["x"]),
        ({}, {}, {}, []),
    ],
)
def test_combine_dicts(d1, d2, expected, expected_keys):
    result = combine_dicts(d1, d2)
    assert result == expected
    assert list(result.keys()) == expected_keys


def test_combine_dicts_no_mutation():
    d1 = {"a": 1, "b": 2}
    d2 = {"b": 99, "c": 3}
    combine_dicts(d1, d2)
    assert d1 == {"a": 1, "b": 2}
    assert d2 == {"b": 99, "c": 3}
