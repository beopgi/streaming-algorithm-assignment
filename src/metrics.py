def relative_error(estimate: float, truth: float) -> float:
    if truth == 0:
        return 0.0 if estimate == 0 else 1.0
    return abs(estimate - truth) / truth


def bytes_to_kb(value: int) -> float:
    return value / 1024


def bytes_to_mb(value: int) -> float:
    return value / (1024 * 1024)
