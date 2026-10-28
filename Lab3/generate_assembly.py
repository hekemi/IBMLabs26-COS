from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


OPTIMIZATIONS = ("O0", "O2", "O3")


def build_cython_source(root: Path) -> Path:
    subprocess.run(
        [sys.executable, "-m", "cython", "--3str", "series_kernel.pyx", "-o", "series_kernel.c"],
        cwd=root,
        check=True,
    )
    return root / "series_kernel.c"


def write_core_source(destination: Path) -> None:
    destination.write_text(
        """/* Cython-typed core emitted for architecture listing. */
double logarithm_series_core(double x, int n) {
    int k;
    double term = x;
    double result = 0.0;
    for (k = 1; k <= n; ++k) {
        result += term;
        term *= -x * k / (k + 1);
    }
    return result;
}
""",
        encoding="ascii",
    )


def compile_listing(source: Path, destination: Path, machine: str, optimization: str) -> None:
    subprocess.run(
        [
            "gcc",
            machine,
            f"-{optimization}",
            "-S",
            "-masm=intel",
            "-fverbose-asm",
            str(source),
            "-o",
            str(destination),
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Сборка Cython и листингов x86/x86-64")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("listings"))
    args = parser.parse_args()
    root = Path(__file__).parent
    args.output.mkdir(parents=True, exist_ok=True)
    build_cython_source(root)
    core_source = root / "build" / "series_core.c"
    core_source.parent.mkdir(exist_ok=True)
    write_core_source(core_source)

    for machine, name in (("-m32", "x86"), ("-m64", "x86-64")):
        for optimization in OPTIMIZATIONS:
            compile_listing(
                core_source,
                args.output / f"series_{name}_{optimization}.s",
                machine,
                optimization,
            )
    print(f"Листинги сохранены в {args.output}")


if __name__ == "__main__":
    main()
