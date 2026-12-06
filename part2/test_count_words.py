import pytest
from count_words import count_words


@pytest.mark.parametrize(
    "sentence, expected",
    [
        ("hello world", 2),
        ("one", 1),
        ("  hello   world  from   python ", 4),
        ("", 0),
        ("     ", 0),
        ("Привет мир тест", 3),
    ],
)
def test_count_words(sentence, expected):
    assert count_words(sentence) == expected
