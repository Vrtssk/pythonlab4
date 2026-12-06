def is_palindrome(value):
    """Принимает строку или целое число и возвращает True, если это палиндром (без учёта регистра)."""
    s = str(value).lower()
    return s == s[::-1]
