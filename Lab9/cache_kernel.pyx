# cython: boundscheck=False, wraparound=False, cdivision=True

from libc.stdint cimport uint32_t, uint64_t


cdef extern from *:
    """
    #include <stdint.h>

    #if defined(_MSC_VER) && (defined(_M_X64) || defined(_M_IX86))
    #include <intrin.h>
    #define LAB9_TSC_AVAILABLE 1
    static uint64_t lab9_read_cycles(void) {
        unsigned int auxiliary;
        uint64_t value;
        _mm_lfence();
        value = __rdtscp(&auxiliary);
        _mm_lfence();
        return value;
    }
    #elif (defined(__i386__) || defined(__x86_64__)) && \
          (defined(__GNUC__) || defined(__clang__))
    #include <x86intrin.h>
    #define LAB9_TSC_AVAILABLE 1
    static uint64_t lab9_read_cycles(void) {
        unsigned int auxiliary;
        uint64_t value;
        _mm_lfence();
        value = __rdtscp(&auxiliary);
        _mm_lfence();
        return value;
    }
    #else
    #define LAB9_TSC_AVAILABLE 0
    static uint64_t lab9_read_cycles(void) {
        return 0;
    }
    #endif

    static const int lab9_has_tsc = LAB9_TSC_AVAILABLE;
    """
    int lab9_has_tsc
    uint64_t lab9_read_cycles() noexcept nogil


cpdef int has_tsc():
    """Return whether this build can read the x86 time-stamp counter."""
    return lab9_has_tsc


cpdef uint32_t build_cycle(
    uint32_t[:] data,
    int fragments,
    int elements_per_fragment,
    int stride_elements,
):
    """Link fragment elements in round-robin order into one circular list."""
    cdef int fragment
    cdef int position
    cdef uint32_t current_index
    cdef uint32_t next_index
    cdef uint32_t first_index = 0
    cdef Py_ssize_t required_length

    if fragments < 1:
        raise ValueError("Число фрагментов должно быть положительным")
    if elements_per_fragment < 1:
        raise ValueError("В каждом фрагменте должен быть хотя бы один элемент")
    if stride_elements < elements_per_fragment:
        raise ValueError("Смещение должно быть не меньше размера фрагмента")

    required_length = (
        (fragments - 1) * stride_elements + elements_per_fragment
    )
    if data.shape[0] < required_length:
        raise ValueError("Буфер меньше необходимого адресного диапазона")

    # Соседние посещения принадлежат разным фрагментам, а не одной строке
    # массива. Так адреса конфликтуют в одном наборе кэша при верном смещении.
    with nogil:
        for position in range(elements_per_fragment):
            for fragment in range(fragments):
                current_index = (
                    fragment * stride_elements + position
                )
                if fragment + 1 < fragments:
                    next_index = (
                        (fragment + 1) * stride_elements + position
                    )
                elif position + 1 < elements_per_fragment:
                    next_index = position + 1
                else:
                    next_index = first_index
                data[current_index] = next_index

    return first_index


cpdef uint64_t measure_cycles(
    uint32_t[:] data,
    uint32_t start_index,
    uint64_t visits,
):
    """Chase the pointer cycle and return elapsed serialized TSC ticks."""
    cdef uint64_t start_cycles
    cdef uint64_t end_cycles
    cdef uint64_t visit
    cdef uint32_t current_index = start_index

    if not lab9_has_tsc:
        raise RuntimeError("Счетчик TSC недоступен на этой архитектуре")

    # Цикл выполняется без GIL; каждое чтение зависит от предыдущего и тем
    # самым не позволяет процессору заменить обход параллельными загрузками.
    with nogil:
        start_cycles = lab9_read_cycles()
        for visit in range(visits):
            current_index = data[current_index]
        end_cycles = lab9_read_cycles()

    # Используем прочитанное значение, чтобы цикл оставался наблюдаемым для
    # компилятора, хотя фактическую цепочку формируют данные в массиве.
    if current_index == 0xFFFFFFFF:
        return end_cycles - start_cycles + current_index
    return end_cycles - start_cycles
