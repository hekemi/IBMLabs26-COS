# cython: boundscheck=False, wraparound=False, cdivision=True

"""Cython-ядро для циклов и зависимых чтений."""

from libc.stdint cimport uint64_t


cpdef void fill_forward(uint64_t[::1] links):
    """Создать цикл для прямого обхода."""
    cdef Py_ssize_t size = links.shape[0]
    cdef Py_ssize_t index

    if size == 0:
        raise ValueError("Массив не должен быть пустым")

    with nogil:
        for index in range(size - 1):
            links[index] = index + 1
        links[size - 1] = 0


cpdef void fill_reverse(uint64_t[::1] links):
    """Создать цикл для обратного обхода."""
    cdef Py_ssize_t size = links.shape[0]
    cdef Py_ssize_t index

    if size == 0:
        raise ValueError("Массив не должен быть пустым")

    with nogil:
        for index in range(1, size):
            links[index] = index - 1
        links[0] = size - 1


cpdef void fill_random(
    uint64_t[::1] links,
    uint64_t[::1] order,
    uint64_t seed,
):
    """Перемешать индексы и связать их в единый цикл."""
    cdef Py_ssize_t size = links.shape[0]
    cdef Py_ssize_t index
    cdef Py_ssize_t other
    cdef uint64_t state = seed
    cdef uint64_t random_value
    cdef uint64_t multiplier = 2685821657736338717
    cdef uint64_t temporary

    if size == 0:
        raise ValueError("Массив не должен быть пустым")
    if order.shape[0] != size:
        raise ValueError("Массивы links и order должны быть одного размера")

    # Fisher — Yates формирует перестановку всех индексов.
    # Xorshift64* дает воспроизводимость без вызовов Python в цикле.
    if state == 0:
        state = 88172645463325252

    with nogil:
        for index in range(size):
            order[index] = index

        for index in range(size - 1, 0, -1):
            state ^= state >> 12
            state ^= state << 25
            state ^= state >> 27
            random_value = state * multiplier
            other = random_value % (index + 1)
            temporary = order[index]
            order[index] = order[other]
            order[other] = temporary

        # Связываем элементы и добавляем ребро к началу цикла.
        for index in range(size - 1):
            links[order[index]] = order[index + 1]
        links[order[size - 1]] = order[0]


cpdef uint64_t traverse(uint64_t[::1] links, uint64_t steps):
    """Выполнить заданное число зависимых чтений."""
    cdef uint64_t current = 0
    cdef uint64_t step

    if links.shape[0] == 0:
        raise ValueError("Массив не должен быть пустым")

    # Следующий индекс зависит от результата текущего чтения.
    with nogil:
        for step in range(steps):
            current = links[current]

    return current
