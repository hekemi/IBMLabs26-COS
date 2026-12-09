"""Сравнение трех порядков обхода массивов разных размеров."""

from __future__ import annotations

import argparse
import csv
import time
from array import array
from pathlib import Path

import matplotlib

# Файловый backend работает и без графической оболочки.
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    import cache_kernel
except ImportError as error:
    raise SystemExit(
        "Не найдено Cython-расширение cache_kernel. "
        "Сначала выполните команду сборки из README."
    ) from error


BYTES_PER_ELEMENT = array("Q").itemsize
ORDERS = ("прямой", "обратный", "случайный")


def build_sizes(min_kib: int, max_mib: int, growth: float) -> list[int]:
    """Создать последовательность размеров массива."""
    minimum = max(1, min_kib * 1024 // BYTES_PER_ELEMENT)
    maximum = max_mib * 1024 * 1024 // BYTES_PER_ELEMENT
    sizes = [minimum]

    # Для малых массивов шаг плотнее, для больших — реже.
    while sizes[-1] < maximum:
        next_size = max(sizes[-1] + 1, int(sizes[-1] * growth))
        sizes.append(min(next_size, maximum))
    return sizes


def measure_order(
    links: array,
    size: int,
    order_name: str,
    repeats: int,
    target_accesses: int,
) -> tuple[float, int]:
    """Измерить минимальное время чтения элемента."""
    if order_name == "прямой":
        cache_kernel.fill_forward(links)
    elif order_name == "обратный":
        cache_kernel.fill_reverse(links)
    else:
        # После построения цикла временная перестановка больше не нужна.
        permutation = array("Q", range(size))
        cache_kernel.fill_random(links, permutation, size * 0x9E3779B1)
        del permutation

    # Число шагов кратно размеру: каждый замер делает полные круги.
    steps = max(size, target_accesses // size * size)
    cache_kernel.traverse(links, size)

    best_elapsed_ns: int | None = None
    final_index = 0
    for _ in range(repeats):
        started = time.perf_counter_ns()
        final_index = cache_kernel.traverse(links, steps)
        elapsed_ns = time.perf_counter_ns() - started
        if best_elapsed_ns is None or elapsed_ns < best_elapsed_ns:
            best_elapsed_ns = elapsed_ns

    # Каждый вариант должен образовывать один цикл без подциклов.
    if final_index != 0:
        raise RuntimeError(
            f"Обход «{order_name}» не вернулся в начало массива"
        )
    if best_elapsed_ns is None:
        raise RuntimeError("Нет выполненных измерений")

    return best_elapsed_ns / steps, steps


def save_results(
    rows: list[dict[str, int | float | str]],
    output_dir: Path,
) -> tuple[Path, Path]:
    """Сохранить таблицу и график в указанную папку."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "cache_benchmark.csv"
    plot_path = output_dir / "cache_benchmark.png"

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    figure, axis = plt.subplots(figsize=(10, 6))
    for order_name in ORDERS:
        selected = [row for row in rows if row["порядок"] == order_name]
        axis.plot(
            [row["размер_байт"] for row in selected],
            [row["нс_на_элемент"] for row in selected],
            marker=".",
            markersize=4,
            label=order_name,
        )

    axis.set_xscale("log", base=2)
    axis.set_yscale("log")
    axis.set_xlabel("Размер массива, байт")
    axis.set_ylabel("Время чтения элемента, нс")
    axis.set_title("Размер массива и порядок обхода")
    axis.grid(True, which="both", linestyle="--", alpha=0.4)
    axis.legend()
    figure.tight_layout()
    figure.savefig(plot_path, dpi=160)
    plt.close(figure)
    return csv_path, plot_path


def parse_arguments() -> argparse.Namespace:
    """Разобрать параметры командной строки."""
    parser = argparse.ArgumentParser(
        description="Сравнить три порядка обхода массивов."
    )
    parser.add_argument("--min-kib", type=int, default=1)
    parser.add_argument("--max-mib", type=int, default=32)
    parser.add_argument(
        "--growth",
        type=float,
        default=1.35,
        help="Множитель роста размера (больше 1).",
    )
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument(
        "--target-accesses",
        type=int,
        default=2_000_000,
        help="Минимум чтений за один замер.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "results",
        help="Папка для CSV и PNG.",
    )
    arguments = parser.parse_args()

    if arguments.min_kib < 1 or arguments.max_mib < 1:
        parser.error("--min-kib и --max-mib должны быть > 0")
    if arguments.min_kib * 1024 > arguments.max_mib * 1024 * 1024:
        parser.error("--min-kib должен быть не больше --max-mib")
    if arguments.growth <= 1:
        parser.error("--growth должен быть больше 1")
    if arguments.repeats < 1 or arguments.target_accesses < 1:
        parser.error("--repeats и --target-accesses должны быть > 0")
    return arguments


def main() -> int:
    """Выполнить измерения и сохранить результаты."""
    arguments = parse_arguments()
    sizes = build_sizes(arguments.min_kib, arguments.max_mib, arguments.growth)
    rows: list[dict[str, int | float | str]] = []

    for size in sizes:
        links = array("Q", [0]) * size
        array_size = size * BYTES_PER_ELEMENT
        print(f"Массив: {array_size / 1024:.1f} КиБ", flush=True)

        for order_name in ORDERS:
            elapsed_ns, steps = measure_order(
                links,
                size,
                order_name,
                arguments.repeats,
                arguments.target_accesses,
            )
            rows.append(
                {
                    "элементов": size,
                    "размер_байт": array_size,
                    "порядок": order_name,
                    "нс_на_элемент": elapsed_ns,
                    "повторов_замера": arguments.repeats,
                    "чтений_за_замер": steps,
                }
            )

    csv_path, plot_path = save_results(rows, arguments.output_dir)
    print(f"Таблица: {csv_path}")
    print(f"График:  {plot_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
