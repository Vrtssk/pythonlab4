def are_anagrams(a, b):
    """Принимает две строки и возвращает True, если они анаграммы (в разном порядке, без учёта регистра)."""
    s1 = a.lower()
    s2 = b.lower()
    if s1 == s2:
        return False
    return sorted(s1) == sorted(s2)
