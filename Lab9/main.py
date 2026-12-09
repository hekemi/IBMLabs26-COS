"""Measure cache associativity by traversing conflict-prone memory regions."""
from __future__ import annotations

import argparse
import csv
import mmap
import statistics
import sys
import time
from pathlib import Path

try:
    import cache_kernel
except ImportError as error:
    raise SystemExit(
        "Модуль cache_kernel не собран. Выполните "
        "`python setup.py build_ext --inplace` в папке Lab9."
    ) from error


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
ELEMENT_SIZE = 4


def parse_arguments() -> argparse.Namespace:
    """Read test size, repetition counts, and output paths from the CLI."""
    parser = argparse.ArgumentParser(
        description="Измерение времени обхода конфликтующих фрагментов памяти."
    )
    parser.add_argument(
        "--cache-kib",
        type=int,
        default=256,
        help="Общий объем рабочего набора в КиБ (по умолчанию: 256).",
    )
    parser.add_argument(
        "--offset-mib",
        type=int,
        default=1,
        help="Смещение между фрагментами в МиБ (по умолчанию: 1).",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=5,
        help="Число измерений для каждой конфигурации (по умолчанию: 5).",
    )
    parser.add_argument(
        "--passes",
        type=int,
        default=32,
        help="Число полных обходов за измерение (по умолчанию: 32).",
    )
    parser.add_argument(
        "--first-fragments",
        type=int,
        default=1,
        help="Первое число фрагментов (по умолчанию: 1).",
    )
    parser.add_argument(
        "--last-fragments",
        type=int,
        default=32,
        help="Последнее число фрагментов (по умолчанию: 32).",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=SCRIPT_DIRECTORY / "results.csv",
        help="Путь для CSV с результатами.",
    )
    parser.add_argument(
        "--plot",
        type=Path,
        default=SCRIPT_DIRECTORY / "results.png",
        help="Путь для графика.",
    )
    arguments = parser.parse_args()

    if arguments.cache_kib < 1:
        parser.error("--cache-kib должен быть положительным")
    if arguments.offset_mib < 1:
        parser.error("--offset-mib должен быть положительным")
    if arguments.repeats < 1 or arguments.passes < 1:
        parser.error("--repeats и --passes должны быть положительными")
    if not 1 <= arguments.first_fragments <= arguments.last_fragments <= 32:
        parser.error("Число фрагментов должно находиться в диапазоне от 1 до 32")
    return arguments


def measure_configuration(
    fragments: int,
    cache_bytes: int,
    offset_bytes: int,
    repeats: int,
    passes: int,
) -> tuple[float | None, float]:
    """Measure median ticks and nanoseconds per element for one fragment count."""
    elements_per_fragment = max(
        1, cache_bytes // fragments // ELEMENT_SIZE
    )
    stride_elements = offset_bytes // ELEMENT_SIZE
    if stride_elements < elements_per_fragment:
        raise ValueError(
            "Смещение между фрагментами должно быть не меньше "
            "размера одного фрагмента."
        )

    # Буфер задается как анонимное отображение памяти. Между фрагментами
    # остается адресный промежуток, но операционная система не выделяет
    # физические страницы для неиспользуемой части отображения.
    buffer_elements = (
        (fragments - 1) * stride_elements + elements_per_fragment
    )
    buffer_bytes = buffer_elements * ELEMENT_SIZE
    with mmap.mmap(-1, buffer_bytes) as memory_map:
        # Формат I — беззнаковое 32-битное целое; значения хранят индексы
        # следующего узла связанного цикла, а не сами измеряемые данные.
        data = memoryview(memory_map).cast("I")
        try:
            start_index = cache_kernel.build_cycle(
                data,
                fragments,
                elements_per_fragment,
                stride_elements,
            )
            visits = fragments * elements_per_fragment * passes
            cycle_samples: list[float] = []
            nanosecond_samples: list[float] = []

            for _ in range(repeats):
                # Внешний таймер работает и на архитектурах, где нет x86 TSC.
                started_ns = time.perf_counter_ns()
                if cache_kernel.has_tsc():
                    elapsed_cycles = cache_kernel.measure_cycles(
                        data, start_index, visits
                    )
                else:
                    elapsed_cycles = None
                elapsed_ns = time.perf_counter_ns() - started_ns

                if elapsed_cycles is not None:
                    cycle_samples.append(elapsed_cycles / visits)
                nanosecond_samples.append(elapsed_ns / visits)
        finally:
            # Освобождаем экспортированный буфер до закрытия mmap; это
            # обязательно для Windows, где отображение нельзя закрыть при
            # существующих представлениях памяти.
            data.release()

    median_cycles = (
        statistics.median(cycle_samples) if cycle_samples else None
    )
    median_nanoseconds = statistics.median(nanosecond_samples)
    return median_cycles, median_nanoseconds


