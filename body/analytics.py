from collections import deque
from datetime import timedelta


def moving_average(points, days=7):
    window = deque()
    total = 0.0
    result = []

    for day, value in points:
        window.append((day, value))
        total += value

        while window[0][0] <= day - timedelta(days=days):
            _, old_value = window.popleft()
            total -= old_value

        result.append((day, total / len(window)))

    return result