# cython: boundscheck=False, wraparound=False, cdivision=True

from libc.math cimport exp, sin


cdef inline double integrand(double x, double y) noexcept:
    return sin(x) * exp(y)


cpdef double simpson_2d(int n):
    # Интегрировать sin(x) * exp(y) на [0, pi] x [0, 1] методом 2D Симпсона.
    cdef int i, j
    cdef double x, y, hx, hy, total, weight_x, weight_y

    if n < 2 or n % 2 != 0:
        raise ValueError("N должно быть чётным целым числом, не меньше 2")

    hx = 3.14159265358979323846 / n
    hy = 1.0 / n
    total = 0.0
    for i in range(n + 1):
        x = i * hx
        if i == 0 or i == n:
            weight_x = 1.0
        elif i % 2 == 0:
            weight_x = 2.0
        else:
            weight_x = 4.0
        for j in range(n + 1):
            y = j * hy
            if j == 0 or j == n:
                weight_y = 1.0
            elif j % 2 == 0:
                weight_y = 2.0
            else:
                weight_y = 4.0
            total += weight_x * weight_y * integrand(x, y)
    return total * hx * hy / 9.0