def save_results(
    rows: list[dict[str, int | float | None]], csv_path: Path
) -> None:
    """Write all measurements to a UTF-8 CSV file."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=(
                "fragments",
                "median_tsc_ticks_per_element",
                "median_nanoseconds_per_element",
            ),
        )
        writer.writeheader()
        writer.writerows(rows)


def save_plot(
    rows: list[dict[str, int | float | None]], plot_path: Path
) -> str:
    """Create a graph and return the name of the timing unit used."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError(
            "Не установлена matplotlib. Выполните "
            "`python -m pip install matplotlib`."
        ) from error

    has_tsc = all(
        row["median_tsc_ticks_per_element"] is not None for row in rows
    )
    if has_tsc:
        values = [
            float(row["median_tsc_ticks_per_element"]) for row in rows
        ]
        unit = "такт(ы) TSC"
        label = "Среднее время доступа, такты TSC"
    else:
        values = [
            float(row["median_nanoseconds_per_element"]) for row in rows
        ]
        unit = "нс"
        label = "Среднее время доступа, нс"

    plot_path.parent.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.plot(
        [int(row["fragments"]) for row in rows],
        values,
        marker="o",
        linewidth=1.5,
    )
    axis.set_title("Время доступа в зависимости от числа фрагментов")
    axis.set_xlabel("Число фрагментов")
    axis.set_ylabel(label)
    axis.set_xticks([int(row["fragments"]) for row in rows])
    axis.grid(True, linestyle="--", alpha=0.5)
    figure.tight_layout()
    figure.savefig(plot_path, dpi=150)
    plt.close(figure)
    return unit


def main() -> int:
    """Run the full 1–32-fragment sweep and save its data and graph."""
    arguments = parse_arguments()
    cache_bytes = arguments.cache_kib * 1024
    offset_bytes = arguments.offset_mib * 1024 * 1024
    rows: list[dict[str, int | float | None]] = []

    print(
        f"Рабочий набор: {arguments.cache_kib} КиБ; "
        f"смещение: {arguments.offset_mib} МиБ; "
        f"TSC: {'доступен' if cache_kernel.has_tsc() else 'недоступен'}"
    )
    for fragments in range(
        arguments.first_fragments, arguments.last_fragments + 1
    ):
        try:
            cycles, nanoseconds = measure_configuration(
                fragments,
                cache_bytes,
                offset_bytes,
                arguments.repeats,
                arguments.passes,
            )
        except (MemoryError, OSError, ValueError) as error:
            print(
                f"Ошибка для {fragments} фрагментов: {error}",
                file=sys.stderr,
            )
            return 1

        rows.append(
            {
                "fragments": fragments,
                "median_tsc_ticks_per_element": (
                    round(cycles, 3) if cycles is not None else None
                ),
                "median_nanoseconds_per_element": round(nanoseconds, 3),
            }
        )
        time_value = cycles if cycles is not None else nanoseconds
        time_unit = "тактов TSC" if cycles is not None else "нс"
        print(
            f"{fragments:2d} фрагм.: {time_value:.3f} {time_unit}/элемент"
        )

    try:
        save_results(rows, arguments.csv)
        unit = save_plot(rows, arguments.plot)
    except (OSError, RuntimeError) as error:
        print(f"Ошибка сохранения результатов: {error}", file=sys.stderr)
        return 1

    print(f"CSV: {arguments.csv}")
    print(f"График ({unit}): {arguments.plot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
