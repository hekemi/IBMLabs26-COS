"""Тесты циклических обходов Cython-ядра."""

import unittest
from array import array

import cache_kernel


class CacheKernelTests(unittest.TestCase):
    """Проверить циклы разных порядков обхода."""

    def assert_single_cycle(self, links: array) -> None:
        """Проверить посещение всех индексов и возврат к началу."""
        size = len(links)
        visited = set()
        current = 0

        for _ in range(size):
            self.assertNotIn(current, visited)
            visited.add(current)
            current = links[current]

        self.assertEqual(len(visited), size)
        self.assertEqual(current, 0)

    def test_forward_and_reverse_cover_every_element(self) -> None:
        """Оба порядка должны содержать один цикл."""
        for fill in (cache_kernel.fill_forward, cache_kernel.fill_reverse):
            with self.subTest(fill=fill.__name__):
                links = array("Q", [0]) * 8
                fill(links)
                self.assert_single_cycle(links)

    def test_random_order_is_one_reproducible_cycle(self) -> None:
        """Случайный порядок воспроизводим и охватывает массив."""
        first = array("Q", [0]) * 64
        second = array("Q", [0]) * 64
        first_order = array("Q", range(64))
        second_order = array("Q", range(64))

        cache_kernel.fill_random(first, first_order, 12345)
        cache_kernel.fill_random(second, second_order, 12345)

        self.assertEqual(first, second)
        self.assert_single_cycle(first)

    def test_single_element_and_empty_array(self) -> None:
        """Одиночный элемент допустим, пустой массив запрещен."""
        links = array("Q", [0])
        cache_kernel.fill_random(links, array("Q", [0]), 1)
        self.assertEqual(cache_kernel.traverse(links, 100), 0)

        with self.assertRaises(ValueError):
            cache_kernel.fill_forward(array("Q"))


if __name__ == "__main__":
    unittest.main()
