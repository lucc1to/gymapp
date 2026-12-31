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

def weekly_rate(trend):
    week = timedelta(days=7)
    if not trend or trend[-1][0] - trend[0][0] < week:
        return None
    last_day, last_value = trend[-1]
    day, value = min(trend[:-1], key=lambda point: abs(point[0] - (last_day - week)))

    return (last_value - value) / (last_day - day).days * 7