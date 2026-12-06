def find_unique(items):
    """Принимает список и возвращает элементы, встречающиеся ровно один раз, в порядке появления."""
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return [item for item in items if counts[item] == 1]
