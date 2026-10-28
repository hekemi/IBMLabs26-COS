# cython: boundscheck=False, wraparound=False, cdivision=True


cpdef double logarithm_series(double x, int n):
    cdef int k
    cdef double term = x
    cdef double result = 0.0

    if not -1 < x <= 1:
        raise ValueError("Должно выполняться условие -1 < x <= 1")
    if n < 1:
        raise ValueError("n должно быть положительным")

    for k in range(1, n + 1):
        result += term
        term *= -x * k / (k + 1)
    return result
