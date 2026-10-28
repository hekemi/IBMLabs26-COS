def logarithm_series(x: float, n: int) -> float:
    """Вычисляет ln(1 + x) по первым n членам степенного ряда."""
    if not -1 < x <= 1:
        raise ValueError("Должно выполняться условие -1 < x <= 1")
    if n < 1:
        raise ValueError("n должно быть положительным")

    term = x
    result = 0.0
    for k in range(1, n + 1):
        result += term
        term *= -x * k / (k + 1)
    return result
